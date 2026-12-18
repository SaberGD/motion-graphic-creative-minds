// Maven Map v2 example (rome-en): "Rome started with a murder" (English, Kokoro am_adam, ~70 s). Cast, props and scenes are code-drawn (toon.js).
import { cam, region, river, atlasName, pin, label, path, captions, end, T, start, add, X, W, H, clamp, lerp, EASE, strokeText, ping, title, dim, cue } from './map.js';
import { area, loadArea, slamYear, heroName, transition } from './v2.js';
import { drawElephant } from './toon.js';
import { stage, drawActor, mapActor, prop, PROPS, elephants, roads, empire, domain, snow, wash, counter, sky, hill, cloud, column, kv, shadeOf } from './toon.js';
import { CAST } from './cast.js';

const ROMAN = await loadArea('kit/history/roman_117.geojson');
const ROME = [12.49, 41.89], CARTHAGE = [10.32, 36.85], RUBI = [12.33, 44.06], CONST = [28.98, 41.01];
const Z = 60;   // above the cartoon scenes

captions({ style: 'clean', y: 1500, size: 56 });

// ---------------------------------------------------------------- camera (no space: we start over Italy)
cam(0, { lon: 16, lat: 42.5, span: 44 });
cam(T('And'), { lon: 15, lat: 42.3, span: 36, ease: 'sine' });
cam(T('murder'), { lon: ROME[0], lat: ROME[1] + .2, span: 6.5, ease: 'io' });
cam(T('Seven'), { lon: ROME[0], lat: ROME[1], span: .9, ease: 'in' });                    // dive into the scene
cam(T('About') - .06, { lon: ROME[0], lat: ROME[1] + .35, span: 3.4, ease: 'linear' });  // out of the scene
cam(T('king.end'), { lon: ROME[0], lat: ROME[1] + .3, span: 2.9, ease: 'sine' });
cam(T('year.end'), { lon: ROME[0], lat: ROME[1] + .3, span: 2.6, ease: 'sine' });
cam(T('Carthage') - .1, { lon: 7.5, lat: 39.4, span: 24, ease: 'io' });
cam(T('218'), { lon: 6.5, lat: 39.8, span: 22, ease: 'sine' });
cam(T('Spain'), { lon: 1.8, lat: 41.4, span: 15, ease: 'io' });
cam(T('elephants'), { lon: 7.2, lat: 44.0, span: 13, ease: 'io' });
cam(T('crushed'), { lon: 11.6, lat: 42.6, span: 13, ease: 'io' });
cam(T('never'), { lon: 12.6, lat: 42.2, span: 12, ease: 'sine' });
cam(T('burned') - .05, { lon: CARTHAGE[0], lat: CARTHAGE[1] + .25, span: 3.0, ease: 'io' });
cam(T('ground.end'), { lon: CARTHAGE[0], lat: CARTHAGE[1] + .25, span: 2.7, ease: 'sine' });
cam(T('49') + .1, { lon: 11.3, lat: 41.0, span: 11, ease: 'io' });
cam(T('Julius') - .1, { lon: RUBI[0], lat: RUBI[1] + .02, span: 1.5, ease: 'io' });
cam(T('Rubicon.end'), { lon: RUBI[0] + .04, lat: RUBI[1] - .02, span: 1.25, ease: 'sine' });
cam(T('Then#2'), { lon: ROME[0], lat: ROME[1] + .3, span: 6, ease: 'linear' });
cam(T('stone.end'), { lon: 17, lat: 43, span: 44, ease: 'io' });
cam(T('Rome#6.end'), { lon: 15, lat: 43, span: 40, ease: 'sine' });
cam(T('Iraq.end'), { lon: 17, lat: 43.5, span: 52, ease: 'io' });
cam(T('fell'), { lon: 15, lat: 42, span: 46, ease: 'sine' });
cam(T('Constantinople'), { lon: CONST[0] - 1, lat: CONST[1] + .5, span: 15, ease: 'io' });
cam(T('1453.end'), { lon: CONST[0] - 1, lat: CONST[1] + .5, span: 13.5, ease: 'sine' });
cam(T('From#3') + .1, { lon: ROME[0], lat: ROME[1] + .8, span: 8, ease: 'io' });
cam(T('years#4.end') + 1.3, { lon: ROME[0], lat: ROME[1] + .8, span: 7.2, ease: 'sine' });

