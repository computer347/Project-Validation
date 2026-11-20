# SPEC: {{slug}}

**Tier:** Demo | Tool | Product — <one-line reason>
**Question:** <the question this study answers, in one sentence>
**Deadline:** <date, or none>

Mark anything guessed rather than confirmed by the user with "(assumed)".

## Hypothesis
<what you expect, stated so a result could contradict it>

## Data
- Sources and versions: …
- Period / population and inclusion rules: …
- Split: train … / validation … / test … (test is not looked at until the end)
- When each field was actually available (for anything time-ordered): …

## Baseline
<the simple thing any result must beat, and its known or expected value>

## Metric and decision rule
- Metric: …
- Real-world costs included: …
- Counts as support: … / as no effect: … / as the opposite: …
- Uncertainty reported as: <confidence interval, seeds, folds>

## Core loop
<raw data → processing → method → metric>

## Acceptance criteria (pipeline, not results)
1. One command from a fresh clone reproduces the reported numbers
2. Shuffled-label / placebo run shows no effect
3. Baseline reproduces its known value
4. …

## Worked examples (calculations by hand)
- <rows in> → <expected value>

## Constraints
- Data size, runtime and compute budget: …

## Out of scope
- <variants and extensions not tested now>

## Stack & data sources
- Stack: …
- Config file: <path>
- Data/APIs: … (checked public-apis list: yes/no)

## Variants (added in Phase 3, expected effect written before running)
### <variant>
- expectation:

## Spec changes
Any change to hypothesis, metric, split, or inclusion rules after results were seen is marked "post hoc".
- <date>: <what changed, from → to> (post hoc? y/n)

## Pre-registration (machine-readable)
Commit and push this block before any file exists in `analysis/`. After analysis starts, changing it makes the verdict `refused`; write deviations in prose under "Spec changes" instead.
A kill criterion reads "kill if <metric> <op> <value>". Metrics available in the finance pack: `t_stat`, `sharpe_annual`, `mean`.

```yaml
slug: {{slug}}
type: pre-registered        # pre-registered | retroactive (retroactive must be stated honestly)
pack: finance
hypothesis: ""              # one sentence a result could contradict
falsifier: ""               # the result that would show it wrong
kill_criteria:              # numeric only
  - {metric: t_stat, op: "<", value: 3.0}
trials_expected: 20         # variants you expect to try
planned_checks: [multiple_testing]
frequency: monthly          # monthly | weekly | daily
holdout: {fraction: 0.2}    # last 20% of the sample, touched once
thresholds: {}              # overrides of pack defaults, e.g. {mt_min_t: 3.5}
```
