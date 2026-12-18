// Maven Islamic 2D engine, by Maven (@maven.iqq).
// Flat painted 2D story reels: gradient-lit sets, faceless puppet people, warm lamplight against a cool night,
// rain / dust / smoke particles, slow camera pushes, captions under the action, big vowelled quotes on top, and a
// title card with the Maven mark at the end.
// web/voice.js sets window.VOICE (from voice.py), web/story.js sets window.STORY. Every frame is a pure function of
// t in seconds: window.__frame(t). Stage 540 x 960 CSS px, drawn at devicePixelRatio 2 (1080 x 1920).
(() => {
const W = 540, H = 960, DPR = window.devicePixelRatio || 2, PI = Math.PI, TAU = PI * 2;
const cv = document.getElementById('c'); cv.width = W * DPR; cv.height = H * DPR;
const main = cv.getContext('2d');

// ---------- maths ----------
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lin = (t, a, b) => clamp((t - a) / (b - a));
const eio = (k) => (k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2);
const eo = (k) => 1 - Math.pow(1 - k, 3);
const ei = (k) => k * k * k;
const mix = (a, b, k) => a + (b - a) * k;
function rng(seed) { let a = (seed * 2654435761) >>> 0; return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const hx = (h) => { h = h.replace('#', ''); if (h.length === 3) h = [...h].map((c) => c + c).join(''); const n = parseInt(h, 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
const rgba = (h, a = 1) => { const [r, g, b] = Array.isArray(h) ? h : hx(h); return `rgba(${r | 0},${g | 0},${b | 0},${a})`; };
const mixc = (h1, h2, k) => { const a = Array.isArray(h1) ? h1 : hx(h1), b = Array.isArray(h2) ? h2 : hx(h2); return a.map((v, i) => v + (b[i] - v) * k); };
const shade = (h, k) => (k >= 0 ? mixc(h, '#ffffff', k) : mixc(h, '#000000', -k));

// ---------- time: voice lines and marks ----------
const S = window.STORY || {};
const V = window.VOICE || { dur: S.dur || 10, lines: [], source: 'none' };
const FPS = S.fps || 30;
const marks = { V: V.dur };
V.lines.forEach((l, i) => { marks[l.id] = l.t0; marks[l.id + 'e'] = l.t1; (l.chunks || []).forEach((c, j) => { marks[`${l.id}c${j + 1}`] = c.t0; }); });
const DUR = +(S.dur || (V.dur + (S.tail ?? 3.4))).toFixed(3);
marks.end = DUR; marks.dur = DUR;
function at(v) {
  if (v == null) return null;
  if (typeof v === 'number') return v;
  const m = String(v).match(/^\s*([A-Za-z_]\w*)?\s*([+-]\s*[\d.]+)?\s*$/);
  if (!m) throw new Error('bad time ' + v);
  if (m[1] && !(m[1] in marks)) throw new Error(`no mark "${m[1]}" (have ${Object.keys(marks).join(', ')})`);
  return (m[1] ? marks[m[1]] : 0) + (m[2] ? parseFloat(m[2].replace(/\s/g, '')) : 0);
}
const shots = (S.shots || []).map((s, i) => ({ ...s, i, t0: at(s.at ?? 0) }));
shots.forEach((s, i) => { s.t1 = i + 1 < shots.length ? shots[i + 1].t0 : DUR; marks['S' + (i + 1)] = s.t0; });
const quotes = (S.quotes || []).map((q, i) => { const t0 = at(q.at), t1 = at(q.until); marks['Q' + (i + 1)] = t0; return { ...q, t0, t1 }; });
const card = S.card ? { ...S.card, t0: at(S.card.at ?? 'V+0.2') } : null;
if (card) marks.card = card.t0;
(S.marks ? Object.entries(S.marks) : []).forEach(([k, v]) => { marks[k] = at(v); });
let caps = [];
if (Array.isArray(S.captions)) caps = S.captions.map((c) => ({ t0: at(c.at), t1: at(c.until), text: c.text }));
else V.lines.forEach((l) => (l.chunks || []).forEach((c) => c.text && caps.push({ t0: c.t0, t1: c.t1, text: c.text })));

// ---------- drawing context and camera ----------
let g = main;                    // the context art draws into (swapped for cross-fades)
let cam = { x: 270, y: 480, z: 1 };
function camAt(s, lt) {
  const c = s.cam || {}; const a = c.from || { x: 270, y: 480, z: 1 }, b = c.to || a;
  const k = (c.ease === 'linear' ? (x) => x : c.ease === 'out' ? eo : eio)(clamp(lt / Math.max(0.01, (c.over ?? (s.t1 - s.t0)))));
  return { x: mix(a.x ?? 270, b.x ?? 270, k), y: mix(a.y ?? 480, b.y ?? 480, k), z: mix(a.z ?? 1, b.z ?? 1, k), r: mix(a.r ?? 0, b.r ?? 0, k) };
}
function setCam(p = 1) {
  const z = 1 + (cam.z - 1) * p, x = 270 + (cam.x - 270) * p, y = 480 + (cam.y - 480) * p;
  g.setTransform(DPR, 0, 0, DPR, 0, 0); g.translate(W / 2, H / 2); g.rotate((cam.r || 0) * p); g.scale(z, z); g.translate(-x, -y);
}
function layer(p, fn) { g.save(); setCam(p); fn(); g.restore(); setCam(1); }
function screen(fn) { g.save(); g.setTransform(DPR, 0, 0, DPR, 0, 0); fn(); g.restore(); }

// ---------- primitives ----------
function ell(x, y, rx, ry, fill) { g.beginPath(); g.ellipse(x, y, Math.max(0.01, rx), Math.max(0.01, ry), 0, 0, TAU); g.fillStyle = fill; g.fill(); }
function glow(x, y, r, col, a = 1, op = 'lighter') {
  if (a <= 0.003 || r <= 0) return;
  const gr = g.createRadialGradient(x, y, 0, x, y, r);
  gr.addColorStop(0, rgba(col, 0.55 * a)); gr.addColorStop(0.35, rgba(col, 0.22 * a)); gr.addColorStop(1, rgba(col, 0));
  g.save(); g.globalCompositeOperation = op; g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); g.restore();
}
function vgrad(y0, y1, stops) { const gr = g.createLinearGradient(0, y0, 0, y1); stops.forEach(([k, c, a]) => gr.addColorStop(k, rgba(c, a ?? 1))); return gr; }
function hgrad(x0, x1, stops) { const gr = g.createLinearGradient(x0, 0, x1, 0); stops.forEach(([k, c, a]) => gr.addColorStop(k, rgba(c, a ?? 1))); return gr; }
function capsule(x1, y1, x2, y2, w, col) { g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.lineWidth = w; g.lineCap = 'round'; g.strokeStyle = col; g.stroke(); }
function shadow(x, y, rx, a = 0.3) { ell(x, y, rx, rx * 0.16, rgba('#000', a)); }
function bigRect(fill) { g.fillStyle = fill; g.fillRect(-W, -H, W * 3, H * 3); }

// ---------- atmosphere ----------
function stars(t, seed = 3, n = 90, y1 = 420, a = 1) {
  const r = rng(seed); g.save();
  for (let i = 0; i < n; i++) {
    const x = r() * W * 1.4 - W * 0.2, y = r() * y1 - 60, s = 0.4 + r() * 1.1, tw = 0.55 + 0.45 * Math.sin(t * (1 + r() * 2) + r() * 9);
    g.fillStyle = rgba('#f4ead2', a * tw * (0.35 + 0.65 * (1 - y / y1)) * (0.4 + r() * 0.6)); g.beginPath(); g.arc(x, y, s, 0, TAU); g.fill();
  }
  g.restore();
}
function dust(t, o = {}) {        // drifting motes in light
  const r = rng(o.seed ?? 11), n = o.n ?? 40, [x0, y0, x1, y1] = o.area || [0, 0, W, H], col = o.color || '#ffd9a0';
  g.save(); g.globalCompositeOperation = 'lighter';
  for (let i = 0; i < n; i++) {
    const sp = 4 + r() * 10, ph = r() * 100, x = x0 + ((r() * (x1 - x0) + Math.sin(t * 0.3 + ph) * 14 + t * sp * (o.wind ?? 0.6)) % (x1 - x0) + (x1 - x0)) % (x1 - x0),
      y = y0 + ((r() * (y1 - y0) - t * sp * (o.rise ?? 0.5) + Math.cos(t * 0.4 + ph) * 10) % (y1 - y0) + (y1 - y0)) % (y1 - y0);
    const s = 0.6 + r() * 1.6, a = (o.a ?? 0.6) * (0.3 + 0.7 * (0.5 + 0.5 * Math.sin(t * 1.3 + ph)));
    g.fillStyle = rgba(col, a); g.beginPath(); g.arc(x, y, s, 0, TAU); g.fill();
  }
  g.restore();
}
function rain(t, o = {}) {        // streaks, deterministic in t
  const r = rng(o.seed ?? 5), n = o.n ?? 130, ang = o.angle ?? 0.18, len = o.len ?? 34, sp = o.speed ?? 900;
  g.save(); g.lineCap = 'round';
  for (let i = 0; i < n; i++) {
    const x0 = r() * (W + 300) - 150, ph = r(), z = 0.45 + r() * 0.55;
    const y = ((ph * (H + 200) + t * sp * z) % (H + 200)) - 100, x = x0 + y * Math.tan(ang);
    g.strokeStyle = rgba(o.color || '#c9d6f0', (o.a ?? 0.35) * z); g.lineWidth = 0.6 + z * 0.9;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x - Math.tan(ang) * len * z, y - len * z); g.stroke();
  }
  g.restore();
}
function ripples(t, o = {}) {     // rings on wet ground / puddles
  const r = rng(o.seed ?? 8), n = o.n ?? 26, [x0, y0, x1, y1] = o.area || [0, 760, W, H];
  g.save();
  for (let i = 0; i < n; i++) {
    const x = x0 + r() * (x1 - x0), y = y0 + r() * (y1 - y0), per = 0.7 + r() * 0.8, k = ((t + r() * per) % per) / per;
    g.strokeStyle = rgba(o.color || '#dfe8ff', (o.a ?? 0.35) * (1 - k)); g.lineWidth = 0.8;
    g.beginPath(); g.ellipse(x, y, 2 + k * 9, (2 + k * 9) * 0.35, 0, 0, TAU); g.stroke();
  }
  g.restore();
}
function smoke(t, x, y, o = {}) {
  const n = o.n ?? 12, h = o.h ?? 160;
  g.save();
  for (let i = 0; i < n; i++) {
    const k = ((t * (o.speed ?? 0.18) + i / n) % 1), yy = y - k * h, xx = x + Math.sin(k * 5 + i) * 10 * k + k * (o.drift ?? 40);
    const rr = 6 + k * 26; const gr = g.createRadialGradient(xx, yy, 0, xx, yy, rr);
    gr.addColorStop(0, rgba(o.color || '#cfd3dc', (o.a ?? 0.28) * Math.sin(k * PI))); gr.addColorStop(1, rgba(o.color || '#cfd3dc', 0));
    g.fillStyle = gr; g.fillRect(xx - rr, yy - rr, rr * 2, rr * 2);
  }
  g.restore();
}
function heat(t, y0, y1, a = 0.12) {   // shimmer over hot ground
  g.save(); g.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 9; i++) {
    const y = y0 + (y1 - y0) * (i / 9) + Math.sin(t * 2 + i) * 3;
    g.beginPath();
    for (let x = -20; x <= W + 20; x += 12) g.lineTo(x, y + Math.sin(x * 0.05 + t * 4 + i * 2) * 2.2);
    g.strokeStyle = rgba('#ffe2b0', a * (0.4 + 0.6 * Math.sin(t * 1.5 + i) ** 2)); g.lineWidth = 1.2; g.stroke();
  }
  g.restore();
}
function rays(x, y, o = {}) {      // soft god rays from a point
  const n = o.n ?? 7, len = o.len ?? 900, a = o.a ?? 0.15, t = o.t ?? 0;
  g.save(); g.globalCompositeOperation = 'lighter';
  for (let i = 0; i < n; i++) {
    const ang = (o.dir ?? PI / 2) + (i - (n - 1) / 2) * (o.spread ?? 0.16) + Math.sin(t * 0.4 + i) * 0.02, w = (o.w ?? 0.05) * (0.6 + 0.4 * Math.sin(i * 7.3));
    const gr = g.createLinearGradient(x, y, x + Math.cos(ang) * len, y + Math.sin(ang) * len);
    gr.addColorStop(0, rgba(o.color || '#ffe0a8', a * (0.6 + 0.4 * Math.sin(t * 0.7 + i * 2)))); gr.addColorStop(1, rgba(o.color || '#ffe0a8', 0));
    g.fillStyle = gr; g.beginPath(); g.moveTo(x, y);
    g.lineTo(x + Math.cos(ang - w) * len, y + Math.sin(ang - w) * len); g.lineTo(x + Math.cos(ang + w) * len, y + Math.sin(ang + w) * len); g.fill();
  }
  g.restore();
}
function cone(x, y, w0, w1, h, col = '#ffc879', a = 0.3) {  // light falling from a door or lamp onto the ground
  const gr = g.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, rgba(col, a)); gr.addColorStop(1, rgba(col, 0));
  g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = gr; g.beginPath();
  g.moveTo(x - w0 / 2, y); g.lineTo(x + w0 / 2, y); g.lineTo(x + w1 / 2, y + h); g.lineTo(x - w1 / 2, y + h); g.fill(); g.restore();
}

// ---------- set pieces ----------
function dune(y, amp, seed, top, bottom, o = {}) {
  const r = rng(seed), f1 = 0.004 + r() * 0.004, f2 = 0.011 + r() * 0.008, p1 = r() * 9, p2 = r() * 9;
  g.beginPath(); g.moveTo(-W, H * 2);
  for (let x = -W; x <= W * 2; x += 8) g.lineTo(x, y - amp * (Math.sin(x * f1 + p1) * 0.7 + Math.sin(x * f2 + p2) * 0.3));
  g.lineTo(W * 2, H * 2); g.closePath();
  g.fillStyle = vgrad(y - amp, y + (o.depth ?? 260), [[0, top], [1, bottom]]); g.fill();
  if (o.rim) { g.strokeStyle = rgba(o.rim, o.rimA ?? 0.35); g.lineWidth = 1.2; g.stroke(); }
}
function palm(x, y, h, o = {}) {
  const t = o.t ?? 0, col = o.color || '#1d2236', lean = o.lean ?? 0.12, sway = Math.sin(t * 0.8 + x) * 0.03;
  const tx = x + Math.sin(lean) * h, ty = y - Math.cos(lean) * h;
  g.save(); g.strokeStyle = col; g.lineCap = 'round';
  g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.sin(lean) * h * 0.2, y - h * 0.6, tx, ty); g.lineWidth = h * 0.045; g.stroke();
  g.fillStyle = col;
  for (let i = 0; i < 9; i++) {
    const a = -PI / 2 + (i - 4) * 0.42 + sway + (i % 2) * 0.1, l = h * (0.42 + 0.08 * Math.sin(i * 3.1)), droop = 0.5 + Math.abs(i - 4) * 0.12;
    const ex = tx + Math.cos(a) * l, ey = ty + Math.sin(a) * l * 0.55 + l * droop * 0.45;
    g.beginPath(); g.moveTo(tx, ty);
    g.quadraticCurveTo(tx + Math.cos(a) * l * 0.5, ty + Math.sin(a) * l * 0.7 - l * 0.12, ex, ey);
    g.quadraticCurveTo(tx + Math.cos(a) * l * 0.5, ty + Math.sin(a) * l * 0.5 + h * 0.03, tx, ty); g.fill();
  }
  g.restore();
}
function rock(x, y, s, col = '#6d5643', light = '#d99a5c') {
  g.beginPath(); g.moveTo(x - s, y); g.quadraticCurveTo(x - s * 0.9, y - s * 0.7, x - s * 0.2, y - s * 0.8); g.quadraticCurveTo(x + s * 0.7, y - s * 0.75, x + s, y); g.closePath();
  g.fillStyle = hgrad(x - s, x + s, [[0, shade(col, -0.25)], [0.6, col], [1, mixc(col, light, 0.35)]]); g.fill();
}
function shrub(x, y, s, col = '#5b4a35') {
  g.save(); g.strokeStyle = col; g.lineCap = 'round'; g.lineWidth = 1.2;
  for (let i = 0; i < 7; i++) { const a = -PI / 2 + (i - 3) * 0.32; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a) * s * 0.5, y + Math.sin(a) * s * 0.8, x + Math.cos(a) * s, y + Math.sin(a) * s * 0.9); g.stroke(); }
  g.restore();
}
function house(x, y, w, h, o = {}) {      // mud-brick block: beams, a lit arched door, a barred window
  const col = o.color || '#5d6a92', t = o.t ?? 0, lit = o.lit ?? 1, warm = o.warm || '#ffbf6a';
  g.fillStyle = vgrad(y - h, y, [[0, shade(col, 0.12)], [1, shade(col, -0.18)]]); g.fillRect(x - w / 2, y - h, w, h);
  g.fillStyle = rgba(shade(col, 0.22), 1); g.fillRect(x - w / 2 - 4, y - h - 6, w + 8, 8);
  g.fillStyle = rgba('#2b2230', 0.8); for (let i = 0; i < Math.floor(w / 36); i++) ell(x - w / 2 + 22 + i * 36, y - h + 18, 4, 4, rgba('#2b2230', 0.85));
  if (o.door) {
    const dx = x + (o.door.x ?? 0), dw = o.door.w ?? 46, dh = o.door.h ?? 92;
    g.beginPath(); g.moveTo(dx - dw / 2, y); g.lineTo(dx - dw / 2, y - dh + dw / 2); g.arc(dx, y - dh + dw / 2, dw / 2, PI, 0); g.lineTo(dx + dw / 2, y); g.closePath();
    g.fillStyle = vgrad(y - dh, y, [[0, mixc('#4a2c1c', warm, 0.55 * lit)], [1, mixc('#3a2418', warm, 0.85 * lit)]]); g.fill();
    glow(dx, y - dh * 0.45, dh * 1.1, warm, 0.5 * lit * (0.92 + 0.08 * Math.sin(t * 7)));
    if (o.door.cone !== false) cone(dx, y, dw, dw * 3.2, 150, warm, 0.22 * lit);
  }
  if (o.window) {
    const wx = x + o.window.x, wy = y - (o.window.y ?? h * 0.55), s = o.window.s ?? 22;
    g.fillStyle = rgba(mixc('#3a2a20', warm, 0.8 * lit)); g.fillRect(wx - s / 2, wy - s / 2, s, s);
    g.strokeStyle = rgba('#2a1d16', 0.9); g.lineWidth = 2; for (let i = 1; i < 4; i++) { g.beginPath(); g.moveTo(wx - s / 2 + (s / 4) * i, wy - s / 2); g.lineTo(wx - s / 2 + (s / 4) * i, wy + s / 2); g.stroke(); }
    glow(wx, wy, s * 2.6, warm, 0.45 * lit);
  }
}
function minaret(x, y, h, col = '#7f8fb6', lit = 1) {
  g.fillStyle = hgrad(x - 14, x + 14, [[0, shade(col, -0.15)], [1, shade(col, 0.1)]]); g.fillRect(x - 14, y - h, 28, h);
  g.fillRect(x - 20, y - h * 0.7, 40, 7); g.fillRect(x - 11, y - h - 36, 22, 36);
  g.beginPath(); g.moveTo(x - 13, y - h - 36); g.lineTo(x, y - h - 58); g.lineTo(x + 13, y - h - 36); g.fill();
  g.fillStyle = rgba('#ffc979', 0.9 * lit); g.fillRect(x - 4, y - h - 26, 8, 14); glow(x, y - h - 19, 40, '#ffc979', 0.5 * lit);
}
function lamp(x, y, t, o = {}) {           // hanging oil lamp with a flickering glow
  const f = 0.9 + 0.1 * Math.sin(t * 9 + x) * Math.sin(t * 5.3);
  if (o.chain !== false) { g.strokeStyle = rgba('#2a1f18', 0.8); g.lineWidth = 1; g.beginPath(); g.moveTo(x, y - (o.chain ?? 80)); g.lineTo(x, y - 8); g.stroke(); }
  g.fillStyle = '#7a5630'; g.beginPath(); g.moveTo(x - 9, y - 8); g.lineTo(x + 9, y - 8); g.lineTo(x + 5, y + 4); g.lineTo(x - 5, y + 4); g.fill();
  ell(x, y - 12, 3, 5 * f, rgba('#ffe7a6', 1));
  glow(x, y - 10, (o.r ?? 150) * f, o.color || '#ffb85c', (o.a ?? 0.9) * f);
}
function arches(y, o = {}) {               // an arcade of columns for an interior; the back wall shows through
  const n = o.n ?? 3, col = o.color || '#5a4660', w = W / n;
  g.fillStyle = vgrad(y - 520, y, [[0, shade(col, -0.55)], [1, shade(col, -0.35)]]); g.fillRect(-W, y - 520, W * 3, 520);
  for (let i = 0; i < n; i++) {               // spandrels: the wall above each arch
    const x = i * w;
    g.beginPath(); g.moveTo(x, y - 560); g.lineTo(x + w, y - 560); g.lineTo(x + w, y - 330); g.lineTo(x + w - 18, y - 330);
    g.quadraticCurveTo(x + w / 2, y - 470, x + 18, y - 330); g.lineTo(x, y - 330); g.closePath();
    g.fillStyle = vgrad(y - 560, y - 330, [[0, shade(col, -0.2)], [1, shade(col, 0.05)]]); g.fill();
  }
  for (let i = 0; i <= n; i++) {
    const x = i * w; g.fillStyle = hgrad(x - 18, x + 18, [[0, shade(col, -0.2)], [0.5, shade(col, 0.15)], [1, shade(col, -0.25)]]); g.fillRect(x - 18, y - 330, 36, 330);
  }
}
function well(x, y, r, part, o = {}) {      // 'back' = opening + posts, 'front' = stone wall; draw people between them
  const h = o.h ?? r * 0.75, ry = r * 0.32, stone = o.stone || '#8c7258', light = o.light || '#e0a465', t = o.t ?? 0;
  if (part === 'back') {
    if (o.posts !== false) {
      const ph = o.postH ?? r * 2.3;
      for (const sx of [-1, 1]) capsule(x + sx * (r + 3), y + 4, x + sx * (r - 2), y - ph, 8, rgba(shade('#6b4a2e', sx > 0 ? 0.1 : -0.15)));
      capsule(x - r - 10, y - ph + 4, x + r + 10, y - ph + 4, 7, rgba('#6b4a2e'));
      ell(x, y - ph + 12, 9, 9, rgba('#5a3d26')); ell(x, y - ph + 12, 4, 4, rgba('#2c1d14'));
      if (o.rope !== false) {
        const sw = Math.sin(t * 1.3) * 3, end = o.ropeTo || [x + 9 + sw, y - h * 0.1 - (o.bucketUp ?? 0)];
        g.strokeStyle = rgba('#c9a777', 0.9); g.lineWidth = 1.4; g.beginPath(); g.moveTo(x + 9, y - ph + 12); g.quadraticCurveTo(x + 10 + sw, (y - ph + end[1]) / 2, end[0], end[1]); g.stroke();
        if (o.bucket !== false && !o.ropeTo) { const bx = end[0], by = end[1]; g.fillStyle = hgrad(bx - 9, bx + 9, [[0, '#4d3422'], [1, '#7a5636']]); g.beginPath(); g.moveTo(bx - 9, by); g.lineTo(bx + 9, by); g.lineTo(bx + 7, by + 13); g.lineTo(bx - 7, by + 13); g.fill(); }
      }
    }
    // the dark opening, with a faint water glint deep inside
    ell(x, y - h, r, ry, vgrad(y - h - ry, y - h + ry, [[0, '#120d10'], [1, '#2b1d18']]));
    ell(x + r * 0.1, y - h + ry * 0.35, r * 0.35, ry * 0.18, rgba('#8fb6d8', (o.water ?? 0.25) * (0.7 + 0.3 * Math.sin(t * 2))));
  } else {
    g.beginPath(); g.moveTo(x - r, y - h); g.lineTo(x - r, y); g.ellipse(x, y, r, ry, 0, PI, 0, true); g.lineTo(x + r, y - h); g.ellipse(x, y - h, r, ry, 0, 0, PI, false); g.closePath();
    g.fillStyle = hgrad(x - r, x + r, [[0, shade(stone, -0.35)], [0.55, stone], [1, mixc(stone, light, 0.4)]]); g.fill();
    g.save(); g.clip(); g.strokeStyle = rgba('#2a1d16', 0.35); g.lineWidth = 1.2;
    for (let row = 0; row < 4; row++) {
      const yy = y - h + ry * 0.9 + row * (h / 4 + 1); g.beginPath(); g.ellipse(x, yy, r, ry, 0, 0, PI); g.stroke();
      for (let i = 0; i < 6; i++) { const a = (i + (row % 2) * 0.5) / 6 * PI; const sx = x + Math.cos(a) * r; g.beginPath(); g.moveTo(sx, yy + Math.sin(a) * ry); g.lineTo(sx, yy + Math.sin(a) * ry + h / 4); g.stroke(); }
    }
    g.restore();
    g.beginPath(); g.ellipse(x, y - h, r + 3, ry + 3, 0, 0, TAU); g.ellipse(x, y - h, r - 6, ry - 3, 0, 0, TAU, true);
    g.fillStyle = hgrad(x - r, x + r, [[0, shade(stone, -0.1)], [1, mixc(stone, light, 0.55)]]); g.fill('evenodd');
  }
}

