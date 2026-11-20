"""Render the ledger site from projects/*/ and papers/*.yaml. Phase 1: crude."""

import json
import subprocess

import jinja2
import yaml

from ledger_harness import config
from ledger_harness.cli import LedgerError, parse_prereg

ROOT = config.REPO_ROOT

PAGE = jinja2.Template("""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Method Ledger</title></head>
<body>
<h1>Method Ledger</h1>
<p><strong>{{ owner_statement }}</strong></p>
<p><a href="papers.html">Papers</a></p>
<table border="1" cellpadding="4">
<tr><th>Project</th><th>Type</th><th>Hypothesis</th><th>Spec pushed (GitHub)</th><th>Checks passed</th><th>Status</th></tr>
{% for r in rows %}<tr>
<td><a href="{{ r.link }}">{{ r.slug }}</a></td><td>{{ r.type }}</td><td>{{ r.hypothesis }}</td>
<td>{{ r.pushed }}</td><td>{{ r.checks }}</td><td>{{ r.status }}</td>
</tr>{% else %}<tr><td colspan="6">No projects yet.</td></tr>{% endfor %}
</table>
</body></html>
""", autoescape=True)

PAPERS = jinja2.Template("""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Method Ledger papers</title></head>
<body><h1>Papers</h1><p><strong>{{ owner_statement }}</strong></p><p><a href="index.html">Projects</a></p>
<ul>{% for p in papers %}<li>{{ p.id }}: {{ p.title }}</li>{% else %}<li>No papers yet.</li>{% endfor %}</ul>
</body></html>
""", autoescape=True)


def git(*args):
    res = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return res.stdout if res.returncode == 0 else None


def push_activity():
    """GitHub's server-recorded pushes, oldest first, or an error string."""
    try:
        res = subprocess.run(
            ["gh", "api", "--paginate", "repos/%s/activity" % config.GITHUB_REPO],
            cwd=ROOT, capture_output=True, text=True, timeout=60,
        )
    except (OSError, subprocess.SubprocessError) as e:
        return "gh not available: %s" % e
    if res.returncode != 0:
        return "GitHub activity API failed: %s" % (res.stderr.strip() or res.returncode)
    items = json.loads(res.stdout or "[]")
    return sorted(items, key=lambda a: a["timestamp"])


def pushed_time(prereg_commit, activity):
    if isinstance(activity, str):
        return "unavailable (%s)" % activity
    for a in activity:
        after = a.get("after", "")
        if after and git("merge-base", "--is-ancestor", prereg_commit, after) is not None:
            return a["timestamp"]
    return "no GitHub push record found"


def build():
    out = ROOT / config.SITE_OUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    activity = None
    rows = []
    pdir = ROOT / config.PROJECTS_DIRNAME
    for proj in sorted(pdir.iterdir() if pdir.exists() else []):
        spec = proj / config.PROJECT_SPEC_NAME
        if not spec.exists():
            continue
        rel = proj.relative_to(ROOT).as_posix()
        try:
            pre = parse_prereg(spec.read_text(), rel)
        except LedgerError as e:
            rows.append({"slug": proj.name, "type": "?", "hypothesis": "unreadable spec: %s" % e,
                         "pushed": "-", "checks": "-", "status": "no verdict", "link": "%s/tree/%s/%s" % (config.GITHUB_REPO_URL, config.GIT_BRANCH, rel)})
            continue
        commits = (git("log", "--reverse", "--format=%H", "-S", config.PREREG_HEADING, "--", "%s/%s" % (rel, config.PROJECT_SPEC_NAME)) or "").split()
        if commits:
            if activity is None:
                activity = push_activity()
            pushed = pushed_time(commits[0], activity)
        else:
            pushed = "not committed"
        vpath = proj / config.VERDICT_NAME
        if vpath.exists():
            v = yaml.safe_load(vpath.read_text())
            planned = len(pre.get("planned_checks") or [])
            passed = sum(1 for c in (v.get("checks") or {}).values() if c.get("passed"))
            checks, status = "%d of %d" % (passed, planned), v["status"]
        else:
            checks, status = "-", "no verdict yet"
        rows.append({"slug": proj.name, "type": pre.get("type", "?"), "hypothesis": pre.get("hypothesis", ""),
                     "pushed": pushed, "checks": checks, "status": status,
                     "link": "%s/tree/%s/%s" % (config.GITHUB_REPO_URL, config.GIT_BRANCH, rel)})
    papers = []
    for f in sorted((ROOT / "papers").glob("*.yaml")) if (ROOT / "papers").exists() else []:
        d = yaml.safe_load(f.read_text()) or {}
        papers.append({"id": d.get("id", f.stem), "title": d.get("title", "")})
    (out / "index.html").write_text(PAGE.render(rows=rows, owner_statement=config.OWNER_STATEMENT))
    (out / "papers.html").write_text(PAPERS.render(papers=papers, owner_statement=config.OWNER_STATEMENT))
    return out
