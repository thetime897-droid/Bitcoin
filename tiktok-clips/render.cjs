#!/usr/bin/env node
// Renders every scene of a storyboard to its own 1080x1920 video clip.
//
//   node render.cjs storyboards/beispiel.json            -> out/<name>/<id>.mp4
//   node render.cjs storyboards/beispiel.json --alpha    -> transparent .mov (ProRes 4444)
//   node render.cjs storyboards/beispiel.json --only 03,05
//   node render.cjs storyboards/beispiel.json --stills   -> one PNG per scene (quick check)
//   node render.cjs storyboards/beispiel.json --preview  -> out/<name>/preview.html (browser)
//   node render.cjs storyboards/beispiel.json --concat   -> also _alle_szenen.mp4
//   node render.cjs storyboards/beispiel.json --nosfx    -> clips without sound effects
//   node render.cjs storyboards/beispiel.json --tiktok   -> TikTok-overlay MP4s, cropped to the graphic on black
//   node render.cjs storyboards/beispiel.json --tiktok --remix -> only re-mix the sound of existing clips
//   node render.cjs storyboards/beispiel.json --bluescreen -> flat blue background for keying (also --greenscreen, --key <hex>)
//
// Needs Node 18+, ffmpeg on PATH and Playwright (npm install in this folder).
const fs = require('fs');
const path = require('path');
const { spawn, execFileSync } = require('child_process');
const { pathToFileURL } = require('url');
const SFX = require('./sfx.cjs');

const args = process.argv.slice(2);
const flag = (n) => args.includes('--' + n);
const opt = (n, d) => { const i = args.indexOf('--' + n); return i >= 0 ? args[i + 1] : d; };
const sbPath = args.find((a) => a.endsWith('.json'));
if (!sbPath) { console.error('Usage: node render.cjs <storyboard.json> [--alpha] [--only ids] [--stills] [--preview] [--concat]'); process.exit(1); }

const sb = JSON.parse(fs.readFileSync(sbPath, 'utf8'));
const sbDir = path.dirname(path.resolve(sbPath));
const name = sb.name || path.basename(sbPath, '.json');
const keySuffix = flag('tiktok') ? '-tiktok' : flag('bluescreen') ? '-bluescreen' : flag('greenscreen') ? '-greenscreen' : opt('key') ? '-key' : '';
const outDir = path.resolve(opt('out', path.join(__dirname, 'out', name + keySuffix)));
fs.mkdirSync(outDir, { recursive: true });
const engine = path.join(__dirname, 'engine');
const fps = +(opt('fps', sb.fps || 30));
const alpha = flag('alpha');
// --bluescreen / --greenscreen / --key <hex>: flat chroma-key background.
const key = flag('tiktok') ? '000000' : flag('bluescreen') ? '0000ff' : flag('greenscreen') ? '00ff00' : opt('key', '');

// Logo paths in the storyboard are relative to the storyboard file.
const fixLogos = (o) => {
  if (Array.isArray(o)) return o.forEach(fixLogos);
  if (o && typeof o === 'object') for (const k in o) {
    if (k === 'logo' && typeof o[k] === 'string' && !/^(https?|file|data):/.test(o[k])) o[k] = pathToFileURL(path.resolve(sbDir, o[k])).href;
    else fixLogos(o[k]);
  }
};
fixLogos(sb);
sb.scenes.forEach((s, i) => (s.id = s.id || String(i + 1).padStart(2, '0')));

if (flag('preview')) {
  const rel = (f) => pathToFileURL(path.join(engine, f)).href;
  const html = `<!doctype html><html><head><meta charset="utf-8"><title>${name}</title><link rel="stylesheet" href="${rel('style.css')}"></head><body>
<script>window.__STORYBOARD__=${JSON.stringify(sb)}</script>
<script src="${rel('core.js')}"></script><script src="${rel('scenes.js')}"></script><script src="${rel('pro.js')}"></script><script src="${rel('tr.js')}"></script><script src="${rel('cx.js')}"></script><script src="${rel('cx2.js')}"></script><script src="${rel('cx3.js')}"></script><script src="${rel('cx4.js')}"></script><script src="${rel('data-hochtief.js')}"></script><script src="${rel('cx5.js')}"></script><script src="${rel('cx6.js')}"></script><script src="${rel('cx7.js')}"></script><script src="${rel('cx8.js')}"></script><script src="${rel('cx9.js')}"></script><script src="${rel('data-etf5.js')}"></script><script src="${rel('cx10.js')}"></script><script src="${rel('cx11.js')}"></script><script src="${rel('cx12.js')}"></script><script src="${rel('data-iran.js')}"></script><script src="${rel('cx13.js')}"></script><script src="${rel('data-krieg.js')}"></script><script src="${rel('cx14.js')}"></script><script src="${rel('data-ruestung.js')}"></script><script src="${rel('cx15.js')}"></script><script src="${rel('data-nvda.js')}"></script><script src="${rel('cx16.js')}"></script><script src="${rel('player.js')}"></script></body></html>`;
  const f = path.join(outDir, 'preview.html');
  fs.writeFileSync(f, html);
  console.log('Preview:', f);
  process.exit(0);
}