// ---------- people: faceless flat puppets ----------
// person(x, y, {s, face: 1 right | -1 left, walk: phase or null, armF/armB: [upper, fore] radians (0 = down,
// PI/2 = forward, PI = up), lean, head (tilt), kneel 0..1, sink (px into the ground, for wells), robe, cloak, belt,
// skin, beard, wrap ('turban' | 'cap' | 'none'), wrapColor, stripe, staff, hand(g, x, y), mouth(g, x, y), light})
function person(x, y, o = {}) {
  const f = o.face ?? 1, s = o.s ?? 1, k = o.kneel ?? 0, ph = o.walk, walking = ph != null;
  const robe = o.robe || '#6b7a9c', skin = o.skin || '#c49673', beard = o.beard || '#2b211d', lightC = o.light || '#ffc98a', lk = o.lightK ?? 0.35;
  const bob = walking ? -Math.abs(Math.sin(ph)) * 3 : (o.breath ?? 1) * Math.sin((o.t ?? 0) * 1.6) * 0.8;
  g.save(); g.translate(x, y); g.scale(s * f, s);
  if (o.shadow !== false) shadow(-4 * k, 0, 40 + 22 * k, o.shadowA ?? 0.28);
  const sh = -150 + 52 * k + bob, hip = -84 + 46 * k + bob, lean = (o.lean ?? 0) + (walking ? 0.05 : 0);
  const rot = (px, py) => { if (py > hip) return [px, py]; const dx = px, dy = py - hip, c = Math.cos(lean), sn = Math.sin(lean); return [dx * c - dy * sn, hip + dx * sn + dy * c]; };
  const shoes = o.shoes || '#2e2420';
  if (k < 0.5 && !o.noFeet) for (const i of [1, 0]) {
    const p = walking ? Math.sin(ph + i * PI) : (i ? 0.25 : -0.25), lift = walking ? Math.max(0, Math.cos(ph + i * PI)) * 5 : 0;
    ell(p * 15 + 7, -4 - lift, 11, 5, rgba(i ? shade(shoes, -0.2) : shoes));
  }
  const arm = (side, a) => {             // a = [upper, fore]
    const [sx, sy] = rot(side > 0 ? 4 : -7, sh + 12), a1 = (a?.[0] ?? 0.1) + lean, a2 = a1 + (a?.[1] ?? 0.15);
    const ex = sx + Math.sin(a1) * 33, ey = sy + Math.cos(a1) * 33, hxp = ex + Math.sin(a2) * 31, hyp = ey + Math.cos(a2) * 31;
    const c = side > 0 ? robe : shade(robe, -0.28);
    capsule(sx, sy, ex, ey, 15, rgba(c)); capsule(ex, ey, hxp, hyp, 13, rgba(side > 0 ? shade(robe, 0.05) : shade(robe, -0.3)));
    ell(hxp + Math.sin(a2) * 4, hyp + Math.cos(a2) * 4, 6, 6, rgba(side > 0 ? skin : shade(skin, -0.25)));
    return [hxp + Math.sin(a2) * 6, hyp + Math.cos(a2) * 6];
  };
  arm(-1, o.armB);
  // robe: shoulders to hem; flares backwards when kneeling
  const hem = walking ? Math.sin(ph * 2) * 2 : 0;
  const pts = [rot(-20, sh + 4), rot(-24, sh + 30), [-30 - 34 * k + hem, -6], [30 + 8 * k + hem, -6], rot(22, sh + 30), rot(18, sh + 4)];
  g.beginPath(); g.moveTo(...pts[0]); g.quadraticCurveTo(...rot(-26, sh + 12), ...pts[1]); g.lineTo(...pts[2]);
  g.quadraticCurveTo(0, 2, ...pts[3]); g.lineTo(...pts[4]); g.quadraticCurveTo(...rot(24, sh + 8), ...pts[5]);
  g.quadraticCurveTo(...rot(0, sh - 6), ...pts[0]); g.closePath();
  g.fillStyle = hgrad(-34 - 34 * k, 34, [[0, shade(robe, -0.3)], [0.55, robe], [1, mixc(robe, lightC, lk)]]); g.fill();
  if (o.cloak) {                          // an open outer cloak over the back half
    g.beginPath(); g.moveTo(...rot(-20, sh + 2)); g.quadraticCurveTo(...rot(-30, sh + 40), -34 - 34 * k + hem, -4); g.lineTo(-4 - 20 * k, -4);
    g.quadraticCurveTo(...rot(-2, sh + 70), ...rot(4, sh + 2)); g.closePath(); g.fillStyle = hgrad(-34, 6, [[0, shade(o.cloak, -0.3)], [1, o.cloak]]); g.fill();
  }
  if (k > 0.4) { ell(18 + 6 * k, -11, 20 * k, 11, rgba(shade(robe, 0.04))); ell(32 + 6 * k, -5, 9, 5, rgba(shoes)); }
  if (o.belt !== false) { const [b1x, b1y] = rot(-22, hip - 4), [b2x, b2y] = rot(22, hip - 4); capsule(b1x, b1y, b2x, b2y, 7, rgba(o.belt || shade(robe, -0.4))); }
  // head
  const [hx0, hy0] = rot(6, sh - 20);
  g.save(); g.translate(hx0, hy0); g.rotate(lean + (o.head ?? 0));
  capsule(-2, 10, -1, 22, 12, rgba(shade(skin, -0.2)));
  g.beginPath(); g.ellipse(0, 0, 15, 18, 0, 0, TAU); g.fillStyle = hgrad(-15, 15, [[0, shade(skin, -0.25)], [1, mixc(skin, lightC, 0.25)]]); g.fill();
  ell(14, 0, 4, 4.5, rgba(mixc(skin, lightC, 0.2)));                         // nose: the only feature
  if (o.beard !== false) { g.beginPath(); g.moveTo(-9, 2); g.quadraticCurveTo(-8, 22, 4, 25); g.quadraticCurveTo(14, 22, 16, 8); g.quadraticCurveTo(8, 12, 2, 8); g.quadraticCurveTo(-3, 6, -9, 2); g.fillStyle = rgba(beard); g.fill(); }
  const wrap = o.wrap ?? 'turban', wc = o.wrapColor || '#e9e2d4';
  if (wrap === 'turban') {
    if (o.tail !== false) { g.beginPath(); g.moveTo(-10, -6); g.quadraticCurveTo(-24, 14, -18, 40); g.lineTo(-7, 36); g.quadraticCurveTo(-10, 14, -2, -2); g.closePath(); g.fillStyle = rgba(shade(wc, -0.18)); g.fill(); }
    g.beginPath(); g.ellipse(0, -7, 18, 15, 0, PI * 0.93, PI * 2.07); g.closePath(); g.fillStyle = hgrad(-18, 18, [[0, shade(wc, -0.22)], [1, mixc(wc, lightC, 0.2)]]); g.fill();
    g.save(); g.clip(); g.strokeStyle = rgba(o.stripe || '#9fa9bf', 0.85); g.lineWidth = 1.8;
    for (const yy of [-6, -11, -16]) { g.beginPath(); g.ellipse(0, yy + 6, 19, 8, 0, PI * 1.05, PI * 1.95); g.stroke(); }
    g.restore();
  } else if (wrap === 'cap') { g.beginPath(); g.ellipse(0, -6, 16, 13, 0, PI, TAU); g.closePath(); g.fillStyle = rgba(wc); g.fill(); }
  if (o.mouth) o.mouth(g, 17, 12);
  g.restore();
  const hand = arm(1, o.armF);
  if (o.staff) { g.strokeStyle = rgba('#7a5531'); g.lineWidth = 3.5; g.lineCap = 'round'; g.beginPath(); g.moveTo(hand[0] + 6, hand[1] - 40); g.lineTo(hand[0] + 12, 0); g.stroke(); }
  if (o.hand) o.hand(g, hand[0], hand[1]);
  g.restore();
}

