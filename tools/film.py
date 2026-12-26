"""Records the 2-minute demo video from the live demo page.

Needs: pip install playwright && playwright install chromium, plus ffmpeg.
Run from the project folder:  python -m tools.film   (or: python -m tools.film stills)
"""
import json, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
FPS, END = 30, 117
V = json.loads((ROOT / "results/validation.json").read_text())
ours = V["effects"][0]["keep"] * 100
naive = V["before_after_false_success"]["per_vehicle_test"] * 100
daily = V["before_after_false_success"]["daily_mean_test"] * 100
out = subprocess.run([sys.executable, "-m", "gatipramaan", "demo"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
term = "<pre>$ python -m gatipramaan demo\n" + out.replace("<", "&lt;") + "</pre>"
bar = lambda n, v, c: f"<div class=bar><span>{n}</span><div><i style='width:{max(.6, v) * 1.3:.1f}%;background:{c}'></i>{v:.0f}%</div></div>"
bars = ("<h3>How often does each method praise a sign that does nothing?</h3>"
        + bar("Before-and-after, every vehicle counted", naive, "#ff7361")
        + bar("Before-and-after, daily averages", daily, "#ffb524")
        + bar("GatiPramaan ON/OFF test", ours, "#46c98b")
        + f"<p>{V['effects'][0]['trials']} simulated 14-day trials. True effect of the sign = 0. Background traffic drift is our assumption.</p>")
# start, caption, page action
CUES = [
    (0, "In 2025, 1,84,769 people died on Indian roads. 71.5% of those deaths were in rural areas.", "pick(0);forced=false;for(let i=0;i<300;i++)step(1/30,false);trialT=0"),
    (7, "Rural highways run straight through villages, where people cross on foot.", ""),
    (13, "Radar speed signs show drivers their speed. But the sign does not tell us if drivers slowed down.", "forced=true"),
    (20, "GatiPramaan adds the proof. First, a speed sign at the village entry.", "focus='gate'"),
    (25, "Second, a witness sensor inside the village, where people actually cross.", "focus='wit'"),
    (30, "The display goes ON and OFF in random half-hour turns. The timetable is fixed before the trial.", "focus='';forced=null;pick(4);for(let i=0;i<300;i++)step(1/30,false);trialT=0"),
    (38, "Then it compares speeds inside the village: ON against OFF. The evidence builds up day by day.", "RUN=true"),
    (52, "Verdict on day 7: KEEP. In this simulation, drivers were about 4 km/h slower.", ""),
    (59, "Now a sign that drivers ignore. Same road, same test.", "pick(0);for(let i=0;i<300;i++)step(1/30,false);trialT=0"),
    (73, "Verdict: UPGRADE. Spend the money on a raised crossing instead.", ""),
    (79, "The same analysis runs from our repository. This is its real output on simulated logs.", "over(TERM)"),
    (88, "The usual before-and-after check can praise a useless sign. Our ON/OFF test did not.", "over(BARS)"),
    (98, "A 4 km/h cut could mean about 28% fewer deaths on that stretch, by a published speed model.", "over('');RUN=false;pick(4);for(let i=0;i<300;i++)step(1/30,false);trialT=TRIAL_S"),
    (107, "Not proven yet: real radar and real drivers. Next: a bench test, then a 14-day village pilot.", ""),
]


def main(stills=False):
    with sync_playwright() as p:
        pg = p.chromium.launch().new_page(viewport=dict(width=1280, height=720))
        pg.on("pageerror", lambda e: sys.exit(f"page error: {e}"))
        pg.goto((ROOT / "web/index.html").as_uri() + "?film")
        pg.evaluate("([a,b])=>{window.TERM=a;window.BARS=b;window.RUN=false;window.over=h=>{const o=document.getElementById('over');o.innerHTML=h;o.style.display=h?'block':'none'}}", [term, bars])
        tmp = ROOT / "submission/_part.mp4"
        ff = None if stills else subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-",
             "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
        q = list(CUES)
        for f in range(END * FPS):
            t = f / FPS
            if q and t >= q[0][0]:
                _, cap, act = q.pop(0)
                pg.evaluate("([c,a])=>{document.getElementById('cap').textContent=c;(0,eval)(a)}", [cap, act])
            pg.evaluate("step(1/30,RUN)")
            if stills and any(abs(t - (c[0] + 4.9)) < .01 for c in CUES) or ff:
                pg.evaluate("render()")
                img = pg.screenshot(type="jpeg", quality=92)
                if ff:
                    ff.stdin.write(img)
                else:
                    Path(f"/tmp/still_{int(t):03d}.jpg").write_bytes(img)
        if ff:
            ff.stdin.close()
            if ff.wait() == 0:
                tmp.rename(ROOT / "submission/GatiPramaan_demo_video.mp4")


if __name__ == "__main__":
    main("stills" in sys.argv)
