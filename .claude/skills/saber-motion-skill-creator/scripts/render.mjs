#!/usr/bin/env node
// Render a code-drawn HTML page to a PNG still, a contact sheet, or an MP4.
// Zero npm dependencies: drives your installed Chrome/Edge over the DevTools protocol
// (Node 22+ built-in WebSocket) and pipes frames into ffmpeg.
//
// Page contract (see templates/scene.html):
//   window.__W, window.__H       canvas size in px (default 1080x1920)
//   window.__duration            seconds (videos/sheets)
//   window.__seek(t)             draw the exact state at time t (sync or returns a Promise)
//   window.__ready               optional Promise resolved when fonts/assets are loaded
//
// Usage:
//   node render.mjs page.html out.png --still 0            # one frame (character sheets: t=0)
//   node render.mjs page.html sheet.jpg --sheet 12         # 12 evenly spaced frames in a grid
//   node render.mjs page.html out.mp4 [--fps 30] [--audio vo.wav] [--from 0 --to 5]
//   any mode: --set NAME=VALUE  (repeatable) sets window.NAME before the page scripts run
// Env: CHROME=/path/to/chrome to override detection.
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync, mkdirSync } from 'node:fs';
import { tmpdir, platform } from 'node:os';
import { join, resolve, dirname } from 'node:path';
import { pathToFileURL } from 'node:url';

const args = process.argv.slice(2);
if (args.length < 2) { console.error('usage: node render.mjs page.html out.(png|jpg|mp4) [--still t | --sheet N] [--fps 30] [--audio f]'); process.exit(1); }
const [pageArg, outArg] = args;
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const flag = (k) => args.includes(k);
const page = resolve(pageArg), out = resolve(outArg);