// ---------------------------------------------------------------- 1. hook
empire(ROMAN, { at: 0, from: ROME, dur: 1.0, color: '#a3162b', until: T('And') + .2 });
pin(ROME, { at: T('And'), until: T('murder') - .08, label: 'ROME', size: 1.4, labelSize: 58, sfx: 'pin' });
counter('2,000 YEARS', { at: T('2,000'), until: T('murder') - .1, y: 400, size: 150, color: '#ffd23f', sfx: 'slam' });
prop({ x: 540, y: 980 }, 'dagger', { at: T('murder') - .05, until: T('Seven') - .2, size: 1500, rotate: 0, sfx: 'stamp' });
wash(T('murder') - .02, { dur: 1.0 });

// ---------------------------------------------------------------- 2. the seven hills, the wall, Remus (scene 1)
const HILLS = [[110, 330, 210], [260, 300, 260], [420, 330, 230], [580, 300, 290], [740, 320, 240], [890, 300, 270], [1030, 300, 210]];
const tiber = (t, k) => { if (k <= 0) return; X.save(); X.beginPath(); X.rect(-200, 0, 1480 * k, 2000); X.clip();
  const r = new Path2D(); r.moveTo(-200, 1180); r.bezierCurveTo(200, 1120, 420, 1300, 640, 1240); r.bezierCurveTo(860, 1180, 980, 1260, 1300, 1220); r.lineTo(1300, 1300); r.bezierCurveTo(980, 1340, 860, 1260, 640, 1320); r.bezierCurveTo(420, 1380, 200, 1200, -200, 1260); r.closePath();
  X.fillStyle = '#4aa8e0'; X.fill(r); X.lineWidth = 9; X.strokeStyle = '#2a1c15'; X.stroke(r);
  X.save(); X.clip(r); X.strokeStyle = 'rgba(255,255,255,.55)'; X.lineWidth = 6; X.setLineDash([40, 70]); X.lineDashOffset = -t * 60; X.beginPath(); X.moveTo(-200, 1220); X.bezierCurveTo(200, 1160, 420, 1340, 640, 1280); X.bezierCurveTo(860, 1220, 980, 1300, 1300, 1260); X.stroke(); X.restore(); X.restore(); };
const fields = (t, hillK) => {
  sky('#7cc4f2', '#ffe7bf', 0, 1150);
  X.fillStyle = '#fff3c4'; X.beginPath(); X.arc(840, 420, 90, 0, 7); X.fill(); X.fillStyle = 'rgba(255,240,180,.35)'; X.beginPath(); X.arc(840, 420, 150, 0, 7); X.fill();
  cloud(200, 300, 1, t); cloud(700, 220, .8, t); cloud(1000, 520, .7, t);
  X.fillStyle = '#9cc7a0'; X.beginPath(); X.moveTo(-100, 1120); for (let x = -100; x <= 1200; x += 60) X.lineTo(x, 1040 + Math.sin(x * .013) * 30); X.lineTo(1200, 1200); X.lineTo(-100, 1200); X.fill();
  HILLS.forEach(([x, w, h], i) => hill(x, 1150, w + 40, h, ['#6db04f', '#5ea345', '#79bb58'][i % 3], hillK(i)));
  X.fillStyle = '#7fbf55'; X.fillRect(-300, 1140, 1700, 1000); X.fillStyle = 'rgba(70,120,40,.35)'; for (let i = 0; i < 60; i++) { const x = (i * 97) % 1300 - 100, y = 1400 + (i * 53) % 500; X.beginPath(); X.moveTo(x - 10, y); X.lineTo(x, y - 30); X.lineTo(x + 10, y); X.fill(); }
};
const S1a = T('Seven') - .22, S1b = T('killed') + .02, S2b = T('About') - .06;
const romulus = { spec: CAST.romulus, x: 330, y: 1680, size: 640, seed: 1, at: T('Romulus'),
  jump: [{ at: T('Romulus'), dur: .35, h: 60 }],
  mood: [[0, 'happy'], [T('jumped') + .3, 'shock'], [T('So'), 'angry']], talk: [],
  look: [[0, [0, 0]], [T('Remus'), [1, 0]], [T('jumped') + .2, [1, -.6]], [T('jumped') + .6, [-1, 0]], [T('So'), [0, 0]]],
  armR: [[T('built'), [20, 10]], [T('built') + .2, [70, 60]], [T('built') + .4, [30, 20]], [T('built') + .6, [70, 60]], [T('wall'), [30, 20]], [T('here'), [70, 60]], [T('here.end'), [20, 10]], [T('So'), [20, 10]], [T('Romulus#2'), [160, -10]]],
  itemR: [[0, 'trowel'], [T('So'), 'sword']], armL: [[T('So'), [8, 6]], [T('So') + .3, [40, 60]]] };
const remus = { spec: CAST.remus, x: 900, y: 1680, size: 620, seed: 2, at: T('Remus'),
  jump: [{ at: T('jumped'), dur: .8, h: 420, dx: -230 }], mood: [[0, 'laugh']], armL: [[0, [120, 30]]], armR: [[0, [40, 80]], [T('jumped'), [150, 10]]] };
