// Deterministic motion helpers. Everything is a pure function of time t (seconds),
// so any frame can be rendered in any order (required by render.mjs).
(function (g) {
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const lerp = (a, b, k) => a + (b - a) * k;
  const ease = {
    linear: (k) => k,
    inOut: (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2),
    out: (k) => 1 - Math.pow(1 - k, 3),
    in: (k) => k * k * k,
    // anticipation + overshoot: dips back ~6% first, lands with ~10% overshoot
    snappy: (k) => { const c1 = 1.70158 * 1.2, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); },
    back: (k) => { const c1 = 1.70158, c3 = c1 + 1; return c3 * k * k * k - c1 * k * k; },
    elastic: (k) => (k === 0 || k === 1 ? k : Math.pow(2, -10 * k) * Math.sin((k * 10 - 0.75) * (2 * Math.PI) / 3) + 1),
  };
  // keys: [[time, value], ...] sorted by time; value may be a number or an array of numbers
  function key(t, keys, e = ease.inOut) {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 0; i < keys.length - 1; i++) {
      const [t0, v0] = keys[i], [t1, v1] = keys[i + 1];
      if (t <= t1) {
        const k = (typeof e === 'function' ? e : ease[e])(clamp((t - t0) / (t1 - t0 || 1)));
        return Array.isArray(v0) ? v0.map((v, j) => lerp(v, v1[j], k)) : lerp(v0, v1, k);
      }
    }
    return keys[keys.length - 1][1];
  }
  const between = (t, a, b) => t >= a && t < b;
  const progress = (t, a, b, e = ease.linear) => e(clamp((t - a) / (b - a)));
  // breathing / idle wobble that stays deterministic
  const breathe = (t, period = 2, amount = 0.02, offset = 0) => 1 + Math.sin((t / period + offset) * Math.PI * 2) * amount;
  // blink: returns 1 when eyes closed; blinks every ~3.2 s, 0.12 s long
  const blink = (t, seed = 0) => { const p = (t + seed * 1.37) % 3.2; return p > 3.08 ? 1 : 0; };
  // mouth open amount from word timings [{w,start,end}]
  const talk = (t, words) => { for (const w of words || []) if (t >= w.start && t < w.end) return 0.35 + 0.65 * Math.abs(Math.sin((t - w.start) * 18)); return 0; };
  g.M = { clamp, lerp, ease, key, between, progress, breathe, blink, talk };
})(window);
