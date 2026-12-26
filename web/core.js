// Same schedule and analysis as the Python package (checked by tests/test_all.py).
(function (root) {
  const BLOCK_S = 1800, WASHOUT_S = 300, MEANINGFUL = 2, MIN_VEH = 5, M = (1n << 64n) - 1n;
  function splitmix64(x) {
    x = (x + 0x9E3779B97F4A7C15n) & M;
    x = ((x ^ (x >> 30n)) * 0xBF58476D1CE4E5B9n) & M;
    x = ((x ^ (x >> 27n)) * 0x94D049BB133111EBn) & M;
    return x ^ (x >> 31n);
  }
  function signOn(t, seed) {
    const b = Math.floor(t / BLOCK_S);
    const first = (splitmix64(BigInt(seed) ^ BigInt(Math.floor(b / 2))) & 1n) === 1n;
    return first === (b % 2 === 0);
  }
  // t quantile for 97.5 % two-sided intervals (Cornish-Fisher expansion)
  function tq(n) {
    const z = 2.2414027, a = z ** 3, b = z ** 5;
    return z + (a + z) / (4 * n) + (5 * b + 16 * a + 3 * z) / (96 * n * n);
  }
  function pairDiffs(t, v, seed) {
    const sum = {}, cnt = {};
    for (let i = 0; i < t.length; i++) {
      if (Math.floor(t[i]) % BLOCK_S < WASHOUT_S) continue;
      const b = Math.floor(t[i] / BLOCK_S);
      sum[b] = (sum[b] || 0) + v[i]; cnt[b] = (cnt[b] || 0) + 1;
    }
    const out = [];
    const ps = [...new Set(Object.keys(cnt).map(b => Math.floor(b / 2)))].sort((a, b) => a - b);
    for (const p of ps) {
      const a = 2 * p, b = a + 1;
      if ((cnt[a] || 0) < MIN_VEH || (cnt[b] || 0) < MIN_VEH) continue;
      const ma = sum[a] / cnt[a], mb = sum[b] / cnt[b];
      out.push(signOn(a * BLOCK_S, seed) ? mb - ma : ma - mb);
    }
    return out;
  }
  function interval(d) {
    const n = d.length; if (n < 3) return [NaN, NaN, NaN];
    const m = d.reduce((a, b) => a + b) / n;
    const se = Math.sqrt(d.reduce((a, b) => a + (b - m) ** 2, 0) / (n - 1) / n), h = tq(n - 1) * se;
    return [m, m - h, m + h];
  }
  function decide(m, lo, hi) {
    if (isNaN(m)) return "KEEP MEASURING";
    if (lo > 0 && m >= MEANINGFUL) return "KEEP";
    if (hi < MEANINGFUL) return "UPGRADE";
    return "KEEP MEASURING";
  }
  function analyse(t, v, seed) {
    const d = pairDiffs(t, v, seed), [m, lo, hi] = interval(d);
    return { vehicles: v.length, pairs: d.length, reduction: m, lo, hi, verdict: decide(m, lo, hi) };
  }
  const api = { BLOCK_S, WASHOUT_S, signOn, pairDiffs, interval, decide, analyse, fatality: r => 1 - Math.exp(-0.081 * r) };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.GP = api;
})(typeof window !== "undefined" ? window : globalThis);
