# GatiPramaan

**The speed sign that proves whether it works.** (gati = speed, pramaan = proof)

Road Safety Hackathon 2027 · Theme 1: Safer Speeds on Rural Roads and Highways
Protects: people walking, crossing and riding two-wheelers where highways pass through villages.

## Problem

Highway traffic carries highway speed into villages. Authorities install radar speed signs, but a sign only shows a driver's speed. It does not show whether drivers slowed down where people cross. A sign that does nothing can stay for years, while the village still needs a raised crossing.

## Solution

1. A **sign unit** at the village entry measures speed and shows it to speeding drivers.
2. Its display goes ON and OFF in random half-hour turns. The timetable is fixed by a published seed before the trial.
3. A **witness unit** about 150 m further on, inside the village, measures speed again. It has no display.
4. After 7 or 14 days the software compares ON with OFF and gives one verdict: **KEEP**, **UPGRADE** to physical calming, or **KEEP MEASURING**.

No cameras, number plates or fines.

## Status: what is real today

| Item | Status |
|---|---|
| ON/OFF timetable, radar data parser, vehicle tracker, analysis, verdict | **Implemented**, 12 automated tests pass |
| Live demo page | **Implemented**, runs offline on simulated traffic |
| Phone-video speed tool | **Implemented**, tested on a drawn video. Not yet tested on a real road |
| Method check, 1,000 trials per setting | **Validated in simulation only** |
| ESP32 firmware | **Written**. Its core logic passes tests on a laptop. The full firmware is not yet compiled for the board or run on it |
| Sign and witness hardware | **Planned** |
| Trial with real drivers | **Planned** |

## Set up and run

You need Python 3.10 or newer. Node.js and g++ are optional: two tests skip without them.

```bash
pip install -r requirements.txt
python -m gatipramaan demo                 # two simulated villages, two verdicts
python -m pytest -q                        # all tests
python -m tools.validate 100               # quick method check (1000 for the full run)
```

Run every command from this folder. On Windows, use `py` if `python` is not found.

**Live demo:** open `web/index.html` in a browser. No internet or server is needed.

**Analyse a log:**
```bash
python -m gatipramaan analyse sample_data/SIMULATED_witness_works.csv --seed 2027
```

**Measure real speeds with a phone:** see `docs/IMPLEMENTATION_GUIDE.md`, step 3.

## Results (simulation, not field data)

1,000 simulated 14-day trials per row, 1,500 vehicles a day.

| True slowdown from the sign | KEEP | UPGRADE | KEEP MEASURING |
|---|---:|---:|---:|
| 0 km/h (useless sign) | 0% | 100% | 0% |
| 1 km/h | 0.1% | 99.4% | 0.5% |
| 2 km/h (exactly at our cut-off) | 59.2% | 3.3% | 37.5% |
| 3 km/h or more | 100% | 0% | 0% |

For the same useless sign, a before-and-after comparison wrongly reported success in **40.6%** of trials when every vehicle was counted as separate evidence, and in **12.6%** using daily averages. These rates depend on our assumed week-to-week traffic drift.

### Where it fails

- **Drivers who stay slower even when the sign is OFF.** If half the effect carries over, a true 4 km/h slowdown is measured as 2.0 km/h. If three quarters carries over, 99% of trials wrongly say UPGRADE. Mitigation: a blank baseline before the trial, and never removing a sign until its replacement is in place.
- **Very quiet roads.** At 100 vehicles a day, 97.5% of trials end undecided. About 200 or more a day in the measured direction is needed.
- **Dense traffic.** With simulated vehicles 3 s apart on average, 4% are missed because trucks hide vehicles behind them.
- **Rain, night and real two-wheelers.** Not tested yet with a real radar.

Full numbers: `results/validation.json`.

## Data and components

All traffic in `sample_data/` is synthetic and labelled SIMULATED. Assumptions are in `gatipramaan/sim.py`. Parts and estimated costs are in `hardware/BILL_OF_MATERIALS.md`: about ₹6,000 for the bench prototype and ₹30,200 for a field set.

## Folder guide

| Folder | What is inside |
|---|---|
| `gatipramaan/` | Timetable, radar parser, tracker, analysis, traffic simulator |
| `firmware/` | ESP32 program for both units |
| `web/` | Live demo page |
| `tools/` | Method check, phone-video speed tool, demo video recorder |
| `tests/` | Automated tests |
| `hardware/` | Parts, wiring, costs |
| `docs/` | Problem, proposal, architecture, technical notes, build guide |
| `submission/` | Idea document, pitch deck, demo video |

## Demo and deck

- Live demo (simulated traffic): https://praveen131106.github.io/GatiPramaan/web/
- Demo video: `submission/GatiPramaan_demo_video.mp4` (1 min 57 s)
- Pitch deck: `submission/GatiPramaan_pitch_deck.pptx`

## Team GatiPramaan

| Name | Role |
|---|---|
| Praveen Kumar Nayak | Team lead, firmware, radar and hardware |
| ArunKumar Perisetti | Analysis, testing, demo and pitch |

## Credits

NumPy, SciPy, OpenCV, Matplotlib, pytest, Playwright, FFmpeg, RTClib, MD_Parola, MD_MAX72XX and Kokoro (kokoro-onnx), under their own licences. Radar frame format: Hi-Link HLK-LD2451 protocol document. Speed and fatality model: Elvik et al. (2019). The demo video uses a computer-generated voice. AI tools helped with drafting, code and testing; the team reviewed and is responsible for the work. Sources are listed in `docs/PROBLEM_STATEMENT.md`.
