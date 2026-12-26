"""Measure vehicle speeds from a phone video. No radar needed.

1. Stand well off the carriageway. Film side-on with the phone fixed on a tripod.
2. Measure the real distance between two roadside marks that are both in view.
3. Run:
   python -m tools.video_speed road.mp4 --x1 200 --x2 1080 --metres 20 --direction right
   x1/x2 are the pixel columns of the two marks. Results go to a CSV file.

One lane, one direction, side view. It undercounts when vehicles overlap.
Processing is local. Do not publish faces or number plates; delete the video
after use.
"""
import argparse, csv
import cv2


def measure(path, x1, x2, metres, direction="right", min_area=600, fps=None):
    cap = cv2.VideoCapture(str(path))
    fps = fps or cap.get(cv2.CAP_PROP_FPS)
    bg = cv2.createBackgroundSubtractorMOG2(history=300, varThreshold=40, detectShadows=True)
    kern = cv2.getStructuringElement(cv2.MORPH_RECT, (9, 9))
    lo, hi = min(x1, x2), max(x1, x2)
    first, last = (lo, hi) if direction == "right" else (hi, lo)
    sign = 1 if direction == "right" else -1
    tracks, out, f = [], [], 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        m = cv2.threshold(bg.apply(img), 200, 255, cv2.THRESH_BINARY)[1]
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, kern)
        fronts = []
        for c in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]:
            x, y, w, h = cv2.boundingRect(c)
            if w * h >= min_area:
                fronts.append((x + w if sign > 0 else x, y + h / 2))
        for tr in tracks:
            tr["hit"] = False
        for x, y in fronts:
            near = [tr for tr in tracks if not tr["hit"] and abs(tr["y"] - y) < 60
                    and -15 < sign * (x - tr["x"]) < 150]
            if near:
                tr = min(near, key=lambda q: abs(q["x"] - x))
                for line, key in ((first, "a"), (last, "b")):
                    p, q = sign * (tr["x"] - line), sign * (x - line)
                    if p < 0 <= q and key not in tr:      # interpolate between frames
                        tr[key] = f - 1 + (-p) / (q - p)
                tr.update(x=x, y=y, f=f, hit=True)
                if "a" in tr and "b" in tr and not tr.get("done"):
                    tr["done"] = True
                    out.append((round(tr["b"] / fps, 2),
                                round(metres / ((tr["b"] - tr["a"]) / fps) * 3.6, 1)))
            else:
                tracks.append(dict(x=x, y=y, f=f, hit=True))
        tracks = [t for t in tracks if f - t["f"] < 8]
        f += 1
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--x1", type=int, required=True); ap.add_argument("--x2", type=int, required=True)
    ap.add_argument("--metres", type=float, required=True)
    ap.add_argument("--direction", choices=["left", "right"], default="right")
    ap.add_argument("--min-area", type=int, default=600)
    ap.add_argument("--out", default="field_speeds.csv")
    a = ap.parse_args()
    r = measure(a.video, a.x1, a.x2, a.metres, a.direction, a.min_area)
    with open(a.out, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["t_s", "speed_kmh"]); w.writerows(r)
    s = sorted(v for _, v in r)
    print(f"{len(s)} vehicles -> {a.out}")
    if s:
        print(f"mean {sum(s)/len(s):.1f} km/h, 85th percentile {s[min(len(s)-1, int(.85*len(s)))]:.1f} km/h")
