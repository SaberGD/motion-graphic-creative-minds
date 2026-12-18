// Maven Map v2 "toon" layer (maven-map-v2 skill): a cartoon cast, props and painted scenes drawn 100% in code (vector, sharp at any size).
// Bold ink outline + flat colour + one cel-shade tone. Everything is a pure function of time like the rest of the engine.
import { add, X, W, H, clamp, lerp, EASE, when, strokeText, P, cam_, kOf, camAt, POST, cue } from './map.js';
import { transition } from './v2.js';
const D = Math.PI / 180, INK = '#2a1c15';
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
export const shadeOf = (hex, k) => { const n = parseInt(hex.slice(1), 16); const f = v => Math.round(clamp(k < 1 ? v * k : v + (255 - v) * (k - 1), 0, 255)); return `rgb(${f(n >> 16)},${f(n >> 8 & 255)},${f(n & 255)})`; };
// keyed values: [[time|word, value], ...] eased in/out between keys
export const kv = (keys, t, d = 0) => {
  if (!keys || !keys.length) return d; const K = keys.map(([a, v]) => [when(a), v]);
  if (t <= K[0][0]) return K[0][1];
  for (let i = 0; i < K.length - 1; i++) { const [t0, v0] = K[i], [t1, v1] = K[i + 1]; if (t < t1) { const u = EASE.io(clamp((t - t0) / Math.max(.001, t1 - t0))); return Array.isArray(v0) ? v0.map((x, j) => lerp(x, v1[j], u)) : lerp(v0, v1, u); } }
  return K[K.length - 1][1];
};
export const step = (keys, t, d) => { let v = d; for (const [k, s] of keys || []) if (t >= when(k)) v = s; return v; };
const inAny = (iv, t) => (iv || []).some(([a, b]) => t >= when(a) && t < when(b));
function inked(path, fill, lw = 14) { X.fillStyle = fill; X.fill(path); X.lineWidth = lw; X.strokeStyle = INK; X.lineJoin = 'round'; X.stroke(path); }
function cel(path, base, dx = -44, dy = -14, k = .8) {   // flat colour with a shade crescent on the lower right
  X.save(); X.clip(path); X.fillStyle = shadeOf(base, k); X.fill(path); X.translate(dx, dy); X.fillStyle = base; X.fill(path); X.restore();
}
function part(path, base, o = {}) { X.save(); X.fillStyle = base; X.fill(path); cel(path, base, o.dx, o.dy, o.k); X.lineWidth = o.lw ?? 14; X.strokeStyle = INK; X.lineJoin = 'round'; X.stroke(path); X.restore(); }
const ell = (x, y, rx, ry, r = 0) => { const p = new Path2D(); p.ellipse(x, y, rx, ry, r, 0, Math.PI * 2); return p; };
const rrect = (x, y, w, h, r) => { const p = new Path2D(); p.roundRect(x, y, w, h, r); return p; };
function limb(x0, y0, x1, y1, w, c) { X.lineCap = 'round'; X.strokeStyle = INK; X.lineWidth = w + 18; X.beginPath(); X.moveTo(x0, y0); X.lineTo(x1, y1); X.stroke(); X.strokeStyle = c; X.lineWidth = w; X.stroke(); }

// ------------------------------------------------------------------ hand-held items (hand frame: the forearm points along +y)
const ITEMS = {
  sword(o) { X.save(); X.rotate((o.itemRot ?? 180) * D);
    const blade = new Path2D(); blade.moveTo(-22, 70); blade.lineTo(22, 70); blade.lineTo(18, 330); blade.lineTo(0, 380); blade.lineTo(-18, 330); blade.closePath();
    inked(blade, '#dfe6ee', 10); X.fillStyle = 'rgba(255,255,255,.8)'; X.fillRect(-4, 90, 8, 260);
    inked(rrect(-14, -40, 28, 100, 10), '#6b3b1d', 10); inked(rrect(-62, 52, 124, 26, 12), '#e8b23a', 10); inked(ell(0, -48, 20, 20), '#e8b23a', 10); X.restore(); },
  dagger(o) { X.save(); X.rotate((o.itemRot ?? 180) * D);
    const blade = new Path2D(); blade.moveTo(-18, 50); blade.lineTo(18, 50); blade.lineTo(0, 230); blade.closePath();
    inked(blade, '#e7edf3', 9); inked(rrect(-11, -30, 22, 76, 8), '#4a2a16', 9); inked(rrect(-42, 40, 84, 20, 10), '#c9a23a', 9);
    if (o.flash) { X.globalAlpha = o.flash; X.fillStyle = '#fff'; X.beginPath(); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, r = i % 2 ? 22 : 70; X.lineTo(Math.cos(a) * r, 200 + Math.sin(a) * r); } X.fill(); X.globalAlpha = 1; }
    X.restore(); },
  trowel(o) { X.save(); X.rotate((o.itemRot ?? 200) * D); inked(rrect(-14, -30, 28, 110, 12), '#8a5a2b', 10); X.strokeStyle = INK; X.lineWidth = 12; X.beginPath(); X.moveTo(0, 80); X.lineTo(0, 120); X.stroke();
    const b = new Path2D(); b.moveTo(0, 110); b.lineTo(70, 200); b.lineTo(0, 300); b.lineTo(-70, 200); b.closePath(); inked(b, '#c9ced6', 10); X.restore(); },
  hammer(o) { X.save(); X.rotate((o.itemRot ?? 180) * D); inked(rrect(-14, -40, 28, 260, 12), '#9a6a35', 10); inked(rrect(-80, 190, 160, 80, 16), '#7d8590', 10); X.restore(); },
  scroll(o) { X.save(); X.rotate((o.itemRot ?? 90) * D); inked(rrect(-30, -10, 200, 130, 14), '#f4e6c4', 10); inked(rrect(-50, -20, 40, 150, 18), '#e2c98f', 10); inked(rrect(160, -20, 40, 150, 18), '#e2c98f', 10);
    X.strokeStyle = 'rgba(90,60,30,.5)'; X.lineWidth = 7; for (let i = 0; i < 4; i++) { X.beginPath(); X.moveTo(10, 20 + i * 26); X.lineTo(140, 20 + i * 26); X.stroke(); } X.restore(); },
  shield(o) { X.save(); X.rotate((o.itemRot ?? 0) * D); const s = rrect(-110, -150, 220, 320, 40); part(s, '#b4262b', { dx: -30, dy: 0 }); X.strokeStyle = '#f1c14b'; X.lineWidth = 12; X.strokeRect(-80, -120, 160, 260);
    inked(ell(0, 10, 42, 42), '#f1c14b', 10); X.restore(); },
};

