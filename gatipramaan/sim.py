"""Synthetic traffic. Every number here is an ASSUMPTION, not field data."""
import numpy as np
from .schedule import BLOCK_S, splitmix64

DAY = 86400
# share of daily traffic in each hour (assumed)
HOURLY = np.array([1, .7, .5, .5, .8, 2, 4, 6, 7, 7, 6, 5.5, 5, 5, 5, 5.5, 6.5,
                   7.5, 7.5, 6, 4.5, 3, 2, 1.5])
HOURLY = HOURLY / HOURLY.sum()


def schedule_on(n_blocks, seed):
    first = np.array([splitmix64((seed ^ p)) & 1 for p in range((n_blocks + 1) // 2)])
    b = np.arange(n_blocks)
    return (first[b // 2] == 1) == (b % 2 == 0)


def background(rng, days, day_sd=1.0, drift_sd=0.6, block_sd=1.5, rho=0.8):
    """Speed level per block that has nothing to do with the sign."""
    n = days * 48
    day = np.repeat(rng.normal(0, day_sd, days) + np.cumsum(rng.normal(0, drift_sd, days)), 48)
    e, x = rng.normal(0, block_sd * np.sqrt(1 - rho**2), n), np.zeros(n)
    x[0] = rng.normal(0, block_sd)
    for i in range(1, n):
        x[i] = rho * x[i - 1] + e[i]
    h = np.arange(n) % 48 / 2
    night = 5 * np.exp(-(((h - 2 + 12) % 24 - 12) / 4) ** 2)
    return day + x + night


def witness(rng, days=14, veh_day=1500, base=58, sd=11, effect=4.0, seed=2027,
            halo=0.0, on=None, miss=0.05):
    """Times (s) and speeds (km/h) recorded by the witness node."""
    n = days * 48
    on = schedule_on(n, seed) if on is None else on
    lam = np.tile(np.repeat(HOURLY / 2, 2), days) * veh_day * (1 - miss)
    cnt = rng.poisson(lam)
    blk = np.repeat(np.arange(n), cnt)
    level = base + background(rng, days) - effect * np.where(on, 1.0, halo)
    t = blk * BLOCK_S + rng.uniform(0, BLOCK_S, len(blk))
    v = level[blk] + rng.normal(0, sd, len(blk))
    return t, np.clip(np.round(v), 10, 160)
