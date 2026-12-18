// Maven Map v2 layer: props on the map, stamps, flag-characters, history areas, slam years, curved hero names,
// and the no-cut transitions (zoom-through, whip, cloud fly-through).
// Built on map.js; everything is still a pure function of time.
import { add, life, X, P, W, H, clamp, lerp, EASE, when, strokeText, fontAr, pill, col, rgba, POST, PRE, cam_, kOf, camAt } from './map.js';
const D2R = Math.PI / 180;
const loadImg = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('image ' + src)); i.src = src; });
const IMG = {};
export async function preload(list) { await Promise.all(list.map(async s => { if (!IMG[s]) IMG[s] = await loadImg(s); })); }
const img = s => { const i = IMG[s]; if (!i) throw new Error('not preloaded: ' + s); return i; };
const at = (pos) => Array.isArray(pos) ? P(pos[0], pos[1]) : [pos.x ?? W / 2, pos.y ?? H / 2, true];
const hash = n => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };

// ------------------------------------------------------------------ code-drawn props (512 box, centred)
function ball(x, y, r, c0, c1) { const g = X.createRadialGradient(x - r * .35, y - r * .4, r * .1, x, y, r); g.addColorStop(0, c0); g.addColorStop(1, c1); X.fillStyle = g; X.beginPath(); X.arc(x, y, r, 0, 7); X.fill(); }
const CODE = {
  sheep() {
    X.fillStyle = 'rgba(0,0,0,.18)'; X.beginPath(); X.ellipse(0, 175, 170, 28, 0, 0, 7); X.fill();
    X.fillStyle = '#3a3029'; for (const lx of [-95, -45, 45, 95]) { X.beginPath(); X.roundRect(lx - 14, 70, 28, 105, 12); X.fill(); }
    for (const [x, y, r] of [[-110, 10, 70], [-40, -30, 80], [40, -30, 80], [110, 10, 70], [-60, 50, 70], [20, 55, 75], [90, 50, 60], [0, 0, 90]]) ball(x, y, r, '#ffffff', '#d9d2c6');
    ball(-165, -20, 58, '#5a4a40', '#2c231d');   // head
    X.fillStyle = '#2c231d'; X.beginPath(); X.ellipse(-200, -55, 30, 14, -.6, 0, 7); X.fill();
    X.fillStyle = '#fff'; X.beginPath(); X.arc(-180, -32, 11, 0, 7); X.fill(); X.fillStyle = '#111'; X.beginPath(); X.arc(-183, -31, 6, 0, 7); X.fill();
    for (const [x, y, r] of [[-150, -80, 30], [-120, -75, 28]]) ball(x, y, r, '#fff', '#e3ddd2');
  },
  copper() {   // an oxhide copper ingot
    X.fillStyle = 'rgba(0,0,0,.2)'; X.beginPath(); X.ellipse(0, 120, 190, 30, 0, 0, 7); X.fill();
    const g = X.createLinearGradient(-180, -90, 180, 110); g.addColorStop(0, '#f2a46a'); g.addColorStop(.5, '#b8582a'); g.addColorStop(1, '#6e2f14');
    X.fillStyle = g; X.beginPath(); X.moveTo(-200, -90); X.quadraticCurveTo(0, -40, 200, -90); X.quadraticCurveTo(150, 0, 200, 90); X.quadraticCurveTo(0, 40, -200, 90); X.quadraticCurveTo(-150, 0, -200, -90); X.fill();
    X.fillStyle = 'rgba(255,230,200,.35)'; X.beginPath(); X.ellipse(-40, -30, 90, 18, -.1, 0, 7); X.fill();
    X.fillStyle = 'rgba(40,90,60,.55)'; for (let i = 0; i < 9; i++) { X.beginPath(); X.arc(-150 + hash(i) * 300, -50 + hash(i + 9) * 100, 6 + hash(i + 3) * 12, 0, 7); X.fill(); }   // verdigris: bad copper
  },
  review() {   // 1 of 5 stars
    X.fillStyle = '#fff'; X.shadowColor = 'rgba(0,0,0,.35)'; X.shadowBlur = 24; X.shadowOffsetY = 8; X.beginPath(); X.roundRect(-240, -80, 480, 160, 40); X.fill(); X.shadowColor = 'transparent';
    for (let k = 0; k < 5; k++) { X.save(); X.translate(-180 + k * 90, 0); X.fillStyle = k === 0 ? '#ffc21a' : '#d8dce3'; X.beginPath(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 16 : 38, a = -Math.PI / 2 + i * Math.PI / 5; X.lineTo(Math.cos(a) * r, Math.sin(a) * r); } X.fill(); X.restore(); }
  },
  scholar() {   // tiny scholar with a book (for crowds)
    ball(0, -60, 50, '#f1c79f', '#c98f62'); X.fillStyle = '#fff'; X.beginPath(); X.ellipse(0, -100, 60, 30, 0, Math.PI, 0); X.fill();
    X.fillStyle = '#2f62d0'; X.beginPath(); X.moveTo(-60, 120); X.quadraticCurveTo(-70, 0, 0, -10); X.quadraticCurveTo(70, 0, 60, 120); X.fill();
    X.fillStyle = '#8b3a1a'; X.fillRect(-40, 30, 80, 55); X.fillStyle = '#f4ead2'; X.fillRect(-34, 36, 68, 43);
  },
};
// sprite(pos, 'clay_tablet' | code kind, {at, until, size (px height), anchor, rotate, bob, from:{x,y}|[lon,lat], wedges:{at,dur}})
export function sprite(pos, name, o = {}) {
  let k0 = null; const isCode = !!CODE[name], src = isCode ? null : `kit/props/${name}.png`;
  return add({ kind: 'sprite', t0: when(o.at ?? 0), t1: o.until != null ? when(o.until) : null, dur: o.dur ?? .45, z: o.z ?? 7, sfx: o.sfx,
    draw(t) {
      const a = clamp((t - this.t0) / this.dur), out = this.t1 == null ? 0 : clamp((t - this.t1) / (o.outDur || .3)); if (a <= 0 || out >= 1) return;
      let [x, y, f] = at(pos); if (!f) return;
      if (o.from) { const [fx, fy] = at(o.from); const e = EASE.out(a); x = lerp(fx, x, e); y = lerp(fy, y, e) - Math.sin(Math.PI * e) * (o.arc ?? 120); }
      if (k0 === null) k0 = kOf(camAt(this.t0).span); const zoom = o.anchor ? Math.pow(cam_().k / k0, .85) : 1;
      const s = (o.size || 180) / 512 * (o.from ? 1 : EASE.back(a)) * (1 - EASE.in(out)) * zoom; if (s <= .002) return;
      const bob = (o.bob ?? 1) * Math.sin((t - this.t0) * 2.6 + (o.phase || 0)) * 6;
      X.save(); X.translate(x, y + bob); X.rotate(((o.rotate || 0) + (o.wiggle ? Math.sin(t * 9) * o.wiggle : 0)) * D2R); X.scale(s * (o.flip ? -1 : 1), s);
      if (isCode) CODE[name](t); else { const im = img(src); X.shadowColor = 'rgba(0,0,0,.35)'; X.shadowBlur = 30; X.shadowOffsetY = 14; X.drawImage(im, -256, -256, 512, 512); X.shadowColor = 'transparent'; }
      if (o.wedges) drawWedges(t, o.wedges);
      X.restore();
      if (o.label) pill(x, y + bob - (o.size || 180) * .62 * zoom, o.label, col(o.labelBg || '#111a2b'), '#fff', o.labelSize || 42, 1 - out, lerp(.6, 1, EASE.back(a)));
    } });
}
function drawWedges(t, w) {   // cuneiform wedges pressed in, row by row, onto the clay tablet (512 box)
  const n = w.count || 34, p = clamp((t - when(w.at)) / (w.dur || 2)) * n; X.save();
  for (let i = 0; i < p; i++) {
    const row = Math.floor(i / 7), cx = -150 + (i % 7) * 50 + hash(i) * 10, cy = -120 + row * 58, s = .7 + hash(i + 4) * .5, k = clamp(p - i);
    X.save(); X.translate(cx, cy); X.rotate((hash(i + 7) > .7 ? 90 : 0) * D2R); X.scale(s * k, s * k);
    X.fillStyle = 'rgba(80,45,20,.75)'; X.beginPath(); X.moveTo(-12, -10); X.lineTo(12, -10); X.lineTo(0, 6); X.closePath(); X.fill(); X.fillRect(-2.5, 0, 5, 26);
    X.restore();
  }
  X.restore();
}

