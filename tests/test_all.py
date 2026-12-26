"""Run with:  python -m pytest -q"""
import json, math, shutil, subprocess
from pathlib import Path
import numpy as np
import pytest
from gatipramaan import analysis, impact, sim
from gatipramaan.radar import Parser, Tracker, encode
from gatipramaan.schedule import BLOCK_S, sign_on
from tools.radar_frames import frames

ROOT = Path(__file__).resolve().parents[1]
DOC = bytes.fromhex("F4F3F2F111000103 8A28003C15 8A1E013C0F 765F003C0F F8F7F6F5".replace(" ", ""))


def run_radar(stream):
    p, tr, ev = Parser(), Tracker(), []
    for t, raw in stream:
        for tg in p.feed(raw):
            ev += tr.update(t, tg)
    return ev + tr.flush(), p


def test_manufacturer_example_frame():
    assert Parser().feed(DOC) == [[(10, 40, 0, 60, 21), (10, 30, 1, 60, 15), (-10, 95, 0, 60, 15)]]


def test_parser_survives_noise_split_and_corruption():
    good = encode([(0, 30, 0, 72, 9)])
    bad = good[:-1] + b"\x00"
    p, n = Parser(), 0
    for byte in b"\x00\xf4\xf3" + good + bad + b"\xf4" + good:
        n += len(p.feed(bytes([byte])))
    assert n == 2 and p.bad == 1


def test_single_vehicle_speed_within_2_kmh():
    rng = np.random.default_rng(1)
    for v in (30, 50, 72, 95, 110):
        ev, _ = run_radar(frames([(6, v, False)], rng))
        assert len(ev) == 1 and abs(ev[0][1] - v) <= 2


def test_receding_vehicle_is_ignored():
    tr = Tracker()
    for k in range(40):
        tr.update(k / 10, [(0, 20 + k, 1, 60, 9)])
    assert tr.flush() == []


def test_schedule_is_balanced():
    for seed in (1, 2027, 99):
        on = [sign_on(b * BLOCK_S, seed) for b in range(672)]
        assert sum(on) == 336 and all(on[2 * i] != on[2 * i + 1] for i in range(336))
        assert (sim.schedule_on(672, seed) == on).all()


def test_analysis_recovers_known_effect():
    est = [analysis.analyse(*sim.witness(np.random.default_rng(i), effect=4), 2027)["reduction"] for i in range(30)]
    assert abs(np.mean(est) - 4) < 0.1


def test_wrong_seed_shows_no_effect():
    t, v = sim.witness(np.random.default_rng(3), effect=6)
    assert abs(analysis.analyse(t, v, 555)["reduction"]) < 1.5


def test_decision_rule():
    assert analysis.decide(4, 3, 5) == "KEEP"
    assert analysis.decide(0.2, -.5, .9) == "UPGRADE"
    assert analysis.decide(2.5, -.1, 5) == "KEEP MEASURING"
    assert analysis.decide(1.8, 1, 2.6) == "KEEP MEASURING"


def test_impact_model():
    assert abs(impact.fatality_change(4) - (1 - math.exp(-.324))) < 1e-9
    assert impact.fatality_change(0) == 0


@pytest.mark.skipif(not shutil.which("g++"), reason="g++ not installed")
def test_firmware_core_matches_python(tmp_path):
    exe = tmp_path / "core"
    subprocess.run(["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror", "-O2",
                    str(ROOT / "tests/core_test.cpp"), "-o", str(exe)], check=True)
    s = subprocess.run([exe, "2027"], capture_output=True, text=True, check=True).stdout.strip()
    assert s == "".join(str(int(sign_on(b * 1800 + 7, 2027))) for b in range(672))
    rng = np.random.default_rng(5)
    t0 = np.cumsum(rng.exponential(5, 60)) + 6
    st = frames([(a, float(rng.normal(60, 11)), rng.random() < .2) for a in t0], rng)
    st = [(t, (b"\xf4\x01" if i % 9 == 0 else b"") + r) for i, (t, r) in enumerate(st)]
    ev, _ = run_radar(st)
    r = subprocess.run([exe], input="\n".join(f"{t} {b.hex()}" for t, b in st), capture_output=True, text=True, check=True)
    assert [int(x) for x in r.stdout.split()] == [e[1] for e in ev] and len(ev) > 30


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_web_analysis_matches_python():
    t, v = sim.witness(np.random.default_rng(8), effect=3)
    js = "const g=require(process.argv[1]);const d=JSON.parse(require('fs').readFileSync(0));" \
         "console.log(JSON.stringify([g.analyse(d.t,d.v,2027),Array.from({length:672},(_,b)=>+g.signOn(b*1800,2027)).join('')]))"
    r = subprocess.run(["node", "-e", js, str(ROOT / "web/core.js")], input=json.dumps(dict(t=t.tolist(), v=v.tolist())),
                       capture_output=True, text=True, check=True)
    got, s = json.loads(r.stdout)
    ref = analysis.analyse(t, v, 2027)
    assert s == "".join(str(int(sign_on(b * 1800, 2027))) for b in range(672))
    assert got["pairs"] == ref["pairs"] and got["verdict"] == ref["verdict"]
    for k in ("reduction", "lo", "hi"):
        assert abs(got[k] - ref[k]) < 0.01