stage({ at: S1a, until: S1b, enter: 'zoom', exit: 'whip', whipDir: -1,
  cam: [[S1a, [540, 1000, 1]], [T('753'), [540, 1000, 1]], [T('Romulus'), [600, 1220, 1.18]], [T('His'), [650, 1200, 1.12]], [T('So'), [420, 1150, 1.3]], [T('killed'), [400, 1120, 1.42]]],
  bg: t => { fields(t, i => clamp((t - (T('Seven') + .05 + i * .09)) / .35)); tiber(t, EASE.io(clamp((t - T('river')) / .9))); },
  draw: t => {
    X.save(); X.translate(690, 1600); X.scale(.55, .55); PROPS.wall(t, { k: clamp((t - T('built')) / (T('here.end') - T('built'))) }); X.restore();
    drawActor(romulus, t); drawActor(remus, t);
    const hk = clamp((t - T('laughing') + .1) / .25); if (hk > 0) { X.save(); X.translate(700, 950); X.rotate(-.12); X.scale(EASE.back(hk), EASE.back(hk)); strokeText(0, 0, 'HA HA!', '110px MapLat', '#ffd23f', '#2a1c15', 18); X.restore(); }
  } });
slamYear('753 BC', { at: T('753'), until: T('Romulus') + .2, y: 380, size: 170, z: Z, color: '#ffd23f', stroke: true });
const romulus2 = { spec: CAST.romulus, x: 380, y: 1640, size: 640, seed: 1, mood: [[0, 'smug'], [T('named'), 'proud']], itemR: [[0, 'hammer']],
  armR: [[S1b, [150, 30]], [T('named'), [150, 30]], [T('named') + .15, [100, 60]], [T('named') + .3, [150, 30]], [T('city') + .1, [100, 60]], [T('after'), [150, 30]], [T('himself'), [100, 60]], [T('himself.end'), [40, 30]]], armL: [[0, [10, 6]]] };
stage({ at: S1b, until: S2b, enter: 'whip', exit: 'zoom', whipDir: -1,
  cam: [[S1b, [560, 1150, 1.15]], [S2b, [560, 1100, 1.08]]],
  bg: t => { fields(t, () => 1); tiber(t, 1); },
  draw: t => {
    X.save(); X.translate(975, 1600); X.scale(.5, .5); PROPS.grave(t); X.restore();
    const sk = clamp((t - T('named')) / .4); if (sk > 0) { X.save(); X.translate(730, 1640); X.scale(.62 * EASE.back(sk), .62 * EASE.back(sk)); PROPS.sign(t, { text: 'ROMA' }); X.restore(); }
    drawActor(romulus2, t);
  } });

// ---------------------------------------------------------------- 3. the last king kicked out, then two consuls a year
slamYear('509 BC', { at: T('250'), until: T('Now') - .1, y: 340, size: 160 });
mapActor({ x: 600, y: 1300 }, { spec: CAST.king, at: T('Romans'), until: T('king.end') + .35, size: 680, mood: [[0, 'smug'], [T('kicked') + .25, 'shock']],
  armR: [[0, [30, 40]]], armL: [[0, [20, 20]], [T('kicked') + .25, [160, 10]]],
  offX: [[T('kicked') + .22, 0], [T('king.end') + .35, 1000]], offY: [[T('kicked') + .22, 0], [T('king.end') + .35, -1300]], spin: [[T('kicked') + .22, 0], [T('king.end') + .35, 540]] });
add({ kind: 'boot', t0: T('kicked') - .1, t1: T('king') + .2, z: 8, sfx: 'punch', draw(t) { const u = (t - this.t0) / (this.t1 - this.t0); if (u < 0 || u > 1) return;
  const sw = u < .35 ? EASE.in(u / .35) : 1 - EASE.out((u - .35) / .65); X.save(); X.translate(lerp(-200, 420, sw), 1240); X.rotate(lerp(-35, 8, sw) * Math.PI / 180); X.scale(.62, .62); PROPS.boot(t); X.restore(); } });
