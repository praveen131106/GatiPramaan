"""Simulated LD2451 byte stream from vehicles with KNOWN speed (for testing)."""
import math
from gatipramaan.radar import encode


def frames(vehicles, rng, hz=10, offset=4.0, reach=90, p_detect=0.93, shadow=True):
    """vehicles: list of (time it reaches the sensor, speed km/h, is_truck).

    offset: sideways distance sensor-to-lane (m), gives real cosine error.
    shadow: a vehicle within 12 m behind a truck is hidden (assumed).
    The 10 Hz rate and detection probability are assumptions.
    """
    out, end = [], max(v[0] for v in vehicles) + 2
    for k in range(int(end * hz)):
        t = k / hz
        seen, trucks = [], []
        for t0, v, truck in vehicles:
            x = (t0 - t) * v / 3.6
            if 2 < x < reach:
                seen.append((x, v))
                if truck:
                    trucks.append(x)
        tg = []
        for x, v in sorted(seen):
            if shadow and any(0 < x - q < 12 for q in trucks):
                continue
            if rng.random() > p_detect or len(tg) == 5:
                continue
            r = math.hypot(x, offset)
            tg.append((int(math.degrees(math.atan2(offset, x))),
                       max(0, round(r + rng.normal(0, 0.5))), 0,
                       max(0, round(v * x / r + rng.normal(0, 0.6))), 20))
        out.append((t, encode(tg)))
    return out
