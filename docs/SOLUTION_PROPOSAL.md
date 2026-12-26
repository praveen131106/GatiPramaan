# Solution proposal

**GatiPramaan: the speed sign that proves whether it works**

## Summary

GatiPramaan is a radar speed sign with a built-in fair test. The display goes ON and OFF at random. A second radar inside the village records the result. Within 14 days the road engineer gets a verdict backed by a margin of error.

## How it works

1. **Baseline (3 days).** The display stays blank and both units record. Drivers have not yet met the sign.
2. **Trial (7 to 14 days).** Every hour has one ON half hour and one OFF half hour. A seed decides the order.
3. **Compare.** The first 5 minutes of each half hour are ignored. For each hour the software subtracts the ON speed from the OFF speed.
4. **Decide.** There are only two planned looks, on days 7 and 14, so nobody can stop when the number looks good.

| Verdict | Rule | Action |
|---|---|---|
| KEEP | Slowdown is at least 2 km/h and the whole interval is above 0 | Leave it ON all the time. Re-test in 3 months |
| UPGRADE | The whole interval is below 2 km/h | Plan physical calming. Leave the sign until that is built |
| KEEP MEASURING | Anything else | No claim. Extend the trial or change the sign position |

**Why 2 km/h?** It is a judgement. By the published model, 2 km/h is about 15% fewer deaths, which is worth a low-cost device. The authority can change it before the trial, not after.

## Features

| Core, implemented in software | Planned |
|---|---|
| Random, balanced, reproducible ON/OFF timetable | Baseline check for drivers who stay slow when OFF |
| Radar frame reading and vehicle tracking | Always ON during school hours, left out of the test |
| Evaluation in hourly pairs with a 97.5% interval | Relay kit to audit signs already installed |
| Three-way verdict | Local-language report for the panchayat |
| Demo page that accepts a real log file | Separate results for trucks and two-wheelers |

We deliberately left out cloud dashboards, AI and number plate reading. They add cost and risk without improving the verdict.

## Impact logic

Lower mean speed inside the village leads to fewer and less severe crashes.

A published model estimates that deaths change by a factor of exp(-0.081 x km/h reduction) [Elvik et al. 2019].

| Measured slowdown | Modelled fall in deaths on that stretch |
|---:|---:|
| 2 km/h | 15% |
| 4 km/h | 28% |
| 6 km/h | 38% |

These are model estimates from studies outside India. They apply only to the measured stretch and only if the slowdown lasts.

## Real-world uses

- A PWD engineer chooses which of 20 villages gets a raised crossing first.
- NHAI audits signs it already owns with a witness unit and relay.
- CoERS compares sign designs or languages by the same method.

## Cost

About ₹6,000 for the bench prototype, ₹30,200 for a field set and ₹7,500 for an audit kit. These are our estimates. See `../hardware/BILL_OF_MATERIALS.md`.

## Limits and what we do about them

| Limit | Response |
|---|---|
| Drivers who see the sign daily may stay slow when it is OFF, so we under-report | Compare OFF periods with the blank baseline |
| Quiet roads give too little data | Do not deploy below about 200 vehicles a day |
| Trucks hide vehicles behind them | Mount the witness higher and report missed counts against a manual count |
| Drivers may slow only near the witness | Use a small plain unit and do not advertise its location |
| Speed is not crashes | Say so, and track police crash records over the years |

## Ethics

The static speed limit board stays in place at all times, so an OFF half hour is no worse than today. The panchayat and road authority must agree before a trial. No images or identities are recorded.
