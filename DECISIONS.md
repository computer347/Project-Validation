# DECISIONS: Method Ledger (Project-Validation)

One entry per significant choice. Newest first. Keep each short.

## D-006: General core with check packs (2026-11-20)
- **Choice:** a check is a function in a named pack (`ledger_harness/packs/<pack>/`) returning `{passed, value, threshold, detail, evidence_level}`. The pre-registration declares `pack` and `planned_checks`; the verdict contains exactly those. v1 ships `finance`.
- **Default I almost used:** six hard-coded finance checks in the verdict schema (the blueprint).
- **Options considered:** A — fixed finance checks / B — general core + one pack / C — several packs in v1.
- **Constraints that decided it:** Mike will use the ledger for future, non-finance projects (Q4, Q18), and no second pack has a real project to test it against yet.
- **Assumptions:** other domains' checks fit the same result shape (safe: `value` and `detail` are free-form; the shape is the reviewer-style record, not a statistic).
- **Why:** same v1 effort; avoids a schema rewrite at the first non-finance project. Confirmed by Mike (Q18).
- **Reversal trigger:** a second pack whose checks don't fit the result shape.
- **Status:** active

## D-005: Site generator (2026-11-20)
- **Choice:** `site/build.py` renders Jinja2 templates to static HTML in `site/out/`; published on GitHub Pages.
- **Default I almost used:** a JS static-site generator (Astro).
- **Options considered:** A — Python + Jinja2 / B — Astro / C — feed Mike's portfolio site.
- **Constraints that decided it:** one user, one language, rebuild with one command, read-only pages.
- **Assumptions:** no client-side interactivity needed beyond sorting/filtering (safe: a small inline script can add it).
- **Why:** reads the same YAML the harness writes, no second toolchain. Confirmed by Mike (grill-me Q5).
- **Reversal trigger:** revisit if the site needs search across many papers or interactive charts.
- **Status:** active

## D-004: Trial identity = config hash (2026-11-20)
- **Choice:** a trial is the SHA-256 of canonical JSON (sorted keys, no whitespace) of `{signal, params, sample, code}` for one run, where `code` is the SHA-256 of each analysis source file's content; the run log stores the first 12 hex characters. Trials = distinct hashes in the project's run log.
- **Default I almost used:** counting every run.
- **Options considered:** A — distinct config hash / B — every run / C — Mike types the count.
- **Constraints that decided it:** reruns for bug fixes must not inflate the count; any tweak must. Confirmed by Mike (grill-me Q10).
- **Assumptions:** every input that changes results is in the config or the analysis source (known: code is hashed, confirmed by Mike, Q17). Data files are not hashed (safe: the sample definition names their version).
- **Why:** makes the multiple-testing input computed, not typed.
- **Reversal trigger:** if two runs with the same hash give different results, the hash is missing an input.
- **Status:** active

## D-003: Proof that the spec came first (2026-11-20)
- **Choice:** `check_state.py` requires, for each project with files in `analysis/`, that the commit that first added the pre-registration block to `SPEC.md` is an ancestor of `origin/main` (`git merge-base --is-ancestor`) and an ancestor of the first commit touching `analysis/`. A later change to the block itself → verdict `refused`; prose edits to SPEC.md (deviation notes) are allowed. The site shows the push time from GitHub's server-side record.
- **Default I almost used:** comparing commit dates (set by the local clock; can be backdated).
- **Options considered:** A — commit order only / B — commit order + pushed to GitHub / C — B + OpenTimestamps.
- **Constraints that decided it:** an outsider must be able to check the order without trusting Mike's clock. Mike chose B (grill-me Q3).
- **Assumptions:** GitHub's repository activity API (`GET /repos/{owner}/{repo}/activity`) returns push times for old pushes (risky, unverified: check retention in Phase 1 against this repo's first push; fallback is a GitHub Action that records each push's server time in its run log).
- **Why:** the push is recorded by GitHub, not by Mike's machine.
- **Reversal trigger:** if the activity API drops old pushes, switch the site's source to the Action run record or add OpenTimestamps.
- **Status:** active

## D-002: Storage and data model (2026-11-20)
- **Choice:** plain files in git. Projects: `projects/<slug>/{SPEC.md, PROGRESS.md, analysis/, verdict.yaml, results.md}`. The pre-registration lives in `SPEC.md` as one fenced ```yaml block under "## Pre-registration (machine-readable)", validated by one JSON Schema in `schema/` (confirmed by Mike, Q15: this is not a separate prereg document). Run log is a Markdown table in the project's `PROGRESS.md`. Papers: `papers/<author-year-keyword>.yaml`. Times are UTC ISO 8601.
- **Default I almost used:** SQLite.
- **Options considered:** A — YAML/Markdown in git / B — SQLite / C — JSON files.
- **Constraints that decided it:** tens of records, one user, and git history *is* the audit trail the ledger exists to show; a database file would hide edits in binary diffs.
- **Assumptions:** under ~1,000 records for years (safe: the format can be loaded into SQLite later).
- **Why:** every change to a spec, run log or verdict is a readable diff on GitHub.
- **Reversal trigger:** site build over 10 s, or queries across projects get awkward.
- **Status:** active

## D-001: Language, runtime and package manager (2026-11-20)
- **Choice:** Python 3.15.2 via uv, pinned in `.python-version`, dependencies locked in `uv.lock`.
- **Default I almost used:** Python 3.13 (safest wheel coverage).
- **Options considered:** A — 3.15 / B — 3.13 / C — 3.12.
- **Constraints that decided it:** Mike's rule: newest if the stack works on it, else 3.13. Checked: `uv pip compile --python-version 3.15 --only-binary :all:` resolves numpy, pandas, scipy, statsmodels, pyarrow; pyyaml has no cp315 wheel but `uv pip install pyyaml` built 6.0.3 on 3.15.2 (pure-Python loader).
- **Assumptions:** packages added later also support 3.15 (safe: switch the pin to 3.14, which resolved the whole stack from wheels).
- **Why:** meets Mike's rule with evidence.
- **Reversal trigger:** any required package fails to install or test on 3.15.
- **Status:** active