// ------------------------------------------------------------------ the character
// spec: {skin, hair:{c, style:'short'|'curly'|'messy'|'bald'|'wavy'}, beard:{c, style:'full'|'short'|'stubble'}, tunic, trim, belt,
//        toga:{c, trim}, robe:{c, trim}, armor:'legion'|'bronze', cape, helmet:{c, crest}, wreath:'#3f9b3a'|'#e8b23a', crown, age, cheeks}
// pose (all optional): {mood, talk, blink, look:[dx,dy], tilt, armL:[sh,el], armR:[sh,el], itemL, itemR, walk (phase), leanDeg, mouth}
export function drawToon(S, p, t) {
  const sk = S.skin || '#f2c29b', mood = p.mood || 'neutral';
  const walk = p.walk ?? null, bob = walk != null ? Math.abs(Math.sin(walk)) * 14 : Math.sin(t * 2.2 + (S.seed || 0)) * 4;
  X.save(); X.lineJoin = 'round'; X.lineCap = 'round';
  // ground shadow
  X.fillStyle = 'rgba(0,0,0,.2)'; X.beginPath(); X.ellipse(0, 0, 230, 34, 0, 0, 7); X.fill();
  X.rotate((p.leanDeg || 0) * D); X.translate(0, -bob);
  // cape behind
  if (S.cape) { const wv = Math.sin(t * 3 + (S.seed || 0)) * 18, c = new Path2D(); c.moveTo(-150, -470); c.quadraticCurveTo(-250 - wv, -250, -230 - wv * 1.5, -60); c.lineTo(230 + wv, -60); c.quadraticCurveTo(250 + wv, -250, 150, -470); c.closePath(); part(c, S.cape, { dx: 40, dy: 0, k: .75 }); }
  // legs
  const long = !!S.robe;
  if (!long) for (const sd of [-1, 1]) {
    const sw = walk != null ? Math.sin(walk + (sd > 0 ? Math.PI : 0)) * 24 : 0; X.save(); X.translate(sd * 62, -190); X.rotate(sw * D);
    limb(0, 0, 0, 150, 66, sk); inked(rrect(-46, 150, 92 + (sd > 0 ? 12 : 0) - 6, 40, 18), S.shoe || '#7a4522', 11);
    X.strokeStyle = 'rgba(70,35,15,.9)'; X.lineWidth = 8; X.beginPath(); X.moveTo(-30, 112); X.lineTo(30, 126); X.moveTo(-30, 82); X.lineTo(30, 96); X.stroke(); X.restore();
  }
  // body
  const body = new Path2D(); const hem = long ? -40 : -170, wd = long ? 200 : 175;
  body.moveTo(-70, -520); body.quadraticCurveTo(-150, -515, -160, -455); body.quadraticCurveTo(-wd, -300, -wd, hem + 10); body.quadraticCurveTo(0, hem + 40, wd, hem + 10); body.quadraticCurveTo(wd, -300, 160, -455); body.quadraticCurveTo(150, -515, 70, -520); body.closePath();
  const base = (S.robe && S.robe.c) || (S.toga && S.toga.under) || S.tunic || '#c8352b';
  part(body, base, { dx: -50, dy: -10 });
  X.save(); X.clip(body);
  if (S.armor === 'legion') { X.strokeStyle = 'rgba(40,40,50,.55)'; X.lineWidth = 9; for (let i = 0; i < 5; i++) { X.beginPath(); X.moveTo(-200, -440 + i * 48); X.quadraticCurveTo(0, -415 + i * 48, 200, -440 + i * 48); X.stroke(); } }
  if (S.armor === 'bronze') { X.fillStyle = 'rgba(255,240,190,.35)'; X.beginPath(); X.ellipse(-50, -400, 60, 40, 0, 0, 7); X.ellipse(50, -400, 60, 40, 0, 0, 7); X.fill(); }
  if (S.trim) { X.fillStyle = S.trim; X.fillRect(-wd - 10, hem - 20, wd * 2 + 20, 30); }
  if (S.toga) {   // drape from the left shoulder to the right hip
    const g = new Path2D(); g.moveTo(-170, -470); g.lineTo(-60, -530); g.quadraticCurveTo(120, -300, 210, -160); g.lineTo(210, -60); g.quadraticCurveTo(40, -200, -170, -360); g.closePath();
    X.fillStyle = S.toga.c || '#f4efe4'; X.fill(g); X.strokeStyle = 'rgba(120,100,80,.35)'; X.lineWidth = 8; for (let i = 1; i < 4; i++) { X.beginPath(); X.moveTo(-150 + i * 20, -440 + i * 25); X.quadraticCurveTo(60, -280 + i * 10, 200, -150 + i * 20); X.stroke(); }
    if (S.toga.trim) { X.strokeStyle = S.toga.trim; X.lineWidth = 26; X.beginPath(); X.moveTo(-70, -528); X.quadraticCurveTo(122, -296, 214, -150); X.stroke(); }
    X.strokeStyle = INK; X.lineWidth = 10; X.stroke(g);
  }
  if (S.robe && S.robe.trim) { X.fillStyle = S.robe.trim; X.fillRect(-26, -520, 52, 520); X.strokeStyle = INK; X.lineWidth = 8; X.strokeRect(-26, -520, 52, 520); }
  if (S.belt !== false && !S.robe) { X.fillStyle = S.belt || '#5a3218'; X.fillRect(-220, -300, 440, 36); X.fillStyle = '#e8b23a'; X.fillRect(-24, -304, 48, 44); }
  X.restore(); X.lineWidth = 14; X.strokeStyle = INK; X.stroke(body);
  if (S.armor === 'legion') { for (const sd of [-1, 1]) inked(ell(sd * 140, -470, 70, 44, sd * .3), '#aeb6c2', 11); }   // shoulder plates
  // arms (+ items)
  const arm = (sd, ang, item) => {
    const [sh, el] = ang || [8, 6]; X.save(); X.translate(sd * 150, -462); X.scale(sd < 0 ? 1 : -1, 1); X.rotate(sh * D);
    const sleeve = S.robe ? S.robe.c : S.toga && S.toga.c && sd > 0 ? S.toga.c : base;
    limb(0, 0, 0, 150, 64, sk); X.lineCap = 'round'; X.strokeStyle = INK; X.lineWidth = 98; X.beginPath(); X.moveTo(0, 0); X.lineTo(0, S.robe ? 140 : 70); X.stroke(); X.strokeStyle = sleeve; X.lineWidth = 74; X.stroke();
    X.translate(0, 150); X.rotate(el * D); limb(0, 0, 0, 130, 58, sk);
    if (S.robe) { X.strokeStyle = INK; X.lineWidth = 92; X.beginPath(); X.moveTo(0, -10); X.lineTo(0, 70); X.stroke(); X.strokeStyle = S.robe.c; X.lineWidth = 68; X.stroke(); }
    X.translate(0, 150); if (item) { X.save(); if (sd > 0) X.scale(-1, 1); ITEMS[item](p); X.restore(); }
    inked(ell(0, 0, 40, 40), sk, 12); X.restore();
  };
  // head
  X.save(); X.translate(0, -515); X.rotate((p.tilt || 0) * D);
  const hy = -190, HR = 178;
  if (S.hair && S.hair.style === 'wavy') inked(ell(0, hy - 10, HR + 26, HR + 20), S.hair.c, 14);
  for (const sd of [-1, 1]) inked(ell(sd * (HR - 6), hy + 10, 34, 46), sk, 12);   // ears
  X.fillStyle = sk; X.fillRect(-48, -40, 96, 60); X.strokeStyle = INK; X.lineWidth = 12; X.beginPath(); X.moveTo(-48, -40); X.lineTo(-48, 10); X.moveTo(48, -40); X.lineTo(48, 10); X.stroke();   // neck
  const head = ell(0, hy, HR, HR * .96); part(head, sk, { dx: -34, dy: -22, k: .86 });
  if (S.age) { X.strokeStyle = 'rgba(120,60,40,.35)'; X.lineWidth = 7; X.beginPath(); X.moveTo(-80, hy - 110); X.lineTo(80, hy - 110); X.moveTo(-60, hy - 130); X.lineTo(60, hy - 130); X.stroke(); }
  if (S.cheeks !== false) { X.fillStyle = 'rgba(240,110,100,.28)'; X.beginPath(); X.ellipse(-102, hy + 40, 34, 20, 0, 0, 7); X.ellipse(102, hy + 40, 34, 20, 0, 0, 7); X.fill(); }
  // beard
  if (S.beard) { const bc = S.beard.c || '#3b2414';
    if (S.beard.style === 'stubble') { X.save(); X.clip(head); X.fillStyle = 'rgba(60,40,30,.22)'; X.beginPath(); X.ellipse(0, hy + 110, 150, 95, 0, 0, 7); X.fill(); X.restore(); }
    else { const b = new Path2D(), d = S.beard.style === 'full' ? 120 : 60; b.moveTo(-HR + 8, hy + 10); b.quadraticCurveTo(-HR + 10, hy + HR + d * .5, 0, hy + HR + d * .6); b.quadraticCurveTo(HR - 10, hy + HR + d * .5, HR - 8, hy + 10); b.quadraticCurveTo(HR - 40, hy + 100, 70, hy + 70); b.quadraticCurveTo(0, hy + 40, -70, hy + 70); b.quadraticCurveTo(-HR + 40, hy + 100, -HR + 8, hy + 10); b.closePath(); part(b, bc, { dx: -20, dy: -20, k: .78, lw: 12 }); } }
  // eyes
  const lk = p.look || [0, 0], blink = p.blink, ey = hy - 10;
  const shock = mood === 'shock', laugh = mood === 'laugh';
  for (const sd of [-1, 1]) { const ex = sd * 66;
    if (laugh || blink) { X.strokeStyle = INK; X.lineWidth = 13; X.beginPath(); if (laugh) X.arc(ex, ey + 14, 30, Math.PI * 1.1, Math.PI * 1.9); else { X.moveTo(ex - 32, ey + 4); X.quadraticCurveTo(ex, ey + 18, ex + 32, ey + 4); } X.stroke(); continue; }
    inked(ell(ex, ey, 40, shock ? 52 : 47), '#fff', 11);
    const pr = shock ? 13 : 21; X.fillStyle = INK; X.beginPath(); X.arc(ex + lk[0] * 14, ey + 4 + lk[1] * 14, pr, 0, 7); X.fill();
    X.fillStyle = '#fff'; X.beginPath(); X.arc(ex + lk[0] * 14 - pr * .35, ey - pr * .3 + lk[1] * 14, pr * .32, 0, 7); X.fill();
    if (mood === 'angry') { X.fillStyle = sk; X.beginPath(); X.moveTo(ex - 50, ey - 60); X.lineTo(ex + 50, ey - 60); X.lineTo(ex - sd * 46, ey - 12); X.lineTo(ex + sd * 46, ey - 30); X.closePath(); X.fill(); }
  }
  // brows
  X.strokeStyle = (S.hair && S.hair.c) || INK; X.lineWidth = 16; X.lineCap = 'round';
  for (const sd of [-1, 1]) { const bx = sd * 66, by = ey - 70; let a = 0, lift = 0;
    if (mood === 'angry') { a = 22; lift = 14; } else if (mood === 'worried' || shock) { a = -16; lift = shock ? -22 : -6; } else if (mood === 'happy' || laugh) lift = -10; else if (mood === 'smug') { a = sd > 0 ? -12 : 8; }
    X.save(); X.translate(bx, by + lift); X.rotate(sd * a * D); X.beginPath(); X.moveTo(-34, 0); X.quadraticCurveTo(0, mood === 'happy' ? -14 : -6, 34, 0); X.stroke(); X.restore(); }
  // nose
  X.strokeStyle = 'rgba(120,60,40,.55)'; X.lineWidth = 9; X.beginPath(); X.moveTo(-8, hy + 28); X.quadraticCurveTo(14, hy + 52, -10, hy + 64); X.stroke();
  // mouth
  let m = p.mouth || ({ happy: 'smile', laugh: 'laugh', angry: 'grit', shock: 'o', worried: 'flat', smug: 'smirk', proud: 'smile' }[mood] || 'closed');
  const my = hy + 104; X.lineWidth = 11; X.strokeStyle = INK;
  const mouthPath = new Path2D();
  if (m === 'closed') { X.beginPath(); X.moveTo(-36, my); X.quadraticCurveTo(0, my + 14, 36, my); X.stroke(); }
  else if (m === 'flat') { X.beginPath(); X.moveTo(-30, my + 6); X.quadraticCurveTo(0, my - 4, 30, my + 6); X.stroke(); }
  else if (m === 'smirk') { X.beginPath(); X.moveTo(-30, my + 4); X.quadraticCurveTo(10, my + 12, 40, my - 10); X.stroke(); }
  else { if (m === 'smile' || m === 'laugh') { mouthPath.moveTo(-58, my - 12); mouthPath.quadraticCurveTo(0, my - 2, 58, my - 12); mouthPath.quadraticCurveTo(50, my + (m === 'laugh' ? 86 : 60), 0, my + (m === 'laugh' ? 90 : 62)); mouthPath.quadraticCurveTo(-50, my + (m === 'laugh' ? 86 : 60), -58, my - 12); }
    else if (m === 'o') mouthPath.ellipse(0, my + 16, 26, 34, 0, 0, 7);
    else if (m === 'open') mouthPath.ellipse(0, my + 14, 40, 30, 0, 0, 7);
    else if (m === 'wide') mouthPath.ellipse(0, my + 18, 50, 44, 0, 0, 7);
    else if (m === 'grit') { mouthPath.roundRect(-52, my - 6, 104, 40, 14); }
    X.save(); X.fillStyle = '#5a1a1a'; X.fill(mouthPath); X.clip(mouthPath);
    if (m === 'grit') { X.fillStyle = '#fff'; X.fillRect(-60, my - 10, 120, 50); X.strokeStyle = 'rgba(60,40,40,.6)'; X.lineWidth = 5; X.beginPath(); X.moveTo(-60, my + 14); X.lineTo(60, my + 14); for (let i = -2; i <= 2; i++) { X.moveTo(i * 22, my - 6); X.lineTo(i * 22, my + 34); } X.stroke(); }
    else { X.fillStyle = '#ef7d7d'; X.beginPath(); X.ellipse(0, my + 70, 40, 30, 0, 0, 7); X.fill(); if (m === 'smile' || m === 'laugh') { X.fillStyle = '#fff'; X.fillRect(-60, my - 20, 120, 22); } }
    X.restore(); X.lineWidth = 11; X.strokeStyle = INK; X.stroke(mouthPath); }
  // hair (front)
  const hs = S.hair && S.hair.style, hc = S.hair && S.hair.c;
  if (hs && hs !== 'bald') { const h = new Path2D();
    if (hs === 'curly') { for (let i = 0; i <= 10; i++) { const a = Math.PI * (1.05 + i * .09), r = HR - 10; h.moveTo(Math.cos(a) * r + 48, hy + Math.sin(a) * r * .96); h.arc(Math.cos(a) * r, hy + Math.sin(a) * r * .96, 48, 0, 7); } }
    else { h.moveTo(-HR - 6, hy + 10); h.quadraticCurveTo(-HR - 10, hy - HR * 1.15, 0, hy - HR - 14); h.quadraticCurveTo(HR + 10, hy - HR * 1.15, HR + 6, hy + 10); h.lineTo(HR - 18, hy - 50);
      const n = hs === 'messy' ? 7 : hs === 'wavy' ? 6 : 5; for (let i = n; i >= 0; i--) { const x = lerp(-HR + 20, HR - 20, i / n), up = hs === 'messy' ? (i % 2 ? 30 : -20) : 0; h.quadraticCurveTo(x + (HR / n) * .5, hy - 70 + up + 26, x, hy - 92 + up); } h.lineTo(-HR + 18, hy - 50); h.closePath(); }
    part(h, hc, { dx: -24, dy: -24, k: .75, lw: 12 }); }
  if (hs === 'bald' && hc) for (const sd of [-1, 1]) inked(ell(sd * (HR - 4), hy - 30, 30, 60), hc, 11);
  // headwear
  if (S.helmet) { const h = new Path2D(); h.moveTo(-HR - 14, hy - 10); h.quadraticCurveTo(-HR - 10, hy - HR * 1.25, 0, hy - HR - 30); h.quadraticCurveTo(HR + 10, hy - HR * 1.25, HR + 14, hy - 10); h.lineTo(HR + 14, hy - 40); h.quadraticCurveTo(0, hy - 70, -HR - 14, hy - 40); h.closePath();
    if (S.helmet.crest) { const c = new Path2D(); c.moveTo(-150, hy - HR - 10); c.quadraticCurveTo(0, hy - HR - 190, 150, hy - HR - 10); c.quadraticCurveTo(0, hy - HR - 60, -150, hy - HR - 10); part(c, S.helmet.crest, { dx: -20, dy: -10, k: .75, lw: 12 }); X.strokeStyle = 'rgba(0,0,0,.25)'; X.lineWidth = 6; for (let i = -5; i <= 5; i++) { X.beginPath(); X.moveTo(i * 22, hy - HR - 30); X.lineTo(i * 26, hy - HR - 110 + Math.abs(i) * 8); X.stroke(); } }
    part(h, S.helmet.c || '#c9a23a', { dx: -30, dy: -20, k: .78 }); for (const sd of [-1, 1]) { const g = new Path2D(); g.moveTo(sd * (HR + 10), hy - 30); g.lineTo(sd * (HR + 14), hy + 70); g.quadraticCurveTo(sd * (HR - 30), hy + 90, sd * (HR - 40), hy + 30); g.closePath(); part(g, S.helmet.c || '#c9a23a', { dx: -10, dy: -10 }); } }
  if (S.wreath) { for (let i = 0; i < 14; i++) { const sd = i < 7 ? -1 : 1, j = i % 7, a = Math.PI * (sd < 0 ? 1.05 + j * .085 : 1.95 - j * .085), r = HR + 6; const x = Math.cos(a) * r, y = hy + Math.sin(a) * r * .95;
      X.save(); X.translate(x, y); X.rotate(a + Math.PI / 2 + sd * .5); inked(ell(0, 0, 18, 40), S.wreath, 8); X.restore(); } }
  if (S.crown) { const c = new Path2D(), y0 = hy - HR + 40; c.moveTo(-120, y0); for (let i = 0; i <= 4; i++) { c.lineTo(-120 + i * 60, y0 - 110 + (i % 2 ? 40 : 0)); c.lineTo(-90 + i * 60, y0 - 50); } c.lineTo(120, y0); c.closePath(); part(c, '#f1c14b', { dx: -20, dy: -10, k: .78, lw: 12 });
    for (const x of [-60, 0, 60]) inked(ell(x, y0 - 30, 14, 14), x ? '#2f62d0' : '#d4202c', 7); }
  X.restore();
  // arms on top (both visible, character faces us)
  arm(-1, p.armL, p.itemL); arm(1, p.armR, p.itemR);
  X.restore();
}
// pose at time t from keyed actor data
export function poseAt(A, t) {
  const talking = inAny(A.talk, t);
  let mood = step(A.mood, t, 'neutral'), mouth = null;
  if (talking) mouth = ['open', 'closed', 'wide', 'o', 'open', 'smile'][Math.floor(t * 10 + (A.seed || 0) * 3) % 6];
  const blink = ((t + (A.seed || 0) * 1.37) % 3.1) < .1 && mood !== 'laugh';
  const look = step(A.look, t, [0, 0]);
  const walking = inAny(A.walk, t);
  return { mood, mouth: step(A.mouth, t, null) || mouth, blink, look, tilt: kv(A.tilt, t, 0) + (talking ? Math.sin(t * 7) * 2.5 : Math.sin(t * 1.3 + (A.seed || 0)) * 1.5) + (mood === 'laugh' ? Math.sin(t * 18) * 4 : 0),
    armL: kv(A.armL, t, [8, 6]), armR: kv(A.armR, t, [8, 6]), itemL: step(A.itemL, t, null), itemR: step(A.itemR, t, null), walk: walking ? t * (A.walkSpeed || 9) : null,
    leanDeg: kv(A.lean, t, 0), flash: A.flash ? A.flash(t) : 0, itemRot: kv(A.itemRot, t, undefined) };
}
// draw an actor in the current frame: A = {spec, x, y, size (px tall), flip, pop:[at, until], jump:[{at, dur, h, dx}], spin:[[t,deg]], ...pose keys}
export function drawActor(A, t) {
  const a0 = A.at != null ? clamp((t - when(A.at)) / .35) : 1, a1 = A.until != null ? clamp((t - when(A.until)) / .3) : 0; if (a0 <= 0 || a1 >= 1) return;
  let x = kv(A.x, t, 540), y = kv(A.y, t, 1500); if (typeof A.x === 'number') x = A.x; if (typeof A.y === 'number') y = A.y;
  for (const J of A.jump || []) { const u = (t - when(J.at)) / J.dur; if (u > 0 && u < 1) { y -= Math.sin(Math.PI * u) * J.h; x += (J.dx || 0) * u; } else if (u >= 1) x += J.dx || 0; }
  const s = (A.size || 700) / 1000 * EASE.back(a0) * (1 - EASE.in(a1)), squash = 1 + Math.sin(clamp((t - when(A.at ?? -9)) / .35) * Math.PI) * .06;
  X.save(); X.translate(x, y); X.rotate(kv(A.spin, t, 0) * D); X.scale(s * (step(A.flip, t, false) ? -1 : 1), s * squash);
  drawToon(A.spec, poseAt(A, t), t); X.restore();
}
// a character standing on the map at [lon,lat] (or {x,y}); grows a little with the zoom
export function mapActor(pt, A, o = {}) {
  let k0 = null;
  return add({ kind: 'toon', t0: when(A.at ?? 0), t1: A.until != null ? when(A.until) : null, z: o.z ?? 7.5, sfx: o.sfx ?? 'pop',
    draw(t) { const q = A.route ? kv(A.route, t) : pt; const [x, y, f] = Array.isArray(q) ? P(...q) : [q.x, q.y, true]; if (!f) return; if (k0 === null) k0 = kOf(camAt(this.t0).span);
      const zoom = o.anchor === false ? 1 : Math.pow(cam_().k / k0, .5);
      drawActor({ ...A, x: x + (A.dx || 0) + kv(A.offX, t, 0), y: y + (A.dy || 0) + kv(A.offY, t, 0), size: (A.size || 300) * zoom }, t); } });
}

