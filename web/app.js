/* Demo page. Traffic is synthetic; schedule and analysis are the real ones in core.js. */
const $ = id => document.getElementById(id), SEED = 2027, DAYS = 14, TRIAL_S = 26;
let rnd; const reseed = s => { rnd = () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
const gauss = () => Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(6.2831853 * rnd());

/* ---------- 14-day trial data ---------- */
const HOUR = [1,.7,.5,.5,.8,2,4,6,7,7,6,5.5,5,5,5,5.5,6.5,7.5,7.5,6,4.5,3,2,1.5];
function makeTrial(effect) {
  reseed(effect ? 11 : 12);
  const t = [], v = [], tot = HOUR.reduce((a, b) => a + b); let ar = 0, drift = 0, day = 0;
  for (let b = 0; b < DAYS * 48; b++) {
    if (b % 48 === 0) { drift += .6 * gauss(); day = drift + gauss(); }
    ar = .8 * ar + .9 * gauss();
    const on = GP.signOn(b * 1800, SEED), lam = HOUR[b % 48 >> 1] / tot / 2 * 1425;
    const n = Math.max(0, Math.round(lam + Math.sqrt(lam) * gauss()));
    for (let i = 0; i < n; i++) { t.push(b * 1800 + rnd() * 1800); v.push(Math.round(58 + day + ar - (on ? effect : 0) + 11 * gauss())); }
  }
  return { t, v, series: curve(t, v) };
}
function curve(t, v) {           // running estimate at the end of every quarter day
  const out = [], end = Math.min(DAYS, Math.ceil(Math.max(...t.slice(-500)) / 86400));
  const d = GP.pairDiffs(t, v, SEED);
  for (let q = 1; q <= end * 4; q++) {
    const lim = q * 21600, k = GP.pairDiffs(t.filter(x => x < lim), v.filter((_, i) => t[i] < lim), SEED).length;
    out.push({ day: q / 4, pairs: k, n: t.reduce((a, x) => a + (x < lim), 0), ci: GP.interval(d.slice(0, k)) });
  }
  return out;
}
/* ---------- road scene ---------- */
let S, cars, spawn, sceneT, trialT, effect = 4, paused = false, forced = null, focus = "";
const X_SIGN = 95, X_WIT = 245, X_END = 330;       // metres along the view
function reset(e) { effect = e; S = makeTrial(e); cars = []; spawn = 0; sceneT = 0; trialT = 0; sceneRnd(e); }
let sr; function sceneRnd(e) { reseed(77 + e); sr = rnd; }
function signState() { return forced !== null ? forced : GP.signOn(Math.floor(sceneT / 6) * 1800, SEED); }
function step(dt, runTrial = true) {
  sceneT += dt; if (runTrial) trialT = Math.min(TRIAL_S, trialT + dt);
  spawn -= dt; rnd = sr;
  if (spawn <= 0) { const last = cars[cars.length - 1]; if (!last || last.x > 28) { const truck = rnd() < .2, bike = !truck && rnd() < .45; cars.push({ x: -14, v: Math.max(48, 70 + 8 * gauss() - (truck ? 8 : 0)), k: truck ? 2 : bike ? 0 : 1, c: ["#e8edf1", "#6db3f2", "#f0896a", "#c7d36f"][Math.floor(rnd() * 4)], slow: null, m: 0 }); spawn = 1.1 + 1.6 * rnd(); } }
  sr = rnd;
  const on = signState();
  cars.forEach((c, i) => {
    if (c.x > X_SIGN - 60 && c.slow === null) c.slow = on && c.v > 50 ? effect : 0;
    let target = c.v - 7 * Math.min(1, Math.max(0, (c.x - 60) / 100)) - (c.slow || 0) * Math.min(1, Math.max(0, (c.x - X_SIGN + 45) / 60));
    const a = cars[i - 1]; if (a && a.x - c.x < 16) target = Math.min(target, (a.now || a.v) - 1);
    c.now = target; c.x += target / 3.6 * dt * 1.15; if (c.x > X_WIT) c.m = 1;
  });
  cars = cars.filter(c => c.x < X_END + 20);
}
function fit(cv) { const r = cv.getBoundingClientRect(), d = window.devicePixelRatio || 1; if (cv.width !== Math.round(r.width * d) || cv.height !== Math.round(r.height * d)) { cv.width = Math.round(r.width * d); cv.height = Math.round(r.height * d); } const g = cv.getContext("2d"); g.setTransform(d, 0, 0, d, 0, 0); return [g, r.width, r.height]; }
const F = "Inter,'Segoe UI',Roboto,Arial,sans-serif";
function rr(g, x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); }
function drawRoad() {
  const [g, W, H] = fit($("road")), k = W / X_END, y0 = H * .60, rh = H * .25, small = W < 700, on = signState();
  const sky = g.createLinearGradient(0, 0, 0, y0); sky.addColorStop(0, "#16202b"); sky.addColorStop(1, "#38495a"); g.fillStyle = sky; g.fillRect(0, 0, W, y0);
  g.fillStyle = "#2f3d2f"; g.fillRect(0, y0 - 10, W, H); g.fillStyle = "#3a3f45"; g.fillRect(0, y0, W, rh);
  g.strokeStyle = "#e9eef1"; g.lineWidth = 2; g.beginPath(); g.moveTo(0, y0 + 4); g.lineTo(W, y0 + 4); g.moveTo(0, y0 + rh - 4); g.lineTo(W, y0 + rh - 4); g.stroke();
  // village
  [[165, 24, 34], [193, 20, 46], [217, 22, 32], [262, 24, 44], [290, 26, 34]].forEach(([x, w, h], i) => {
    h *= H / 290; g.fillStyle = ["#7d6350", "#8b7358", "#6d5c55", "#86694f", "#74655a"][i]; g.fillRect(x * k, y0 - 10 - h, w * k, h);
    g.fillStyle = "#4e3a30"; g.beginPath(); g.moveTo((x - 2) * k, y0 - 10 - h); g.lineTo((x + w / 2) * k, y0 - 24 - h); g.lineTo((x + w + 2) * k, y0 - 10 - h); g.fill();
    g.fillStyle = "#ffd98a"; g.fillRect((x + w * .3) * k, y0 - h * .72 - 10, 8, 9);
  });
  [[20, 30], [46, 38], [135, 34]].forEach(([x, h]) => { g.fillStyle = "#4a3a2c"; g.fillRect(x * k - 3, y0 - 10 - h * .7, 6, h * .7); g.fillStyle = "#40583d"; g.beginPath(); g.arc(x * k, y0 - 14 - h, h * .55, 0, 7); g.fill(); });
  // zebra crossing and people waiting
  g.fillStyle = "#e9eef1"; for (let i = 0; i < 6; i++) g.fillRect(X_WIT * k + 14, y0 + 8 + i * (rh - 12) / 6, 26, (rh - 12) / 11);
  [[X_WIT + 9, 1], [X_WIT + 12.5, .75]].forEach(([x, s]) => { const px = x * k, py = y0 - 2; g.fillStyle = "#ffd98a"; g.beginPath(); g.arc(px, py - 27 * s, 5 * s, 0, 7); g.fill(); rr(g, px - 5 * s, py - 21 * s, 10 * s, 21 * s, 4); });
  // sign
  const sx = X_SIGN * k, near = cars.filter(c => c.x < X_SIGN && c.x > X_SIGN - 60).sort((a, b) => b.x - a.x)[0], sp = near ? Math.round(near.now || near.v) : 0, lit = on && sp > 50;
  g.fillStyle = "#9aa7b1"; g.fillRect(sx - 3, y0 - 62, 6, 62); g.fillStyle = "#05080a"; g.strokeStyle = focus === "gate" ? "#ffb524" : "#9aa7b1"; g.lineWidth = focus === "gate" ? 4 : 2; g.beginPath(); g.roundRect(sx - 42, y0 - 122, 84, 62, 6); g.fill(); g.stroke();
  g.textAlign = "center"; g.fillStyle = lit ? "#ffb524" : "#2a3238"; g.font = `800 40px ${F}`; g.fillText(lit ? sp : "– –", sx, y0 - 77);
  g.font = `700 ${small ? 12 : 15}px ${F}`; g.fillStyle = "#eef2f5"; if (!small) g.fillText("1  Sign at village entry", sx, y0 - 151);
  g.fillStyle = on ? "#46c98b" : "#ff7361"; g.fillText(small ? (on ? "SIGN ON" : "SIGN OFF") : on ? "Display ON" : "Display OFF", sx, small ? y0 - 127 : y0 - 132);
  // witness
  const wx = X_WIT * k; g.fillStyle = "#9aa7b1"; g.fillRect(wx - 2, y0 - 70, 4, 70); g.fillStyle = focus === "wit" ? "#ffb524" : "#eef2f5"; rr(g, wx - 11, y0 - 84, 22, 18, 4);
  g.font = `700 ${small ? 12 : 15}px ${F}`; g.fillStyle = "#eef2f5"; g.fillText(small ? "WITNESS" : "2  Witness sensor inside village", wx, y0 - 122);
  const seen = cars.filter(c => c.m).sort((a, b) => a.x - b.x)[0]; g.font = `800 20px ${F}`; g.fillStyle = "#ffb524"; if (seen) g.fillText(Math.round(seen.now) + " km/h", wx, y0 - 97);
  // distance
  if (!small) { g.strokeStyle = g.fillStyle = "#a3b0bb"; g.lineWidth = 1.5; const y = y0 + rh + 18; g.beginPath(); g.moveTo(sx, y); g.lineTo(wx, y); g.moveTo(sx, y - 5); g.lineTo(sx, y + 5); g.moveTo(wx, y - 5); g.lineTo(wx, y + 5); g.stroke(); g.fillStyle = "#2f3d2f"; g.fillRect((sx + wx) / 2 - 62, y - 9, 124, 18); g.fillStyle = "#d5dee5"; g.font = `600 14px ${F}`; g.fillText("about 150 metres", (sx + wx) / 2, y + 5); }
  // vehicles
  cars.forEach(c => { const L = [16, 34, 58][c.k] , h = [14, 17, 30][c.k], x = c.x * k, y = y0 + rh * .60; g.fillStyle = c.c;
    if (c.k === 0) { g.fillRect(x - L, y - 8, L, 5); g.beginPath(); g.arc(x - 8, y - 22, 5, 0, 7); g.fill(); rr(g, x - 13, y - 18, 9, 12, 3); }
    else if (c.k === 1) { rr(g, x - L, y - h + 4, L, h - 4, 4); g.fillStyle = "#223"; rr(g, x - L * .75, y - h - 3, L * .5, 9, 3); }
    else { rr(g, x - L, y - h, L * .72, h, 2); g.fillStyle = "#d98b3a"; rr(g, x - L * .26, y - h * .75, L * .26, h * .75, 3); }
    g.fillStyle = "#0b0e11"; [x - L + 5, x - 5].forEach(q => { g.beginPath(); g.arc(q, y, 5, 0, 7); g.fill(); });
    const s = Math.round(c.now || c.v); g.font = `700 14px ${F}`; g.fillStyle = s > 50 ? "#ff9d8f" : "#7fe0b2"; g.fillText(s, x - L / 2, y + 19); });
}
/* ---------- evidence ---------- */
const COL = { KEEP: "#46c98b", UPGRADE: "#ff7361", "KEEP MEASURING": "#ffb524" };
const WHY = { KEEP: "The sign clearly slows drivers by 2 km/h or more. Keep it running.", UPGRADE: "The sign does not give a useful slowdown. Use physical calming, such as a raised crossing.", "KEEP MEASURING": "Not enough proof yet. The sign makes no claim." };
function planned(day) { const at = d => { const q = S.series.find(s => s.day === d); return q ? GP.decide(...q.ci) : "KEEP MEASURING"; }; if (day >= 7 && at(7) !== "KEEP MEASURING") return [at(7), 7]; if (day >= 14) return [at(14), 14]; return ["KEEP MEASURING", 0]; }
function drawEvidence() {
  const day = trialT / TRIAL_S * DAYS, pts = S.series.filter(s => s.day <= day && !isNaN(s.ci[0])), cur = pts[pts.length - 1];
  const [g, W, H] = fit($("chart")), L = 46, R = 14, T = 12, B = 26, x = d => L + d / DAYS * (W - L - R), lo = -4, hi = 10, y = v => T + (hi - Math.max(lo, Math.min(hi, v))) / (hi - lo) * (H - T - B);
  g.clearRect(0, 0, W, H); g.font = `13px ${F}`; g.textAlign = "right";
  [-4, 0, 4, 8].forEach(v => { g.strokeStyle = v ? "#2b3640" : "#8a98a4"; g.lineWidth = 1; g.beginPath(); g.moveTo(L, y(v)); g.lineTo(W - R, y(v)); g.stroke(); g.fillStyle = "#a3b0bb"; g.fillText(v, L - 8, y(v) + 4); });
  g.textAlign = "center"; for (let d = 0; d <= 14; d += 7) g.fillText(d ? "Day " + d : "Start", Math.min(W - R - 18, x(d)), H - 6);
  g.setLineDash([6, 5]); g.strokeStyle = "#ffb524"; g.beginPath(); g.moveTo(L, y(2)); g.lineTo(W - R, y(2)); g.stroke(); g.setLineDash([]); g.textAlign = "right"; g.fillStyle = "#ffb524"; g.fillText("2 km/h: worth keeping", W - R, y(2) - 6);
  const [verdict, vd] = planned(day);
  if (pts.length > 1) { g.fillStyle = "rgba(109,179,242,.28)"; g.beginPath(); pts.forEach((p, i) => g[i ? "lineTo" : "moveTo"](x(p.day), y(p.ci[2]))); [...pts].reverse().forEach(p => g.lineTo(x(p.day), y(p.ci[1]))); g.fill(); g.strokeStyle = "#8cc4f8"; g.lineWidth = 3; g.beginPath(); pts.forEach((p, i) => g[i ? "lineTo" : "moveTo"](x(p.day), y(p.ci[0]))); g.stroke(); }
  g.textAlign = "left"; g.fillStyle = "#a3b0bb"; g.fillText("km/h slower when ON", L + 6, T + 8);
  $("day").textContent = `Day ${Math.floor(day)} of 14` + (vd ? ` (decided on day ${vd})` : ""); $("verdict").textContent = verdict; $("verdict").style.color = COL[verdict]; $("why").textContent = WHY[verdict];
  $("n").textContent = cur ? cur.n.toLocaleString("en-IN") : "0"; $("p").textContent = cur ? cur.pairs : 0;
  $("r").textContent = cur ? `${cur.ci[0].toFixed(1)} km/h (${cur.ci[1].toFixed(1)} to ${cur.ci[2].toFixed(1)})` : "–";
  $("f").textContent = verdict === "KEEP" ? `about ${Math.round(100 * GP.fatality(cur.ci[0]))}%` : "–";
}
function render() { drawRoad(); drawEvidence(); }
function pick(e) { reset(e); $("b1").setAttribute("aria-pressed", e > 0); $("b0").setAttribute("aria-pressed", e === 0); $("badge").textContent = "SIMULATED TRAFFIC"; }
$("b1").onclick = () => pick(4); $("b0").onclick = () => pick(0);
$("pause").onclick = () => { paused = !paused; $("pause").textContent = paused ? "Play" : "Pause"; };
$("csv").onchange = async e => {
  const f = e.target.files[0]; if (!f) return;
  const rows = (await f.text()).split(/\r?\n/).map(r => r.split(",").map(Number)).filter(r => r.length > 1 && isFinite(r[0]) && isFinite(r[1]) && r[1] > 0).sort((a, b) => a[0] - b[0]);
  if (rows.length < 100) { $("badge").textContent = "FILE NEEDS t_s,speed_kmh ROWS"; return; }
  const t = rows.map(r => r[0]), v = rows.map(r => r[1]); S = { t, v, series: curve(t, v) }; trialT = TRIAL_S;
  $("badge").textContent = "CHART: " + f.name + " (seed 2027). ROAD: SIMULATED"; };
pick(4);
if (new URLSearchParams(location.search).has("film")) { document.body.classList.add("film"); render(); }
else { let last = 0; (function loop(ts) { const dt = Math.min(.05, (ts - last) / 1000 || 0); last = ts; if (!paused) step(dt); render(); requestAnimationFrame(loop); })(0); }
