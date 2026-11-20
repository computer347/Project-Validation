# SPEC: Method Ledger (Project-Validation)

**Tier:** Tool — Mike relies on it himself for months; it moves to Product if other people start submitting projects.
**Pitch:** A public repo, a Python harness and a thin Claude Code skill that turn any of Mike's projects into pre-registered, checked and honestly recorded research, failures included. The core is general; domain-specific checks come in check packs, and v1 ships the finance pack.
**Deadline:** none

Mark anything guessed rather than confirmed by the user with "(assumed)". Decisions confirmed in the grill-me session and its follow-ups are in `docs/decisions-2026-11-20-grill-me.md`.

## Core loop
Scaffold a project → write its research spec (hypothesis, numeric kill criteria, trials_expected, holdout) → commit and **push** the spec → only then run analysis; every distinct config+code is logged as a trial → the harness runs the checks the spec declared from a check pack → `verdict.yaml` → the site rebuilds with the project's row, whatever its status.

## Acceptance criteria (v1)
1. Mike runs `uv run ledger new <slug>` (CLI name `ledger` (assumed)) → `projects/<slug>/` appears with `SPEC.md` (builder's research template plus a machine-readable pre-registration block), a `PROGRESS.md` with an empty run log, and an empty `analysis/` folder.
2. Mike runs `uv run ledger validate <slug>` on a spec whose kill criterion is words ("Sharpe too low") or which has no `trials_expected` → exit code 1 and a message naming the field and what is wrong. A correct spec → exit 0.
3. A file exists in `projects/<slug>/analysis/` while the commit that first added that project's pre-registration block is missing, not on `origin/main`, or not earlier than the first commit touching `analysis/` → `python3 tools/check_state.py` exits 1 naming the project, and the pre-commit hook blocks the commit. The error does not suggest `--no-verify`.
4. Mike runs the same config and code twice, then a changed config, then changed analysis code → the run log shows 4 runs and **3 trials**. Mike requests the holdout a second time → refused with an error; the first access is logged.
5. Mike runs `uv run ledger verdict <slug>` → `verdict.yaml` holds exactly the checks the pushed pre-registration declared (pack + check names), each with `passed, value, threshold, detail, evidence_level`, plus `status`, `trials` (counted from the run log, not typed), `deviations_from_prereg` and `not_checked` (each with a reason).
6. The finance pack's control suite runs on synthetic data, before any real data goes through the harness → (a) a planted Sharpe 1.5 signal over 480 months is marked `survived` by the full verdict in ≥95 of 100 seeded runs; (b) pure noise (Sharpe 0) is marked `killed` by the placebo and multiple-testing checks in ≥95 of 100 runs, with trials = 20 and 1,000 placebo shuffles per run; (c) survival at Sharpe 0.8 and 0.5 is printed as a power curve, not gated. The harness tests also include a null test (noise in → no effect), an oracle test (hand-computed answer per check) and a mutation check of each check's code.
7. The finance pack's replication runs on Chen-Zimmermann open data → Momentum (Mom12m) long-short t-stat over the original sample is within ±15% of the CZ-reported value, and its post-publication mean is below its in-sample mean.
8. Mike runs `uv run ledger build-site` → `site/out/index.html` has one row per project (hypothesis, pre-registered/retroactive tag, spec push time from GitHub, checks passed, status, repo link). Every status (survived, killed, inconclusive, refused) uses the same row layout and type size, and none is hidden, collapsed or filtered out by default. There is a papers page, and the page states that the owner signature is Mike's alone with no independent reviewer. No manual editing of HTML.
9. Mike runs `method paper <url>` on a domain outside the allowlist (arxiv.org, nber.org, openassetpricing.com, plus author pages Mike adds to config), e.g. ssrn.com → refused with a message asking for a pasted PDF or text. On an allowlisted URL → exactly one fetch, no links followed, and `papers/<id>.yaml` with `my_prior_design` empty; generating `what_i_missed` is refused while `my_prior_design` is empty.
10. The `method` skill adds only `paper`, `check`, `verdict`, `build-site` and `suggest`, and defers everything else to builder. Its evals pass, including: (a) asked to start analysis on a project whose spec is not committed and pushed, it refuses and says why; (b) `check` reports the check_state result for a project; (c) `verdict` writes `verdict.yaml`; (d) `build-site` rebuilds `site/out/`.
11. At project launch (`ledger new <slug>` via the `method` skill), or later with `uv run ledger suggest <slug>`, on a project with no analysis yet → a launch search queries open scholarly APIs (arXiv, OpenAlex, Semantic Scholar: metadata and abstracts only, no page scraping) for the project's question; Mike sees the hits and picks which to keep (kept ones become `papers/` records); then a list of suggested hypothesis wording, kill criteria, thresholds, trials budget and minimum detectable effect appears, each tagged with its source (pack default, power calculation, or a named paper). The paper library does not need to be filled first. Full text is fetched only from allowlisted domains. Accepting one writes it into the pre-registration block with that source tag. Run on a project that already has files in `analysis/` or any run-log entry → refused, because suggestions must not see the project's data.

## Business rules (worked examples)
- **Suggest (power):** 480 monthly observations (40 years), 20 planned trials → multiple-testing bar 3.02 → minimum detectable annualised Sharpe at 80% power = (3.02 + 0.84) / √40 = 0.61. If the spec's expected effect is below that, `suggest` warns that the test cannot reliably see it.
- **Check packs:** the pre-registration names `pack: finance` and `planned_checks: [oos_split, multiple_testing, placebo]` → the verdict has those three checks and no others. `planned_checks: [leakage]` with `pack: finance` → `ledger validate` fails naming the unknown check. A planned check that cannot apply (size_exclusion on a single series) → `not_checked` with the reason. The finance pack's checks and rules follow.
- **Trials:** a trial is one distinct hash of `{signal, params, sample}` plus the content of the analysis source files. Runs A, A, B → 2 trials. Abandoned config C run once → 3. Same config as A with an edited analysis file → 4.
- **Multiple testing:** pass if |t| > max(3.0, Bonferroni bar), where the Bonferroni bar is the standard-normal quantile at 1 − 0.05/(2N) for N trials (a normal approximation, not Student-t). N=1 → bar 3.00; N=20 → 3.02; N=50 → 3.29; N=200 → 3.66. With N=20: t=2.9 fails, t=3.1 passes.
- **Sharpe to t:** annualised Sharpe × √years. Sharpe 1.5 over 40 years → t = 9.49; 0.8 → 5.06; 0.5 → 3.16.
- **oos_split:** in-sample Sharpe 1.0; holdout 0.6 → pass (same sign, ≥50%); holdout 0.4 → fail; holdout −0.2 → fail.
- **costs:** gross long-short mean 0.50%/month, one-way turnover 200%/month (both legs), 5 bps one-way → cost 0.10%/month → net 0.40%/month. Passes if the net metric is still on the right side of every kill criterion.
- **placebo:** 1,000 shuffled or time-shifted runs; pass if the real statistic is above the 95th percentile of the placebo statistics. Real t = 3.5, placebo 95th percentile = 1.7 → pass.
- **subperiod:** pass if the sign is the same in every half/regime. First half mean +0.4%, second +0.1% → pass; second −0.1% → fail.
- **size_exclusion:** drop the smallest 20% of names by market cap, or the illiquid assets named in the spec, and rerun; pass if the effect keeps its sign and passes the multiple-testing bar. For portfolio-level series with no cross-section, it goes in `not_checked` with that reason.
- **Status:** `refused` if the process was broken (analysis before the pushed spec, holdout touched twice, pre-registration block changed after analysis started); otherwise `killed` if any kill criterion is met or any planned check fails; `inconclusive` if a planned check could not run; else `survived`.
- **Evidence level per check:** E3 = ran, and the same check code passed the controls (criterion 6) in this harness version; E2 = ran; E1 = quoted from a source (paper, old record); E0 = reasoning only. A retroactive record cannot hold E3 for checks that were not rerun.
- **Default costs (one-way):** US large-cap 5 bps, small/micro-cap 20 bps, equity-index futures 1 bp, Nordic power futures 5 bps; spot strategies costed in the project spec.
- **Threshold overrides** are allowed only in the pushed pre-registration block; a threshold that differs from it → status `refused`.

## Constraints
- Data scale (now / in a year): a handful of projects and papers now; ~20 projects and ~50 papers in a year (assumed). Chen-Zimmermann portfolio files are tens of MB.
- Frequency of key operations: a few harness runs a day at most; site rebuild on each push.
- Latency target: one verdict with 1,000 placebo shuffles in under a minute on this Mac (assumed). The 100-run control suites may take minutes.
- Memory / CPU limits: one Apple Silicon laptop.
- Access pattern: write-rarely, read by the site build.
- Users: one (Mike), offline except for data downloads and git push.
- Device: the site reads well on desktop and phone (assumed).

## Out of scope for v1
- Automated paper discovery or crawling; any SSRN access
- WRDS
- A hosted database or login system
- Live trading
- Backfilling the trading graveyard (dropped 2026-11-20)
- Check packs other than finance (ML, A/B tests, …): added when a real project needs one

## Stack & data sources
- Stack: Python 3.15.2 via uv (`uv.lock`); numpy, pandas, scipy, statsmodels, pyyaml, jinja2, jsonschema, pytest; static site on GitHub Pages. See `DECISIONS.md`.
- Pre-registration schema: one JSON Schema in `schema/` that validates the YAML block inside each project's `SPEC.md` (no separate prereg document).
- Config file: `harness/ledger_harness/config.py` (planned)
- Data/APIs: Chen-Zimmermann Open Source Asset Pricing (official downloads), Ken French data library (official downloads). Nordic project source decided in its own spec (candidates: Energi Data Service, no key; ENTSO-E, free token). (checked public-apis list: yes, 2026-11-20)

## Builder phases (blueprint phases mapped)
The blueprint's "Phase 3 gate" (controls + replication) is builder Phase 2 here.

| Builder | Contains |
|---|---|
| 0 Spec | This spec, state files, `tools/check_state.py`, repo, Choice checkpoint |
| 1 Skeleton | Core loop at its crudest: `new` → spec pushed → spec-before-analysis check → one check on toy data → `verdict.yaml` → one site row |
| 2 Harden | Finance pack: six checks; controls on synthetic data, then the Momentum replication (criteria 6, 7); `method` skill with evals (skill-creator); site design (ui-design) |
| 3 Features | `ledger suggest` (criterion 11, before Nordic); paper library (5 papers, `my_prior_design` by Mike); Nordic energy project, pre-registered, with a complete verdict (the v1 showpiece) |
| 4 Ship | GitHub Pages live, one-command rebuild |

## Feature specs (added in Phase 3)

## Spec changes
One line per change to a criterion, rule, constraint, or the core loop after the spec was confirmed.
- 2026-11-20: positive-control gate from "Sharpe 0.8 survives ≥95/100" → "Sharpe 1.5 survives the full verdict ≥95/100; 0.8 and 0.5 reported as a power curve". Reason: simulation showed a correct harness keeps Sharpe 0.8 only ~79% of the time under the default checks (review F1). (proposed by Claude, user agreed)
- 2026-11-20: trial hash from "signal, params, sample" → "signal, params, sample + analysis source content". (proposed by Claude, user agreed)
- 2026-11-20: spec-first anchor from "commit that last changed SPEC.md" → "commit that first added the pre-registration block"; later edits to the block after analysis → `refused`. Reason: deviation notes added to SPEC.md later would otherwise fail the check forever (review question). (proposed by Claude after review; design detail, not a confirmed decision)
- 2026-11-20: criterion 11 now searches at project launch instead of relying on a pre-filled paper library (open scholarly APIs, metadata only). (asked by user)
- 2026-11-20: added criterion 11 (`ledger suggest`, a fifth skill command) as a v1 Phase 3 feature; suggestions come only from pack defaults, power calculations and papers, never from the project's data. (asked by user, Q19)
- 2026-11-20: scope from "six fixed finance checks in every verdict" → "general core; each spec declares its checks from a check pack; v1 ships the finance pack" (criteria 5–7, core loop, pitch). (asked by user, Q18)
- 2026-11-20: the multiple-testing rule, status mapping, E0–E3 meanings and the 20% size cut moved from (assumed) to confirmed. (user agreed)