// ------------------------------------------------------------------ elephant (side view, walking), optional rider
export function drawElephant(t, o = {}) {
  const ph = t * (o.speed ?? 7) + (o.seed || 0), g = '#8e939c';
  X.save(); X.lineJoin = 'round'; X.lineCap = 'round';
  X.fillStyle = 'rgba(0,0,0,.22)'; X.beginPath(); X.ellipse(0, 0, 420, 40, 0, 0, 7); X.fill();
  X.translate(0, -Math.abs(Math.sin(ph)) * 10);
  const legs = [[-250, 0], [-130, Math.PI], [140, Math.PI * .5], [260, Math.PI * 1.5]];
  for (const [lx, o2] of legs) { const sw = Math.sin(ph + o2) * 18; X.save(); X.translate(lx, -260); X.rotate(sw * D); inked(rrect(-50, 0, 100, 270, 40), lx < 0 && lx > -200 || lx > 200 ? shadeOf(g, .85) : g, 14); X.fillStyle = '#e9e4da'; for (let i = -1; i <= 1; i++) { X.beginPath(); X.arc(i * 26, 262, 12, 0, 7); X.fill(); } X.restore(); }
  X.strokeStyle = INK; X.lineWidth = 12; X.beginPath(); X.moveTo(-370, -450); X.quadraticCurveTo(-430, -340 + Math.sin(ph * 2) * 20, -410, -260); X.stroke();   // tail
  const body = ell(-40, -470, 360, 250); part(body, g, { dx: -50, dy: -40, k: .82 });
  if (o.cloth !== false) { const c = new Path2D(); c.moveTo(-210, -690); c.lineTo(150, -690); c.lineTo(170, -420); c.quadraticCurveTo(-20, -380, -230, -420); c.closePath(); part(c, o.cloth || '#b4262b', { dx: -20, dy: -20 }); X.strokeStyle = '#f1c14b'; X.lineWidth = 14; X.beginPath(); X.moveTo(170, -440); X.quadraticCurveTo(-20, -400, -228, -440); X.stroke(); }
  const head = ell(330, -560, 175, 165); part(head, g, { dx: -30, dy: -30, k: .84 });
  const tr = Math.sin(ph * .9) * 14, trunk = new Path2D(); trunk.moveTo(420, -520); trunk.quadraticCurveTo(540, -420, 520 + tr, -200); trunk.quadraticCurveTo(515 + tr, -150, 560 + tr * 1.2, -140); trunk.lineTo(560 + tr * 1.2, -100); trunk.quadraticCurveTo(470 + tr, -120, 460 + tr, -220); trunk.quadraticCurveTo(470, -380, 370, -450); trunk.closePath(); part(trunk, g, { dx: -20, dy: 0 });
  const tusk = new Path2D(); tusk.moveTo(400, -440); tusk.quadraticCurveTo(470, -330, 560, -360); tusk.quadraticCurveTo(470, -360, 430, -470); tusk.closePath(); inked(tusk, '#f6f1e4', 10);
  const ear = new Path2D(), ew = Math.sin(ph * .5) * 10; ear.moveTo(260, -680); ear.quadraticCurveTo(130 - ew, -700, 120 - ew, -560); ear.quadraticCurveTo(120 - ew, -400, 250, -420); ear.closePath(); part(ear, shadeOf(g, .92), { dx: 20, dy: 0, k: .85 });
  X.fillStyle = 'rgba(240,140,140,.5)'; X.beginPath(); X.ellipse(180 - ew, -560, 40, 80, 0, 0, 7); X.fill();
  inked(ell(380, -610, 20, 24), '#fff', 8); X.fillStyle = INK; X.beginPath(); X.arc(386, -606, 11, 0, 7); X.fill();
  if (o.rider) { X.save(); X.translate(-30, -560); X.scale(.62, .62); X.save(); X.beginPath(); X.rect(-400, -1300, 800, 1060); X.clip(); drawToon(o.rider, { mood: o.riderMood || 'smug', armL: [30, 30], armR: [150, 20], itemR: 'sword', look: [1, 0] }, t); X.restore(); X.restore(); }
  X.restore();
}
// a column of elephants walking along a lon/lat route, spaced in screen pixels
export function elephants(route, o = {}) {
  const n = o.count || 5;
  return add({ kind: 'elephants', t0: when(o.at), t1: o.until != null ? when(o.until) : null, z: o.z ?? 7, sfx: o.sfx,
    draw(t) { const a = clamp((t - this.t0) / .4), out = this.t1 == null ? 0 : clamp((t - this.t1) / .35); if (a <= 0 || out >= 1) return;
      const s = route.map(p => P(p[0], p[1])); const cum = [0]; for (let i = 1; i < s.length; i++) cum.push(cum[i - 1] + Math.hypot(s[i][0] - s[i - 1][0], s[i][1] - s[i - 1][1])); const L = cum[cum.length - 1];
      const at = d => { d = clamp(d, 0, L); let i = 1; while (i < cum.length - 1 && cum[i] < d) i++; const u = (d - cum[i - 1]) / Math.max(1e-6, cum[i] - cum[i - 1]); return [lerp(s[i - 1][0], s[i][0], u), lerp(s[i - 1][1], s[i][1], u), s[i][0] - s[i - 1][0]]; };
      const prog = EASE.sine(clamp((t - this.t0) / (o.dur || 4))) * L, sp = (o.spacing || 70), sz = (o.size || 90) / 1000;
      for (let k = n - 1; k >= 0; k--) { const d = prog - k * sp; if (d < -sp * .5) continue; const [x, y, dx] = at(d), pop = clamp((d + sp * .5) / (sp * .5));
        X.save(); X.translate(x, y); const sc = sz * EASE.back(Math.min(a, pop)) * (1 - EASE.in(out)); X.scale(sc * (dx < 0 ? -1 : 1), sc);
        drawElephant(t, { seed: k * 1.7, rider: k === 0 ? o.rider : null, speed: t < this.t0 + (o.dur || 4) ? 7 : 0 }); X.restore(); }
    } });
}