// ------------------------------------------------------------------ stamp: red rubber stamp that slams onto the map
export function stamp(pos, text, o = {}) {
  return add({ kind: 'stamp', t0: when(o.at ?? 0), t1: o.until != null ? when(o.until) : null, dur: .32, z: o.z ?? 9, sfx: o.sfx ?? 'stamp',
    draw(t) {
      const [a, b] = life(this, t); if (a <= 0 || b <= 0) return; const [x, y] = at(pos); const c = col(o.color || '#d4202c');
      const s = lerp(2.4, 1, EASE.out(a)) * (o.size || 1), sh = a < 1 ? 0 : Math.max(0, 1 - (t - this.t0 - .32) / .25) * 6;
      X.save(); X.globalAlpha = b * clamp(a * 2.2) * .95; X.translate(x + Math.sin(t * 80) * sh, y); X.rotate((o.rotate ?? -9) * D2R); X.scale(s, s);
      X.font = `110px MapLat`; const w = X.measureText(text).width + 90, h = 170;
      X.drawImage(img('kit/ui/' + (o.round ? 'stamp_round_red.png' : 'stamp_rect_red.png')), -w / 2 - 20, -h / 2 - 40, w + 40, h + 80);
      X.globalCompositeOperation = 'source-over'; strokeText(0, 8, text, `110px MapLat`, c, null);
      X.restore();
    } });
}

