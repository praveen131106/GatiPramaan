"""Stress-test the method on synthetic traffic. Writes results/validation.json.

These are SIMULATION results. They show that the method is honest and how much
data it needs. They do not show that a sign slows real Indian drivers.
"""
import json, sys, time
from functools import partial
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy import stats
from scipy.optimize import linear_sum_assignment
from gatipramaan import analysis, sim
from gatipramaan.radar import Parser, Tracker
from tools.radar_frames import frames

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
OUT = Path(__file__).resolve().parents[1] / "results"


def trial(i, k, planned=True):
    """planned=True: look on day 7, and again on day 14 only if undecided."""
    t, v = sim.witness(np.random.default_rng(10_000 + i), seed=i, **k)
    r14 = analysis.analyse(t, v, i)
    if planned:
        w = t < 7 * sim.DAY
        r7 = analysis.analyse(t[w], v[w], i)
        if r7["verdict"] != "KEEP MEASURING":
            return r7, 7
    return r14, 14


def summary(n=N, **k):
    with Pool() as p:
        R = p.map(partial(trial, k=k), range(n), chunksize=20)
    e = k.get("effect", 4.0)
    vs = [r["verdict"] for r, _ in R]
    return dict(settings=k, trials=n,
                keep=vs.count("KEEP") / n, upgrade=vs.count("UPGRADE") / n,
                undecided=vs.count("KEEP MEASURING") / n,
                mean_estimate=float(np.nanmean([r["reduction"] for r, _ in R])),
                interval_contains_truth=float(np.mean([r["lo"] <= e <= r["hi"] for r, _ in R])),
                wrongly_claims_any_effect=float(np.mean([r["lo"] > 0 for r, _ in R])) if e == 0 else None,
                median_days=float(np.median([d for _, d in R])))


def before_after(n=N):
    """Usual practice: 7 days with the sign off, then 7 days on. True effect = 0."""
    veh = day = 0
    on = np.arange(14 * 48) >= 7 * 48
    for i in range(n):
        t, v = sim.witness(np.random.default_rng(50_000 + i), effect=0, on=on)
        d = (t // sim.DAY).astype(int)
        b, a = v[d < 7], v[d >= 7]
        veh += b.mean() > a.mean() and stats.ttest_ind(b, a).pvalue < .05
        m = np.bincount(d, v) / np.bincount(d)
        day += m[:7].mean() > m[7:].mean() and stats.ttest_ind(m[:7], m[7:]).pvalue < .05
    return dict(per_vehicle_test=veh / n, daily_mean_test=day / n)


def radar(mean_gap, n=1500, seed=4):
    rng = np.random.default_rng(seed)
    t0 = np.cumsum(rng.exponential(mean_gap, n)) + 6
    veh = [(float(a), float(np.clip(rng.normal(58, 11), 20, 120)), bool(rng.random() < .2)) for a in t0]
    p, tr, ev = Parser(), Tracker(), []
    for t, raw in frames(veh, rng):
        for tg in p.feed(raw):
            ev += tr.update(t, tg)
    ev += tr.flush()
    # One-to-one matching of radar events to true vehicles passing within 1 s.
    truth = np.array([a for a, *_ in veh])
    spd = np.array([b for _, b, _ in veh])
    te, ve = np.array(ev).T
    cost = np.abs(truth[:, None] - te - .1) + np.abs(spd[:, None] - ve) / 20
    cost[np.abs(truth[:, None] - te - .1) > 1] = 1e3
    r, c = linear_sum_assignment(cost)
    ok = cost[r, c] < 1e3
    err = ve[c[ok]] - spd[r[ok]]
    return dict(mean_gap_s=mean_gap, vehicles=n, matched=float(ok.sum() / n),
                unmatched_events=int(len(ev) - ok.sum()),
                mean_abs_error=float(np.abs(err).mean()), bias=float(err.mean()),
                within_3_kmh=float((np.abs(err) <= 3).mean()))


if __name__ == "__main__":
    t0 = time.time()
    res = dict(
        note="Synthetic traffic. Assumptions are in gatipramaan/sim.py.",
        effects=[summary(effect=e) for e in (0, 1, 2, 3, 4, 6)],
        before_after_false_success=before_after(),
        low_volume=[summary(effect=4.0, veh_day=q) for q in (100, 200, 400, 800)],
        halo=[summary(effect=4.0, halo=h) for h in (.25, .5, .75)],
        radar=[radar(g) for g in (30, 8, 3)])
    OUT.mkdir(exist_ok=True)
    (OUT / "validation.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1)); print(f"{time.time() - t0:.0f} s")
