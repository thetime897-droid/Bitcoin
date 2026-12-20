// Rendert index.html Frame für Frame zu frames.mp4 (1080x1920, 30 fps)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const FPS = 30, url = process.argv[2] || 'http://127.0.0.1:8765/index.html', out = process.argv[3] || 'frames.mp4';
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto(url); await p.evaluate(() => window.ready);
  const total = await p.evaluate(() => TOTAL);
  const starts = await p.evaluate(() => SCENE_STARTS);
  require('fs').writeFileSync('scenes.json', JSON.stringify({ total, starts }));
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.round(total * FPS);
  for (let f = 0; f < n; f++) {
    await p.evaluate(t => renderAt(t), f / FPS);
    const buf = await p.locator('#c').screenshot({ type: 'jpeg', quality: 95 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 150 === 0) console.log(`frame ${f}/${n}`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close();
})();