// ---------- animals ----------
// dog(x, y, {s, face, walk, head: 0 up .. 1 to the ground, pant 0..1, wag 0..1, t, coat, thin})
function dog(x, y, o = {}) {
  const f = o.face ?? 1, s = o.s ?? 1, t = o.t ?? 0, coat = o.coat || '#c79d68', dark = shade(coat, -0.35), ph = o.walk;
  const breathe = 1 + (o.pant ?? 0) * 0.05 * Math.sin(t * 14);
  g.save(); g.translate(x, y); g.scale(s * f, s);
  if (o.shadow !== false) shadow(-4, 0, 48, 0.25);
  const leg = (hx, hy, i, back) => {
    const a = ph != null ? Math.sin(ph + i * PI + (back ? PI / 2 : 0)) * 0.45 : (back ? -0.08 : 0.06) * (i ? 1 : -1);
    const kx = hx + Math.sin(a) * 17, ky = hy + 17, fx = kx + Math.sin(a * 0.4) * 2 - (back ? 3 : -2), fy = -2;
    g.strokeStyle = rgba(i ? dark : shade(coat, -0.12)); g.lineWidth = 5; g.lineCap = 'round';
    g.beginPath(); g.moveTo(hx, hy); g.lineTo(kx, ky); g.lineTo(fx, fy); g.stroke();
  };
  leg(-34, -36, 1, true); leg(26, -36, 1, false);
  // body (thin: ribs show when o.thin)
  g.save(); g.translate(0, -40); g.scale(1, breathe);
  g.beginPath(); g.moveTo(34, -14); g.bezierCurveTo(10, -18, -24, -16, -40, -8); g.quadraticCurveTo(-48, 0, -40, 8);
  g.quadraticCurveTo(-22, 12, -8, 10); g.quadraticCurveTo(14, 18, 30, 12); g.quadraticCurveTo(42, 2, 34, -14);
  g.fillStyle = vgrad(-18, 16, [[0, mixc(coat, '#ffd7a0', 0.2)], [1, dark]]); g.fill();
  if (o.thin) { g.strokeStyle = rgba(dark, 0.45); g.lineWidth = 1; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(4 + i * 6, -6); g.quadraticCurveTo(8 + i * 6, 2, 6 + i * 6, 10); g.stroke(); } }
  g.restore();
  leg(-30, -36, 0, true); leg(30, -36, 0, false);
  // tail
  const wag = (o.wag ?? 0) * Math.sin(t * 16) * 0.5;
  g.save(); g.translate(-42, -46); g.rotate(-0.2 + wag); g.strokeStyle = rgba(coat); g.lineWidth = 4.5; g.lineCap = 'round';
  g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(-14, 6, -20, 22, -14, 34); g.stroke(); g.restore();
  // neck and head: hd 0 = looking ahead, 1 = nose on the ground
  const hd = o.head ?? 0, th = hd * 1.25 + (o.nod ?? 0) * Math.sin(t * 5) * 0.06;
  const nx = 30, ny = -50, Lh = 30, hx2 = nx + Math.cos(-0.9 + th) * Lh, hy2 = ny + Math.sin(-0.9 + th) * Lh;
  capsule(nx - 4, ny + 6, hx2, hy2, 15, rgba(shade(coat, -0.05)));
  g.save(); g.translate(hx2, hy2); g.rotate(th * 0.9);
  ell(0, 0, 12, 10, rgba(coat));
  g.beginPath(); g.moveTo(6, -6); g.quadraticCurveTo(26, -2, 30, 4); g.quadraticCurveTo(22, 9, 4, 8); g.closePath(); g.fillStyle = rgba(mixc(coat, '#ffd7a0', 0.15)); g.fill();
  ell(30, 3, 2.6, 2.2, rgba('#1d1512'));
  if (o.onMouth) o.onMouth(g, 27, 7);
  ell(7, -3, 1.8, 1.8, rgba('#1d1512'));
  g.beginPath(); g.moveTo(-6, -6); g.quadraticCurveTo(-14, 4, -10, 16); g.quadraticCurveTo(-4, 10, -1, -4); g.closePath(); g.fillStyle = rgba(dark); g.fill();
  if ((o.pant ?? 0) > 0 || o.drink) {
    const tl = o.drink ? 5 + 3 * Math.sin(t * 18) : 3 + 5 * (o.pant ?? 0) * (0.5 + 0.5 * Math.sin(t * 14));
    g.beginPath(); g.moveTo(16, 8); g.quadraticCurveTo(20, 8 + tl, 25, 7 + tl * 0.6); g.quadraticCurveTo(24, 6, 22, 6); g.closePath(); g.fillStyle = rgba('#d9787a'); g.fill();
  }
  g.restore();
  g.restore();
}

