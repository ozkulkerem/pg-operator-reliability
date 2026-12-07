"""Descriptive statistics for repeated runs: n, mean, sample standard deviation, 95% confidence
interval of the mean (Student's t, two-sided), median, min, max."""
import math
import statistics

# Two-sided 95% critical values of Student's t distribution (t_{0.975, df}), df = 1..30.
# Standard table values; for df > 30 the df = 30 value is used (slightly conservative).
T_975 = [12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228,
         2.201, 2.179, 2.160, 2.145, 2.131, 2.120, 2.110, 2.101, 2.093, 2.086,
         2.080, 2.074, 2.069, 2.064, 2.060, 2.056, 2.052, 2.048, 2.045, 2.042]


def describe(values: list[float]) -> dict | None:
    values = [float(v) for v in values if v is not None]
    if not values:
        return None
    n = len(values)
    mean = statistics.fmean(values)
    out = {"n": n, "mean": mean, "median": statistics.median(values),
           "min": min(values), "max": max(values), "sd": None, "ci95_low": None, "ci95_high": None}
    if n >= 2:
        sd = statistics.stdev(values)
        half = T_975[min(n - 1, 30) - 1] * sd / math.sqrt(n)
        out.update(sd=sd, ci95_low=mean - half, ci95_high=mean + half)
    return out
