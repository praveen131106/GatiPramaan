"""Did the sign slow drivers down INSIDE the village?

Input: speeds measured by the witness node (about 150 m past the sign).
Unit of analysis: a pair of neighbouring half-hour blocks, one ON and one OFF.
Vehicles in the same half hour are not independent, so we never treat each
vehicle as separate evidence.
"""
import math
import numpy as np
from scipy import stats
from .schedule import BLOCK_S, in_washout, sign_on

MEANINGFUL_KMH = 2.0     # smallest reduction worth keeping a sign for
MIN_VEHICLES = 5         # per block
LOOK_DAYS = (7, 14)      # only two planned looks at the data
CONF = 1 - 0.05 / len(LOOK_DAYS)   # 97.5 % intervals, so two looks stay honest


def pair_differences(t, v, seed, stat=np.mean):
    """OFF minus ON for each complete pair (positive = sign reduced it)."""
    t, v = np.asarray(t, float), np.asarray(v, float)
    keep = (t.astype(int) % BLOCK_S) >= 300
    t, v = t[keep], v[keep]
    blk = (t // BLOCK_S).astype(int)
    order = np.argsort(blk, kind="stable")
    blk, v = blk[order], v[order]
    ids, start = np.unique(blk, return_index=True)
    vals = {int(b): stat(g) for b, g in zip(ids, np.split(v, start[1:]))
            if len(g) >= MIN_VEHICLES}
    out = []
    for p in sorted({b // 2 for b in vals}):
        a, b = 2 * p, 2 * p + 1
        if a in vals and b in vals:
            on_first = sign_on(a * BLOCK_S, seed)
            out.append(vals[b] - vals[a] if on_first else vals[a] - vals[b])
    return np.array(out)


def interval(d, conf=CONF):
    n = len(d)
    if n < 3:
        return float("nan"), float("nan"), float("nan")
    m, se = float(np.mean(d)), float(np.std(d, ddof=1) / math.sqrt(n))
    h = float(stats.t.ppf(0.5 + conf / 2, n - 1)) * se
    return m, m - h, m + h


def decide(m, lo, hi):
    if math.isnan(m):
        return "KEEP MEASURING"
    if lo > 0 and m >= MEANINGFUL_KMH:
        return "KEEP"
    if hi < MEANINGFUL_KMH:
        return "UPGRADE"
    return "KEEP MEASURING"


def analyse(t, v, seed, limit=50):
    d = pair_differences(t, v, seed)
    m, lo, hi = interval(d)
    p85 = pair_differences(t, v, seed, lambda g: np.percentile(g, 85))
    over = pair_differences(t, v, seed, lambda g: 100 * np.mean(g > limit))
    return dict(vehicles=len(v), pairs=len(d), reduction=m, lo=lo, hi=hi,
                verdict=decide(m, lo, hi),
                v85_reduction=float(np.mean(p85)) if len(p85) else float("nan"),
                over_limit_drop_pts=float(np.mean(over)) if len(over) else float("nan"))