// ---------- props ----------
function khuff(gc, x, y, a = 0, s = 1) {   // a leather sock / soft shoe
  gc.save(); gc.translate(x, y); gc.rotate(a); gc.scale(s, s);
  gc.beginPath(); gc.moveTo(-5, -14); gc.lineTo(5, -14); gc.lineTo(6, 4); gc.quadraticCurveTo(18, 6, 17, 12); gc.lineTo(-6, 12); gc.closePath();
  gc.fillStyle = '#6a4325'; gc.fill(); gc.fillStyle = '#8a5a33'; gc.fillRect(-5, -14, 10, 3); gc.restore();
}
function pour(t, x1, y1, x2, y2, o = {}) {  // falling water: drops along an arc with glints
  const n = o.n ?? 18;
  g.save(); g.globalCompositeOperation = 'lighter';
  for (let i = 0; i < n; i++) {
    const k = ((t * (o.speed ?? 1.6) + i / n) % 1), x = mix(x1, x2, k) + Math.sin(i * 3.7) * 1.5, y = mix(y1, y2, k * k);
    ell(x, y, 1.3, 2.0, rgba('#cfe9ff', 0.55)); if (i % 4 === 0) glow(x, y, 5, '#bfe3ff', 0.25);
  }
  g.restore();
}
function splash(t, x, y, o = {}) {
  g.save();
  for (let i = 0; i < 3; i++) { const k = ((t * 1.2 + i / 3) % 1); g.strokeStyle = rgba(o.color || '#bfe3ff', 0.5 * (1 - k)); g.lineWidth = 1; g.beginPath(); g.ellipse(x, y, 4 + k * (o.r ?? 26), (4 + k * (o.r ?? 26)) * 0.3, 0, 0, TAU); g.stroke(); }
  g.restore();
}

