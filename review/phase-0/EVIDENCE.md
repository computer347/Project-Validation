# Evidence card: phase-0 — Method Ledger Phase 0 (spec, state files, state check)
Change: (root)..919b4b2   Owner: Mike   Reviewer: Claude Opus 5.5 (fresh context), 2026-11-20
Executed: yes — python3 3.15.2, git, gh (read-only), stdlib numerics. Probes ran on scratch clones in `<scratchpad>/review0/` (`base`, `p1`–`p9`, `m1`), never on the repo.
Base check: n/a (feature; root commit, no "before")

## Story (under 15 lines)
Phase 0 of a Tool-tier project: turns the confirmed grill-me record (docs/decisions-2026-11-20-grill-me.md) into SPEC.md (10 ACs, 10 worked
business rules, 5 items marked assumed), DECISIONS.md (D-001..D-005, Choice checkpoint on stack and data model), PROGRESS/BACKLOG/DEPENDENCIES/
CLAUDE.md, copies builder's check_state.py unchanged and wires it as a pre-commit hook via `core.hooksPath`. No product code yet; the
spec-before-analysis rule is deliberately deferred to Phase 1. Remote `computer347/Project-Validation` is PUBLIC and empty; nothing pushed.

## Diff map
Docs 9 (SPEC, DECISIONS, PROGRESS, BACKLOG, DEPENDENCIES, CLAUDE.md, 2 in docs/) | Derived 1 (tools/check_state.py, vendored: cmp match) |
Build 2 (.gitignore, tools/hooks/pre-commit; plus local `core.hooksPath`) | Source 0 | Test 0.  Out-of-scope hunks: none.

## Route: Full read
Rules fired: build/CI change — tools/hooks/pre-commit, .gitignore, core.hooksPath; refuted claim — commit message "missing DECISIONS.md -> FAILED, 2 errors" (F4).
Full read here = ~300 lines of Markdown + a 4-line hook; check_state.py needs no reading (byte-identical to builder).
Area trust: tools/: probation; state docs (root *.md, docs/): probation.

## Findings (verified, worst first)
- F1 high, spec conflict: the confirmed control gate (decisions:13, SPEC:18 "Sharpe 0.8 over 480 months ... survived in ≥95 of 100") is not reachable under the
  confirmed default thresholds (decisions:12) if the control plans oos_split. Sim: P(oos_split)=0.86/0.90/0.94, P(oos+t>3+subperiod)=0.80/0.80/0.65 at holdout 20/30/50%. `python3 -I review0/scripts/posctl.py`. Risk: thresholds get tuned to pass the control.
- F2 medium, requirement not met (R0.1): decision 7 "plus null, oracle and mutation tests" appears nowhere in SPEC/DECISIONS/PROGRESS.
  `grep -n 'oracle\|null' SPEC.md DECISIONS.md PROGRESS.md` → no hits.
- F3 medium, requirement not met (R0.12): CLAUDE.md:10 lacks the rules "ask before assuming anything about the environment or open decisions" and "check
  public-apis when choosing data sources". The line has only scraping, SSRN, retroactive, killed-visible and quote-output rules.
- F4 medium, refuted author claim: the commit message says a copy with "missing DECISIONS.md -> FAILED, 2 errors", but at phase 0 check_state does not
  require tier files (check_state.py:335 `if tier and (phase is None or phase >= 1)`). P2 (DECISIONS.md removed) → `OK: 0 error(s)`, exit 0; P8 (both) → 1 error.
- F5 medium, weakened AC (R0.9): decisions:13 says noise is "killed by placebo + multiple testing ... (trials = 20, 1,000 shuffles)", but SPEC:18 says only
  "pure noise is marked killed". Any check (e.g. costs) could satisfy it, and the parameters are dropped.
- F6 low (R0.12): SPEC:20 makes "killed and refused" as prominent as survivors but leaves out `inconclusive` (blueprint rule 6). "As prominently" has no 30-second check.
- F7 low (R0.3): SPEC:26 says "critical t", but the numbers are normal quantiles (3.02/3.29/3.66 match). With Student-t df=59 the N=20 bar is 3.16, so the
  worked example "t=3.1 passes" would flip. The distribution and df need to be specified.
