// "رجلٌ سقى كلبًا" (A man who gave water to a dog): the Maven Islamic 2D demo, by Maven (@maven.iqq).
// Source: Sahih al-Bukhari 2363 (sunnah.com/bukhari:2363). The three on-screen quotes are its exact words.
// Times are voice marks: L3 = line 3 starts, L3e = it ends, L5c2 = the 2nd caption of line 5, V = voice end.
const WELL = { x: 300, y: 720, r: 56 };
const MAN = { s: 0.72, robe: '#56688f', cloak: '#7d5b3e', belt: '#3a2c26', wrapColor: '#ece5d6', stripe: '#8e9bb8', beard: '#2a201c', skin: '#c09170' };
const DOG = { s: 0.66, coat: '#c99c66', thin: true };

// one world for every shot: the desert, the well, the man and the dog, each placed per shot
function world(L, s, o) {
  const { t } = s;
  L.set.desert(t, { dusk: o.dusk, sunX: 400, sunY: 515, moon: o.dusk > 0.6 ? [445, 120] : null });
  L.layer(1, () => {
    for (const [x, y, k] of [[60, 800, 14], [470, 790, 10], [520, 860, 18], [30, 900, 22]]) L.rock(x, y, k);
    for (const [x, y] of [[110, 770], [430, 812], [205, 880]]) L.shrub(x, y, 14);
    if (o.glow) L.glow(o.glow[0], o.glow[1], o.glow[2], '#ffd79a', o.glow[3]);
    const W_ = { ...WELL, x: o.wellX ?? WELL.x, t, bucketUp: o.bucketUp ?? 0, water: 0.3, bucket: !o.inWell };
    if (o.well !== false) L.well(W_.x, W_.y, W_.r, 'back', W_);
    if (o.splash) L.splash(t, W_.x, W_.y - 40, { r: 30 });
    if (o.inWell) {                                // clip to the opening and the sky above the far rim, darker deeper
      const g = L.ctx, h = W_.r * 0.75, ry = W_.r * 0.32, deep = L.clamp((o.inWell.y - 700) / 118);
      g.save(); g.beginPath(); g.rect(-600, -600, 1800, W_.y - h + 600); g.ellipse(W_.x, W_.y - h, W_.r - 4, ry - 2, 0, 0, L.TAU); g.clip();
      L.person(o.inWell.x, o.inWell.y, { ...MAN, t, shadow: false, ...o.inWell });
      g.beginPath(); g.ellipse(W_.x, W_.y - h, W_.r - 4, ry - 2, 0, 0, L.TAU); g.fillStyle = L.rgba('#120d10', 0.55 * deep); g.fill();
      g.restore();
    }
    if (o.well !== false) L.well(W_.x, W_.y, W_.r, 'front', W_);
    if (o.dog) L.dog(o.dog.x, o.dog.y, { ...DOG, t, ...o.dog });
    if (o.man) L.person(o.man.x, o.man.y, { ...MAN, t, ...o.man });
    if (o.after) o.after();
    L.dust(t, { n: 36, area: [-60, 380, 600, 900], color: '#ffd8a6', a: 0.45 * (1 - o.dusk * 0.6) });
  });
}