// ---------- text ----------
function wrap(text, font, maxW) {
  g.font = font; const words = text.split(' '); const lines = []; let cur = '';
  for (const w of words) { const tst = cur ? cur + ' ' + w : w; if (g.measureText(tst).width > maxW && cur) { lines.push(cur); cur = w; } else cur = tst; }
  if (cur) lines.push(cur); return lines;
}
function caption(text, a, o = {}) {
  if (a <= 0.01 || !text) return;
  screen(() => {
    const font = `${o.size ?? 26}px Cairo`, lines = wrap(text, font, o.maxW ?? 430), y0 = (o.y ?? 768) - (lines.length - 1) * 19;
    g.direction = 'rtl'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = font;
    lines.forEach((l, i) => {
      const y = y0 + i * 38;
      g.globalAlpha = a * 0.5; g.fillStyle = '#000'; g.filter = 'blur(6px)'; g.fillText(l, 270, y + 2); g.filter = 'none';
      g.globalAlpha = a; g.fillStyle = o.color || '#fbf7ef'; g.fillText(l, 270, y);
    });
  });
}
function quote(lines, a, o = {}) {
  if (a <= 0.01) return;
  screen(() => {
    const size = o.size ?? 40, lh = size * 1.62, y0 = o.y ?? 178;
    g.direction = 'rtl'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `bold ${size}px AmiriB`;
    const blur = (1 - a) * 10;
    lines.forEach((l, i) => {
      const y = y0 + i * lh - (1 - a) * 8;
      g.globalAlpha = a * 0.55; g.fillStyle = '#000'; g.filter = `blur(${8 + blur}px)`; g.fillText(l, 270, y + 3);
      g.globalAlpha = a; g.filter = blur > 0.3 ? `blur(${blur}px)` : 'none'; g.fillStyle = o.color || '#fffaf0'; g.fillText(l, 270, y); g.filter = 'none';
    });
  });
}
function star8(x, y, r, col, a = 1, lw = 1.6) {   // the Maven mark: two squares, one turned 45 degrees
  g.save(); g.translate(x, y); g.strokeStyle = rgba(col, a); g.lineWidth = lw; g.lineJoin = 'miter';
  for (const rot of [0, PI / 4]) { g.save(); g.rotate(rot); g.strokeRect(-r * 0.7071, -r * 0.7071, r * 1.4142, r * 1.4142); g.restore(); }
  g.beginPath(); g.arc(0, 0, r * 0.3, 0, TAU); g.stroke(); g.restore();
}
function titleCard(c, t) {
  const k = lin(t, c.t0, c.t0 + 0.9);
  if (k <= 0) return;
  screen(() => {
    g.fillStyle = rgba(c.dim || '#0c1224', 0.5 * eio(k)); g.fillRect(0, 0, W, H);
    const a1 = eio(lin(t, c.t0 + 0.1, c.t0 + 0.9)), a2 = eio(lin(t, c.t0 + 0.5, c.t0 + 1.3)), a3 = eio(lin(t, c.t0 + 0.8, c.t0 + 1.6));
    const y = c.y ?? 210;
    g.direction = 'rtl'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.globalAlpha = a1; g.font = `${c.size ?? 46}px CairoBlack`; g.fillStyle = c.color || '#e9e4dc';
    g.filter = `blur(${(1 - a1) * 8}px)`; g.fillText(c.title, 270, y + (1 - a1) * 10); g.filter = 'none';
    if (c.sub) { g.globalAlpha = a2 * 0.85; g.font = '18px Cairo'; g.fillStyle = '#e6c98e'; g.fillText(c.sub, 270, y + 50); }
    const my = y + 128;
    // Saber Group copy: no mark by default. Set card.wordmark / card.handle only when the client asks for a brand line.
    if (c.wordmark) { g.globalAlpha = a3; g.font = 'bold 22px CairoBlack'; g.fillStyle = '#f3e6c4'; g.fillText(c.wordmark, 270, my + 20); }
    if (c.handle) { g.globalAlpha = a3; g.direction = 'ltr'; g.font = '15px Cairo'; g.fillStyle = 'rgba(240,232,214,0.8)'; g.fillText(c.handle, 270, my + 50); }
  });
}

