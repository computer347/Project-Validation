# PROGRESS: Method Ledger (Project-Validation)

**Tier:** Tool
**Phase:** 1 Skeleton
**Next step:** Phase 1: pre-registration schema + project template, then `ledger new/validate/run/verdict/build-site` crude loop.

## How to run it
- Run: not yet (`uv run ledger …` coming in Phase 1)
- Test: `uv run pytest -q`
- State check: `python3 tools/check_state.py`
- Try the core loop yourself: not yet available.

## Assumptions
- macOS, zsh, Apple Silicon — checked (`uname`, shell)
- Python 3.15.2 + uv 0.13.8 work for the stack — checked (D-001)
- Repo `computer347/Project-Validation` public and empty, gh logged in as computer347 — checked (`gh repo view`, `gh auth status`)
- GitHub activity API records each push with a server timestamp — checked (`gh api repos/computer347/Project-Validation/activity` → branch_creation, after=4b081dc, 2026-11-20T20:56:57Z). It records only the pushed head, so a spec commit's push time = the earliest push whose head has it as an ancestor.
- GitHub activity API keeps those records long-term — unknown (cannot be checked today; fallback in D-003 is a GitHub Action that records each push's server time)
- Multiple-testing rule, status mapping, E0–E3 meanings, 20% size cut — asked (Q16)
- Planted Sharpe 1.5 survives the full default verdict ~98% of the time — checked (own simulation, 2,000 runs, iid normal, 20% holdout: 0.980; Sharpe 0.8: 0.788)
- A fresh clone has no pre-commit hook until `core.hooksPath` is set — checked (review F11); Phase 1: `ledger` warns when it is unset
- CLI name `ledger`, ~20 projects/~50 papers in a year, phone-readable site — assumed
- One verdict with 1,000 shuffles runs in under a minute — assumed (SPEC constraints)
- Chen-Zimmermann publishes a Mom12m in-sample t-stat to compare against — assumed (verify in Phase 2 before building the replication)

## Core gate
Tick only with evidence after the dash (command and result, or what was done and seen). For an item that can't apply to this project, leave it unticked and write "n/a" plus the reason after the dash.

### All tiers
- [ ] Every acceptance criterion has a passing check (Demo: a manual check is fine) —
- [ ] Core loop works from a fresh start (fresh clone/install or cleared data) —
- [ ] No known bugs in the core loop —
- [ ] No failure on the core loop is silent —
- [ ] Stubs and fake data: none left in the core loop (Demo: all listed below and the user knows) —
- [ ] No secrets in code or git history —
- [ ] Significant choices recorded; no risky assumption left unconfirmed —
- [ ] Explain-back done and the user understood it —
- [ ] User has done the core loop themselves and confirmed it —

### Tool and Product
- [ ] Automated tests derived from the spec cover every criterion and business-rule example —
- [ ] Combined edge cases listed and tested —
- [ ] Break-it pass done; every failure shows a visible error —
- [ ] Usability pass done: a newcomer could complete the core loop without being told how —
- [ ] Review checklist passed (`references/review-checklist.md`), including security and data safety —
- [ ] README setup works when followed literally from a fresh clone —
- [ ] `DEPENDENCIES.md` matches the code; no unlisted hardcoded paths —
- [ ] Core logic with calculations or rules: property tests, and a mutation check with no important surviving mutants (n/a if the core is glue) —

## Ship
Tool tier deployed to GitHub Pages. Details in builder `references/phase-4-ship.md`.
- [ ] Deployed from a clean, tagged commit with all tests passing —
- [ ] Production config and secrets separate from development; debug off —
- [ ] Backup of real data exists and a restore was tested —
- [ ] Way back to the previous version written in the README as commands —
- [ ] Live errors reach somewhere the user looks; test error received —
- [ ] Spending capped at the provider —
- [ ] Core loop run on the live version —
- [ ] Version, date, and where it runs recorded below —

## Works (with evidence)
- Spec-before-analysis rule in `tools/check_state.py` (SPEC criterion 3) — `uv run pytest -q` → 8 passed; 6 of the 8 failed on their assertions before the rule existed (2026-11-20)

## Unverified

## Known bugs

## Stubs / fakes

## Overrides

## Releases

## Log (ten most recent; git has the rest)
- 2026-11-20: Phase 1 started: uv project (Python 3.15.2), central config, spec-first rule + tests, hook runs fast tests.
- 2026-11-20: Q19: `ledger suggest` added to SPEC as criterion 11 (Phase 3).
- 2026-11-20: Q18: general core + finance check pack (D-006, SPEC spec change).
- 2026-11-20: Phase 0 signed off by Mike in chat ("yes push, signed off"); pushed to origin/main.
- 2026-11-20: Phase 0 review (route Full read, 11 findings): F1 changed the positive-control gate (Q14), F2–F11 fixed in SPEC/CLAUDE/DECISIONS; Q15–Q17 answered.
- 2026-11-20: Phase 0. Grill-me run and confirmed (`docs/decisions-2026-11-20-grill-me.md`); SPEC, DECISIONS (D-001..D-005), state files, `tools/check_state.py` copied unchanged, pre-commit hook installed.