function findChrome() {
  if (process.env.CHROME && existsSync(process.env.CHROME)) return process.env.CHROME;
  const c = {
    darwin: ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge', '/Applications/Chromium.app/Contents/MacOS/Chromium'],
    win32: ['C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe', 'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe', 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe', 'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe'],
    linux: ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/usr/bin/microsoft-edge'],
  }[platform()] || [];
  const f = c.find(existsSync);
  if (!f) { console.error('Chrome/Edge not found. Install Chrome or set CHROME=/path/to/browser.'); process.exit(1); }
  return f;
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const profile = mkdtempSync(join(tmpdir(), 'smsc-chrome-'));
const chrome = spawn(findChrome(), ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`,
  '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio',
  '--allow-file-access-from-files', '--force-device-scale-factor=1', 'about:blank'], { stdio: 'ignore' });

let ws, nextId = 1; const pending = new Map(), waiters = [];
function send(method, params = {}) {
  const id = nextId++;
  ws.send(JSON.stringify({ id, method, params }));
  return new Promise((res, rej) => pending.set(id, { res, rej }));
}
function waitEvent(name) { return new Promise((r) => waiters.push({ name, r })); }
async function evaluate(expr) {
  const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error('Page error: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text));
  return r.result.value;
}
function cleanup() { try { ws?.close(); } catch {} chrome.kill(); try { rmSync(profile, { recursive: true, force: true }); } catch {} }

async function connect() {
  const portFile = join(profile, 'DevToolsActivePort');
  for (let i = 0; i < 100 && !existsSync(portFile); i++) await sleep(100);
  if (!existsSync(portFile)) throw new Error('Chrome did not start (no DevToolsActivePort).');
  const port = readFileSync(portFile, 'utf8').split('\n')[0].trim();
  const target = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json();
  ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  ws.onmessage = (m) => {
    const d = JSON.parse(m.data);
    if (d.id && pending.has(d.id)) { const p = pending.get(d.id); pending.delete(d.id); d.error ? p.rej(new Error(d.error.message)) : p.res(d.result); }
    else if (d.method) { for (let i = waiters.length - 1; i >= 0; i--) if (waiters[i].name === d.method) { waiters[i].r(d.params); waiters.splice(i, 1); } }
  };
}

async function shot(t, format) {
  await evaluate(`(async()=>{ if (window.__seek) await window.__seek(${t}); await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))); return 1; })()`);
  const r = await send('Page.captureScreenshot', { format, quality: format === 'jpeg' ? 92 : undefined, fromSurface: true, captureBeyondViewport: false });
  return Buffer.from(r.data, 'base64');
}

function ffmpeg(argv, input) {
  return new Promise((res, rej) => {
    const p = spawn('ffmpeg', argv, { stdio: [input ? 'pipe' : 'ignore', 'ignore', 'pipe'] });
    let err = ''; p.stderr.on('data', (d) => (err += d));
    p.on('close', (c) => (c === 0 ? res() : rej(new Error('ffmpeg failed: ' + err.slice(-600)))));
    if (input) input(p.stdin);
  });
}

try {
  await connect();
  await send('Page.enable'); await send('Runtime.enable');
  // --set NAME=VALUE (repeatable): defines window.NAME before the page's own scripts run
  const sets = args.flatMap((a, i) => (a === '--set' ? [args[i + 1]] : [])).filter(Boolean);
  if (sets.length) {
    const src = sets.map((s) => { const [k, ...v] = s.split('='); const val = v.join('='); return `window[${JSON.stringify(k)}] = ${/^-?\d+(\.\d+)?$/.test(val) ? val : JSON.stringify(val)};`; }).join('\n');
    await send('Page.addScriptToEvaluateOnNewDocument', { source: src });
  }
  const loaded = waitEvent('Page.loadEventFired');
  await send('Page.navigate', { url: pathToFileURL(page).href });
  await loaded;
  const meta = await evaluate(`(async()=>{ if (window.__ready) await window.__ready; if (document.fonts) await document.fonts.ready;
    return { W: window.__W||1080, H: window.__H||1920, D: window.__duration||0, seek: typeof window.__seek==='function' }; })()`);
  await send('Emulation.setDeviceMetricsOverride', { width: meta.W, height: meta.H, deviceScaleFactor: 1, mobile: false });
  mkdirSync(dirname(out), { recursive: true });
  const isJpg = /\.jpe?g$/i.test(out);

  if (flag('--sheet')) {
    const n = Math.max(1, parseInt(opt('--sheet', '12'), 10));
    const tmp = mkdtempSync(join(tmpdir(), 'smsc-sheet-'));
    const files = [];
    for (let i = 0; i < n; i++) {
      const t = meta.D ? ((i + 0.5) * meta.D) / n : 0;
      const f = join(tmp, `f${String(i).padStart(3, '0')}.png`);
      writeFileSync(f, await shot(t, 'png')); files.push(f);
      process.stdout.write(`\rsheet ${i + 1}/${n} (t=${t.toFixed(2)}s)`);
    }
    const cols = Math.min(n, meta.W >= meta.H ? 3 : 6), rows = Math.ceil(n / cols);
    await ffmpeg(['-y', '-v', 'error', '-framerate', '1', '-i', join(tmp, 'f%03d.png'), '-vf', `scale=360:-2,tile=${cols}x${rows}:padding=6:color=white`, '-frames:v', '1', out]);
    rmSync(tmp, { recursive: true, force: true });
    console.log(`\nwrote ${out}`);
  } else if (!/\.mp4$|\.mov$|\.webm$/i.test(out)) {
    const t = parseFloat(opt('--still', '0'));
    writeFileSync(out, await shot(t, isJpg ? 'jpeg' : 'png'));
    console.log(`wrote ${out} (t=${t}s, ${meta.W}x${meta.H})`);
  } else {
    if (!meta.seek || !meta.D) throw new Error('Video needs window.__seek(t) and window.__duration on the page.');
    const fps = parseFloat(opt('--fps', '30'));
    const from = parseFloat(opt('--from', '0')), to = Math.min(parseFloat(opt('--to', String(meta.D))), meta.D);
    const total = Math.round((to - from) * fps), audio = opt('--audio');
    const silent = audio ? out.replace(/\.(mp4|mov|webm)$/i, '.silent.mp4') : out;
    const t0 = Date.now();
    await ffmpeg(['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', '-movflags', '+faststart', silent], async (stdin) => {
      for (let i = 0; i < total; i++) {
        const buf = await shot(from + i / fps, 'jpeg');
        if (!stdin.write(buf)) await new Promise((r) => stdin.once('drain', r));
        if (i % 15 === 0) process.stdout.write(`\rframe ${i + 1}/${total}  ${((i + 1) / ((Date.now() - t0) / 1000)).toFixed(1)} fps`);
      }
      stdin.end();
    });
    if (audio) {
      await ffmpeg(['-y', '-v', 'error', '-i', silent, '-ss', String(from), '-i', resolve(audio), '-map', '0:v', '-map', '1:a',
        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out]);
      rmSync(silent, { force: true });
    }
    console.log(`\nwrote ${out} (${total} frames @ ${fps} fps, ${((Date.now() - t0) / 1000).toFixed(1)} s)`);
  }
} catch (e) {
  console.error('\nERROR:', e.message); process.exitCode = 1;
} finally { cleanup(); }
