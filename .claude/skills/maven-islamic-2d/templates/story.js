// A blank Maven Islamic 2D story, by Maven (@maven.iqq): the night-rain street and the lamplit room.
// Replace the placeholder narration in script.json, then shape the shots here. See references/story-api.md.
// Times are marks from the voice: 'L2' = line 2 starts, 'L2e' = it ends, 'L2c2' = its 2nd caption, 'V' = voice end.
const MAN = { s: 0.72, robe: '#4f6a5a', cloak: '#6b4e3a', wrapColor: '#e8e2d6', stripe: '#9aa6bc' };

window.STORY = {
  title: 'PLACEHOLDER TITLE',
  tail: 3.4,
  shots: [
    { // 1. the lane at night, rain: he walks toward the lit door
      at: 0, cam: { from: { x: 270, y: 560, z: 1.25 }, to: { x: 280, y: 590, z: 1.45 } },
      draw(L, s) {
        L.set.street(s.t, { rain: true });
        const w = L.walk(470, 330, 0.3, L.at('L1e'), s.t, 28);
        L.layer(1, () => L.person(w.x, 800, { ...MAN, t: s.t, face: -1, walk: w.phase, light: '#ffc27a', lightK: 0.25 }));
      },
    },
    { // 2. closer on the door: light falls on the wet ground
      at: 'L2-0.1', cam: { from: { x: 270, y: 600, z: 1.9 }, to: { x: 270, y: 590, z: 2.05 } },
      draw(L, s) {
        L.set.street(s.t, { rain: true });
        L.layer(1, () => L.person(350, 800, { ...MAN, t: s.t, face: -1, armF: [L.tween(s.t, [['L2', 0.2], ['L2+0.8', 1.5]]), 0.2] }));
      },
    },
    { // 3. inside: the lamp, the arcade, dust in the light
      at: 'L3-0.1', cut: 'fade', fade: 0.5, cam: { from: { x: 270, y: 560, z: 1.3 }, to: { x: 270, y: 540, z: 1.45 } },
      draw(L, s) {
        L.set.room(s.t, { lamps: [270] });
        L.layer(1, () => L.person(330, 850, { ...MAN, t: s.t, face: -1, kneel: L.tween(s.t, [['L3c2', 0], ['L3c2+0.8', 1]]), light: '#ffb85c', lightK: 0.45 }));
      },
    },
  ],
  quotes: [
    { at: 'L4+0.05', until: 'L4e+0.5', lines: ['PLACEHOLDER', 'الجملة المشكولة هنا'] },
  ],
  card: { at: 'V+0.25', title: 'PLACEHOLDER TITLE', sub: 'المصدر ورقمه' },
};