// ------------------------------------------------------------------ props (code-drawn, 1000-unit box, base at y=0)
export const PROPS = {
  wall(t, o) {   // stone wall that builds up block by block (o.k 0..1)
    const rows = 4, cols = 7, bw = 150, bh = 80, k = o.k ?? 1; let n = 0;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols - (r % 2 ? 1 : 0); c++) { const i = r * cols + c, show = clamp(k * rows * cols - i); n++; if (show <= 0) continue;
      const x = -cols * bw / 2 + c * bw + (r % 2 ? bw / 2 : 0), y = -(r + 1) * bh - (1 - EASE.out(show)) * 120; X.globalAlpha = clamp(show * 3);
      part(rrect(x + 4, y + 4, bw - 8, bh - 8, 12), ['#cdb894', '#bfa67f', '#d7c4a2'][Math.floor(hash(i) * 3)], { dx: -10, dy: -8, lw: 10 }); }
    X.globalAlpha = 1;
  },
  grave(t) { const g = new Path2D(); g.moveTo(-150, 0); g.lineTo(-150, -260); g.arc(0, -260, 150, Math.PI, 0); g.lineTo(150, 0); g.closePath(); part(g, '#9aa3ad', { dx: -24, dy: -10 });
    X.fillStyle = INK; X.font = '64px MapLat'; X.textAlign = 'center'; X.fillText('R.I.P.', 0, -260); X.font = '54px MapLat'; X.fillText('REMUS', 0, -170);
    X.fillStyle = '#4f9a3c'; for (let i = -4; i <= 4; i++) { X.beginPath(); X.moveTo(i * 40 - 14, 0); X.lineTo(i * 40, -40 - hash(i) * 20); X.lineTo(i * 40 + 14, 0); X.fill(); } },
  sign(t, o) { inked(rrect(-20, -520, 40, 520, 10), '#8a5a2b', 12); const b = rrect(-260, -560, 520, 200, 26); part(b, '#e9c98b', { dx: -20, dy: -10 });
    X.fillStyle = '#b4262b'; X.font = '150px MapSerifB'; X.textAlign = 'center'; X.textBaseline = 'middle'; X.fillText(o.text || 'ROMA', 0, -452); },
  flames(t, o) {   // flickering fire, base at 0
    const n = o.n || 7; for (let layer = 0; layer < 3; layer++) { const c = ['#e2401c', '#ff8a1f', '#ffd23f'][layer];
      for (let i = 0; i < n; i++) { const x = (i - (n - 1) / 2) * 90 * (1 - layer * .2), h = (260 + hash(i + layer * 9) * 220) * (1 - layer * .28) * (1 + .18 * Math.sin(t * 13 + i * 2.1 + layer));
        const f = new Path2D(); f.moveTo(x - 70, 0); f.quadraticCurveTo(x - 80, -h * .5, x + Math.sin(t * 9 + i) * 30, -h); f.quadraticCurveTo(x + 80, -h * .5, x + 70, 0); f.closePath(); X.fillStyle = c; X.fill(f); } }
    X.fillStyle = 'rgba(60,50,50,.35)'; for (let i = 0; i < 6; i++) { const u = (t * .6 + i / 6) % 1; X.beginPath(); X.arc(Math.sin(i * 3 + t) * 80, -400 - u * 500, 60 + u * 90, 0, 7); X.globalAlpha = (1 - u) * .8; X.fill(); } X.globalAlpha = 1;
  },
  swords(t) {   // crossed swords battle badge
    inked(ell(0, -200, 190, 190), '#b4262b', 14); X.save(); X.translate(0, -200); for (const a of [-45, 45]) { X.save(); X.rotate(a * D); X.translate(0, 150); X.scale(.62, .62); ITEMS.sword({ itemRot: 180 }); X.restore(); } X.restore();
    for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5 + t * 2; X.strokeStyle = '#ffd23f'; X.lineWidth = 12; X.beginPath(); X.moveTo(Math.cos(a) * 220, -200 + Math.sin(a) * 220); X.lineTo(Math.cos(a) * 270, -200 + Math.sin(a) * 270); X.stroke(); }
  },
  shield(t) { X.save(); X.translate(0, -200); X.scale(1.1, 1.1); ITEMS.shield({}); X.restore(); },
  dagger(t) { X.save(); X.translate(0, -420); X.scale(1.6, 1.6); ITEMS.dagger({ itemRot: 0 }); X.restore(); },
  boot(t) {   // a leg in a Roman sandal, kicking from the left (pivot at the hip, off to the left)
    X.save(); limb(-700, -120, -120, -40, 130, '#e0a77c'); const b = new Path2D(); b.moveTo(-170, -120); b.quadraticCurveTo(40, -140, 80, -50); b.quadraticCurveTo(70, 10, -170, 20); b.closePath(); part(b, '#7a4522', { dx: -20, dy: -10 });
    X.strokeStyle = '#4a2a12'; X.lineWidth = 12; for (let i = 0; i < 4; i++) { X.beginPath(); X.moveTo(-420 + i * 70, -150); X.lineTo(-400 + i * 70, -20); X.stroke(); } X.restore(); },
  person(t, o) {   // a simple person icon (for "1 in 4")
    inked(ell(0, -300, 70, 70), o.c || '#cfd5dd', 12); const b = new Path2D(); b.moveTo(-110, 0); b.quadraticCurveTo(-110, -200, 0, -210); b.quadraticCurveTo(110, -200, 110, 0); b.closePath(); inked(b, o.c || '#cfd5dd', 12);
    if (o.wreath) for (let i = 0; i < 8; i++) { const a = Math.PI * (1.08 + i * .12); X.save(); X.translate(Math.cos(a) * 74, -300 + Math.sin(a) * 70); X.rotate(a + Math.PI / 2); inked(ell(0, 0, 10, 22), '#3f9b3a', 6); X.restore(); } },
};
// prop on the map or screen: prop(pt|{x,y}, 'flames', {at, until, size (px of the 1000 box), ...})
export function prop(pt, name, o = {}) {
  let k0 = null;
  return add({ kind: 'prop', t0: when(o.at ?? 0), t1: o.until != null ? when(o.until) : null, z: o.z ?? 7, sfx: o.sfx ?? 'pop',
    draw(t) { const a = clamp((t - this.t0) / .4), out = this.t1 == null ? 0 : clamp((t - this.t1) / .3); if (a <= 0 || out >= 1) return;
      const [x, y, f] = Array.isArray(pt) ? P(...pt) : [pt.x, pt.y, true]; if (!f) return; if (k0 === null) k0 = kOf(camAt(this.t0).span);
      const zoom = o.anchor ? Math.pow(cam_().k / k0, .6) : 1, s = (o.size || 200) / 1000 * (o.noPop ? 1 : EASE.back(a)) * (1 - EASE.in(out)) * zoom;
      X.save(); X.translate(x, y + (o.bob ? Math.sin(t * 3) * 6 : 0)); X.rotate((o.rotate || 0) * D); X.scale(s, s); if (o.noPop) X.globalAlpha = clamp(a * 2) * (1 - out);
      PROPS[name](t, { ...o, k: o.k ? kv(o.k, t, 1) : 1 }); X.restore(); } });
}