const PAIRS = [[CAST.consulA, CAST.consulB], [CAST.consulC, CAST.consulD], [CAST.consulB, CAST.consulC], [CAST.consulD, CAST.consulA], [CAST.consulA, CAST.consulC]];
const y0 = T('changed'), dy = (T('year.end') - y0) / 4;
PAIRS.forEach(([a, b], i) => {
  const at = i === 0 ? T('two') : y0 + (i - 1) * dy + dy, until = i === PAIRS.length - 1 ? T('Then') - .1 : y0 + i * dy + dy;
  [[a, -190], [b, 190]].forEach(([spec, dx], j) => mapActor(ROME, { spec, at, until: until - .02, size: 520, dx, dy: 140, seed: i * 2 + j, mood: [[0, i ? 'happy' : 'proud']], armR: [[0, [j ? 10 : 60, j ? 6 : 70]]], itemR: [[0, j ? null : 'scroll']] }, { sfx: j ? false : 'pop' }));
});
counter('# BC', { at: T('two'), until: T('Then') - .1, y: 360, size: 150, color: '#ffffff', count: { from: 509, to: 505, at: y0, dur: T('year.end') - y0 } });
label({ x: 540, y: 500 }, 'TWO CONSULS · ONE YEAR', { at: T('consuls'), until: T('Then') - .1, size: 52, pill: '#7a2a8c', z: 8 });

// ---------------------------------------------------------------- 4. Carthage, the rival
region('ITA', { at: T('Then'), until: T('Hannibal'), style: 'red', reveal: 'flash', label: 'ROME', labelAt: [13.2, 42.6], labelSize: 60 });
const CARTH = [[[-9.6, 35.8], [-9.6, 37.6], [-6.5, 38.6], [-3.5, 40.0], [-0.5, 41.2], [1.2, 41.2], [3.6, 40], [3.6, 35.8]], [[2, 35.6], [2, 37.6], [12, 37.6], [12.2, 33.0], [10.2, 33.6], [8.6, 34.5], [6.2, 35.2], [4, 35.5]]];
domain(['ESP', 'DZA', 'TUN', 'LBY'], CARTH, { at: T('Carthage'), until: T('burned') + .2, color: '#e3901e', label: 'CARTHAGE', labelAt: [9.0, 35.9], labelSize: 64, sfx: 'pop' });
title('VS', { at: T('rival'), until: T('218') - .1, pt: [9.6, 39.6], size: 150, color: '#ffd23f', z: 9, sfx: 'slam' });

// ---------------------------------------------------------------- 5. Hannibal over the Alps
slamYear('218 BC', { at: T('218'), until: T('Hannibal') + .5, y: 330, size: 170 });
const ROUTE = [[-0.98, 37.6], [0.2, 39.4], [0.9, 40.8], [2.2, 41.6], [2.9, 42.5], [3.6, 43.4], [4.6, 43.9], [5.6, 44.8], [6.9, 45.2], [7.7, 45.05], [9.6, 45.0], [10.9, 44.0], [12.1, 43.2], [13.6, 42.2], [16.13, 41.3]];
const E0 = T('marched') - .3, ED = T('never') - E0;
path(ROUTE, { at: E0, dur: ED, color: '#ffb02e', width: 7, dash: [16, 12], flow: 40, until: T('burned'), glow: false });
elephants(ROUTE, { at: E0, dur: ED, until: T('burned') - .1, count: 5, spacing: 62, size: 118, rider: CAST.hannibal });
pin(ROUTE[0], { at: T('Hannibal') - .1, until: T('burned'), label: 'HANNIBAL', size: 1.3, labelSize: 52, labelBg: '#b4262b', sfx: 'pin' });
snow(T('over#3'), T('37') + .9);
atlasName([7.3, 46.2], 'Alps', { at: T('Alps'), until: T('He'), size: 90, rotate: -10 });
counter('37', { at: T('37'), until: T('He') + .1, x: 470, y: 380, size: 190, sfx: 'pop' });
add({ kind: 'el', t0: T('37'), t1: T('He') + .1, z: 10, draw(t) { const a = clamp((t - this.t0) / .35), out = clamp((t - this.t1) / .3); if (a <= 0 || out >= 1) return;
  X.save(); X.translate(700, 450); const s = .15 * EASE.back(a) * (1 - out); X.scale(s, s); drawElephant(t, { cloth: '#b4262b' }); X.restore(); } });
[[[9.6, 45.05], 'army'], [[12.1, 43.2], 'after#2'], [[16.13, 41.3], 'army#2']].forEach(([p, w]) => prop(p, 'swords', { at: T(w), until: T('burned') - .1, size: 260, sfx: 'stamp' }));
prop(ROME, 'shield', { at: T('never'), until: T('burned') - .1, size: 420, sfx: 'stamp' });
label([ROME[0], ROME[1] - 1.1], 'ROME', { at: T('never') + .1, until: T('burned') - .1, size: 56, pill: '#111a2b' });

