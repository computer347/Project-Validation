# DEPENDENCIES: Method Ledger (Project-Validation)

Updated: 2026-11-20 (Phase 0: only state files and tooling exist; planned modules are marked "planned"). Update in the same change as any structural edit.

## Module map
| File / module | Purpose | Depends on | Used by |
|---|---|---|---|
| tools/check_state.py | state-file checks; spec-before-analysis rule (Phase 1) | git, stdlib | tools/hooks/pre-commit, `method check` |
| tools/hooks/pre-commit | runs check_state in pre-commit mode (fast tests added in Phase 1) | tools/check_state.py | git (via `core.hooksPath`) |
| harness/ledger_harness/config.py (planned) | all thresholds, costs, paths, allowlist | — | everything |
| harness/ledger_harness/ (planned) | CLI `ledger`, checks, run log, verdict | config | skill, site |
| site/build.py (planned) | static site from YAML | jinja2, config | `ledger build-site` |
| .claude/skills/method/SKILL.md (planned) | thin skill over builder | ledger CLI | Mike via Claude Code |

## Data flow (core loop)
projects/<slug>/SPEC.md → git commit + push → analysis/ runs → run log in projects/<slug>/PROGRESS.md → checks → projects/<slug>/verdict.yaml → site/build.py → site/out/

## Paths
| Path | Used in | In config? | Why hardcoded (if so) |
|---|---|---|---|
| SPEC.md, PROGRESS.md, … (repo root) | tools/check_state.py | no | builder convention; the script must run without the package installed |

## Environment variables
| Name | Used in | Required? | Example |
|---|---|---|---|

## External services & APIs
| Service | Used in | Auth | Failure behaviour shown to user |
|---|---|---|---|
| GitHub (git push, activity API) | check_state (planned), site build (planned) | gh login (keyring) | planned: error naming the project and the missing push |
| Chen-Zimmermann open data (planned) | replication | none | planned |
| Ken French data library (planned) | replication | none | planned |

## Data stores
| DB / file / bucket | Tables / keys | Read by | Written by |
|---|---|---|---|
| git repo (files) | projects/, papers/ | site build, check_state | Mike, ledger CLI |

## Ports, jobs & processes
- git pre-commit hook — `git config core.hooksPath tools/hooks`

## Cross-project links
- none
