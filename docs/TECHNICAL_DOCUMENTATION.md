# Technical documentation

## 1. Timetable

Time since trial start is cut into 1,800 s blocks. Blocks 2p and 2p+1 form pair p. The lowest bit of `splitmix64(seed XOR p)` decides whether the first block is ON. Each pair has exactly one ON block.

Python, C++ and JavaScript give the same timetable for all 672 blocks of a 14-day trial (tested).

## 2. Radar message

`F4 F3 F2 F1 | length (2 bytes, low byte first) | alarm | count | 5 bytes per target | F8 F7 F6 F5`

Each target is: angle + 0x80, distance (m), direction, speed (km/h), signal quality.

**Known problem:** the Hi-Link document contradicts itself about which direction value means approaching. We use 0, following its worked example. **Check this on the bench first** by walking towards the radar.

## 3. Tracker

- A reading joins a track if it is within 8 m of the predicted position and 15 km/h of the last speed.
- A track closes after 0.8 s without a reading.
- Vehicle speed is the median of readings taken 15 to 60 m away. At least 4 readings are needed.
- Closer than 15 m, the angle to the vehicle makes radar read low. At 4 m sideways and 15 m ahead the reading is about 3% low; at 40 m it is 0.5% low.

## 4. Analysis

For pair *p*: `d = mean speed in OFF block - mean speed in ON block`

Blocks with fewer than 5 vehicles are dropped with their partner. The result is the average of all *d*, with a t-interval using the number of pairs. We plan two looks, so each uses a 97.5% interval. This keeps the overall chance of a wrong interval near 5%.

Rules: KEEP if `lower > 0` and `mean >= 2`. UPGRADE if `upper < 2`. Otherwise KEEP MEASURING.

## 5. Simulation assumptions

| Setting | Value | Basis |
|---|---|---|
| Mean speed inside village | 58 km/h | Assumed |
| Spread between vehicles | 11 km/h | Assumed |
| Volume, one direction | 1,500 a day | Assumed |
| Day-to-day change | 1.0 km/h plus a drift of 0.6 a day | Assumed |
| Half-hour change | 1.5 km/h, correlated 0.8 | Assumed |
| Night traffic | up to 5 km/h faster | Assumed |

Replace these with your own field study values as soon as you have them.

## 6. Results (simulation)

1,000 trials per row. "Contains truth" should be near 97.5%.

| True effect (km/h) | Average estimate | Contains truth | KEEP | UPGRADE | Undecided |
|---:|---:|---:|---:|---:|---:|
| 0 | -0.02 | 97.6% | 0% | 100% | 0% |
| 1 | 0.95 | 97.7% | 0.1% | 99.4% | 0.5% |
| 2 | 2.04 | 95.7% | 59.2% | 3.3% | 37.5% |
| 3 | 2.98 | 97.6% | 100% | 0% | 0% |
| 4 | 3.98 | 97.6% | 100% | 0% | 0% |
| 6 | 5.98 | 97.6% | 100% | 0% | 0% |

**False success with a useless sign:** before-and-after with every vehicle counted 40.6%, before-and-after with daily averages 12.6%, GatiPramaan KEEP 0%.

**Quiet roads, true effect 4 km/h:**

| Vehicles a day | KEEP | Undecided |
|---:|---:|---:|
| 100 | 2.4% | 97.5% |
| 200 | 99.1% | 0.9% |
| 400 | 100% | 0% |

**Drivers stay slow when OFF, true effect 4 km/h:**

| Share carried over | Measured effect | KEEP | UPGRADE |
|---:|---:|---:|---:|
| 25% | 2.98 | 100% | 0% |
| 50% | 2.04 | 59.2% | 3.3% |
| 75% | 0.95 | 0.1% | 99.4% |

**Radar software on simulated radar messages, 1,500 vehicles:**

| Average gap | Matched to a true vehicle | Average error | Within 3 km/h |
|---:|---:|---:|---:|
| 30 s | 99.5% | 0.52 km/h | 99.7% |
| 8 s | 98.5% | 0.61 km/h | 99.3% |
| 3 s | 96.0% | 0.75 km/h | 98.5% |

These test our software, not the real radar. The simulated noise is ours.

## 7. Tests

`python -m pytest -q` runs 12 tests: manufacturer's example message, noise and damage, single-vehicle speed, receding vehicles, timetable balance, known-effect recovery, wrong seed, decision rule, impact model, C++ match, JavaScript match, and phone-video speeds.

## 8. Troubleshooting

| Problem | Try |
|---|---|
| `No module named gatipramaan` | Run from the project folder |
| No radar data | Swap RX and TX, check 115200 baud, join grounds |
| Only departing vehicles are logged | Change `APPROACH` to 1 in `radar.py` and `gp_core.hpp` |
| Analysis says "nan" | Too few vehicles or less than 3 full hours |
| Slowdown is near zero but you expected one | Check the seed and both clocks |