// ---------------------------------------------------------------- 6. Carthage burns
prop(CARTHAGE, 'flames', { at: T('burned'), until: T('In#3') + .1, size: 600, anchor: true, noPop: true, sfx: 'whoosh' });
prop([CARTHAGE[0] - .35, CARTHAGE[1] - .12], 'flames', { at: T('burned') + .15, until: T('In#3') + .1, size: 400, anchor: true, noPop: true, n: 5 });
prop([CARTHAGE[0] + .3, CARTHAGE[1] - .2], 'flames', { at: T('burned') + .25, until: T('In#3') + .1, size: 380, anchor: true, noPop: true, n: 5 });
slamYear('146 BC', { at: T('Carthage#2'), until: T('In#3'), y: 340, size: 160 });
dim(T('burned'), .7, T('ground.end'));

// ---------------------------------------------------------------- 7. Caesar crosses the Rubicon
slamYear('49 BC', { at: T('49'), until: T('Julius') + .3, y: 340, size: 170 });
const RUBICON = [[12.16, 43.93], [12.22, 43.97], [12.27, 44.01], [12.31, 44.05], [12.36, 44.09], [12.41, 44.13], [12.45, 44.17]];
river(RUBICON, { at: T('tiny') - .2, dur: .7, color: '#5fd8ff', width: 10, glow: 20, until: T('Five') });
atlasName([12.43, 44.03], 'Rubicon', { at: T('Rubicon'), until: T('Five'), size: 78, rotate: -38 });
const MARCH = [[T('Julius') - .2, [12.18, 44.16]], [T('Rubicon.end') + .1, [12.40, 43.97]]];
[[CAST.legion, -.07, .05, 430], [CAST.legion, -.11, -.02, 430], [CAST.caesar, 0, 0, 540]].forEach(([spec, ox, oy, sz], i) =>
  mapActor(null, { spec, route: MARCH.map(([t, p]) => [t, [p[0] + ox, p[1] + oy]]), at: T('Julius') - .2, until: T('Five') - .05, size: sz, seed: i, walk: [[T('Julius') - .2, T('Rubicon.end') + .1]], walkSpeed: 11,
    mood: [[0, i === 2 ? 'smug' : 'neutral']], armR: [[0, i === 2 ? [100, 40] : [10, 6]]], itemR: [[0, i === 2 ? null : 'sword']], armL: [[0, [10, 6]]] }, { sfx: i === 2 ? 'pop' : false }));
label({ x: 540, y: 300 }, 'JULIUS CAESAR', { at: T('Caesar'), until: T('river#2'), size: 58, pill: '#7a2a8c' });

// ---------------------------------------------------------------- 8. the Senate: 23 stabs, then Augustus (scene 2)
const S3a = T('Five') - .04, S3b = T('Then#2') - .05;
const senate = t => {
  sky('#f2e3c6', '#d8c19b', 0, 1900);
  X.fillStyle = '#c9b089'; X.fillRect(-300, 1180, 1700, 900);
  X.strokeStyle = 'rgba(120,90,60,.35)'; X.lineWidth = 4; for (let i = -8; i <= 8; i++) { X.beginPath(); X.moveTo(540 + i * 60, 1180); X.lineTo(540 + i * 260, 2000); X.stroke(); } for (let y = 1220; y < 2000; y += 70 + (y - 1180) * .25) { X.beginPath(); X.moveTo(-300, y); X.lineTo(1400, y); X.stroke(); }
  for (const [x, h] of [[60, 1000], [300, 900], [780, 900], [1020, 1000]]) column(x, 1190, h);
  X.fillStyle = '#8b1e2c'; for (const sd of [-1, 1]) { X.beginPath(); X.moveTo(540 + sd * 700, 0); X.quadraticCurveTo(540 + sd * 420, 200, 540 + sd * 460, 640); X.quadraticCurveTo(540 + sd * 520, 260, 540 + sd * 260, 0); X.fill(); }
  X.fillStyle = '#e9dcc0'; X.fillRect(300, 1060, 480, 130); X.strokeStyle = '#2a1c15'; X.lineWidth = 9; X.strokeRect(300, 1060, 480, 130);
  X.fillStyle = '#b4262b'; X.font = '64px MapSerifB'; X.textAlign = 'center'; X.textBaseline = 'middle'; X.fillText('S·P·Q·R', 540, 1127);
};
const STAB0 = T('stabbed'), STAB1 = T('times.end');
const stabKeys = (side) => { const k = [[T('senators'), [10, 6]], [T('senators') + .25, [150, 30]]]; for (let tt = STAB0; tt < STAB1; tt += .26) { k.push([tt + (side ? .13 : 0), [150, 30]]); k.push([tt + .13 + (side ? .13 : 0), [80, 100]]); } k.push([STAB1 + .2, [150, 30]]); return k; };
const OUT = T('His#2') - .02;
const sen = (spec, x, y, sz, side, flip, seed) => ({ spec, x, y, size: sz, seed, flip: [[0, flip]], until: OUT, mood: [[0, 'angry']], itemR: [[0, 'dagger']], armR: stabKeys(side), armL: [[0, [20, 30]]],
  flash: t => { const u = ((t - STAB0) % .26) / .26; return t > STAB0 && t < STAB1 && u < .3 ? 1 - u / .3 : 0; } });