const FC = {}; function flagCanvas(src) {   // SVG flags have no pixel size: rasterise once at 640x480
  if (FC[src]) return FC[src]; const c = document.createElement('canvas'); c.width = 640; c.height = 480; c.getContext('2d').drawImage(img(src), 0, 0, 640, 480); return FC[src] = c; }
// ------------------------------------------------------------------ flag-character: waving flag on a pole with googly eyes
export function flagChar(pos, iso, o = {}) {
  const src = `kit/flags/${iso}.svg`;
  return add({ kind: 'flag', t0: when(o.at ?? 0), t1: o.until != null ? when(o.until) : null, dur: .45, z: o.z ?? 8, sfx: o.sfx,
    draw(t) {
      const a = clamp((t - this.t0) / .45), out = this.t1 == null ? 0 : clamp((t - this.t1) / .3); if (a <= 0 || out >= 1) return;
      const [x, y, f] = at(pos); if (!f) return; const s = (o.size || 1) * EASE.back(a) * (1 - EASE.in(out)), im = flagCanvas(src), fw = 220, fh = 165, N = 22;
      X.save(); X.translate(x, y + Math.sin(t * 3) * 4); X.scale(s, s); X.rotate((o.lean || 0) * D2R);
      X.fillStyle = 'rgba(0,0,0,.25)'; X.beginPath(); X.ellipse(0, 0, 40, 10, 0, 0, 7); X.fill();
      const pg = X.createLinearGradient(-6, 0, 6, 0); pg.addColorStop(0, '#d9b24a'); pg.addColorStop(1, '#8a6a1c'); X.fillStyle = pg; X.fillRect(-6, -330, 12, 330); ball(0, -336, 14, '#ffe9a6', '#b8860b');
      X.shadowColor = 'rgba(0,0,0,.35)'; X.shadowBlur = 20; X.shadowOffsetY = 8;
      for (let i = 0; i < N; i++) {   // vertical strips with a travelling wave
        const u = i / N, wv = Math.sin(u * 6 - t * 6) * 12 * u, sh = .85 + .15 * Math.cos(u * 6 - t * 6);
        X.globalAlpha = 1; X.drawImage(im, u * im.width, 0, im.width / N + 1, im.height, 6 + u * fw, -320 + wv, fw / N + 1.2, fh);
        X.fillStyle = `rgba(0,0,0,${(1 - sh) * .9})`; X.fillRect(6 + u * fw, -320 + wv, fw / N + 1.2, fh);
        if (i === 0) X.shadowColor = 'transparent';
      }
      // googly eyes, looking at o.look ('left' | 'right' | 'up' | undefined)
      const lx = o.look === 'left' ? -9 : o.look === 'right' ? 9 : 0, ly = o.look === 'up' ? -8 : 2, wv = Math.sin(.5 * 6 - t * 6) * 12 * .5;
      for (const ex of [90, 140]) { X.fillStyle = '#fff'; X.strokeStyle = '#111'; X.lineWidth = 4; X.beginPath(); X.ellipse(ex, -250 + wv, 22, 26, 0, 0, 7); X.fill(); X.stroke();
        const blink = ((t + 1.3) % 3.4) < .1; X.fillStyle = '#111'; X.beginPath(); if (blink) X.fillRect(ex - 18, -252 + wv, 36, 5); else X.arc(ex + lx, -250 + wv + ly, 10, 0, 7); X.fill(); }
      if (o.brows) { X.strokeStyle = '#111'; X.lineWidth = 7; X.lineCap = 'round'; X.beginPath(); X.moveTo(70, -290 + wv); X.lineTo(106, -280 + wv); X.moveTo(160, -290 + wv); X.lineTo(124, -280 + wv); X.stroke(); }
      if (o.crown) { X.save(); X.translate(115, -335 + wv); X.drawImage(img('kit/props/crown.png'), -60, -60, 120, 120); X.restore(); }
      X.restore();
    } });
}

