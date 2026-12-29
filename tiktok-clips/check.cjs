// Stil-Check vor dem Export: node check.cjs storyboards/<name>.json [--boerse]
// Prüft Signalfarben, Textmenge und Wiederholungen. Hinweise blockieren nichts.
const fs = require('fs'), sb = JSON.parse(fs.readFileSync(process.argv[2])), sc = sb.scenes, out = [];
const tones = (o, a = []) => { if (o && typeof o === 'object') Object.entries(o).forEach(([k, v]) => (/tone/i.test(k) && typeof v === 'string' ? a.push(v) : tones(v, a))); return a; };
const all = new Set(sc.flatMap((s) => tones(s.params)));
if (process.argv.includes('--boerse')) ['green', 'red'].forEach((c) => all.has(c) || out.push(`Signalfarbe fehlt im ganzen Video: ${c}`));
sc.forEach((s, i) => {
  const p = s.params || {}, t = (p.title || '').replace(/\*/g, '');
  if (t.length > 30) out.push(`${s.id}: Titel zu lang (${t.length} Zeichen, max. 30)`);
  if ((t.match(/./g) || []).length && !/\*/.test(p.title)) out.push(`${s.id}: Titel ohne farbiges Signalwort`);
  if ((p.pills || []).filter((q) => !q.until).length > 1) out.push(`${s.id}: mehr als ein Label gleichzeitig`);
  if (i && sc[i - 1].type === s.type && s.type !== 'cxProb') out.push(`${s.id}: gleiche Szene wie Clip davor (${s.type})`);
  const down = /[−-]\s?\d/.test(p.text || ''); if (down && ['green'].includes(p.tone)) out.push(`${s.id}: Minus in Grün`);
});
console.log(out.length ? out.map((x) => '⚠ ' + x).join('\n') : '✔ Stil-Check ohne Hinweise');