// ------------------------------------------------------------------ roads spreading from a hub, one generation after another
export function roads(cities, edges, o = {}) {
  const hub = o.hub, G = {}; for (const [a, b] of edges) { (G[a] = G[a] || []).push(b); (G[b] = G[b] || []).push(a); }
  const depth = { [hub]: 0 }, q = [hub]; while (q.length) { const c = q.shift(); for (const n of G[c] || []) if (depth[n] == null) { depth[n] = depth[c] + 1; q.push(n); } }
  const E = edges.map(([a, b, sea]) => { const [p, c] = depth[a] <= depth[b] ? [a, b] : [b, a]; return { p, c, d: depth[p], sea }; });
  const maxD = Math.max(...E.map(e => e.d)) + 1;
  return add({ kind: 'roads', t0: when(o.at), t1: o.until != null ? when(o.until) : null, z: o.z ?? 3, sfx: o.sfx,
    draw(t) { const out = this.t1 == null ? 0 : clamp((t - this.t1) / .4); if (t < this.t0 || out >= 1) return; const per = (o.dur || 3) / maxD;
      X.save(); X.globalAlpha = 1 - out; X.lineCap = 'round'; X.lineJoin = 'round';
      const flowT = o.flow != null ? when(o.flow) : 1e9;
      for (const pass of [0, 1, 2]) for (const e of E) { const u = EASE.out(clamp((t - this.t0 - e.d * per) / per)); if (u <= 0) continue;
        const A = cities[e.p], B = cities[e.c], mid = [(A[0] + B[0]) / 2 + (B[1] - A[1]) * .08, (A[1] + B[1]) / 2 - (B[0] - A[0]) * .08];
        const pts = []; for (let i = 0; i <= 16; i++) { const s = i / 16 * u, a1 = [lerp(A[0], mid[0], s), lerp(A[1], mid[1], s)], b1 = [lerp(mid[0], B[0], s), lerp(mid[1], B[1], s)]; pts.push(P(lerp(a1[0], b1[0], s), lerp(a1[1], b1[1], s))); }
        X.beginPath(); pts.forEach(([x, y], i) => i ? X.lineTo(x, y) : X.moveTo(x, y));
        if (e.sea) { if (pass === 1) { X.setLineDash([6, 12]); X.strokeStyle = 'rgba(255,255,255,.45)'; X.lineWidth = 3; X.stroke(); X.setLineDash([]); } continue; }
        if (pass === 0) { X.strokeStyle = 'rgba(40,20,5,.55)'; X.lineWidth = (o.width || 6) + 6; X.stroke(); }
        if (pass === 1) { X.shadowColor = '#ffcf6a'; X.shadowBlur = 10; X.strokeStyle = '#ffe2a0'; X.lineWidth = o.width || 6; X.stroke(); X.shadowBlur = 0; }
        if (pass === 2 && t > flowT) {   // light running toward the hub
          X.save(); X.globalAlpha = clamp((t - flowT) / .4) * (1 - out); X.setLineDash([10, 40]); X.lineDashOffset = -(t - flowT) * 80; X.beginPath(); [...pts].reverse().forEach(([x, y], i) => i ? X.lineTo(x, y) : X.moveTo(x, y)); X.strokeStyle = '#fff'; X.lineWidth = (o.width || 6) * .6; X.stroke(); X.restore(); }
        if (pass === 1 && u >= 1) { const [x, y] = P(...B); X.fillStyle = '#fff'; X.strokeStyle = INK; X.lineWidth = 3; X.beginPath(); X.arc(x, y, 5, 0, 7); X.fill(); X.stroke(); }
      }
      X.restore(); } });
}