- F8 low (R0.1): there are additions that are neither marked (assumed) nor in the decisions record. SPEC:39 "~20 projects and ~50 papers", SPEC:45 phone layout, the CLI name `ledger`
  (AC1–8), DECISIONS "Confirmed by Mike (grill-me Q3/Q5/Q10)" (no Q numbers in the frozen record; Jinja2 and SHA-256/12-hex are not in it), D-001 "Mike's rule: ... else 3.13".
- F9 low (R0.7): `method check|verdict|build-site` have no AC (only `method paper` in AC9 and the evals in AC10). "Only adds these four" cannot be checked.
- F10 low (R0.1): some settled items have no SPEC line or AC: the riskiest-assumption ordering (controls on synthetic data before real data), Nordic showpiece (decision 14), and the allowlist hosts (decision 10).
- F11 low (R0.14): the hook depends on per-clone config (P9 fresh clone: `git config core.hooksPath` → exit 1, unset), and check_state's own error text suggests
  `--no-verify`. This matters once the Phase-1 spec-before-analysis rule relies on it.

## Refused: the owner decides
- D-002 "validated by a JSON Schema in `schema/`" vs amendment "Drop the separate prereg.md schema" — judgement — read DECISIONS.md:36, SPEC.md:13.
- Choice checkpoint quality (D-001 stack, D-002 data model, D-005 site) — judgement; E1: all template fields present — read DECISIONS.md:5-53.
- D-003/D-004 risky assumptions deferred to Phase 1/2 instead of asked (choice-checkpoint: "risky unknowns go to the user") — read DECISIONS.md:20,30.
- The 5 (assumed) business rules — genuinely unsettled in the record (E1), acceptance is yours — read SPEC.md:26,32-34,41.
- SPEC.md itself has no confirmation record (the decisions file was confirmed, SPEC was drafted after) — your sign-off is that confirmation.

## Questions (not verified, E0)
- D-003 (DECISIONS:26) keys on "the commit that last changed SPEC.md". Any later edit, such as a Spec-changes line or a deviation note, would postdate analysis and fail forever,
  or discourage recording deviations. Should it be the commit that first added the pre-registration block?
- "Phase-3 gate" (decisions:13, blueprint numbering) sits in builder Phase 2 (SPEC:64) and the mapping is not written down. Is that intended?

## Not checked, and why
- GitHub activity API push-time retention (D-003): network/API behaviour, planned Phase 1.
- D-001 wheel resolution on 3.15: not rerun (needs installs); only `uv 0.13.8` and `python3 3.15.2` seen.
- "(checked public-apis list: yes)" SPEC:57: not re-fetched (network). Same for CZ publishing a Mom12m t-stat (PROGRESS:22).
- Whether the decisions file faithfully records the grill-me session: no transcript available.
- Provenance of docs/method-ledger-blueprint.md: no original to compare.
- Secrets: pattern grep over all history only (no entropy scanner).
- F1 sim covers iid-normal returns, end holdout, in-sample halves, and N=1. Placebo/costs/size_exclusion are not simulated (they can only lower survival).
- The reviewer read the author's commit message (it contains verification claims) before writing claims. It was used only as claims to falsify (F4).

## Rerun
`cd /Users/mikbs/Desktop/dev/Research_Papers && python3 tools/check_state.py && cmp tools/check_state.py <skill>/builder/scripts/check_state.py`
`python3 -I <scratchpad>/review0/scripts/numbers.py; python3 -I <scratchpad>/review0/scripts/posctl.py`

--- appendix ---
`<scratchpad>` = /private/tmp/claude-501/-Users-mikbs-Desktop-dev-Research-Papers/339f3c50-9fca-48b3-b14d-a037f999ec84/scratchpad ; `<skill>` = `<scratchpad>`/my-skills/my-skills

## Requirement points
R0.1 every settled decision (1–15) reflected faithfully; nothing contradicted, dropped, or invented-as-confirmed | R0.2 SPEC.md has every Phase-0 field, 5–10 checkable ACs |
R0.3 business rules as worked examples with correct numbers | R0.4 PROGRESS, BACKLOG, DEPENDENCIES, DECISIONS (Choice checkpoint: stack + data model), CLAUDE.md |
R0.5 tools/check_state.py copied unchanged, passes, fails when it should | R0.6 SPEC-research + kill_criteria + trials_expected, no separate prereg schema, extension planned Phase 1 |
R0.7 `method` thin over builder, adds only paper/check/verdict/build-site | R0.8 trials from run log | R0.9 positive control + noise + replication gate |
R0.10 verdict E0–E3, refused, not_checked | R0.11 site states signature is Mike's alone | R0.12 rules listed in the amendment | R0.13 no secrets (assumed: from review brief) |
R0.14 pre-commit hook installed and blocks (assumed: from decision 4 / brief)

