#!/usr/bin/env node
// Maven Counting Light renderer, by Maven (@maven.iqq).
// Renders <project>/web/index.html frame by frame (window.__frame(t)) in headless Chromium, in parallel workers,
// into <project>/out/picture.mp4 (1080x1920, H.264 CRF 16, BT.709). Also writes out/timeline.json for the cues.
//
//   node render.mjs <project> [--workers 6] [--fps 30] [--from 0 --to 20]   film
//   node render.mjs <project> --stills 0.5,3.2,8.4                          PNG stills into out/check/
//   node render.mjs <project> --timeline                                    only out/timeline.json
import { spawn } from 'node:child_process';
import { parseArgs } from 'node:util';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const { values: o, positionals } = parseArgs({
  allowPositionals: true,
  options: { workers: { type: 'string' }, fps: { type: 'string' }, from: { type: 'string' }, to: { type: 'string' },
    stills: { type: 'string' }, timeline: { type: 'boolean' }, chrome: { type: 'string' } },
});
if (positionals.length !== 1) { console.log(fs.readFileSync(new URL(import.meta.url), 'utf8').split('\n').slice(1, 9).join('\n')); process.exit(1); }
const proj = path.resolve(positionals[0]);
const page = path.join(proj, 'web', 'index.html');
if (!fs.existsSync(page)) throw new Error('no web/index.html in ' + proj);
const outDir = path.join(proj, 'out'), checkDir = path.join(outDir, 'check');
fs.mkdirSync(checkDir, { recursive: true });

let chromium;
try { ({ chromium } = await import('playwright')); }
catch { throw new Error('playwright missing: run `npm ci` and `npx playwright install chromium` in the skill folder'); }
const browser = await chromium.launch({ headless: true, executablePath: o.chrome || process.env.CHROME_PATH || undefined,
  args: ['--hide-scrollbars', '--mute-audio', '--allow-file-access-from-files'] });

async function open() {
  const ctx = await browser.newContext({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
  const p = await ctx.newPage();
  p.on('pageerror', (e) => console.log('pageerror:', e.message));
  p.on('console', (m) => m.type() === 'error' && console.log('console:', m.text()));
  await p.goto(pathToFileURL(page).href, { waitUntil: 'load' });
  await p.evaluate(async () => { await window.__ready(); await document.fonts.ready; });
  const bad = await p.evaluate(() => [...document.fonts].filter((f) => f.status !== 'loaded').map((f) => f.family));
  if (bad.length) console.log('WARN fonts not loaded:', [...new Set(bad)].join(', '));
  return p;
}
async function shot(p, t) {
  await p.evaluate((t) => window.__frame(t), t);
  await p.evaluate(() => new Promise((r) => requestAnimationFrame(() => r())));
  return p.screenshot({ type: 'png', clip: { x: 0, y: 0, width: 540, height: 960 } });
}

try {
  const p0 = await open();
  const info = await p0.evaluate(() => ({ dur: window.__dur, fps: window.__fps, T: window.__timeline() }));
  fs.writeFileSync(path.join(outDir, 'timeline.json'), JSON.stringify(info.T, null, 1));
  console.log(`timeline: ${Object.keys(info.T).length} marks -> out/timeline.json`);
  if (o.timeline) process.exit(0);

  if (o.stills) {
    for (const t of o.stills.split(',').map(Number)) {
      fs.writeFileSync(path.join(checkDir, `still-${t.toFixed(2)}.png`), await shot(p0, t));
    }
    console.log(`stills -> ${checkDir}`);
  } else {
    const fps = +(o.fps || info.fps || 30);
    const a = Math.round(+(o.from || 0) * fps), b = Math.round(+(o.to || info.dur) * fps);
    const K = Math.max(1, Math.min(+(o.workers || Math.max(2, Math.floor(os.cpus().length / 4))), 12, b - a));
    const per = Math.ceil((b - a) / K), parts = [];
    const tmp = path.join(outDir, '_parts'); fs.rmSync(tmp, { recursive: true, force: true }); fs.mkdirSync(tmp);
    const t0 = Date.now(); let done = 0;
    const work = async (i) => {
      const f0 = a + i * per, f1 = Math.min(b, f0 + per); if (f0 >= f1) return;
      const file = path.join(tmp, `part${String(i).padStart(2, '0')}.mp4`); parts[i] = file;
      const p = i === 0 ? p0 : await open();
      for (let attempt = 1; ; attempt++) {
        // one ffmpeg per segment; on Windows an encoder can die at start (0xC0000005), so a failed segment is redone
        const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-framerate', String(fps), '-i', '-',
          '-vf', 'scale=out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
          '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', file], { stdio: ['pipe', 'inherit', 'inherit'] });
        let code = null; const closed = new Promise((r) => ff.on('close', (c) => { code = c; r(); }));
        ff.stdin.on('error', () => {});
        let n = 0;
        for (let f = f0; f < f1 && code === null; f++, n++) {
          const png = await shot(p, f / fps);
          if (!ff.stdin.write(png)) await Promise.race([new Promise((r) => ff.stdin.once('drain', r)), closed]);
          if (++done % 60 === 0) { const s = (Date.now() - t0) / 1000; console.log(`  ${done}/${b - a} frames, ${(s / done).toFixed(2)} s/frame, ~${Math.round(s / done * (b - a - done))} s left`); }
        }
        ff.stdin.end(); await closed;
        if (code === 0) break;
        done -= n;
        if (attempt >= 3) throw new Error(`segment ${i} failed 3 times (ffmpeg exited ${code})`);
        console.log(`  segment ${i}: ffmpeg exited ${code}, redoing it (try ${attempt + 1})`);
      }
    };
    console.log(`rendering ${b - a} frames at ${fps} fps with ${K} workers`);
    await Promise.all([...Array(K).keys()].map(work));
    const list = path.join(tmp, 'list.txt');
    fs.writeFileSync(list, parts.filter(Boolean).map((f) => `file '${f.replace(/\\/g, '/')}'`).join('\n'));
    const out = path.join(outDir, o.from || o.to ? `picture-${o.from || 0}-${o.to || info.dur}.mp4` : 'picture.mp4');
    await new Promise((r, j) => spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', '-movflags', '+faststart', out], { stdio: 'inherit' })
      .on('close', (c) => (c ? j(new Error('concat failed')) : r())));
    fs.rmSync(tmp, { recursive: true, force: true });
    console.log(`picture -> ${out} (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
  }
} finally { await browser.close(); }
