# Project architecture

Diagrams are in `DIAGRAMS.md`.

## Parts

| Part | Job | Code |
|---|---|---|
| Sign unit | Measure, decide ON or OFF, show speed, log | `firmware/src/main.cpp` (gate role) |
| Witness unit | Measure and log only | same file, `ROLE_WITNESS` |
| Core logic | Timetable, radar parser, tracker | `firmware/src/gp_core.hpp` and `gatipramaan/` |
| Analysis | Hourly pairs, interval, verdict | `gatipramaan/analysis.py`, `web/core.js` |
| Demo page | Explain and explore | `web/` |

## Key design choices

| Choice | Why | What we gave up |
|---|---|---|
| Two units that do not talk to each other | Works with no network, and a failure in one cannot corrupt the other | Clocks must be set carefully |
| Same seed in both units and the analysis | Anyone can check when the sign was ON | The seed must be published first |
| Random half-hour pairs | Morning, night, weather and festivals affect both halves almost equally | Under-reports if drivers stay slow when OFF |
| Hourly pairs as evidence, not vehicles | Vehicles in the same half hour behave alike. Counting each one gives false confidence | Needs several days |
| Radar, not camera | Works in darkness and records no identity | No vehicle photo |
| HLK-LD2451 radar | Reports distance, angle, direction and speed for each target, up to 100 m by its manual | Real accuracy must be tested |
| ESP32 | Low cost, two serial ports, Wi-Fi for collecting logs | More power use than an STM32 |

## Data format

`log.csv`, one row per vehicle:

| Column | Unit | Example |
|---|---|---|
| `t_s` | seconds since trial start | 86512 |
| `speed_kmh` | whole km/h | 63 |

At about 10 bytes a row, 1,500 vehicles a day for 14 days is about 0.2 MB.

## API on the unit

| Method | Path | Returns |
|---|---|---|
| GET | `/log.csv` | Trial log. 404 if no vehicle is logged yet |
| GET | `/baseline.csv` | Log from the blank days before `TRIAL_START` |

The unit makes its own password-protected Wi-Fi network. Nothing is sent to the internet.

## Database (planned, for many sites)

The pilot needs only CSV files. For a district rollout:

```sql
CREATE TABLE site  (id INTEGER PRIMARY KEY, name TEXT, road TEXT, lat REAL, lon REAL, limit_kmh INTEGER);
CREATE TABLE trial (id INTEGER PRIMARY KEY, site_id INTEGER REFERENCES site(id),
                    seed INTEGER NOT NULL, start_utc TEXT NOT NULL, published_utc TEXT NOT NULL);
CREATE TABLE pass  (trial_id INTEGER REFERENCES trial(id), unit TEXT CHECK (unit IN ('gate','witness')),
                    t_s INTEGER, speed_kmh INTEGER);
CREATE TABLE verdict (trial_id INTEGER REFERENCES trial(id), day INTEGER, reduction REAL,
                    lo REAL, hi REAL, verdict TEXT, PRIMARY KEY (trial_id, day));
CREATE INDEX pass_trial_time ON pass(trial_id, t_s);
```

## Reliability and safety

- If the radar is silent for 1 second, the display goes blank. It never shows an old speed.
- Damaged radar messages are rejected and counted.
- Both units re-read the battery-backed clock every 10 minutes.
- Before a trial, the operator checks both clocks to within 5 seconds.
- **Not done yet:** watchdog restart, battery voltage log, tamper switch, weatherproof testing.

## Security

Change the default Wi-Fi password in `main.cpp`. Each log should get a SHA-256 checksum when it is collected (planned). The published seed shows the timetable was not chosen afterwards.

## Scaling

The method is the same for 1 or 1,000 sites because each site is a separate trial. The limits are field staff and maintenance, not computing.
