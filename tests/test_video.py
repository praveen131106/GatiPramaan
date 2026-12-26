"""Checks the phone-video tool on a drawn video with known speeds."""
import cv2
import numpy as np
from tools.video_speed import measure


def test_known_speeds(tmp_path):
    rng, fps, ppm = np.random.default_rng(0), 30, 44.0        # 44 pixels per metre
    road = np.clip(rng.normal(120, 6, (360, 1280, 3)), 0, 255).astype(np.uint8)
    speeds, starts = [35, 50, 62, 80, 95], [2, 6, 10, 14, 18]
    f = tmp_path / "v.mp4"
    w = cv2.VideoWriter(str(f), cv2.VideoWriter_fourcc(*"mp4v"), fps, (1280, 360))
    for k in range(22 * fps):
        img = road.copy()
        for v, s in zip(speeds, starts):
            x = int(-200 + (k / fps - s) * v / 3.6 * ppm)
            cv2.rectangle(img, (x, 170), (x + 170, 250), (40, 40, 200), -1)
        w.write(img)
    w.release()
    got = [v for _, v in measure(f, 200, 1080, 880 / ppm)]
    assert len(got) == 5
    assert max(abs(a - b) for a, b in zip(got, speeds)) < 2
