"""HLK-LD2451 radar: frame parser, frame encoder (for tests) and tracker.

Frame (Hi-Link serial protocol V1.02):
  F4 F3 F2 F1 | len (2, little endian) | alarm | count |
  count x [angle+0x80, distance m, direction, speed km/h, SNR] | F8 F7 F6 F5
The Hi-Link document is inconsistent about which direction value means
"approaching", so it is a setting (APPROACH) that must be checked on the bench.
"""
HEAD = bytes([0xF4, 0xF3, 0xF2, 0xF1])
TAIL = bytes([0xF8, 0xF7, 0xF6, 0xF5])
APPROACH = 0
MAX_TARGETS = 10


def encode(targets):
    body = bytes([1 if targets else 0, len(targets)])
    for angle, dist, direction, speed, snr in targets:
        body += bytes([(angle + 0x80) & 0xFF, dist, direction, speed, snr])
    return HEAD + len(body).to_bytes(2, "little") + body + TAIL


class Parser:
    """Byte-stream parser. Survives noise, truncated and corrupt frames."""

    def __init__(self):
        self.buf = bytearray()
        self.bad = 0

    def feed(self, data):
        self.buf += data
        out = []
        while True:
            i = self.buf.find(HEAD)
            if i < 0:
                del self.buf[:-3]
                return out
            del self.buf[:i]
            if len(self.buf) < 6:
                return out
            n = int.from_bytes(self.buf[4:6], "little")
            if n > 2 + 5 * MAX_TARGETS:
                self.bad += 1
                del self.buf[:4]
                continue
            if len(self.buf) < 6 + n + 4:
                return out
            body, tail = self.buf[6:6 + n], self.buf[6 + n:10 + n]
            if tail != TAIL or n < 2 or n != 2 + 5 * body[1]:
                self.bad += 1
                del self.buf[:4]
                continue
            out.append([(body[k] - 0x80, body[k + 1], body[k + 2],
                         body[k + 3], body[k + 4]) for k in range(2, n, 5)])
            del self.buf[:10 + n]


class Tracker:
    """Turns radar targets into one speed event per approaching vehicle.

    The event speed is the median reading while the vehicle is 15-60 m away.
    """

    def __init__(self, near=15, far=60, min_hits=4, gap_s=0.8):
        self.near, self.far, self.min_hits, self.gap = near, far, min_hits, gap_s
        self.tracks = []

    def update(self, t, targets):
        done = self._expire(t)
        used = set()
        for angle, dist, direction, speed, _snr in targets:
            if direction != APPROACH or speed < 5:
                continue
            best, err = None, 8.0
            for tr in self.tracks:
                if id(tr) in used:
                    continue
                pred = tr["d"] - tr["v"] / 3.6 * (t - tr["t"])
                e = abs(pred - dist)
                if e < err and abs(tr["v"] - speed) < 15:
                    best, err = tr, e
            if best is None:
                best = {"s": []}
                self.tracks.append(best)
            used.add(id(best))
            best.update(t=t, d=dist, v=speed)
            if self.near <= dist <= self.far:
                best["s"].append(speed)
        return done

    def _expire(self, t):
        done, keep = [], []
        for tr in self.tracks:
            if t - tr["t"] > self.gap:
                if len(tr["s"]) >= self.min_hits:
                    s = sorted(tr["s"])
                    done.append((tr["t"], s[len(s) // 2]))
            else:
                keep.append(tr)
        self.tracks = keep
        return done

    def flush(self):
        return self._expire(float("inf"))
