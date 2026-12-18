// Maven Map v2 starter: map moment -> zoom into a code-drawn cartoon scene -> back to the map. API: references/story-api-v2.md
import { cam, region, pin, captions, end, T, start, X, cue } from './map.js';
import { slamYear, heroName } from './v2.js';
import { stage, drawActor, mapActor, sky, hill, cloud, bubble } from './toon.js';
import { CAST } from './cast.js';

const PLACE = [12.49, 41.89];   // lon, lat of the place the story is about
captions({ style: 'clean', y: 1500, size: 56 });

cam(0, { lon: PLACE[0], lat: PLACE[1], span: 30 });
cam(T('country'), { lon: PLACE[0], lat: PLACE[1], span: 12, ease: 'io' });
cam(T('It'), { lon: PLACE[0], lat: PLACE[1], span: 1.2, ease: 'in' });              // dive into the scene

region('ITA', { at: T('country'), until: T('It'), style: 'red', reveal: 'flash' });
heroName({ x: 540, y: 420 }, 'THE WHOLE WORLD', { at: T('whole'), until: T('It'), size: 84, radius: 900 });

const king = { spec: CAST.king, x: 540, y: 1640, size: 700, at: T('one'), jump: [{ at: T('one'), dur: .4, h: 120 }], mood: [[0, 'happy']], armR: [[T('king'), [150, 20]]] };
stage({ at: T('It') - .2, until: 99, enter: 'zoom',
  cam: [[T('It'), [540, 1000, 1]], [T('king'), [540, 1150, 1.15]]],
  bg: t => { sky('#7cc4f2', '#ffe7bf', 0, 1150); cloud(250, 300, 1, t); for (let i = 0; i < 5; i++) hill(100 + i * 220, 1150, 360, 220, ['#6db04f', '#79bb58'][i % 2], 1); X.fillStyle = '#7fbf55'; X.fillRect(-300, 1140, 1700, 1000); },
  draw: t => { drawActor(king, t); bubble(t, { at: T('king'), x: 600, y: 760, text: 'Hello!', size: 70 }); } });
cue(T('one'), 'boing');

end(T('king.end') + 1);
start();