// ------------------------------------------------------------------ history / custom areas from GeoJSON (textured, raised, white flash -> colour)
export async function loadArea(url, pick) {
  const g = await fetch(url).then(r => r.json()); const rings = [];
  for (const f of g.features || [g]) { if (pick && !pick(f.properties || {})) continue; const gm = f.geometry; if (!gm) continue;
    const polys = gm.type === 'Polygon' ? [gm.coordinates] : gm.type === 'MultiPolygon' ? gm.coordinates : []; for (const p of polys) for (const r of p) rings.push(r); }
  return rings;
}
export function area(rings, o = {}) {
  const hue = col(o.color || '#e3901e');
  return add({ kind: 'area', t0: when(o.at ?? 0), t1: o.until != null ? when(o.until) : null, dur: .7, z: o.z ?? 1.2, sfx: o.sfx,
    draw(t) {
      const [a, b] = life(this, t); if (a <= 0 || b <= 0) return; const p = new Path2D();
      for (const r of rings) { r.forEach(([lo, la], i) => { const [x, y] = P(lo, la); i ? p.lineTo(x, y) : p.moveTo(x, y); }); p.closePath(); }
      const wk = 1 - EASE.out(clamp((t - this.t0 - .08) / .55)), fa = EASE.sine(clamp((t - this.t0) / .5)), fk = o.fade ? lerp(1, o.fade[1], EASE.sine(clamp((t - when(o.fade[0])) / .6))) : 1;
      X.save(); X.globalAlpha = b;
      X.save(); X.shadowColor = 'rgba(0,0,0,.5)'; X.shadowBlur = 26; X.shadowOffsetY = 9; X.globalAlpha *= fa * fk; X.fillStyle = 'rgba(0,0,0,.14)'; X.fill(p, 'evenodd'); X.restore();
      X.save(); X.globalCompositeOperation = 'color'; X.globalAlpha *= fa * fk; X.fillStyle = rgba(hue, .9); X.fill(p, 'evenodd'); X.restore();
      X.save(); X.globalCompositeOperation = 'multiply'; X.globalAlpha *= fa * fk * (1 - wk); X.fillStyle = rgba(hue, .6); X.fill(p, 'evenodd'); X.restore();
      X.save(); X.globalAlpha *= fa * fk; X.fillStyle = rgba(hue, .2); X.fill(p, 'evenodd'); X.restore();
      if (wk > 0) { X.save(); X.globalAlpha *= wk * .85 * clamp(a * 4); X.fillStyle = '#fff8f0'; X.fill(p, 'evenodd'); X.restore(); }
      X.save(); X.clip(p, 'evenodd'); X.globalAlpha *= fa * fk; X.lineWidth = 14; X.strokeStyle = 'rgba(0,0,0,.22)'; X.stroke(p); X.restore();
      X.globalAlpha *= Math.max(fk, .5); X.lineJoin = 'round'; X.shadowColor = hue; X.shadowBlur = o.neon ? 22 : 0; X.lineWidth = o.lineWidth || 4; X.strokeStyle = o.neon ? hue : 'rgba(255,255,255,.85)'; X.stroke(p);
      if (o.neon) { X.shadowBlur = 0; X.lineWidth = 1.6; X.strokeStyle = '#fff'; X.stroke(p); }
      X.restore();
      if (o.label) { const [x, y] = P(...o.labelAt); pill(x, y, o.label, rgba(hue, .95), '#fff', o.labelSize || 40, b * clamp((a - .4) / .4), lerp(.6, 1, EASE.back(clamp((a - .3) / .7)))); }
    } });
}

