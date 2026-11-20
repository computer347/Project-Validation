"""Finance check pack. Phase 1 skeleton: only multiple_testing is built."""

import math
from statistics import NormalDist, fmean, stdev

from ledger_harness import config

CHECKS = ["oos_split", "multiple_testing", "costs", "subperiod", "placebo", "size_exclusion"]
METRICS = ["t_stat", "sharpe_annual", "mean"]


def metrics(returns, frequency):
    n = len(returns)
    if n < 3:
        raise ValueError("need at least 3 returns to compute metrics, got %d" % n)
    m, s = fmean(returns), stdev(returns)
    if s == 0:
        raise ValueError("returns have zero variance; t-stat and Sharpe are undefined")
    return {
        "n": n,
        "mean": m,
        "t_stat": m / s * math.sqrt(n),
        "sharpe_annual": m / s * math.sqrt(config.PERIODS_PER_YEAR[frequency]),
    }


def multiple_testing(returns, frequency, trials, thresholds):
    min_t = float(thresholds.get("mt_min_t", config.MT_MIN_T))
    alpha = float(thresholds.get("mt_alpha", config.MT_ALPHA))
    bonferroni = NormalDist().inv_cdf(1 - alpha / (2 * trials))
    bar = max(min_t, bonferroni)
    t = metrics(returns, frequency)["t_stat"]
    return {
        "passed": abs(t) > bar,
        "value": round(t, 4),
        "threshold": round(bar, 4),
        "detail": "|t| vs max(%.2f, Bonferroni bar %.2f for %d trials at alpha %.2f)" % (min_t, bonferroni, trials, alpha),
        "evidence_level": "E2",
    }


IMPLEMENTED = {"multiple_testing": multiple_testing}
# TODO(stub): oos_split, costs, subperiod, placebo, size_exclusion are not built yet (Phase 2);
# verdicts list them under not_checked.