// ---------- finish: vignette, grain, fades ----------
const grain = [0, 1, 2].map((i) => { const c = document.createElement('canvas'); c.width = c.height = 256; const q = c.getContext('2d'); const d = q.createImageData(256, 256); const r = rng(40 + i);
  for (let p = 0; p < d.data.length; p += 4) { const v = r() * 255; d.data[p] = d.data[p + 1] = d.data[p + 2] = v; d.data[p + 3] = 255; } q.putImageData(d, 0, 0); return c; });
function finish(t) {
  screen(() => {
    const vg = S.grade?.vignette ?? 0.55;
    const gr = g.createRadialGradient(270, 470, 200, 270, 480, 640); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, `rgba(4,6,14,${vg})`);
    g.fillStyle = gr; g.fillRect(0, 0, W, H);
    const ga = S.grade?.grain ?? 0.06; if (ga > 0) {
      g.save(); g.globalAlpha = ga; g.globalCompositeOperation = 'overlay'; const f = Math.floor(t * FPS);
      g.fillStyle = g.createPattern(grain[f % 3], 'repeat'); g.translate((f * 37) % 256, (f * 61) % 256); g.fillRect(-256, -256, W + 512, H + 512); g.restore();
    }
    const fin = S.fadeIn ?? 0.35, fo = S.fadeOut ?? 0.4;
    const a = Math.max(1 - lin(t, 0, fin), lin(t, DUR - fo, DUR));
    if (a > 0) { g.fillStyle = `rgba(0,0,0,${a})`; g.fillRect(0, 0, W, H); }
  });
}