// ------------------------------------------------------------------ slam year: a big serif year flying in from past the lens (motion trails)
export function slamYear(text, o = {}) {
  return add({ kind: 'year', t0: when(o.at ?? 0), t1: o.until != null ? when(o.until) : null, dur: .42, z: o.z ?? 10, sfx: o.sfx ?? 'slam',
    draw(t) {
      const a = clamp((t - this.t0) / .42), out = this.t1 == null ? 0 : clamp((t - this.t1) / .35); if (a <= 0 || out >= 1) return;
      const x = o.x ?? W / 2, y = (o.y ?? H * .2) - EASE.in(out) * 260, sz = o.size || 150, fnt = `${sz}px MapSerifB`;
      const drift = 1 + (t - this.t0) * .015;   // keeps creeping toward the viewer
      X.save(); X.translate(x, y);
      for (let k = 4; k >= 0; k--) {   // trail
        const s = lerp(3.4, 1, EASE.out(clamp(a - k * .05))) * drift; X.save(); X.scale(s, s); X.globalAlpha = (k ? .16 : 1) * clamp(a * 3) * (1 - out);
        X.shadowColor = 'rgba(0,0,0,.6)'; X.shadowBlur = k ? 0 : 26; X.shadowOffsetY = k ? 0 : 6; strokeText(0, 0, text, fnt, col(o.color || '#ffffff'), o.stroke && !k ? '#2a1c15' : null, 16); X.restore();
      }
      X.restore();
    } });
}

// ------------------------------------------------------------------ hero name: serif letters laid on an arc, appearing one by one, with a hand-drawn arrow
export function heroName(pt, text, o = {}) {
  return add({ kind: 'hero', t0: when(o.at ?? 0), t1: o.until != null ? when(o.until) : null, dur: .8, z: o.z ?? 8, sfx: o.sfx,
    draw(t) {
      const [a, b] = life(this, t); if (a <= 0 || b <= 0) return; const [x, y, f] = Array.isArray(pt) ? P(...pt) : [pt.x, pt.y, true]; if (!f) return;
      const sz = o.size || 92, fnt = `${sz}px MapSerifB`, R = o.radius || 900, bend = o.bend ?? 1; X.save(); X.globalAlpha = b; X.translate(x, y); X.rotate((o.rotate || 0) * D2R); X.font = fnt;
      const ws = [...text].map(ch => X.measureText(ch).width), tot = ws.reduce((s, v) => s + v, 0); let cx = -tot / 2;
      [...text].forEach((ch, i) => { const k = clamp(a * (text.length + 3) / 1 - i) / 1; const ang = (cx + ws[i] / 2) / R * bend;
        if (k > 0) { X.save(); X.translate(R * Math.sin(ang), -R * (1 - Math.cos(ang))); X.rotate(ang); const s = lerp(1.6, 1, EASE.out(clamp(k)));
          X.scale(s, s); X.globalAlpha = b * clamp(k * 2); X.shadowColor = 'rgba(0,0,0,.6)'; X.shadowBlur = 16; X.shadowOffsetY = 4; strokeText(0, 0, ch, fnt, col(o.color || '#fff8e8'), null); X.restore(); }
        cx += ws[i]; });
      if (o.arrow) { const k = clamp((t - this.t0 - .5) / .5); if (k > 0) { const im = img('kit/ui/arrow_curve_hand.png'); const [ax, ay, ar, asz] = o.arrow; X.save(); X.translate(ax, ay); X.rotate(ar * D2R); X.beginPath(); X.rect(-asz / 2, -asz / 2, asz * k, asz); X.clip(); X.shadowColor = 'rgba(0,0,0,.5)'; X.shadowBlur = 10; X.drawImage(im, -asz / 2, -asz / 2, asz, asz); X.restore(); } }
      X.restore();
    } });
}