// ------------------------------------------------------------------ empire area: spreads from a point, split/recolour by meridian
// empire(rings, {at, from:[lon,lat], dur, color, until, split:{lon, at, west:'#7d7f86', crack:true}})
export function empire(rings, o = {}) {
  return add({ kind: 'empire', t0: when(o.at), t1: o.until != null ? when(o.until) : null, z: o.z ?? 1.2, sfx: o.sfx,
    draw(t) { const a = clamp((t - this.t0) / (o.dur || 1.6)), out = this.t1 == null ? 0 : clamp((t - this.t1) / .5); if (a <= 0 || out >= 1) return;
      const p = new Path2D(); for (const r of rings) { r.forEach(([lo, la], i) => { const [x, y] = P(lo, la); i ? p.lineTo(x, y) : p.moveTo(x, y); }); p.closePath(); }
      const [cx, cy] = P(...o.from), R = EASE.io(a) * 2600;
      const sp = o.split, sk = sp ? clamp((t - when(sp.at)) / .9) : 0;
      const half = (west) => { const q = new Path2D(); const L = sp.lon, pts = west ? [[L, 70], [-30, 70], [-30, 15], [L, 15]] : [[L, 15], [70, 15], [70, 70], [L, 70]];
        const line = []; for (let la = 70; la >= 15; la -= 2.5) line.push([L + (la < 38 ? 0 : 0), la]); pts.forEach((pp, i) => { const [x, y] = P(...pp); i ? q.lineTo(x, y) : q.moveTo(x, y); }); q.closePath(); return q; };
      const paint = (color, clip) => { X.save(); if (clip) X.clip(clip);
        X.save(); X.globalCompositeOperation = 'color'; X.fillStyle = color; X.globalAlpha = .85; X.fill(p, 'evenodd'); X.restore();
        X.save(); X.globalCompositeOperation = 'multiply'; X.fillStyle = color; X.globalAlpha = .55; X.fill(p, 'evenodd'); X.restore();
        X.save(); X.fillStyle = color; X.globalAlpha = .18; X.fill(p, 'evenodd'); X.restore(); X.restore(); };
      X.save(); X.globalAlpha = 1 - out; X.beginPath(); X.arc(cx, cy, R, 0, 7); X.clip();
      X.save(); X.shadowColor = 'rgba(0,0,0,.5)'; X.shadowBlur = 24; X.shadowOffsetY = 8; X.fillStyle = 'rgba(0,0,0,.12)'; X.fill(p, 'evenodd'); X.restore();
      const col = o.color || '#9b1c2e';
      if (sk > 0) { paint(col, half(false)); X.save(); X.clip(half(true)); paint(col, null); X.globalAlpha = sk; paint(sp.west || '#5b5f68', null);
          if (sp.crack) { X.clip(p, 'evenodd'); X.strokeStyle = 'rgba(20,10,10,.8)'; X.lineWidth = 4; for (let i = 0; i < 9; i++) { let [x, y] = P(-6 + hash(i) * 24, 36 + hash(i + 5) * 16); X.beginPath(); X.moveTo(x, y); for (let j = 0; j < 6 * sk; j++) { x += (hash(i * 9 + j) - .5) * 90; y += (hash(i * 7 + j + 3) - .3) * 70; X.lineTo(x, y); } X.stroke(); } }
          X.restore(); }
      else paint(col, null);
      X.lineJoin = 'round'; X.lineWidth = 3.5; X.strokeStyle = 'rgba(255,240,220,.9)'; X.stroke(p);
      if (sp && sk > 0) { X.save(); X.globalAlpha = sk; X.setLineDash([14, 10]); X.lineWidth = 5; X.strokeStyle = '#fff'; X.beginPath(); for (let la = 52; la >= 29; la -= 1) { const [x, y] = P(sp.lon, la); la === 52 ? X.moveTo(x, y) : X.lineTo(x, y); } X.stroke(); X.restore(); }
      // bright rim on the spreading front
      if (a < 1) { X.globalCompositeOperation = 'lighter'; X.strokeStyle = 'rgba(255,200,160,.5)'; X.lineWidth = 30; X.beginPath(); X.arc(cx, cy, R, 0, 7); X.stroke(); }
      X.restore(); } });
}