// ---------- the helper object handed to story code ----------
const L = {
  W, H, PI, TAU, get ctx() { return g; }, marks, at, dur: DUR, voice: V,
  clamp, lin, eio, eo, ei, mix, rng, rgba, mixc, shade, hx,
  layer, screen, ell, glow, vgrad, hgrad, capsule, shadow, bigRect,
  stars, dust, rain, ripples, smoke, heat, rays, cone,
  dune, palm, rock, shrub, house, minaret, lamp, arches, well,
  person, dog, khuff, pour, splash, caption, quote, star8,
  // toScreen(gc, x, y): where a point in the current drawing transform lands on the 540 x 960 stage
  toScreen(gc, x, y) { const p = gc.getTransform().transformPoint({ x, y }); return [p.x / DPR, p.y / DPR]; },
  // walk(x0, x1, t0, t1, t): position and leg phase between two times
  walk(x0, x1, t0, t1, t, stride = 34) { const k = clamp((t - t0) / (t1 - t0)); const x = mix(x0, x1, k); return { x, phase: k > 0 && k < 1 ? Math.abs(x - x0) / stride * PI : null, k }; },
  // tween(t, [[t0, v0], [t1, v1], ...]) eased between keys; times may be marks
  tween(t, keys, ease = eio) { const ks = keys.map(([a, v]) => [at(a), v]); if (t <= ks[0][0]) return ks[0][1]; for (let i = 1; i < ks.length; i++) if (t <= ks[i][0]) { const k = ease((t - ks[i - 1][0]) / (ks[i][0] - ks[i - 1][0] || 1)); const a = ks[i - 1][1], b = ks[i][1]; return Array.isArray(a) ? a.map((v, j) => mix(v, b[j], k)) : mix(a, b, k); } return ks[ks.length - 1][1]; },
};
L.set = {
  // desert(t, {dusk 0 golden .. 1 night, sunX, sunY, horizon})
  desert(t, o = {}) {
    const d = o.dusk ?? 0, hz = o.horizon ?? 560, sx = o.sunX ?? 380, sy = (o.sunY ?? 520) + d * 120;
    layer(0, () => {
      bigRect(vgrad(-200, hz + 40, [[0, mixc('#2a2f5c', '#0b1126', d)], [0.55, mixc('#6d4c78', '#1c2446', d)], [0.85, mixc('#e48a58', '#4a3a5c', d)], [1, mixc('#f6c07a', '#7a5a62', d)]]));
      stars(t, 3, 110, hz - 120, 0.15 + 0.85 * d);
      if (d < 0.95) { glow(sx, sy, 260, '#ffb066', 0.9 * (1 - d)); ell(sx, sy, 26, 26, rgba(mixc('#fff1cf', '#ffb37a', d), 1 - d)); }
      if (o.moon) { ell(o.moon[0], o.moon[1], 16, 16, rgba('#f3ead4', d)); glow(o.moon[0], o.moon[1], 110, '#cfd8ff', 0.35 * d); }
    });
    layer(0.25, () => { dune(hz, 26, 4, mixc('#a0607a', '#2d2f52', d), mixc('#5d3b5c', '#1a1d36', d)); for (const [x, h] of o.palms || [[90, 70], [118, 54], [470, 62]]) palm(x, hz + 4, h, { color: rgba(mixc('#3c2a44', '#151a30', d)), t }); });
    layer(0.5, () => { dune(hz + 70, 40, 9, mixc('#c97a56', '#3b3654', d), mixc('#7a4a44', '#211f38', d), { rim: mixc('#ffc58a', '#6a6a9a', d), rimA: 0.3 }); if (d < 0.7) heat(t, hz + 20, hz + 80, 0.1 * (1 - d)); });
    layer(1, () => {
      dune(hz + 170, 22, 21, mixc('#d79a62', '#4c4258', d), mixc('#8c5a3e', '#26223a', d), { depth: 400 });
      // wind ripples in the sand, a warm sheen toward the sun and a cool shade at the bottom
      const r = rng(31); g.save(); g.lineWidth = 1;
      for (let i = 0; i < 26; i++) {
        const y = hz + 200 + r() * 420, x0 = r() * W * 1.4 - W * 0.2, len = 60 + r() * 140;
        g.strokeStyle = rgba(mixc('#ffd29c', '#8a86b4', d), 0.18 + r() * 0.12); g.beginPath();
        for (let x = 0; x <= len; x += 6) g.lineTo(x0 + x, y + Math.sin(x * 0.06 + i) * 2.2 + x * 0.02);
        g.stroke();
      }
      g.restore();
      g.fillStyle = vgrad(hz + 300, hz + 520, [[0, '#1a1430', 0], [1, mixc('#3a2238', '#0d0f22', d), 0.45]]); g.fillRect(-W, hz + 300, W * 3, 900);
    });
  },
  // street(t, {rain}) a cool night lane of mud-brick houses with one lit door
  street(t, o = {}) {
    layer(0, () => { bigRect(vgrad(-200, 700, [[0, '#121a33'], [1, '#33406a']])); stars(t, 7, 50, 300, 0.5); });
    layer(0.4, () => { minaret(o.minaretX ?? 420, 560, 260, '#6d7ca3'); house(150, 560, 260, 170, { color: '#46527a', t, lit: 0 }); });
    layer(1, () => {
      g.fillStyle = vgrad(600, 960, [[0, '#3c4870'], [1, '#1b2340']]); g.fillRect(-W, 640, W * 3, 800);
      house(270, 650, 420, 260, { color: '#56648f', t, door: { x: o.doorX ?? 0 }, window: { x: 110 } });
    });
    if (o.rain !== false) { layer(1, () => ripples(t, { area: [-40, 660, 580, 960] })); screen(() => rain(t, { a: 0.3 })); }
  },
  // room(t, {}) a warm lamplit interior with an arcade and a rug
  room(t, o = {}) {
    layer(0.6, () => { bigRect('#2e2333'); arches(720, { color: o.color || '#5b4459' }); for (const x of o.lamps || [270]) lamp(x, 420, t, { r: 220 }); });
    layer(1, () => { g.fillStyle = vgrad(700, 960, [[0, '#5a4048'], [1, '#2a1d26']]); g.fillRect(-W, 700, W * 3, 600);
      g.fillStyle = rgba('#8a3b36', 0.55); g.beginPath(); g.moveTo(120, 760); g.lineTo(420, 760); g.lineTo(470, 880); g.lineTo(70, 880); g.fill(); });
    layer(1, () => dust(t, { n: 30, area: [100, 300, 440, 700], a: 0.4 }));
  },
};