const caesar = { spec: CAST.caesar, x: 540, y: 1560, size: 640, seed: 9, until: OUT, mood: [[0, 'neutral'], [T('stabbed') - .1, 'shock']], look: [[0, [0, 0]], [T('stabbed'), [-1, 0]], [T('him#2'), [1, 0]], [T('times'), [0, -.4]]],
  armL: [[0, [10, 6]], [T('stabbed'), [120, 60]]], armR: [[0, [10, 6]], [T('stabbed'), [120, 60]]], tilt: [[STAB0, 0], [STAB0 + .1, -8], [STAB0 + .3, 8], [STAB0 + .5, -6], [STAB1, 4]] };
const augustus = { spec: CAST.augustus, x: 540, y: 1560, size: 680, seed: 15, at: T('Augustus') - .05, jump: [{ at: T('Augustus') - .05, dur: .45, h: 160 }, { at: T('emperor'), dur: .35, h: 70 }],
  mood: [[0, 'happy'], [T('emperor'), 'proud']], armR: [[0, [20, 10]], [T('emperor'), [165, 10]]], armL: [[0, [20, 10]], [T('emperor'), [165, 10]]], talk: [] };
stage({ at: S3a, until: S3b, enter: 'whip', exit: 'zoom', whipDir: 1,
  cam: [[S3a, [540, 1080, 1]], [T('senators'), [540, 1150, 1.08]], [STAB0, [540, 1100, 1.2]], [STAB1, [540, 1080, 1.24]], [OUT + .1, [540, 1080, 1.05]], [S3b, [540, 1060, 1.1]]],
  bg: senate,
  draw: t => {
    const shake = t > STAB0 && t < STAB1 ? Math.sin(t * 70) * 6 : 0; X.save(); X.translate(shake, 0);
    drawActor(sen(CAST.senC, 300, 1420, 520, 1, false, 13), t); drawActor(sen(CAST.senD, 780, 1420, 520, 0, true, 14), t);
    drawActor(caesar, t);
    drawActor(sen(CAST.senA, 150, 1640, 600, 0, false, 11), t); drawActor(sen(CAST.senB, 930, 1640, 600, 1, true, 12), t);
    const pf = clamp((t - OUT) / .5); if (pf > 0 && pf < 1) { X.fillStyle = `rgba(240,230,210,${(1 - pf) * .9})`; for (let i = 0; i < 9; i++) { X.beginPath(); X.arc(540 + Math.cos(i * .7) * 260 * pf, 1300 + Math.sin(i * 1.3) * 160 * pf, 90 * (1 - pf * .4), 0, 7); X.fill(); } }
    drawActor(augustus, t);
    X.restore();
    const bk = clamp((t - T('times')) / .25), bo = clamp((t - OUT + .1) / .15); if (bk > 0 && bo < 1) { X.save(); X.globalAlpha = 1 - bo; X.translate(540, 830); X.scale(EASE.back(bk), EASE.back(bk)); X.fillStyle = '#fff'; X.strokeStyle = '#2a1c15'; X.lineWidth = 9; X.beginPath(); X.roundRect(-250, -70, 500, 140, 60); X.moveTo(-20, 68); X.lineTo(10, 130); X.lineTo(40, 68); X.fill(); X.stroke(); strokeText(0, 4, 'Et tu, Brute?', '62px MapLat', '#2a1c15', null); X.restore(); }
  } });
slamYear('44 BC', { at: T('Five'), until: T('senators') + .2, y: 330, size: 160, z: Z, color: '#ffd23f', stroke: true });
counter('×#', { at: T('23') - .35, until: OUT, y: 330, size: 200, color: '#ffffff', count: { from: 1, to: 23, at: T('23') - .35, dur: 1.0 }, z: Z, sfx: 'pop' });
title('FIRST EMPEROR', { at: T('emperor'), until: S3b, y: 420, size: 112, color: '#ffd23f', z: Z, sfx: 'slam' });
label({ x: 540, y: 560 }, 'AUGUSTUS', { at: T('Augustus') + .2, until: S3b, size: 60, pill: '#7a2a8c', z: Z });

