# DEPENDENCIES: Method Ledger (Project-Validation)

Updated: 2026-11-20 (Phase 1 skeleton). Update in the same change as any structural edit.

## Module map
| File / module | Purpose | Depends on | Used by |
|---|---|---|---|
| tools/check_state.py | state-file checks; spec-before-analysis rule (Phase 1) | git, stdlib | tools/hooks/pre-commit, `method check` |
| tools/hooks/pre-commit | runs check_state in pre-commit mode (fast tests added in Phase 1) | tools/check_state.py | git (via `core.hooksPath`) |
| harness/ledger_harness/config.py | all thresholds, paths, repo names, owner statement (stdlib only) | — | everything, incl. check_state (loaded by path) |
| harness/ledger_harness/cli.py | `ledger new/validate/run/verdict/build-site`; prereg parsing, trial hash, run log, verdict | config, packs, tools/check_state.py (loaded by path, for spec_first_problems), pyyaml, jsonschema, schema/prereg.schema.json, templates/project/ | Mike, site_build |
| harness/ledger_harness/packs/finance.py | finance checks (multiple_testing only so far) and metrics | config | cli |
| harness/ledger_harness/site_build.py | renders site/out/index.html, papers.html | cli (parse_prereg), jinja2, gh CLI | cli build-site, site/build.py |
| site/build.py | thin wrapper: `ledger build-site` | cli | Mike |
| schema/prereg.schema.json | JSON Schema for the pre-registration block | — | cli |
| templates/project/{SPEC,PROGRESS}.md | files copied by `ledger new` | — | cli |
| harness/tests/test_spec_first.py | spec-first rule tests (temp git repos with bare origin) | tools/check_state.py, config | pytest, pre-commit hook |
| .claude/skills/method/SKILL.md (planned) | thin skill over builder | ledger CLI | Mike via Claude Code |

## Data flow (core loop)
projects/<slug>/SPEC.md → git commit + push → analysis/run.py + config.yaml → `ledger run` → runs/<trial>.json + run log row in projects/<slug>/PROGRESS.md → `ledger verdict` (pack checks, kill criteria, registered-vs-current prereg) → projects/<slug>/verdict.yaml → `ledger build-site` (+ GitHub activity API for push time) → site/out/ (git-ignored)

## Paths
| Path | Used in | In config? | Why hardcoded (if so) |
|---|---|---|---|
| SPEC.md, PROGRESS.md, … (repo root) | tools/check_state.py | no | builder convention; the script must run without the package installed |
| harness/ledger_harness/config.py | tools/check_state.py | no | the script loads config from this path |
| tools/check_state.py | cli.py | no | single source of the spec-first rule |

## Environment variables
| Name | Used in | Required? | Example |
|---|---|---|---|

## External services & APIs
| Service | Used in | Auth | Failure behaviour shown to user |
|---|---|---|---|
| git remote origin/main | check_state, cli run/verdict | gh login (keyring) for push | error naming the project and the missing push |
| GitHub activity API via `gh api` | site_build | gh login | push-time cell shows "unavailable (<reason>)" |
| Chen-Zimmermann open data (planned) | replication | none | planned |
| Ken French data library (planned) | replication | none | planned |

## Data stores
| DB / file / bucket | Tables / keys | Read by | Written by |
|---|---|---|---|
| git repo (files) | projects/<slug>/{SPEC.md, PROGRESS.md run log, analysis/, runs/*.json, verdict.yaml}, papers/ | cli, site_build, check_state | Mike, ledger CLI |

## Ports, jobs & processes
- git pre-commit hook — `git config core.hooksPath tools/hooks`; runs check_state --pre-commit and `uv run --frozen pytest -q`

## Cross-project links
- none