const only = opt('only', '').split(',').filter(Boolean);
const scenes = sb.scenes.map((s, i) => ({ s, i })).filter(({ s }) => !only.length || only.includes(s.id));

(async () => {
  const { chromium } = require('playwright');
  const browser = await chromium.launch();
  // Frames are rendered at 2x (supersampling) for crisp text and lines; full-
// frame clips are downscaled to 1080x1920 with Lanczos, TikTok overlay crops
// keep the 2x pixels (cards ~2100 px wide) so they stay sharp when scaled.
  const SS = +(opt('ss', '2'));
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: SS });
  page.on('pageerror', (e) => console.error('  Seitenfehler:', e.message));
  await page.goto(pathToFileURL(path.join(engine, 'player.html')).href + '?render=1' + (alpha ? '&alpha=1' : '') + (key ? '&key=' + key : ''));
  const files = [];
  for (const { s, i } of scenes) {
    const dur = await page.evaluate(([sb, i]) => window.Clip.load(sb, i), [sb, i]);
    const base = `${s.id}-${s.type}`;
    if (flag('stills')) {
      const at = s.stillAt ?? dur - 0.5;
      await page.evaluate((t) => window.Clip.seek(t), at);
      await page.screenshot({ path: path.join(outDir, base + '.png'), omitBackground: alpha });
      console.log('✓', base + '.png');
      continue;
    }
    const file = path.join(outDir, base + (alpha ? '.mov' : '.mp4'));
    // Sound effects: the scene's own cues plus any extra ones from the
    // storyboard ("sfx": [{ "name": "cash", "at": 1.2 }]). "sfxDefault": false
    // drops the scene's built-in cues, "sfx": false makes the clip silent.
    let audio = [];
    if (!flag('nosfx')) {
      const own = s.sfxDefault === false || s.sfx === false ? [] : await page.evaluate(() => window.Clip.cues());
      let cues = own.concat(Array.isArray(s.sfx) ? s.sfx : []);
      // Intro pop (balloon pop = "POP 7"): loud pop on EVERY clip's entrance.
      // Storyboard "introPop": false disables it (a number sets the gain),
      // "introPopFirstOnly": true keeps it on clip 01 only; per scene
      // "introPop": false / "introPopAt" override.
      if (s.sfx !== false && sb.introPop !== false && s.introPop !== false && (i === 0 || sb.introPopFirstOnly !== true)) cues.push({ name: 'pop-intro', at: s.introPopAt ?? sb.introPopAt ?? 0.12, gain: typeof sb.introPop === 'number' ? sb.introPop : 10.35 });
      // "sfxOnly": ["whoosh", "cash"] keeps just those effects; "sfxGap"
      // thins out whooshes so they never stack up within that many seconds.
      if (Array.isArray(sb.sfxOnly)) cues = cues.filter((c) => sb.sfxOnly.some((n) => c.name === n || c.name.startsWith(n + '-')));
      if (sb.sfxGap) {
        let last = -Infinity;
        cues = cues.sort((a, b) => a.at - b.at).filter((c) => {
          if (!c.name.startsWith('whoosh')) return true;
          if (c.at - last < sb.sfxGap) return false;
          last = c.at; return true;
        });
      }
      const audioFile = path.join(outDir, `.${base}.f32`);
      const samples = SFX.mix(cues, dur, sb.sfxVolume);
      fs.writeFileSync(audioFile, Buffer.from(samples.buffer, samples.byteOffset, samples.byteLength));
      audio = ['-f', 'f32le', '-ar', String(SFX.SR), '-ac', '2', '-i', audioFile];
      s._audioFile = audioFile;
    }
    // --remix: keep the rendered picture, only re-mix and swap the sound.
    if (flag('remix')) {
      for (const ext of ['.mp4', '.mov', '.webm']) {
        const f = path.join(outDir, base + ext);
        if (!fs.existsSync(f) || !audio.length) continue;
        const tmp = f.replace(ext, '.remix' + ext);
        const ac = ext === '.mov' ? ['-c:a', 'pcm_s16le'] : ext === '.webm' ? ['-c:a', 'libopus', '-b:a', '160k'] : ['-c:a', 'aac', '-b:a', '192k', '-ar', '48000'];
        execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', f, ...audio, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', ...ac, '-shortest', ...(ext === '.mp4' ? ['-movflags', '+faststart'] : []), tmp]);
        fs.renameSync(tmp, f);
        console.log('♪', path.basename(f));
      }
      if (s._audioFile) fs.unlinkSync(s._audioFile);
      continue;
    }
    const aenc = audio.length ? ['-map', '0:v', '-map', '1:a', '-ac', '2', ...(alpha ? ['-c:a', 'pcm_s16le'] : ['-c:a', 'aac', '-b:a', '192k'])] : [];
    const enc = alpha
      ? ['-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-qscale:v', '13', '-vendor', 'apl0']
      : [...(flag('tiktok') ? [] : ['-vf', 'scale=1080:1920:flags=lanczos']), '-c:v', 'libx264', '-preset', 'slow', '-crf', flag('tiktok') ? '10' : '15', '-pix_fmt', 'yuv420p', '-movflags', '+faststart'];
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', alpha ? 'png' : 'mjpeg', '-i', '-', ...audio, ...enc, ...aenc, '-r', String(fps), file], { stdio: ['pipe', 'inherit', 'inherit'] });
    const frames = Math.round(dur * fps);
    for (let f = 0; f < frames; f++) {
      await page.evaluate((t) => window.Clip.seek(t), f / fps);
      const buf = await page.screenshot(alpha ? { type: 'png', omitBackground: true } : { type: 'jpeg', quality: 97 });
      if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    }
    ff.stdin.end();
    await new Promise((r, j) => ff.on('close', (c) => (c ? j(new Error('ffmpeg ' + c)) : r())));
    if (s._audioFile) fs.unlinkSync(s._audioFile);
    // --tiktok: crop to the union of all non-black pixels (+4 px), keep H.264.
    // The TikTok app cannot decode alpha video, so overlays must be plain MP4.
    if (flag('tiktok')) {
      const log = require('child_process').spawnSync('ffmpeg', ['-hide_banner', '-i', file, '-vf', 'cropdetect=limit=24:round=2:reset=0', '-f', 'null', '-'], { encoding: 'utf8' }).stderr;
      const m = [...log.matchAll(/crop=(\d+):(\d+):(\d+):(\d+)/g)].pop();
      if (m) {
        let [w, h, x, y] = m.slice(1).map(Number);
        const W = 1080 * SS, H = 1920 * SS, m2 = 4 * SS;
        x = Math.max(0, x - m2); y = Math.max(0, y - m2);
        w = Math.min(W - x, w + 2 * m2) & ~1; h = Math.min(H - y, h + 2 * m2) & ~1;
        const tmp = file.replace(/\.mp4$/, '.crop.mp4');
        execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', file, '-vf', `crop=${w}:${h}:${x}:${y}`, '-c:v', 'libx264', '-profile:v', 'high', '-level', '5.1', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-crf', '14', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-movflags', '+faststart', tmp]);
        fs.renameSync(tmp, file);
      }
    }
    // Alongside the .mov, a small VP9 WebM with alpha for editors that take it.
    if (alpha) execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', file, '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '3M', '-auto-alt-ref', '0', '-c:a', 'libopus', file.replace(/\.mov$/, '.webm')]);
    files.push(file);
    console.log(`✓ ${path.basename(file)}  (${dur}s)`);
  }
  await browser.close();
  if (flag('concat') && files.length && !alpha) {
    const list = path.join(outDir, '_list.txt');
    fs.writeFileSync(list, files.map((f) => `file '${f.replace(/'/g, "'\\''")}'`).join('\n'));
    const all = path.join(outDir, '_alle_szenen.mp4');
    execFileSync('ffmpeg', ['-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', all]);
    fs.unlinkSync(list);
    console.log('✓', path.basename(all));
  }
  console.log('Fertig →', outDir);
})().catch((e) => { console.error(e); process.exit(1); });