// ---------- frame ----------
const off = document.createElement('canvas'); off.width = W * DPR; off.height = H * DPR; const offg = off.getContext('2d');
function drawShot(s, t, ctx) {
  g = ctx; g.setTransform(DPR, 0, 0, DPR, 0, 0); g.clearRect(0, 0, W, H);
  const lt = t - s.t0; cam = camAt(s, lt); setCam(1);
  s.draw && s.draw(L, { t, lt, k: clamp(lt / (s.t1 - s.t0)), dur: s.t1 - s.t0, i: s.i });
  g.setTransform(DPR, 0, 0, DPR, 0, 0);
}
function frame(t) {
  t = clamp(t, 0, DUR - 1e-4);
  let i = shots.findIndex((s) => t >= s.t0 && t < s.t1); if (i < 0) i = shots.length - 1;
  const s = shots[i];
  main.setTransform(1, 0, 0, 1, 0, 0); main.fillStyle = '#000'; main.fillRect(0, 0, cv.width, cv.height);
  if (s) drawShot(s, t, main);
  // incoming transition: 'fade' cross-fades from the previous shot, 'dip' goes through black
  const tr = s && i > 0 ? (s.cut || 'cut') : 'cut', td = s?.fade ?? 0.45;
  if (tr !== 'cut' && t < s.t0 + td) {
    const k = eio((t - s.t0) / td);
    if (tr === 'fade') { drawShot(shots[i - 1], t, offg); main.setTransform(1, 0, 0, 1, 0, 0); main.globalAlpha = 1 - k; main.drawImage(off, 0, 0); main.globalAlpha = 1; }
    else { main.setTransform(1, 0, 0, 1, 0, 0); main.fillStyle = `rgba(0,0,0,${1 - Math.abs(k * 2 - 1)})`; main.fillRect(0, 0, cv.width, cv.height); }
  }
  g = main;
  if (S.overlay) { cam = { x: 270, y: 480, z: 1 }; g.setTransform(DPR, 0, 0, DPR, 0, 0); S.overlay(L, t); }
  for (const q of quotes) { const a = Math.min(eo(lin(t, q.t0, q.t0 + 0.6)), 1 - eio(lin(t, q.t1 - 0.45, q.t1))); quote(q.lines, a, q); }
  const hideCaps = card && t > card.t0;
  if (!hideCaps) for (const c of caps) { const a = Math.min(lin(t, c.t0 - 0.05, c.t0 + 0.12), 1 - lin(t, c.t1 - 0.05, c.t1 + 0.1)); caption(c.text, a, S.captionStyle); }
  if (card) titleCard(card, t);
  finish(t);
}

window.__dur = DUR;
window.__fps = FPS;
window.__timeline = () => Object.fromEntries(Object.entries(marks).map(([k, v]) => [k, +(+v).toFixed(3)]));
window.__ready = async () => {
  await Promise.all(['26px Cairo', '46px CairoBlack', 'bold 40px AmiriB', '20px Amiri'].map((f) => document.fonts.load(f, 'ابت')));
  await document.fonts.ready; frame(0);
};
window.__frame = (t) => frame(t);
window.MAVEN2D = L;

const q = new URLSearchParams(location.search);
if (q.has('play') || q.has('t')) window.__ready().then(() => {
  if (q.has('t')) return frame(+q.get('t'));
  const t0 = performance.now(); const loop = () => { frame(((performance.now() - t0) / 1000) % DUR); requestAnimationFrame(loop); }; loop();
});
})();
