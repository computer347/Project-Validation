# Method Ledger (Project-Validation): decisions
Date: 2026-11-20. Produced by a grill-me session on `method-ledger-blueprint.md` plus Mike's amendments. Confirmed by Mike on 2026-11-20 ("confirmed, start phase 0").
This file is the frozen record of that session. Changes after this date go in the "Spec changes" list in `SPEC.md`, not here.

## Settled
1. Tier: Tool. Moves to Product if other people start submitting projects. (confirmed)
2. Environment: macOS (Apple Silicon), zsh, Python 3.15.2 via uv, pinned with `.python-version` and `uv.lock`. Every dependency has a 3.15 wheel except pyyaml, which builds from source (checked). (confirmed)
3. Repo: `computer347/Project-Validation`, public from day one, cloned into `~/Desktop/dev/Research_Papers`. (confirmed)
4. Timestamps: `check_state.py` fails if a project has analysis code before its `SPEC.md` is committed AND pushed. The site shows GitHub's server-recorded push time for each spec. Runs as a pre-commit hook with the fast tests. (confirmed)
5. Pre-registration = builder's `SPEC-research.md` plus a numeric `kill_criteria` and `trials_expected`. No separate prereg schema. (confirmed)
6. Trial count comes from the run log in `PROGRESS.md`. One trial = one distinct config (a hash of signal, params and sample); abandoned variants count too. (confirmed)
7. Harness: the blueprint's six checks with its default thresholds, plus null, oracle and mutation tests. Costs (one-way): large-cap 5 bps, small/micro-cap 20 bps, index futures 1 bp, Nordic power futures 5 bps; spot strategies are costed per project. (confirmed)
8. Phase-3 gate: positive control (Sharpe 0.8, 480 months) survives in at least 95 of 100 runs; Sharpe 0.5 is reported as a power curve but not gated. Noise (Sharpe 0) is killed by placebo + multiple testing in at least 95 of 100 runs (trials = 20, 1,000 shuffles). Momentum (Mom12m, Chen-Zimmermann) t-stat within ±15% of the CZ value, and post-publication mean below in-sample. (confirmed)
9. Data: open only (Chen-Zimmermann, Ken French). No WRDS, no SSRN. (confirmed)
10. `paper <url>`: one URL per command, allowlist in the central config (arxiv.org, nber.org, openassetpricing.com, plus author pages Mike adds). No crawling. Anything else is a pasted PDF or text. `my_prior_design` stays empty for Mike; `what_i_missed` only afterwards. (confirmed)
11. `method` skill: a thin layer over builder that adds paper, check, verdict and build-site. Built with skill-creator; its evals include refusing analysis before the spec is committed and pushed. (confirmed)
12. verdict.yaml: an E0–E3 evidence level per check; status survived, killed, inconclusive or refused; a "not checked, and why" list. (confirmed)
13. Site: static HTML from `site/build.py`, published on GitHub Pages; ui-design used for the site only, from builder Phase 2. Killed projects are shown as prominently as survivors. The site states the owner signature is Mike's alone, with no independent reviewer. (confirmed)
14. Seeds: graveyard dropped. Nordic energy is the v1 showpiece, properly pre-registered. (confirmed)
15. Reviewer at the end of every phase with Mike as the named owner. No deadline. (confirmed)

## Still open
- Nordic project: hypothesis, kill criteria and data source (Energi Data Service needs no key and is on public-apis; ENTSO-E needs a free token and is not listed). Settled in that project's own spec.
- Five papers' `my_prior_design`: about 30 minutes each from Mike.
- Enabling GitHub Pages: ask before changing the repo setting (Phase 4).

## Riskiest assumption
The harness checks are correct. Cheapest test: the positive and noise controls on synthetic data before any real data.

## Out of scope for v1
Automated discovery or crawling, SSRN, WRDS, a hosted database or logins, live trading, graveyard backfill.

## Question numbers and answers as given
Rounds 1–4 of the grill-me session, as Mike answered them (2026-11-20):
- Q1 Python: "Just search it up first, if new exists go with it, if not use 3.13" → 3.15 checked and chosen (D-001).
- Q2 Repo: public, this folder. Q3 Timestamps: commit order + GitHub push. Q4 Graveyard: "Lets not use this one … something ill use on future projects".
- Q5 Site: Python HTML + GitHub Pages. Q6 Showpiece: Nordic energy. Q7 Data: open only, no WRDS. Q8 Costs: the recommended defaults.
- Q9 Replication: Momentum ±15%. Q10 Trials: distinct configs. Q11 Paper fetch: allowlist, one URL. Q12: no deadline, add the hook.
- Q13 Controls: "Two levels".

Follow-ups after the Phase 0 review (same day):
- Q14 Positive control: gate a planted Sharpe 1.5 through the full verdict (≥95/100); 0.8 and 0.5 as a power curve.
- Q15 Schema: one JSON Schema for the pre-registration block inside SPEC.md is fine.
- Q16 Rules: multiple-testing bar, status mapping, E0–E3 meanings and the 20% size cut accepted.
- Q17 Trial hash: include the analysis source content.
- Q19 Suggestions: `ledger suggest` in v1 as a Phase 3 feature, sources limited to pack defaults, power calculation and literature; refused once the project has data.
- Q19 follow-up (Mike): "at project launch start searching for info perhaps. dont need to front load" → launch search via open scholarly APIs (Claude's reading; Mike to correct).
- Q18 Scope: general core + finance check pack (each project's spec declares its checks; other packs added when a real project needs one).

Not asked; chosen by Claude as implementation details: the Jinja2 library, SHA-256 truncated to 12 hex characters for the run log, and the CLI name `ledger`.