// ------------------------------------------------------------------ painted scene with its own camera: stage({at, until, enter, exit, bg(t), draw(t), cam:[[t,[x,y,zoom]]]})
const GRAIN = document.createElement('canvas'); GRAIN.width = 540; GRAIN.height = 960; { const g = GRAIN.getContext('2d'), im = g.createImageData(540, 960); for (let i = 0; i < im.data.length; i += 4) { const v = 128 + (hash(i * .37) - .5) * 60; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 26; } g.putImageData(im, 0, 0); }
export function stage(o) {
  const t0 = when(o.at), t1 = when(o.until);
  const it = add({ kind: 'scene', t0, t1, z: 50, sfx: o.sfx, cover: true,
    draw(t) {
      if (t < t0 - .001 || t > t1 + .2) return;
      const ein = clamp((t - t0) / .3), eout = clamp((t - t1) / .2);
      X.save();
      const zin = o.enter === 'whip' ? 1 : lerp(1.4, 1, EASE.out(ein)), zo = o.exit === 'zoom' ? lerp(1, 1.7, EASE.in(eout)) : 1;
      const wx = o.enter === 'whip' ? (1 - EASE.out(ein)) * W * (o.whipDir || 1) : 0, wo = o.exit === 'whip' ? -EASE.in(eout) * W * (o.whipDir || 1) : 0;
      X.globalAlpha = o.enter === 'whip' ? 1 : clamp(ein * 2.5); if (eout > 0 && o.exit !== 'whip') X.globalAlpha *= 1 - eout;
      const [cx, cy, cz] = kv(o.cam, t, [540, 960, 1]);
      X.translate(W / 2 + wx + wo, H / 2); X.scale(zin * zo * cz, zin * zo * cz); X.translate(-cx, -cy);
      o.bg(t); o.draw(t);
      X.restore();
      X.save(); X.globalAlpha = (o.enter === 'whip' ? 1 : clamp(ein * 2.5)) * (1 - eout); X.globalCompositeOperation = 'overlay'; X.drawImage(GRAIN, 0, 0, W, H); X.restore();
    } });
  if (o.enter) { transition(t0, o.enter === 'whip' ? 'whip' : 'zoom', { dur: .36, dir: o.whipDir }); if (o.sound !== false) cue(t0, 'whoosh'); }
  if (o.exit) { transition(t1, o.exit === 'whip' ? 'whip' : 'zoom', { dur: .36, dir: o.whipDir }); if (o.sound !== false && o.exit !== 'whip') cue(t1, 'whoosh'); }
  return it;
}
// speech bubble drawn in code, for use inside stage draw(): bubble(t, {at, until, x, y, text, size, tail:'down'|'left'|'right'})
export function bubble(t, o) {
  const k = clamp((t - when(o.at)) / .25), out = o.until != null ? clamp((t - when(o.until)) / .15) : 0; if (k <= 0 || out >= 1) return;
  const sz = o.size || 60; X.save(); X.font = `${sz}px MapLat`; const lines = o.text.split('\n'), w = Math.max(...lines.map(l => X.measureText(l).width)) + sz * 1.4, h = lines.length * sz * 1.2 + sz * .9;
  X.translate(o.x, o.y); X.scale(EASE.back(k), EASE.back(k)); X.globalAlpha = 1 - out; X.fillStyle = '#fff'; X.strokeStyle = INK; X.lineWidth = 9; X.beginPath(); X.roundRect(-w / 2, -h / 2, w, h, h / 2.2);
  const tx = o.tail === 'left' ? -w * .25 : o.tail === 'right' ? w * .25 : 0; X.moveTo(tx - 24, h / 2 - 2); X.lineTo(tx + (o.tail === 'left' ? -40 : o.tail === 'right' ? 40 : 6), h / 2 + 60); X.lineTo(tx + 26, h / 2 - 2); X.fill(); X.stroke();
  lines.forEach((l, i) => strokeText(0, (i - (lines.length - 1) / 2) * sz * 1.2 + sz * .06, l, `${sz}px MapLat`, INK, null)); X.restore();
}
// scene painting helpers
export function sky(top, bottom, y0 = -400, y1 = 1400) { const g = X.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, top); g.addColorStop(1, bottom); X.fillStyle = g; X.fillRect(-1000, -1000, 3080, 4000); }
export function cloud(x, y, s, t) { X.save(); X.translate(x + t * 12, y); X.scale(s, s); X.fillStyle = 'rgba(255,255,255,.92)'; X.beginPath(); for (const [cx, cy, r] of [[-90, 10, 60], [-30, -20, 80], [50, -5, 70], [110, 15, 50], [0, 25, 70]]) { X.moveTo(cx + r, cy); X.arc(cx, cy, r, 0, 7); } X.fill(); X.fillStyle = 'rgba(200,215,235,.6)'; X.fillRect(-150, 30, 300, 40); X.restore(); }
export function hill(x, y, w, h, c, k = 1) {   // grows from the ground with k (0..1)
  if (k <= 0) return; const hh = h * EASE.back(k), p = new Path2D(); p.moveTo(x - w / 2, y); p.bezierCurveTo(x - w * .3, y - hh * 1.05, x + w * .3, y - hh * 1.05, x + w / 2, y); p.closePath();
  X.save(); X.fillStyle = c; X.fill(p); X.clip(p); X.fillStyle = shadeOf(c, .84); X.beginPath(); X.ellipse(x + w * .3, y, w * .4, hh * 1.1, 0, 0, 7); X.fill(); X.fillStyle = shadeOf(c, 1.12); X.beginPath(); X.ellipse(x - w * .18, y - hh * .78, w * .16, hh * .12, -.2, 0, 7); X.fill(); X.restore();
  X.lineWidth = 9; X.strokeStyle = INK; X.stroke(p);
}
export function column(x, y, h, c = '#efe6d6') {   // marble column
  inked(rrect(x - 55, y - h, 110, h, 8), c, 10); X.fillStyle = 'rgba(150,130,110,.25)'; for (let i = -2; i <= 2; i++) X.fillRect(x + i * 20 - 4, y - h + 30, 8, h - 60);
  inked(rrect(x - 80, y - h - 40, 160, 46, 10), c, 10); inked(rrect(x - 80, y - 40, 160, 40, 10), c, 10);
}
// big centred count badge: "×23"
export function counter(text, o = {}) {
  return add({ kind: 'counter', t0: when(o.at), t1: o.until != null ? when(o.until) : null, z: o.z ?? 60, sfx: o.sfx,
    draw(t) { const a = clamp((t - this.t0) / .35), out = this.t1 == null ? 0 : clamp((t - this.t1) / .3); if (a <= 0 || out >= 1) return;
      let s = text; if (o.count) { const v = Math.round(lerp(o.count.from ?? 0, o.count.to, EASE.out(clamp((t - when(o.count.at ?? this.t0)) / (o.count.dur || 1))))); s = text.replace('#', v.toLocaleString('en-US')); }
      const pulse = 1;
      X.save(); X.globalAlpha = 1 - out; X.translate(o.x ?? 540, o.y ?? 420); X.rotate((o.rotate ?? -4) * D); X.scale(EASE.back(a) * pulse, EASE.back(a) * pulse);
      X.shadowColor = 'rgba(0,0,0,.45)'; X.shadowBlur = 20; X.shadowOffsetY = 8; strokeText(0, 0, s, `${o.size || 170}px MapLat`, o.color || '#ffd23f', INK, 22); X.restore(); } });
}

