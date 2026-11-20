"""`ledger` command line. Phase 1 skeleton: crude, one module."""

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import re
import subprocess
import sys

import jsonschema
import yaml

from ledger_harness import config
from ledger_harness.packs import finance

PACKS = {"finance": finance}
ROOT = config.REPO_ROOT


class LedgerError(Exception):
    """A problem shown to Mike as 'ERROR: ...' with exit code 1."""


# --- helpers ------------------------------------------------------------------

def project_dir(slug):
    return ROOT / config.PROJECTS_DIRNAME / slug


def require_project(slug):
    p = project_dir(slug)
    if not p.is_dir():
        raise LedgerError("no project '%s' (expected folder %s). Create it with: uv run ledger new %s" % (slug, p, slug))
    return p


def load_check_state():
    path = ROOT / "tools" / "check_state.py"
    spec = importlib.util.spec_from_file_location("check_state", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def git(*args):
    res = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if res.returncode != 0:
        return None
    return res.stdout


def parse_prereg(spec_text, where):
    i = spec_text.find(config.PREREG_HEADING)
    if i < 0:
        raise LedgerError("%s has no '%s' section." % (where, config.PREREG_HEADING))
    m = re.search(r"```yaml\n(.*?)```", spec_text[i:], re.DOTALL)
    if not m:
        raise LedgerError("%s: no ```yaml block under '%s'." % (where, config.PREREG_HEADING))
    try:
        data = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        raise LedgerError("%s: the pre-registration block is not valid YAML: %s" % (where, e))
    if not isinstance(data, dict):
        raise LedgerError("%s: the pre-registration block must be a YAML mapping." % where)
    return data


def prereg_errors(data):
    schema = json.loads((ROOT / config.SCHEMA_FILE).read_text())
    errors = []
    for e in sorted(jsonschema.Draft202012Validator(schema).iter_errors(data), key=lambda e: list(e.path)):
        field = "/".join(str(p) for p in e.path) or "(top level)"
        errors.append("%s: %s" % (field, e.message))
    pack = PACKS.get(data.get("pack"))
    if pack:
        for c in data.get("planned_checks") or []:
            if c not in pack.CHECKS:
                errors.append("planned_checks: '%s' is not a check in the %s pack (known: %s)" % (c, data["pack"], ", ".join(pack.CHECKS)))
        for k in data.get("kill_criteria") or []:
            if isinstance(k, dict) and k.get("metric") not in pack.METRICS:
                errors.append("kill_criteria: metric '%s' is not available in the %s pack (known: %s)" % (k.get("metric"), data["pack"], ", ".join(pack.METRICS)))
    return errors


def load_valid_prereg(slug):
    p = require_project(slug)
    spec_path = p / config.PROJECT_SPEC_NAME
    data = parse_prereg(spec_path.read_text(), str(spec_path.relative_to(ROOT)))
    errs = prereg_errors(data)
    if errs:
        raise LedgerError("pre-registration in %s is invalid:\n  - %s" % (spec_path.relative_to(ROOT), "\n  - ".join(errs)))
    return data


def trial_hash(analysis_config, analysis_dir):
    code = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(analysis_dir.glob("*.py"))}
    payload = json.dumps({"config": analysis_config, "code": code}, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode()).hexdigest()[: config.TRIAL_HASH_LEN]


def run_log_rows(progress_text):
    i = progress_text.find(config.RUN_LOG_HEADING)
    if i < 0:
        raise LedgerError("project PROGRESS.md has no '%s' section." % config.RUN_LOG_HEADING)
    rows = []
    for line in progress_text[i:].splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) == 5 and cells[0].isdigit():
            rows.append({"n": int(cells[0]), "utc": cells[1], "trial": cells[2], "holdout": cells[3], "note": cells[4]})
    return rows


def now_utc():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# --- commands -----------------------------------------------------------------

def cmd_new(args):
    slug = args.slug
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug):
        raise LedgerError("slug '%s' must be lowercase letters, digits and dashes." % slug)
    p = project_dir(slug)
    if p.exists():
        raise LedgerError("project folder %s already exists; not overwriting it." % p)
    (p / config.ANALYSIS_DIRNAME).mkdir(parents=True)
    tdir = ROOT / config.PROJECT_TEMPLATE_DIR
    for name in (config.PROJECT_SPEC_NAME, config.PROJECT_PROGRESS_NAME):
        (p / name).write_text((tdir / name).read_text().replace("{{slug}}", slug))
    print("Created %s" % p.relative_to(ROOT))
    print("Next: fill in %s/%s (including the pre-registration block), run `uv run ledger validate %s`," % (p.relative_to(ROOT), config.PROJECT_SPEC_NAME, slug))
    print("then commit and push it BEFORE adding anything to %s/." % config.ANALYSIS_DIRNAME)


def cmd_validate(args):
    load_valid_prereg(args.slug)
    print("OK: pre-registration for '%s' is valid." % args.slug)


