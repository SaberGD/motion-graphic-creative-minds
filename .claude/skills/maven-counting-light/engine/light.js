// Maven Counting Light engine, by Maven (@maven.iqq).
// The "counting light" data-reel look: navy night, fog, rays and dust, plus a dot grid whose light flies into
// gold and blue odometer counters, lens rings, blur-to-sharp bilingual headings and an Uthmani verse as proof.
// A story (web/story.js) sets window.STORY. Every frame is a pure function of t in seconds: window.__frame(t).
// Stage: 540 x 960 CSS px, rendered at device pixel ratio 2 (1080 x 1920).
(() => {
'use strict';
const W = 540, H = 960, DPR = window.devicePixelRatio || 2;
const cv = document.getElementById('c');
cv.width = W * DPR; cv.height = H * DPR;
const ctx = cv.getContext('2d');

const COLORS = { ink: '#ece6d6', gold: '#d8b66a', goldHi: '#ffe2a0', blue: '#9db3e6', grey: '#8a94a8' };
// rgb triples for glows, keyed by the counter colour name
const RGB = {
  gold: { lit: '230,190,110', spark: '255,225,160', head: '255,230,170', hot: '255,220,150', line: '216,182,106' },
  blue: { lit: '165,190,240', spark: '200,215,255', head: '215,228,255', hot: '180,205,255', line: '157,179,230' },
};
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lin = (t, a, b) => clamp((t - a) / (b - a));
const eo = (x) => 1 - Math.pow(1 - x, 3);
const eio = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const ei = (x) => x * x * x;
function rng(seed) { return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const bez = (p0, p1, p2, s) => [(1 - s) * (1 - s) * p0[0] + 2 * (1 - s) * s * p1[0] + s * s * p2[0], (1 - s) * (1 - s) * p0[1] + 2 * (1 - s) * s * p1[1] + s * s * p2[1]];
const col = (c) => COLORS[c] || c;

// ---------- primitives ----------
function text(s, x, y, o) {
  const { font, color = COLORS.ink, alpha = 1, blur = 0, align = 'center', rtl = false, ls = 0, glow = 0 } = o;
  if (!s || alpha <= 0.002) return;
  ctx.save();
  ctx.globalAlpha = clamp(alpha);
  ctx.font = font; ctx.fillStyle = col(color); ctx.textAlign = align; ctx.direction = rtl ? 'rtl' : 'ltr';
  ctx.letterSpacing = ls + 'px';
  if (blur > 0.05) ctx.filter = `blur(${blur}px)`;
  if (glow) { ctx.shadowColor = col(color); ctx.shadowBlur = glow; }
  ctx.fillText(s, x, y);
  ctx.restore();
}
function measure(s, font, ls = 0) { ctx.save(); ctx.font = font; ctx.letterSpacing = ls + 'px'; const w = ctx.measureText(s).width; ctx.restore(); return w; }
function glowDot(x, y, r, c, a, halo = 4) {
  if (a <= 0.003) return;
  const g = ctx.createRadialGradient(x, y, 0, x, y, r * halo);
  g.addColorStop(0, `rgba(${c},${a})`); g.addColorStop(0.25, `rgba(${c},${a * 0.35})`); g.addColorStop(1, `rgba(${c},0)`);
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r * halo, 0, 7); ctx.fill();
  ctx.fillStyle = `rgba(255,250,235,${Math.min(1, a * 1.2)})`; ctx.beginPath(); ctx.arc(x, y, r * 0.55, 0, 7); ctx.fill();
}
function ring(x, y, r, a, w = 0.8, c = '236,230,214') {
  if (a <= 0.003 || r <= 0) return;
  ctx.strokeStyle = `rgba(${c},${a})`; ctx.lineWidth = w; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.stroke();
}
function pulseRings(x, y, t0, t, r0, r1, a0 = 0.7) {
  for (let i = 0; i < 2; i++) {
    const u = lin(t, t0 + i * 0.12, t0 + i * 0.12 + 1.3); if (u <= 0 || u >= 1) continue;
    ring(x, y, r0 + (r1 - r0) * eo(u) * (1 - i * 0.3), a0 * (1 - u), 1 - i * 0.3);
  }
}
function flare(x, y, s, a) {
  if (a <= 0.003) return;
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  glowDot(x, y, s, '255,236,190', a, 5);
  ctx.strokeStyle = `rgba(255,240,205,${a * 0.6})`; ctx.lineWidth = 0.8;
  for (let i = 0; i < 4; i++) { const an = i * Math.PI / 4, L = s * (i % 2 ? 6 : 11); ctx.beginPath(); ctx.moveTo(x - Math.cos(an) * L, y - Math.sin(an) * L); ctx.lineTo(x + Math.cos(an) * L, y + Math.sin(an) * L); ctx.stroke(); }
  ctx.restore();
}
// odometer number; v may be fractional while rolling
function odometer(v, cx, by, size, color, alpha, glow) {
  if (alpha <= 0.003) return;
  const n = Math.floor(v + 1e-6), frac = v - n;
  const digits = String(Math.max(n + (frac > 0 ? 1 : 0), 0)).length;
  ctx.save(); ctx.font = `${size}px Gara`; ctx.textAlign = 'center'; ctx.globalAlpha = alpha;
  const dw = size * 0.52, total = digits * dw, h = size * 0.95;
  ctx.beginPath(); ctx.rect(cx - total / 2 - 10, by - size * 0.85, total + 20, size * 1.05); ctx.clip();
  ctx.fillStyle = col(color); ctx.shadowColor = col(color); ctx.shadowBlur = glow;
  for (let i = 0; i < digits; i++) {
    const pow = Math.pow(10, digits - 1 - i);
    const d = Math.floor(n / pow) % 10;
    const lower = n % pow;
    const f = pow === 1 ? frac : (lower === pow - 1 ? frac : 0);
    const x = cx - total / 2 + dw * (i + 0.5);
    ctx.globalAlpha = alpha * (1 - f * 0.6); ctx.fillText(String(d), x, by - f * h);
    if (f > 0) { ctx.globalAlpha = alpha * (0.4 + f * 0.6); ctx.fillText(String((d + 1) % 10), x, by + (1 - f) * h); }
  }
  ctx.restore();
}
// an 8-point star (two squares) drawn on by u in 0..1
function star(x, y, s, u, a = 0.85, c = '216,182,106') {
  if (u <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.strokeStyle = `rgba(${c},${a * u})`; ctx.lineWidth = 0.9;
  ctx.shadowColor = `rgba(${c},0.8)`; ctx.shadowBlur = 8; const per = s * 8;
  for (const rot of [0, Math.PI / 4]) { ctx.save(); ctx.rotate(rot); ctx.setLineDash([per * u, per]); ctx.strokeRect(-s, -s, s * 2, s * 2); ctx.restore(); }
  ctx.restore();
}
// blur-to-sharp fade between t0 and t1 (in 0.7 s, out 0.35 s); t0 < 0 = visible from frame 0
function appear(t, t0, t1, inDur = 0.7, outDur = 0.35) {
  return (t0 < 0 ? 1 : eo(lin(t, t0, t0 + inDur))) * (1 - eio(lin(t, t1, t1 + outDur)));
}

// ---------- story ----------
const S = window.STORY;
if (!S) throw new Error('web/story.js must set window.STORY');
const DUR = S.dur, END = S.end ?? DUR - 1.4;
const counters = {};
for (const c of S.counters || []) counters[c.id] = c;

// grid of dots
const G = S.grid;
const dots = [];
let arrivals = {}, emits = [];
if (G) {
  const n = G.n, cols = G.cols || 12, sp = G.sp || 21, rows = Math.ceil(n / cols);
  const cx = G.cx ?? 270, gy = G.y ?? 392, rtl = G.rtl !== false;
  const gx0 = cx + (rtl ? 1 : -1) * ((cols - 1) / 2) * sp;
  const R = rng(G.seed ?? 7);
  const skip = new Set(G.skip || []);
  const scan = G.scan || null;
  for (let k = 0; k < n; k++) {
    const r = Math.floor(k / cols), c = k % cols;
    const x = gx0 + (rtl ? -1 : 1) * c * sp, y = gy + r * sp;
    const a = R() * Math.PI * 2, d = 120 + R() * 380;
    const dd = { k, r, c, x, y, sx: 270 + Math.cos(a) * d, sy: 480 + Math.sin(a) * d * 1.3, fd: 0.15 + R() * 1.1, L: null, side: (R() - 0.5) * 140, tw: R() * 6.28 };
    dd.L = scan ? scan.t + r * scan.rowDt + (c / cols) * scan.rowDt * 0.92 : null;
    dd.skip = skip.has(k);
    dots.push(dd);
  }
  for (const d of dots) {
    if (G.lit) d.L = G.lit(d);                       // story override: time a dot lights, or null
    d.to = G.target ? G.target(d) : (G.to || 'left'); // counter id its spark flies to (null = no spark)
    d.color = (d.to && counters[d.to] && counters[d.to].color) || 'gold';
  }
  G._rows = rows; G._sp = sp; G._gy = gy; G._cx = cx; G._cols = cols;
  const travel = G.travel ?? 0.65;
  for (const d of dots) if (!d.skip && d.L != null && d.to) emits.push({ d, t0: d.L, big: false, to: d.to });
  for (const e of G.extra || []) emits.push({ d: dots[e.k], t0: e.t, big: true, to: e.to || dots[e.k].to });
  for (const e of emits) (arrivals[e.to] ||= []).push(e.t0 + travel);
  for (const k in arrivals) arrivals[k].sort((a, b) => a - b);
}

// pre-rendered layers
function off(w, h) { const c = document.createElement('canvas'); c.width = w * DPR; c.height = h * DPR; const g = c.getContext('2d'); g.scale(DPR, DPR); return [c, g]; }
let FOG, PANEL, GRAIN = [];
function build() {
  const rf = rng(3);
  let g; [FOG, g] = off(W * 1.5, H * 1.3);
  for (let i = 0; i < 70; i++) {
    const x = rf() * W * 1.5, y = rf() * H * 1.3, rad = 60 + rf() * 220;
    const c = rf() < 0.7 ? '58,92,150' : '120,140,190';
    const gr = g.createRadialGradient(x, y, 0, x, y, rad);
    gr.addColorStop(0, `rgba(${c},${0.05 + rf() * 0.09})`); gr.addColorStop(1, `rgba(${c},0)`);
    g.fillStyle = gr; g.fillRect(x - rad, y - rad, rad * 2, rad * 2);
  }
  let p; [PANEL, p] = off(300, 260);
  for (let y = 4; y < 260; y += 5) for (let x = 4; x < 300; x += 5) { p.fillStyle = `rgba(150,175,220,${0.05 + rf() * 0.05})`; p.fillRect(x, y, 1.1, 1.1); }
  for (let n = 0; n < 4; n++) {
    const c = document.createElement('canvas'); c.width = 256; c.height = 256; const q = c.getContext('2d');
    const im = q.createImageData(256, 256);
    for (let i = 0; i < im.data.length; i += 4) { const v = rf() * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }
    q.putImageData(im, 0, 0); GRAIN.push(c);
  }
}

// ---------- layers ----------
function ground(t) {
  const bg = ctx.createLinearGradient(0, 0, 0, H);
  bg.addColorStop(0, '#0e1a2e'); bg.addColorStop(0.45, '#0c1729'); bg.addColorStop(1, '#080f1c');
  ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
  ctx.globalAlpha = 0.9;
  ctx.drawImage(FOG, -W * 0.25 + Math.sin(t * 0.11) * 30 - t * 2, -H * 0.15 + Math.cos(t * 0.08) * 20, W * 1.5, H * 1.3);
  ctx.globalAlpha = 1;
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 3; i++) {
    const sw = Math.sin(t * 0.25 + i * 1.7) * 0.05, ang = -0.28 + i * 0.28 + sw, len = 820;
    const x0 = 270 + (i - 1.5) * 40;
    const g = ctx.createLinearGradient(x0, -40, x0 + Math.sin(ang) * len, Math.cos(ang) * len);
    g.addColorStop(0, 'rgba(150,175,230,0.045)'); g.addColorStop(0.6, 'rgba(150,175,230,0.012)'); g.addColorStop(1, 'rgba(150,175,230,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x0 - 6, -40); ctx.lineTo(x0 + 6, -40);
    ctx.lineTo(x0 + Math.sin(ang) * len + 110, Math.cos(ang) * len); ctx.lineTo(x0 + Math.sin(ang) * len - 110, Math.cos(ang) * len); ctx.fill();
  }
  ctx.restore();
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const rd = rng(11);
  for (let i = 0; i < 70; i++) {
    const x = (rd() * W + Math.sin(t * 0.3 + i) * 12 + t * (rd() - 0.5) * 6 + W) % W;
    const y = (rd() * H - t * (4 + rd() * 8) + H * 4) % H;
    const a = (0.08 + rd() * 0.25) * (0.5 + 0.5 * Math.sin(t * (0.6 + rd()) + i));
    ctx.fillStyle = `rgba(200,215,245,${a})`; ctx.beginPath(); ctx.arc(x, y, 0.5 + rd() * 0.9, 0, 7); ctx.fill();
  }
  ctx.restore();
}

function headings(t) {
  const hs = S.heads || [];
  for (let i = 0; i < hs.length; i++) {
    const hd = hs[i], next = hs[i + 1];
    const tin = hd.t, tout = hd.out ?? (next ? next.t - 0.35 : 99);
    const enA = (tin < 0 ? 1 : eo(lin(t, tin, tin + 0.7))) * (1 - eio(lin(t, tout, tout + 0.35)));
    const arA = (tin < 0 ? 1 : eo(lin(t, tin + 0.25, tin + 0.95))) * (1 - eio(lin(t, tout, tout + 0.35)));
    if (enA > 0) text(hd.en, 270, 150, { font: `${hd.size || 25}px Gara`, alpha: enA, blur: (1 - enA) * 7, ls: 0.2 });
    if (arA > 0) text(hd.ar, 270, 184, { font: `${hd.arSize || 19}px Amiri`, alpha: arA * 0.82, blur: (1 - arA) * 7, rtl: true });
  }
  if (S.divider !== false) {
    const a = 0.35 * eo(lin(t, 0.2, 1.2)); ctx.strokeStyle = `rgba(216,182,106,${a})`; ctx.lineWidth = 0.6;
    ctx.beginPath(); ctx.moveTo(232, 200); ctx.lineTo(265, 200); ctx.moveTo(275, 200); ctx.lineTo(308, 200); ctx.stroke();
    ctx.save(); ctx.translate(270, 200); ctx.rotate(Math.PI / 4); ctx.strokeRect(-2, -2, 4, 4); ctx.restore();
  }
}

function counterValue(c, t) {
  const v = c.value || {};
  if (v.roll) { const [t0, t1, to] = v.roll; return to * eio(lin(t, t0, t1)); }
  let n = v.start || 0; for (const a of arrivals[c.id] || []) n += eo(lin(t, a - 0.05, a + 0.1));
  return n;
}
function drawCounters(t) {
  for (const c of S.counters || []) {
    const a = eo(lin(t, c.show, c.show + 0.8)), color = c.color || 'gold', rgb = RGB[color] || RGB.gold;
    const lb = c.label || {}, ly = c.y - 90;
    text(lb.ar, c.x, ly, { font: '25px AmiriQ', color, alpha: a, rtl: true, blur: (1 - a) * 5 });
    text(lb.caps, c.x, ly + 26, { font: '9.5px Gara', color, alpha: a * 0.8, ls: 2.6 });
    text(lb.gloss, c.x, ly + 40, { font: '12px GaraIt', alpha: a * 0.7 });
    const v = counterValue(c, t), arr = arrivals[c.id] || [];
    let zeroA = 0;
    if (!(c.value && c.value.roll) && arr.length && c.zero !== false) {
      zeroA = a * (1 - lin(t, arr[0] - 0.1, arr[0] + 0.05));   // empty "O" before the first spark lands
      ring(c.x, c.y - 18, 15, 0.55 * zeroA, 1.2, rgb.line);
    }
    odometer(v, c.x, c.y, c.size || 58, color, a * (1 - zeroA), c.value && c.value.roll ? 10 : 12);
    let hot = 0; for (const x of arr) { const d = t - x; if (d > -0.02 && d < 0.25) hot += 1 - d / 0.25; }
    if (hot > 0) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; glowDot(c.x, c.y - 20, 10, rgb.hot, Math.min(0.35, hot * 0.08), 5); ctx.restore(); }
    for (const f of c.flares || []) {
      flare(c.x, c.y - 22, 3.5, Math.exp(-Math.max(0, t - f) * 3) * (t >= f) * 0.9);
      pulseRings(c.x, c.y - 22, f, t, 20, 95, 0.55);
    }
  }
}

function sign(t) {
  const s = S.sign; if (!s) return;
  const base = eo(lin(t, s.show, s.show + 0.8));
  const eqU = s.equal != null ? eio(lin(t, s.equal, s.equal + 0.5)) : 0;
  const nq = s.notEqual != null ? lin(t, s.notEqual, s.notEqual + 0.6) : 0;
  const a = s.notEqual != null ? base * (0.35 + 0.65 * eo(nq)) : base;
  text('=', s.x, s.y + 8, { font: '40px Gara', alpha: Math.min(1, a) * (0.55 + 0.45 * eqU), color: eqU > 0.5 ? COLORS.ink : COLORS.grey, glow: eqU * 12 });
  if (s.notEqual != null) {
    const sa = Math.min(1, a) * (1 - eqU) * nq * (s.clear != null ? 1 - lin(t, s.clear, s.clear + 0.6) : 1);
    ctx.strokeStyle = `rgba(160,170,190,${sa})`; ctx.lineWidth = 1.4; ctx.beginPath(); ctx.moveTo(s.x + 7, s.y - 14); ctx.lineTo(s.x - 7, s.y + 14); ctx.stroke();
  }
}

function grid(t, endFade) {
  if (!G) return;
  const f0 = G.form ?? 0;
  const formU = (d) => eio(lin(t, f0 + d.fd * 0.8, f0 + d.fd * 0.8 + 1.0));
  const sp = G._sp, gy = G._gy;
  if (G.panel !== false) {
    ctx.save(); ctx.globalAlpha = 0.9 * eo(lin(t, f0 + 0.6, f0 + 1.8)) * endFade;
    ctx.drawImage(PANEL, G._cx - 150, gy - 18, 300, 250); ctx.restore();
  }
  const sc = G.scan;
  if (sc) {
    const last = sc.t + G._rows * sc.rowDt;
    const scanY = gy - sp * 0.5 + (t - sc.t) / sc.rowDt * sp;
    const scanA = lin(t, sc.t - 0.3, sc.t) * (1 - lin(t, last, last + 0.5));
    if (scanA > 0) {
      ctx.save(); ctx.globalCompositeOperation = 'lighter';
      const y = Math.min(scanY, gy + G._rows * sp);
      const wash = ctx.createLinearGradient(0, y - 40, 0, y);
      wash.addColorStop(0, 'rgba(160,190,240,0)'); wash.addColorStop(1, `rgba(160,190,240,${0.10 * scanA})`);
      ctx.fillStyle = wash; ctx.fillRect(120, y - 40, 300, 40);
      const bar = ctx.createLinearGradient(110, 0, 430, 0);
      bar.addColorStop(0, 'rgba(200,220,255,0)'); bar.addColorStop(0.5, `rgba(225,235,255,${0.85 * scanA})`); bar.addColorStop(1, 'rgba(200,220,255,0)');
      ctx.fillStyle = bar; ctx.shadowColor = 'rgba(170,200,255,0.9)'; ctx.shadowBlur = 14; ctx.fillRect(110, y - 0.8, 320, 1.6);
      ctx.restore();
    }
  }
  const shT = G.shimmer;
  const shimmer = (d) => { const w = t - shT - 0.15 - (d.c * 0.035 + d.r * 0.05); return Math.exp(-(w * w) / 0.012); };
  const pulses = G.pulses || [];
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (const d of dots) {
    const u = formU(d);
    const x = d.sx + (d.x - d.sx) * u, y = d.sy + (d.y - d.sy) * u;
    const lit = !d.skip && d.L != null && t >= d.L;
    const flash = lit ? Math.exp(-(t - d.L) * 6) : 0;
    const tw = 0.85 + 0.15 * Math.sin(t * 2.2 + d.tw);
    const sh = shT != null && t > shT ? shimmer(d) : 0;
    if (d.skip) {
      // the light tries to reach it, it flickers and stays dark
      const fl = d.L != null && t >= d.L ? Math.exp(-(t - d.L) * 9) * (0.5 + 0.5 * Math.sin((t - d.L) * 60)) : 0;
      const a = (0.22 + 0.3 * u) * tw * (d.L != null && t > d.L ? 0.6 : 1) + fl * 0.5;
      glowDot(x, y, 2.2, '160,175,205', a * endFade, 2.2);
      continue;
    }
    if (!lit) { glowDot(x, y, 2.2, '170,190,230', (0.12 + 0.38 * u) * tw * endFade, 2.4); continue; }
    let a = 0.55 + 0.2 * tw + flash * 0.6 + sh * 0.6;
    for (const p of pulses) if (p.k === d.k && t >= p.t) a += Math.exp(-(t - p.t) * 4) * 0.8;
    glowDot(x, y, 2.5 + flash * 2.5 + sh * 1.5, (RGB[d.color] || RGB.gold).lit, Math.min(1, a) * endFade, 3.2);
  }
  ctx.restore();
  // sparks
  const travel = G.travel ?? 0.65;
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
  for (const { d, t0, big, to } of emits) {
    const u = (t - t0) / travel; if (u < 0 || u > 1.15) continue;
    const c = counters[to]; if (!c) continue;
    const rgb = RGB[c.color] || RGB.gold;
    const p0 = [d.x, d.y], p2 = [c.x, c.y - 22], p1 = [d.x + d.side * (big ? 1.8 : 1), (d.y + p2[1]) / 2 - 40];
    const head = ei(clamp(u)) * 0.85 + clamp(u) * 0.15, tail = Math.max(0, head - (big ? 0.35 : 0.22));
    const N = 12;
    for (let i = 0; i < N; i++) {
      const s0 = tail + (head - tail) * i / N, s1 = tail + (head - tail) * (i + 1) / N;
      const a = (i + 1) / N * (u > 1 ? 1 - (u - 1) / 0.15 : 1);
      const [x0, y0] = bez(p0, p1, p2, s0), [x1, y1] = bez(p0, p1, p2, s1);
      ctx.strokeStyle = `rgba(${rgb.spark},${a * (big ? 0.9 : 0.55)})`; ctx.lineWidth = (big ? 2.2 : 1.1) * (0.4 + 0.6 * (i + 1) / N);
      ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
    }
    if (u <= 1) { const [hx, hy] = bez(p0, p1, p2, head); glowDot(hx, hy, big ? 2.6 : 1.4, rgb.head, big ? 1 : 0.8, 4); }
  }
  ctx.restore();
}

// a ring around one dot, with a three-line label under the grid
function focus(t) {
  for (const f of S.focus || []) {
    const d = dots[f.k]; if (!d) continue;
    const c = f.color === 'gold' ? '216,182,106' : f.color === 'blue' ? '157,179,230' : '236,230,214';
    const until = f.until ?? END;
    const rA = eo(lin(t, f.t, f.t + 0.5)) * (1 - lin(t, until, until + 0.5));
    pulseRings(d.x, d.y, f.t, t, 6, 40);
    ring(d.x, d.y, 10, 0.75 * rA, 0.9, c);
    if (f.echo != null) {
      pulseRings(d.x, d.y, f.echo, t, 6, 30, 0.5);
      ring(d.x, d.y, 13.5, 0.45 * rA * lin(t, f.echo, f.echo + 0.4), 0.7, c);
    }
    const lb = f.label; if (!lb) continue;
    const l0 = lb.t ?? f.t, l1 = lb.until ?? until;
    const la = eo(lin(t, l0, l0 + 0.6)) * (1 - eio(lin(t, l1, l1 + 0.4)));
    const y = lb.y ?? 640;
    text(lb.ar, 270, y, { font: '21px Amiri', alpha: la, rtl: true, blur: (1 - la) * 5 });
    text(lb.caps, 270, y + 20, { font: '10px Gara', color: 'gold', alpha: la * 0.9, ls: 2.4 });
    text(lb.gloss, 270, y + 37, { font: '13px GaraIt', alpha: la * 0.7 });
  }
}

// the verse: Uthmani lines (one may be highlighted), italic translation, small-caps reference
function verse(t, endFade) {
  const v = S.verse; if (!v) return;
  const vA = (k) => eo(lin(t, v.t + k, v.t + k + 0.8)) * endFade;
  let y = v.y ?? 650, k = 0;
  for (const ln of v.lines) {
    const a = vA(k);
    if (ln.hl) text(ln.ar, 270, y, { font: `${ln.size || 27}px AmiriQ`, color: ln.color || 'goldHi', alpha: a, blur: (1 - a) * 6, rtl: true, glow: 10 * a });
    else text(ln.ar, 270, y, { font: `${ln.size || 26}px AmiriQ`, color: ln.color || 'ink', alpha: a, blur: (1 - a) * 6, rtl: true });
    y += 44; k += 0.35;
  }
  y -= 6; k = 0.8;
  for (const tr of v.tr || []) {
    text(tr.en, 270, y, { font: '14px GaraIt', color: tr.hl ? 'gold' : 'ink', alpha: vA(k) * (tr.hl ? 1 : 0.9) });
    y += 18; k += 0.15;
  }
  y += 6; k += 0.1;
  if (v.ref) {
    const a = vA(k);
    text(v.ref, 270, y, { font: '9.5px Gara', color: 'gold', alpha: a * 0.85, ls: 2.4 });
    const hw = measure(v.ref, '9.5px Gara', 2.4) / 2;
    ctx.strokeStyle = `rgba(216,182,106,${a * 0.4})`; ctx.lineWidth = 0.6; ctx.beginPath();
    ctx.moveTo(270 - hw - 26, y - 3); ctx.lineTo(270 - hw - 10, y - 3); ctx.moveTo(270 + hw + 10, y - 3); ctx.lineTo(270 + hw + 26, y - 3); ctx.stroke();
  }
}

function equality(t) {
  const e = S.equality, s = S.sign; if (!e || t <= e.t) return;
  const c = [e.x ?? (s ? s.x : 270), e.y ?? (s ? s.y - 10 : 296)];
  pulseRings(c[0], c[1], e.t, t, 30, 250, 0.5);
  flare(c[0], c[1], 3, Math.exp(-Math.max(0, t - e.t - 0.1) * 2.5) * 0.8);
  const la = eo(lin(t, e.t + 0.1, e.t + 0.9)) * (1 - lin(t, e.t + 1.6, e.t + 3));
  if (la > 0) {
    ring(c[0], c[1], 150, 0.18 * la, 0.7); ctx.strokeStyle = `rgba(236,230,214,${0.22 * la})`; ctx.lineWidth = 0.6;
    for (let i = 0; i < 72; i++) { const an = i / 72 * Math.PI * 2 + t * 0.05, l = i % 6 ? 4 : 9; ctx.beginPath(); ctx.moveTo(c[0] + Math.cos(an) * 150, c[1] + Math.sin(an) * 150); ctx.lineTo(c[0] + Math.cos(an) * (150 - l), c[1] + Math.sin(an) * (150 - l)); ctx.stroke(); }
  }
}

function mark(t) {
  const m = S.mark, s = S.sign; if (!m) return;
  star(m.x ?? (s ? s.x : 270), m.y ?? (s ? s.y - 9 : 297), m.size || 23, eio(lin(t, m.t, m.t + 1.0)));
}

// Optional end card: name + wordmark + handle, centred in the empty lower field
function brand(t) {
  const b = S.brand; if (!b || !b.endcard) return;
  const t0 = b.t ?? END + 0.4, y = b.y ?? 500;
  const u = eio(lin(t, t0, t0 + 1.0)), a = eo(lin(t, t0 + 0.3, t0 + 1.1));
  // Saber Group copy: the card shows only what the story sets (Saber Group or the client's brand), never a default mark.
  if (b.name) text(b.name, 270, y + 7, { font: '19px Amiri', color: 'gold', alpha: a * 0.95, rtl: true, blur: (1 - a) * 4 });
  if (b.wordmark) text(b.wordmark, 270, y + 66, { font: '13px Gara', color: 'ink', alpha: a * 0.85, ls: 7, blur: (1 - a) * 4 });
  if (b.handle) text(b.handle, 270, y + 87, { font: '12px GaraIt', alpha: a * 0.6 });
  if (b.tagline) text(b.tagline, 270, y + (b.handle ? 106 : 87), { font: '9px Gara', color: 'gold', alpha: a * 0.6, ls: 2.2 });
}

function finish(t) {
  const vg = ctx.createRadialGradient(270, 430, 180, 270, 480, 640);
  vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(2,5,12,0.75)');
  ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
  ctx.save(); ctx.globalAlpha = 0.035; ctx.globalCompositeOperation = 'overlay';
  const gt = GRAIN[Math.floor(t * 30) % GRAIN.length];
  for (let y = 0; y < H; y += 128) for (let x = 0; x < W; x += 128) ctx.drawImage(gt, x, y, 128, 128);
  ctx.restore();
  const fo = lin(t, DUR - (S.fadeOut ?? 0.35), DUR); if (fo > 0) { ctx.fillStyle = `rgba(4,8,16,${fo})`; ctx.fillRect(0, 0, W, H); }
}

// what a story's own draw(t, L) hook can use
const L = { ctx, W, H, COLORS, RGB, clamp, lin, eo, eio, ei, rng, bez, text, measure, glowDot, ring, pulseRings, flare, odometer, star, appear, dots, counters, arrivals, counterValue };

function frame(t) {
  ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
  ground(t);
  let endFade = 1 - eio(lin(t, END, END + 0.7)) * 0.85;
  if (S.brand && S.brand.endcard) { const b0 = S.brand.t ?? END + 0.4; endFade *= 1 - eio(lin(t, b0 - 0.3, b0 + 0.4)); }  // clear the field for the card
  headings(t);
  drawCounters(t);
  sign(t);
  grid(t, endFade);
  if (S.under) S.under(t, L, endFade);
  focus(t);
  verse(t, endFade);
  equality(t);
  mark(t);
  brand(t);
  if (S.draw) S.draw(t, L, endFade);
  finish(t);
}

// the timeline the sound cues refer to (cues.json "at": "h5+0.02")
function timeline() {
  const T = { ...(S.T || {}), dur: DUR, end: END };
  (S.heads || []).forEach((h, i) => { if (h.t >= 0) T['head' + (i + 1)] = h.t; });
  for (const c of S.counters || []) {
    const a = arrivals[c.id] || [];
    if (a.length) { T[c.id + '_first'] = a[0]; T[c.id + '_last'] = a[a.length - 1]; }
    if (c.value && c.value.roll) { T[c.id + '_roll'] = c.value.roll[0]; T[c.id + '_lands'] = c.value.roll[1]; }
    (c.flares || []).forEach((f, i) => (T[c.id + '_flare' + (i + 1)] = f));
  }
  (S.focus || []).forEach((f, i) => { T['focus' + (i + 1)] = f.t; if (f.echo != null) T['focus' + (i + 1) + '_echo'] = f.echo; });
  if (G && G.scan) T.scan = G.scan.t;
  if (S.verse) T.verse = S.verse.t;
  if (S.equality) T.equal = S.equality.t;
  if (S.mark) T.mark = S.mark.t;
  if (S.brand && S.brand.endcard) T.brand = S.brand.t ?? END + 0.4;
  return T;
}

window.__dur = DUR;
window.__fps = S.fps || 30;
window.__timeline = timeline;
window.__ready = async () => {
  await Promise.all(['25px Gara', '12px GaraIt', '25px AmiriQ', '19px Amiri'].map((f) => document.fonts.load(f, 'aبس')));
  build();
};
window.__frame = (t) => frame(t);
window.MavenLight = L;
// live preview: open index.html?play (loops), ?t=12.5 (one still)
const q = new URLSearchParams(location.search);
if (q.has('play') || q.has('t')) window.__ready().then(() => {
  if (q.has('t')) return frame(+q.get('t'));
  const s0 = performance.now(); const loop = () => { frame(((performance.now() - s0) / 1000) % DUR); requestAnimationFrame(loop); }; loop();
});
})();