## Claims
| # | Req | Claim | Verdict | Evidence |
|---|---|---|---|---|
| C1 | R0.5 | check_state.py identical to builder copy | Verified | E2: `cmp` exit 0; sha256 both 4db9a961…f054d |
| C2 | R0.5 | state check passes on the change | Verified | E2: `python3 tools/check_state.py` → `OK: 0 error(s), 0 warning(s) [tier Tool, phase 0]` exit 0 |
| C3 | R0.5 | check fails when it should | Verified (in part: tier files not enforced at phase 0, F4) | E2: P1 ticked-no-evidence → `ERROR: Core gate: ticked without evidence` exit 1; P4 "Tool or Product" → `tier is not decided` exit 1; P3 phase 1 w/o DECISIONS → `DECISIONS.md is required at Tool tier` exit 1; P2 phase 0 w/o DECISIONS → OK exit 0 |
| C4 | R0.14 | hook installed and blocks bad commits | Verified | E3: `git config core.hooksPath` → `tools/hooks`; `sh tools/hooks/pre-commit` → OK exit 0; P6 staged foo.py w/o PROGRESS → `Code is staged but PROGRESS.md is not` commit exit 1; P7 ticked-no-evidence → commit exit 1; M1 (hook minus `--pre-commit`) → same P6 commit succeeds (mutation killed by probe) |
| C5 | R0.3 | every worked number is correct | Verified (in part: F7 distribution ambiguity) | E2 numbers.py: bars 3.00/3.02/3.29/3.66 match; 0.8√40=5.0596, 0.5√40=3.1623; 2.00×5bp=0.10%, net 0.40%; oos/placebo/subperiod/trials cases match |
| C6 | R0.9 | control gate is achievable as specified | Refuted (conditional on oos_split being planned for the control) | E2 posctl.py, 4000 sims/fraction: see F1 |
| C7 | R0.1 | "(assumed)" items are genuinely unsettled | Verified | E1: multiple-testing rule, size 20%, status mapping, E-level meanings, latency: none settled in decisions:5-20 (decision 7 says "default thresholds"; blueprint:147 is "Adjusted stat above threshold, or t > 3.0") |
| C8 | R0.1 | nothing invented is marked confirmed | Refuted (low) | E1: F8 |
| C9 | R0.1 | no settled decision dropped | Refuted | E1/E2 grep: F2, F5, F10 |
| C10 | R0.2/R0.4 | Phase-0 files and fields present | Verified | E1: all 7 files tracked (`git ls-files`); SPEC has tier, pitch, core loop, 10 ACs, rules, constraints, out of scope, stack; Product gate group removed |
| C11 | R0.6 | prereg = SPEC-research + 2 fields; extension planned Phase 1 | Verified (in part: D-002 schema refused) | E1 SPEC:13-14, PROGRESS:5; E2 P5 (analysis file, no spec) → OK exit 0, confirming the rule is not yet built, as planned |
| C12 | R0.8/R0.10/R0.11 | trials from log; verdict fields; signature statement | Verified (text) | E1 SPEC:16-17, SPEC:20, D-004 |
| C13 | R0.12 | owner's rules recorded | Refuted (in part) | E1 CLAUDE.md:10: F3 |
| C14 | R0.13 | no secrets committed | Verified | E2: `git log -p --all \| grep -nEi 'ghp_\|github_pat_\|sk-…\|AKIA…\|api[_-]?key *[:=]\|token *[:=]\|password *[:=]\|secret *[:=]\|BEGIN … PRIVATE KEY'` → exit 1 (no match); .DS_Store and .textClipping are ignored, untracked |
| C15 | R0.1 #3 | repo public, empty | Verified | E2: `gh repo view` → `{"isEmpty":true,"visibility":"PUBLIC"}` |

## Test audit
No author tests in this change (Phase 0). check_state.py is vendored builder code; its behaviour was probed (C3, C4), not its own tests.

## Before-and-after sweep
No base exists (root commit). 10 probes on scratch clones (P1–P9, M1); every outcome is listed in C3/C4. The only unexpected result is P2 (F4).