// (cartoon scenes and characters live in toon.js, all drawn in code)

// ------------------------------------------------------------------ transitions: motion blur on the finished frame
const TR = []; const tmp = document.createElement('canvas'); tmp.width = W; tmp.height = H; const TX = tmp.getContext('2d');
export function transition(t, kind = 'zoom', o = {}) { TR.push({ t: when(t), kind, dur: o.dur || .4, k: o.k ?? 1, dir: o.dir || 1 }); }
POST.push(t => {
  for (const r of TR) { const u = (t - (r.t - r.dur / 2)) / r.dur; if (u <= 0 || u >= 1) continue; const k = Math.sin(Math.PI * u) * r.k;
    TX.clearRect(0, 0, W, H); TX.drawImage(X.canvas, 0, 0); X.save();
    const N = 9; for (let i = 1; i <= N; i++) { X.globalAlpha = .22;
      if (r.kind === 'zoom') { const s = 1 + k * .28 * i / N; X.setTransform(s, 0, 0, s, W / 2 * (1 - s), H * .45 * (1 - s)); }
      else { X.setTransform(1, 0, 0, 1, r.dir * k * 160 * (i / N - .5), 0); }
      X.drawImage(tmp, 0, 0); }
    X.restore(); X.setTransform(1, 0, 0, 1, 0, 0);
  }
});

// ------------------------------------------------------------------ cloud fly-through (hides a jump from space)
const CL = document.createElement('canvas'); CL.width = 540; CL.height = 960; { const c = CL.getContext('2d');
  for (let i = 0; i < 140; i++) { const x = hash(i) * 540, y = hash(i + 50) * 960, r = 30 + hash(i + 99) * 110, g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); } }
export function clouds(t0, t1, o = {}) {
  return add({ kind: 'clouds', t0: when(t0), t1: when(t1), z: o.z ?? 9.5,
    draw(t) { if (t < this.t0 || t > this.t1) return; const u = (t - this.t0) / (this.t1 - this.t0), s = lerp(1, 3.2, EASE.in(u)), a = Math.sin(Math.PI * u) * (o.k ?? .9);
      X.save(); X.globalAlpha = a; X.translate(W / 2, H * .45); X.scale(s, s); X.drawImage(CL, -W / 2, -H * .45 - 40, W, H); X.rotate(.4); X.globalAlpha = a * .6; X.drawImage(CL, -W / 2, -H / 2, W, H); X.restore(); } });
}

// ------------------------------------------------------------------ screen frame for the old-times part: soft warm grade
export function grade(t0, t1, o = {}) {
  PRE.length; return add({ kind: 'grade', t0: when(t0), t1: when(t1), z: o.z ?? 1.05,
    draw(t) { const a = clamp((t - this.t0) / .6) * (1 - clamp((t - this.t1) / .6)); if (a <= 0) return; X.save(); X.globalCompositeOperation = 'soft-light'; X.globalAlpha = a * (o.k ?? .45); X.fillStyle = o.color || '#c98a3c'; X.fillRect(0, 0, W, H); X.restore(); } });
}
