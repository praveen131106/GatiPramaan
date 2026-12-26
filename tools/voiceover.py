"""Adds the narration to the demo video. The picture is copied, not re-encoded.

The voice is computer-generated (Kokoro, runs offline). To use your own voice,
record the lines below and replace the track in any video editor.

  pip install kokoro-onnx soundfile
  Put kokoro-v1.0.onnx and voices-v1.0.bin (kokoro-onnx GitHub releases) in one folder.
  python -m tools.voiceover SILENT.mp4 OUT.mp4 --models FOLDER [--voice am_michael]
"""
import argparse, subprocess, tempfile
from pathlib import Path
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

SR, END = 24000, 117.0
NAME = "ɡˈʌti pɹəmˈɑːn"          # how to say GatiPramaan
# start second, latest end second, text
LINES = [
    (0.3, 6.8, "In 2025, over one lakh eighty thousand people died on Indian roads."),
    (7.2, 12.7, "Rural highways run straight through villages, where people cross on foot."),
    (13.2, 19.7, "Radar signs show drivers their speed. But did those drivers actually slow down?"),
    (20.2, 24.8, "{NAME} adds the proof. First, a speed sign at the entry."),
    (25.2, 29.7, "Second, a witness sensor inside the village, where people cross."),
    (30.2, 37.6, "The display goes on and off, in random half hour turns. The timetable is fixed before the trial."),
    (38.3, 44.6, "Then it compares speeds inside the village, with the sign on, and with the sign off."),
    (45.2, 51.5, "The shaded band is our uncertainty. It shrinks as more vehicles pass."),
    (52.4, 58.6, "Day seven. Keep the sign. In this simulation, drivers slowed by about four kilometres an hour."),
    (59.4, 64.5, "Now, a sign that drivers ignore. Same road, same test."),
    (65.5, 72.3, "The slowdown stays close to zero. So the software will not praise our own sign."),
    (73.3, 78.7, "The verdict is, upgrade. Spend the money on a raised crossing instead."),
    (79.3, 87.5, "The same analysis runs from our repository. This is its real output, on simulated traffic."),
    (88.3, 97.5, "The usual before and after check can praise a useless sign. In one thousand simulated trials, ours never did."),
    (98.3, 106.6, "Driving four kilometres an hour slower could mean about twenty eight percent fewer deaths on that stretch, by a published speed model."),
    (107.3, 116.6, "This is not proven on a real road yet. Next comes a bench test, then a fourteen day village pilot. Help us find one village."),
]


def speak(k, text, voice, speed):
    ph = "".join(NAME if part is None else k.tokenizer.phonemize(part, "en-us")
                 for part in ([None, text.split("{NAME}")[1]] if "{NAME}" in text else [text]))
    ph = ph.replace(NAME, NAME + " ", 1) if "{NAME}" in text else ph
    a, sr = k.create(ph, voice=voice, speed=speed, is_phonemes=True)
    assert sr == SR
    loud = np.flatnonzero(np.abs(a) > .01)
    return a[max(0, loud[0] - 600):loud[-1] + 2400]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("out")
    ap.add_argument("--models", required=True); ap.add_argument("--voice", default="am_michael")
    a = ap.parse_args()
    m = Path(a.models)
    k = Kokoro(str(m / "kokoro-v1.0.onnx"), str(m / "voices-v1.0.bin"))
    track = np.zeros(int(END * SR), np.float32)
    for start, latest, text in LINES:
        speed = 1.0
        clip = speak(k, text, a.voice, speed)
        while start + len(clip) / SR > latest:
            speed += .04
            if speed > 1.25:
                raise SystemExit(f"Line too long for its scene ({len(clip) / SR:.1f} s): {text}")
            clip = speak(k, text, a.voice, speed)
        i = int(start * SR)
        track[i:i + len(clip)] += clip
        print(f"{start:6.1f}-{start + len(clip) / SR:5.1f} s  speed {speed:.2f}  {text}")
    with tempfile.TemporaryDirectory() as d:
        w = Path(d) / "voice.wav"
        sf.write(w, track, SR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.video, "-i", str(w), "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-af", "highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000", "-ac", "2",
                        "-c:a", "aac", "-b:a", "160k", "-t", str(END), "-movflags", "+faststart", a.out], check=True)


if __name__ == "__main__":
    main()