// ---------------------------------------------------------------- 9. roads: all roads lead to Rome
const C = { Rome: ROME, Capua: [14.25, 41.08], Brundisium: [17.94, 40.64], Rhegium: [15.65, 38.11], Ariminum: [12.57, 44.06], Mediolanum: [9.19, 45.46], Aquileia: [13.37, 45.77], Genua: [8.93, 44.41],
  Massilia: [5.37, 43.3], Narbo: [3.0, 43.18], Tarraco: [1.25, 41.12], Caesaraugusta: [-0.88, 41.65], Emerita: [-6.34, 38.92], Corduba: [-4.78, 37.88], Gades: [-6.29, 36.53], Olisipo: [-9.14, 38.72], Asturica: [-6.05, 42.46],
  Lugdunum: [4.83, 45.76], Burdigala: [-0.58, 44.84], Lutetia: [2.35, 48.86], Durocortorum: [4.03, 49.26], Treveri: [6.64, 49.75], Colonia: [6.96, 50.94], Gesoriacum: [1.61, 50.73], Londinium: [-0.13, 51.51], Eboracum: [-1.08, 53.96], Deva: [-2.89, 53.19],
  Augusta: [10.9, 48.37], Vindobona: [16.37, 48.21], Sirmium: [19.61, 44.97], Naissus: [21.9, 43.32], Serdica: [23.32, 42.7], Byzantium: CONST, Thessalonica: [22.94, 40.64], Dyrrachium: [19.45, 41.32], Athenae: [23.73, 37.98],
  Nicomedia: [29.92, 40.77], Ancyra: [32.85, 39.93], Ephesus: [27.34, 37.94], Tarsus: [34.9, 36.92], Antiochia: [36.16, 36.2], Damascus: [36.3, 33.51], Hierosolyma: [35.21, 31.77], Pelusium: [32.55, 31.04], Alexandria: [29.92, 31.2],
  Cyrene: [21.86, 32.82], Lepcis: [14.29, 32.64], Carthago: CARTHAGE, Caesarea: [2.19, 36.6], Tingis: [-5.8, 35.77], Palmyra: [38.27, 34.55], Satala: [39.66, 40.03], Trapezus: [39.72, 41.0], Edessa: [38.79, 37.16], Nisibis: [41.21, 37.07], Syracusae: [15.29, 37.08] };
const ED_ = [['Rome', 'Capua'], ['Capua', 'Brundisium'], ['Capua', 'Rhegium'], ['Rome', 'Ariminum'], ['Ariminum', 'Mediolanum'], ['Ariminum', 'Aquileia'], ['Rome', 'Genua'], ['Genua', 'Massilia'], ['Massilia', 'Narbo'], ['Narbo', 'Tarraco'],
  ['Tarraco', 'Caesaraugusta'], ['Caesaraugusta', 'Asturica'], ['Caesaraugusta', 'Emerita'], ['Tarraco', 'Corduba'], ['Corduba', 'Gades'], ['Emerita', 'Olisipo'], ['Emerita', 'Corduba'], ['Massilia', 'Lugdunum'], ['Narbo', 'Burdigala'],
  ['Lugdunum', 'Lutetia'], ['Lugdunum', 'Durocortorum'], ['Durocortorum', 'Gesoriacum'], ['Durocortorum', 'Treveri'], ['Treveri', 'Colonia'], ['Gesoriacum', 'Londinium', 1], ['Londinium', 'Eboracum'], ['Londinium', 'Deva'], ['Mediolanum', 'Lugdunum'],
  ['Mediolanum', 'Augusta'], ['Aquileia', 'Vindobona'], ['Aquileia', 'Sirmium'], ['Sirmium', 'Naissus'], ['Naissus', 'Serdica'], ['Serdica', 'Byzantium'], ['Brundisium', 'Dyrrachium', 1], ['Dyrrachium', 'Thessalonica'], ['Thessalonica', 'Byzantium'],
  ['Thessalonica', 'Athenae'], ['Byzantium', 'Nicomedia'], ['Nicomedia', 'Ancyra'], ['Nicomedia', 'Ephesus'], ['Ancyra', 'Tarsus'], ['Ancyra', 'Satala'], ['Satala', 'Trapezus'], ['Tarsus', 'Antiochia'], ['Antiochia', 'Damascus'], ['Damascus', 'Hierosolyma'],
  ['Hierosolyma', 'Pelusium'], ['Pelusium', 'Alexandria'], ['Damascus', 'Palmyra'], ['Antiochia', 'Edessa'], ['Edessa', 'Nisibis'], ['Alexandria', 'Cyrene'], ['Cyrene', 'Lepcis'], ['Lepcis', 'Carthago'], ['Carthago', 'Caesarea'], ['Caesarea', 'Tingis'],
  ['Rhegium', 'Syracusae', 1], ['Syracusae', 'Carthago', 1], ['Ariminum', 'Augusta']];