window.STORY = {
  title: 'رجلٌ سقى كلبًا',
  tail: 3.4,                                  // seconds after the voice for the title card
  grade: { vignette: 0.55, grain: 0.06 },
  shots: [
    { // 1. the road at sunset: he walks, slows, the heat gets to him
      at: 0, cam: { from: { x: 300, y: 610, z: 1.2 }, to: { x: 335, y: 640, z: 1.45 } },
      draw(L, s) {
        const w = L.walk(520, 352, 0.0, L.at('L1c2+0.2'), s.t, 30);
        const tired = L.eio(L.lin(s.t, L.at('L1c2'), L.at('L1c2+0.9')));
        world(L, s, { dusk: 0.05, well: false, man: { x: w.x, y: 772, s: 0.62, face: -1, walk: w.phase, staff: true,
          armF: [L.mix(0.35, 2.55, tired), L.mix(0.3, 1.25, tired)], lean: 0.1 + 0.12 * tired, head: 0.18 * tired } });
        L.layer(1, () => L.heat(s.t, 700, 790, 0.08));
      },
    },
    { // 2. the well: he climbs down, drinks, comes back up
      at: 'L2-0.1', cut: 'fade', fade: 0.4, cam: { from: { x: 306, y: 636, z: 2.2 }, to: { x: 306, y: 640, z: 2.35 } },
      draw(L, s) {
        const t = s.t, down = L.tween(t, [['L2', 0], ['L2+0.9', 1], ['L2c2-0.25', 1], ['L2c2+0.55', 0]]);
        const inside = down > 0.02;
        const m = { x: L.tween(t, [['L2', 350], ['L2+0.5', 304], ['L2c2+0.4', 304], ['L2c2+0.8', 352]]), face: -1 };
        world(L, s, { dusk: 0.15,
          inWell: inside ? { x: m.x, y: 700 + down * 118, face: -1, armF: [2.9, 0.1], armB: [2.7, 0.2], noFeet: true } : null,
          man: inside ? null : { x: m.x, y: 744, face: -1, armF: [0.6, 1.4], armB: [0.2, 0.3] },
          splash: down > 0.95 });
      },
    },
    { // 3. a dog panting, licking the damp earth
      at: 'L3-0.1', cam: { from: { x: 214, y: 676, z: 2.5 }, to: { x: 228, y: 680, z: 2.68 } },
      draw(L, s) {
        const t = s.t, hd = L.tween(t, [['L3', 0.25], ['L3c2', 0.3], ['L3c2+0.5', 1.0]]);
        world(L, s, { dusk: 0.22, dog: { x: 196, y: 748, face: 1, head: hd, pant: hd > 0.8 ? 0.4 : 1, nod: hd > 0.8 ? 1 : 0 },
          man: { x: 410, y: 748, face: -1, armF: [0.4, 1.6] },
          after: () => { if (hd > 0.8) L.dust(t, { n: 10, area: [230, 720, 270, 752], color: '#e8c08a', a: 0.6, rise: 0.4, wind: 0.1, seed: 3 }); } });
      },
    },
    { // 4. close on the man: "it has reached him as it reached me"
      at: 'L4-0.1', cam: { from: { x: 402, y: 652, z: 2.9 }, to: { x: 398, y: 646, z: 3.1 } },
      draw(L, s) {
        const k = L.eio(L.lin(s.t, L.at('L4+0.3'), L.at('L4+1.1')));
        world(L, s, { dusk: 0.3, glow: [330, 560, 220, 0.25], dog: { x: 196, y: 748, face: 1, head: 1, nod: 1 },
          man: { x: 410, y: 748, face: -1, armF: [L.mix(0.4, 0.15, k), L.mix(1.6, 2.7, k)], head: 0.12 + 0.08 * k, lightK: 0.5 } });
      },
    },
    { // 5. down again: fills his khuff, climbs back up holding it in his mouth
      at: 'L5-0.1', cut: 'fade', fade: 0.35, cam: { from: { x: 302, y: 640, z: 2.25 }, to: { x: 302, y: 628, z: 2.45 } },
      draw(L, s) {
        const t = s.t, down = L.tween(t, [['L5-0.1', 0.75], ['L5+0.6', 1], ['L5c2', 1], ['L5c3-0.15', 0.05]]);
        const inMouth = t > L.at('L5c2-0.2');
        world(L, s, { dusk: 0.4, rope: true,
          inWell: { x: 304, y: 700 + down * 118, face: -1, noFeet: true,
            armF: inMouth ? [2.95, 0.05] : [L.mix(2.6, 0.4, L.lin(t, L.at('L5'), L.at('L5+0.5'))), 0.3], armB: [2.8, 0.1],
            hand: inMouth ? null : (g, x, y) => L.khuff(g, x, y + 4, 0.2, 0.9),
            mouth: inMouth ? (g, x, y) => L.khuff(g, x + 2, y + 10, 0.25, 0.85) : null },
          splash: !inMouth && down > 0.9 });
      },
    },
    { // 6. he gives the dog water; "God thanked him and forgave him"
      at: 'L5c3-0.1', cam: { from: { x: 236, y: 676, z: 2.6 }, to: { x: 244, y: 652, z: 2.1 } },
      draw(L, s) {
        const t = s.t, light = L.eio(L.lin(t, L.at('L6-0.2'), L.at('L6+1.0')));
        let tip = null, mouth = null;
        world(L, s, { dusk: 0.55, wellX: 410, glow: [240, 690, 260, 0.2 + 0.45 * light],
          dog: { x: 168, y: 748, face: 1, head: 0.5, drink: true, wag: 0.6 + 0.4 * light, pant: 0, onMouth: (g, x, y) => { mouth = L.toScreen(g, x, y); } },
          man: { x: 300, y: 748, face: -1, kneel: 1, armF: [1.05, 0.55], armB: [0.8, 0.9], head: 0.25,
            hand: (g, x, y) => { L.khuff(g, x + 2, y + 2, -2.3, 0.9); tip = L.toScreen(g, x + 14, y + 12); } } });
        if (tip && mouth) L.screen(() => L.pour(t, tip[0], tip[1], mouth[0] + 2, mouth[1] - 2, { n: 12, speed: 2.4 }));
        L.screen(() => L.rays(300, -160, { a: 0.09 * light, t, len: 1250, n: 9, spread: 0.07, w: 0.035 }));
      },
    },
    { // 7. night falls: the wide shot, "in every living thing there is a reward", then the title card
      at: 'L7-0.35', cut: 'fade', fade: 0.8, cam: { from: { x: 292, y: 648, z: 1.7 }, to: { x: 290, y: 612, z: 1.32 } },
      draw(L, s) {
        world(L, s, { dusk: 0.95, glow: [300, 700, 200, 0.25],
          dog: { x: 236, y: 752, face: 1, head: 0.05, wag: 1 }, man: { x: 372, y: 752, face: -1, armF: [0.3, 0.4] } });
      },
    },
  ],
  quotes: [
    { at: 'L4+0.05', until: 'L4e+0.45', lines: ['لَقَدْ بَلَغَ هَذَا', 'مِثْلُ الَّذِي بَلَغَ بِي'] },
    { at: 'L6+0.05', until: 'L6e+0.55', lines: ['فَشَكَرَ اللَّهُ لَهُ', 'فَغَفَرَ لَهُ'] },
    { at: 'L7+0.05', until: 'V+0.15', lines: ['فِي كُلِّ كَبِدٍ', 'رَطْبَةٍ أَجْرٌ'] },
  ],
  card: { at: 'V+0.25', title: 'رجلٌ سقى كلبًا', sub: 'صحيح البخاري ٢٣٦٣' },
};
