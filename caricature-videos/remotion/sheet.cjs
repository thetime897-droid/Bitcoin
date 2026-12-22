// Prüfbilder: node sheet.cjs <bundle> <Composition> <outdir> <frame,frame,…> [scale]   (ein Browser, parallel → schnell)
const { renderStill, selectComposition, openBrowser } = require("@remotion/renderer");
const B = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
(async () => {
  const [, , serveUrl, id, out, frames, scale = "0.34"] = process.argv;
  const puppeteerInstance = await openBrowser("chrome", { browserExecutable: B });
  const composition = await selectComposition({ serveUrl, id, puppeteerInstance, browserExecutable: B });
  const q = frames.split(",").map(Number).filter((f) => f < composition.durationInFrames);
  await Promise.all([0, 1, 2].map(async () => { while (q.length) { const frame = q.shift(); await renderStill({ serveUrl, composition, frame, scale: +scale, output: `${out}/s_${String(frame).padStart(4, "0")}.jpeg`, imageFormat: "jpeg", puppeteerInstance, browserExecutable: B, overwrite: true }); } }));
  await puppeteerInstance.close({ silent: true });
})().catch((e) => { console.error(e); process.exit(1); });