def cmd_run(args):
    slug = args.slug
    p = require_project(slug)
    problems = load_check_state().spec_first_problems(ROOT, slug, config)
    if problems:
        raise LedgerError("refusing to run analysis:\n  - " + "\n  - ".join(problems))
    load_valid_prereg(slug)
    adir = p / config.ANALYSIS_DIRNAME
    entry, cfg_path = adir / config.ANALYSIS_ENTRY, adir / config.ANALYSIS_CONFIG
    for f in (entry, cfg_path):
        if not f.exists():
            raise LedgerError("missing %s (the analysis needs %s defining run(config) and %s)." % (f.relative_to(ROOT), config.ANALYSIS_ENTRY, config.ANALYSIS_CONFIG))
    analysis_config = yaml.safe_load(cfg_path.read_text()) or {}
    h = trial_hash(analysis_config, adir)
    spec = importlib.util.spec_from_file_location("analysis_run_%s" % slug.replace("-", "_"), entry)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    returns = [float(x) for x in mod.run(analysis_config)]
    rdir = p / config.RUNS_DIRNAME
    rdir.mkdir(exist_ok=True)
    (rdir / ("%s.json" % h)).write_text(json.dumps({"trial": h, "config": analysis_config, "returns": returns}, indent=1))
    prog = p / config.PROJECT_PROGRESS_NAME
    text = prog.read_text()
    rows = run_log_rows(text)
    n = rows[-1]["n"] + 1 if rows else 1
    note = (args.note or "").replace("|", "/")
    prog.write_text(text.rstrip("\n") + "\n| %d | %s | %s | no | %s |\n" % (n, now_utc(), h, note))
    trials = len({r["trial"] for r in rows} | {h})
    print("Run %d logged: trial %s, %d returns. Distinct trials so far: %d." % (n, h, len(returns), trials))


def registered_prereg(slug):
    """The pre-registration as pushed before analysis started, or None if unknown."""
    rel = "%s/%s" % (config.PROJECTS_DIRNAME, slug)
    out = git("log", "--reverse", "--format=%H", "--", "%s/%s" % (rel, config.ANALYSIS_DIRNAME))
    first = (out or "").split()[:1]
    ref = ("%s^" % first[0]) if first else "%s/%s" % (config.GIT_REMOTE, config.GIT_BRANCH)
    text = git("show", "%s:%s/%s" % (ref, rel, config.PROJECT_SPEC_NAME))
    if text is None:
        return None
    return parse_prereg(text, "registered spec at %s" % ref)


def kill_hit(crit, value):
    op, v = crit["op"], crit["value"]
    return {"<": value < v, "<=": value <= v, ">": value > v, ">=": value >= v}[op]


def cmd_verdict(args):
    slug = args.slug
    p = require_project(slug)
    pre = load_valid_prereg(slug)
    pack = PACKS[pre["pack"]]
    rows = run_log_rows((p / config.PROJECT_PROGRESS_NAME).read_text())
    if not rows:
        raise LedgerError("no runs logged for '%s'. Run `uv run ledger run %s` first." % (slug, slug))
    trial = args.trial or rows[-1]["trial"]
    run_file = p / config.RUNS_DIRNAME / ("%s.json" % trial)
    if not run_file.exists():
        raise LedgerError("no saved output for trial %s (%s)." % (trial, run_file.relative_to(ROOT)))
    returns = json.loads(run_file.read_text())["returns"]
    trials = len({r["trial"] for r in rows})

    refused = list(load_check_state().spec_first_problems(ROOT, slug, config))
    reg = registered_prereg(slug)
    if reg is None:
        refused.append("could not read the registered pre-registration from git.")
    elif reg != pre:
        refused.append("the pre-registration block differs from the version registered before analysis started.")

    checks, not_checked = {}, []
    for name in pre["planned_checks"]:
        fn = pack.IMPLEMENTED.get(name)
        if fn is None:
            not_checked.append({"check": name, "reason": "not built yet (Phase 1 skeleton)"})
            continue
        try:
            checks[name] = fn(returns, pre["frequency"], trials, pre.get("thresholds") or {})
        except ValueError as e:
            not_checked.append({"check": name, "reason": "could not run: %s" % e})
    m = pack.metrics(returns, pre["frequency"])
    kills = [dict(k, actual=round(m[k["metric"]], 4), hit=kill_hit(k, m[k["metric"]])) for k in pre["kill_criteria"]]

    if refused:
        status = "refused"
    elif any(k["hit"] for k in kills) or any(not c["passed"] for c in checks.values()):
        status = "killed"
    elif not_checked:
        status = "inconclusive"
    else:
        status = "survived"
    verdict = {
        "slug": slug,
        "status": status,
        "type": pre["type"],
        "pack": pre["pack"],
        "trial": trial,
        "trials": trials,
        "checks": checks,
        "kill_criteria": kills,
        "not_checked": not_checked,
        "refused_because": refused,
        "deviations_from_prereg": [],
        "generated_utc": now_utc(),
        "signed_by": config.OWNER_NAME,
    }
    out = p / config.VERDICT_NAME
    out.write_text(yaml.safe_dump(verdict, sort_keys=False))
    print("Verdict for '%s': %s (%d trial(s); %d check(s) run, %d not checked). Written to %s"
          % (slug, status, trials, len(checks), len(not_checked), out.relative_to(ROOT)))


def cmd_build_site(args):
    from ledger_harness import site_build

    out = site_build.build()
    print("Site written to %s" % out.relative_to(ROOT))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ledger", description="Method Ledger")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn, helptext in [
        ("new", cmd_new, "scaffold projects/<slug>"),
        ("validate", cmd_validate, "check the pre-registration block"),
        ("run", cmd_run, "run analysis/run.py and log the trial"),
        ("verdict", cmd_verdict, "run the planned checks and write verdict.yaml"),
    ]:
        sp = sub.add_parser(name, help=helptext)
        sp.add_argument("slug")
        sp.set_defaults(fn=fn)
        if name == "run":
            sp.add_argument("--note", default="")
        if name == "verdict":
            sp.add_argument("--trial", default=None, help="trial hash (default: latest run)")
    sp = sub.add_parser("build-site", help="render site/out from the YAML")
    sp.set_defaults(fn=cmd_build_site)
    args = ap.parse_args(argv)
    try:
        args.fn(args)
    except LedgerError as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