roads(C, ED_, { hub: 'Rome', at: T('roads') - .1, dur: 2.6, until: T('117') + .4, flow: T('All'), width: 7 });
counter('# KM', { at: T('80,000') - .1, until: T('All') + .2, y: 360, size: 150, count: { from: 0, to: 80000, dur: 1.1 }, sfx: 'pop' });
ping(ROME, { at: T('lead'), until: T('By'), color: '#ffd23f' });
title('ALL ROADS LEAD HERE', { at: T('All'), until: T('By') - .05, y: 360, size: 84, color: '#ffffff', sfx: 'slam' });

// ---------------------------------------------------------------- 10. 117 AD: Britain to Iraq
slamYear('117 AD', { at: T('117'), until: T('Britain') - .1, y: 330, size: 170 });
empire(ROMAN, { at: T('117') + .1, from: ROME, dur: 1.8, color: '#a3162b', split: { lon: 19.5, at: T('West') - .05, west: '#5b5f68', crack: true }, until: T('murder#2') + .4 });
pin([-1.5, 52.6], { at: T('Britain'), until: T('Roughly'), label: 'BRITAIN', size: 1.2, labelSize: 46, sfx: 'pin' });
pin([43.1, 36.4], { at: T('Iraq'), until: T('Roughly'), label: 'IRAQ', size: 1.2, labelSize: 46, sfx: 'pin' });
path([[-1.5, 52.6], [20, 50.5], [43.1, 36.4]], { at: T('way'), dur: .8, until: T('Roughly'), color: '#ffffff', width: 5, dash: [14, 12], arrow: true });

// ---------------------------------------------------------------- 11. one in four people on Earth
dim(T('Roughly') - .1, .6, T('Rome#7.end'));
[0, 1, 2, 3].forEach(i => prop({ x: 225 + i * 210, y: 1300 }, 'person', { at: T('one#2') + i * .12, until: T('West') - .2, size: 420, c: i === 3 ? '#b4262b' : '#d9dee6', wreath: i === 3, sfx: i === 3 ? 'pop' : null }));
counter('1 IN 4', { at: T('four'), until: T('Rome#7.end') + .1, y: 640, size: 190, color: '#ffd23f', sfx: 'slam' });

// ---------------------------------------------------------------- 12. the West falls, the East holds
slamYear('476', { at: T('476'), until: T('But#2') + .2, y: 330, size: 180 });
atlasName([5, 45.5], 'WEST', { at: T('West'), until: T('East') - .2, size: 100, color: '#e4e6ea' });
atlasName([33, 38.5], 'EAST', { at: T('East') - .1, until: T('murder#2'), size: 100, color: '#ffd7da' });
pin(CONST, { at: T('Constantinople'), until: T('murder#2'), label: 'CONSTANTINOPLE', size: 1.3, labelSize: 50, sfx: 'pin' });
slamYear('1453', { at: T('1453'), until: T('From#3'), y: 330, size: 180 });

// ---------------------------------------------------------------- 13. ending: back to the village
mapActor(ROME, { spec: CAST.romulus, at: T('From#3') + .1, size: 520, dy: 40, mood: [[0, 'happy']], itemL: [[0, null]], armR: [[T('From#3') + .2, [150, 20]], [T('murder#2'), [120, 50]], [T('murder#2') + .25, [150, 20]], [T('2,000#2'), [120, 50]], [T('2,000#2') + .25, [150, 20]]] });
heroName({ x: 540, y: 430 }, '2,000 YEARS', { at: T('2,000#2'), size: 130, radius: 1500, color: '#ffd23f' });

// ---------------------------------------------------------------- sounds with no picture item of their own (scripts/cues.py)
[T('And') - .1, T('Carthage') - .1, T('Spain'), T('burned') - .05, T('49') + .1, T('Julius') - .1, T('roads'), T('Constantinople'), T('From#3') + .1].forEach(t => cue(t, 'whoosh'));
for (let i = 0; i < 7; i++) cue(T('Seven') + .15 + i * .09, 'pop', { gain: -22 });                       // the hills pop up
for (let k = 0; k < 4; k++) cue(T('built') + k * (T('here.end') - T('built')) / 4, 'pop', { gain: -21 });   // wall blocks
cue(T('Romulus'), 'pop', { gain: -18 }); cue(T('jumped'), 'boing');
[T('named') + .15, T('city') + .1, T('himself')].forEach(t => cue(t, 'punch', { gain: -22 }));             // hammer on the sign
cue(T('kicked') + .3, 'whoosh', { gain: -17 });                                                             // the king flies off
for (let k = 0, t = STAB0; t < STAB1 && k < 5; k++, t += .52) cue(t, 'swish');                              // the stabs: swishes, no gore
cue(T('Augustus') - .05, 'boing', { gain: -21 });

end(T('years#4.end') + 1.3);
start();
