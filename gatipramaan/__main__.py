"""python -m gatipramaan demo | analyse LOG.csv --seed N [--limit 50] | schedule --seed N"""
import argparse, csv
import numpy as np
from . import analysis, impact, sim
from .schedule import BLOCK_S, sign_on


def report(r):
    print(f"Vehicles logged           : {r['vehicles']}")
    print(f"ON/OFF block pairs used   : {r['pairs']}")
    print(f"Mean speed reduction      : {r['reduction']:.1f} km/h (97.5% interval {r['lo']:.1f} to {r['hi']:.1f})")
    print(f"85th percentile reduction : {r['v85_reduction']:.1f} km/h")
    print(f"Fewer drivers over limit  : {r['over_limit_drop_pts']:.1f} percentage points")
    print(f"VERDICT                   : {r['verdict']}")
    if r["verdict"] == "KEEP":
        a, b, c = (100 * impact.fatality_change(max(0, x)) for x in (r["reduction"], r["lo"], r["hi"]))
        print(f"Modelled fall in deaths   : about {a:.0f}% ({b:.0f}-{c:.0f}%) on the measured stretch, if sustained [MODEL]")


def main():
    ap = argparse.ArgumentParser(prog="gatipramaan")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("demo")
    p = sub.add_parser("analyse"); p.add_argument("log")
    p.add_argument("--seed", type=int, required=True); p.add_argument("--limit", type=int, default=50)
    p = sub.add_parser("schedule"); p.add_argument("--seed", type=int, required=True); p.add_argument("--days", type=int, default=14)
    a = ap.parse_args()
    if a.cmd == "schedule":
        print("block,day,start,display")
        for b in range(a.days * 48):
            print(f"{b},{b//48+1},{b%48//2:02d}:{b%2*30:02d},{'ON' if sign_on(b*BLOCK_S, a.seed) else 'OFF'}")
    elif a.cmd == "analyse":
        with open(a.log) as fh:
            rows = [r for r in csv.reader(fh) if r and r[0].replace(".", "", 1).isdigit()]
        report(analysis.analyse(np.array([float(r[0]) for r in rows]), np.array([float(r[1]) for r in rows]), a.seed, a.limit))
    else:
        for name, e, k in (("Sign that works", 4, 2027), ("Sign drivers ignore", 0, 2028)):
            t, v = sim.witness(np.random.default_rng(k), effect=e, seed=2027)
            print(f"\n=== SIMULATED village: {name} (true effect {e} km/h, hidden from the analysis) ===")
            report(analysis.analyse(t, v, 2027))


main()