// territory of a power: polygons in lon/lat clipped to the real coastline of the given countries (white flash, then colour)
import { countryPath, country } from './map.js';
export function domain(isos, polys, o = {}) {
  const cs = isos.map(i => country(i));
  return add({ kind: 'domain', t0: when(o.at), t1: o.until != null ? when(o.until) : null, z: o.z ?? 1.25, sfx: o.sfx,
    draw(t) { const a = clamp((t - this.t0) / .6), out = this.t1 == null ? 0 : clamp((t - this.t1) / .4); if (a <= 0 || out >= 1) return;
      const land = countryPath(cs).p, q = new Path2D(); for (const r of polys) { r.forEach((pp, i) => { const [x, y] = P(...pp); i ? q.lineTo(x, y) : q.moveTo(x, y); }); q.closePath(); }
      const c = o.color || '#e3901e', wk = 1 - EASE.out(clamp((t - this.t0 - .08) / .5));
      X.save(); X.globalAlpha = (1 - out) * clamp(a * 4); X.clip(q); X.clip(land, 'nonzero');
      X.save(); X.globalCompositeOperation = 'color'; X.globalAlpha *= .85; X.fillStyle = c; X.fill(land); X.restore();
      X.save(); X.globalCompositeOperation = 'multiply'; X.globalAlpha *= .5 * (1 - wk); X.fillStyle = c; X.fill(land); X.restore();
      X.save(); X.globalAlpha *= .2; X.fillStyle = c; X.fill(land); X.restore();
      if (wk > 0) { X.globalAlpha *= wk * .85; X.fillStyle = '#fff8f0'; X.fill(land); }
      X.restore();
      X.save(); X.globalAlpha = (1 - out) * clamp(a * 2); X.clip(q); X.lineJoin = 'round'; X.lineWidth = 3; X.strokeStyle = 'rgba(255,255,255,.85)'; X.stroke(land); X.restore();
      if (o.label) { const [x, y] = P(...o.labelAt); X.save(); X.globalAlpha = 1 - out; const la = clamp((t - this.t0 - .3) / .4); X.translate(x, y); X.scale(lerp(.6, 1, EASE.back(la)), lerp(.6, 1, EASE.back(la))); X.globalAlpha *= clamp(la * 2);
        strokeText(0, 0, o.label, `${o.labelSize || 64}px MapSerifB`, '#fff', 'rgba(0,0,0,.6)', 12); X.restore(); }
    } });
}
// gentle snowfall over the frame
export function snow(t0, t1, o = {}) {
  return add({ kind: 'snow', t0: when(t0), t1: when(t1), z: o.z ?? 9,
    draw(t) { const a = clamp((t - this.t0) / .5) * (1 - clamp((t - this.t1) / .5)); if (a <= 0) return; X.save(); X.globalAlpha = a * .9; X.fillStyle = '#fff';
      for (let i = 0; i < 140; i++) { const x = (hash(i) * W + Math.sin(t * 1.3 + i) * 30) % W, y = (hash(i + 77) * H + t * (120 + hash(i + 5) * 160)) % H, r = 3 + hash(i + 9) * 6; X.beginPath(); X.arc(x, y, r, 0, 7); X.fill(); } X.restore(); } });
}
// screen-space colour wash (e.g. a red pulse on "murder")
export function wash(at, o = {}) {
  return add({ kind: 'wash', t0: when(at), t1: null, z: o.z ?? 9.6,
    draw(t) { const u = (t - this.t0) / (o.dur || .9); if (u < 0 || u > 1) return; const k = Math.sin(Math.PI * Math.min(1, u * 2.2)) * (1 - u * .4);
      const g = X.createRadialGradient(W / 2, H * .45, H * .15, W / 2, H * .45, H * .75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, o.color || 'rgba(150,0,10,.85)');
      X.save(); X.globalAlpha = k; X.fillStyle = g; X.fillRect(0, 0, W, H); X.restore(); } });
}
