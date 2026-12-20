// 3D-Stadt-News: Blender-Kamerafahrt durch eine cleane Stadt (Hintergrund-Frames), die News-Grafiken leben auf den
// Billboards (pro Frame per Homographie auf die vier Bildschirm-Ecken aus Blender gelegt), Panda als Moderator vorne.
import React, { useEffect, useMemo, useState } from "react";
import { AbsoluteFill, Audio, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Panda as RasterPanda, DeskData } from "../DeskShort";
import { OPT, Card3D, ANTON, INTER, spr, BigNumber, BigEmoji, Payment, CapBar, RuleCard, NoTiles, FollowCard } from "../fox/FoxGraphics";
import { Face } from "../fox/PandaBust";

type G = { type: string; p: any; st: number; ts: number; t1: number };
type Cap = { s: number; e: number; words: { w: string; c?: string }[] };
export type CityData = {
  name: string; fps: number; frames: number; have: number[]; stations: { t0: number; fly: number }[];
  track: number[][][][]; gfx: G[]; caps: Cap[]; audio: string; chapters: { t: number; label: string }[];
  intro: [number, number]; disclaimer: string;
};

const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const ease = (u: number) => { const x = clamp(u); return x * x * (3 - 2 * x); };
const BASE: Face = { eyes: "happy", gaze: [0, 0], lid: 0, brow: 0, browTilt: 0, vis: "X", open: 0, smile: 1, shock: 0, blush: 0 };
const SW = 1080, SH = 675;                 // virtuelle Bildschirm-Fläche (16:10)
const GREEN = "#17B26A";

const useFonts = () => {
  const [h] = useState(() => delayRender("fonts"));
  useEffect(() => {
    Promise.all([new FontFace(ANTON, `url(${staticFile("fox/anton.woff2")})`).load(), new FontFace(INTER, `url(${staticFile("fox/inter.otf")})`).load()])
      .then((fs) => { fs.forEach((f) => (document.fonts as any).add(f)); continueRender(h); }).catch(() => continueRender(h));
  }, [h]);
};

// Einheitsquadrat → Viereck (Heckbert), als CSS matrix3d für ein Element der Größe w×h
const quadMatrix = (q: number[][], w: number, h: number) => {
  const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = q;
  const dx1 = x1 - x2, dx2 = x3 - x2, dy1 = y1 - y2, dy2 = y3 - y2;
  const sx = x0 - x1 + x2 - x3, sy = y0 - y1 + y2 - y3;
  let g = 0, hh = 0;
  if (Math.abs(sx) > 1e-9 || Math.abs(sy) > 1e-9) {
    const den = dx1 * dy2 - dx2 * dy1;
    g = (sx * dy2 - dx2 * sy) / den; hh = (dx1 * sy - sx * dy1) / den;
  }
  const a = x1 - x0 + g * x1, b = x3 - x0 + hh * x3, c = x0, d = y1 - y0 + g * y1, e = y3 - y0 + hh * y3, f = y0;
  return `matrix3d(${a / w},${d / w},0,${g / w},${b / h},${e / h},0,${hh / h},0,0,1,0,${c},${f},0,1)`;
};

const gfxEl = (g: G, lt: number) => {
  const p = g.p || {};
  switch (g.type) {
    case "card": return <Card3D lt={lt} coins={p.coins} label={p.label} w={(p.w ?? 600) * 1.05} />;
    case "number": return <BigNumber lt={lt} value={p.value} suffix={p.suffix} prefix={p.prefix} label={p.label} emoji={p.emoji} color={p.color} />;
    case "emoji": return <BigEmoji lt={lt} n={p.n} label={p.label} ring={p.ring} size={(p.size ?? 330) * 0.9} labelColor={p.labelColor} />;
    case "payment": return <Payment lt={lt} />;
    case "cap": return <CapBar lt={lt} />;
    case "rule": return <RuleCard lt={lt} fail={p.fail} />;
    case "no": return <NoTiles lt={lt} at={p.at} />;
    case "follow": return <FollowCard lt={lt} face={BASE} />;
  }
  return null;
};
const FIT: Record<string, number> = { card: 1.0, number: 1.05, emoji: 0.95, payment: 0.95, cap: 1.05, rule: 1.0, no: 0.95, follow: 1.0 };

// Ein Billboard-Bildschirm: Einschalten (Lichtlinie öffnet sich), Inhalt, Wechsel per Wisch, LED-Raster + Glanz
const Screen: React.FC<{ q: number[][]; items: G[]; t: number; on: number }> = ({ q, items, t, on }) => {
  const cur = items[items.length - 1];
  const prev = items.length > 1 ? items[items.length - 2] : null;
  const u = t - on;                               // seit Einschalten
  const open = ease(u / 0.22);                    // Lichtlinie → volle Höhe
  const sw = prev ? ease((t - cur.ts) / 0.32) : 1;  // Inhaltswechsel
  const flash = Math.exp(-Math.max(0, u - 0.18) * 9) * (u > 0 ? 1 : 0);
  const content = (g: G, x: number) => (
    <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center",
      transform: `translateX(${x * SW}px)` }}>
      <div style={{ transform: `scale(${FIT[g.type] ?? 1})` }}>{gfxEl(g, t - g.ts)}</div>
    </div>
  );
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: SW, height: SH, transformOrigin: "0 0", transform: quadMatrix(q, SW, SH) }}>
      <div style={{ position: "absolute", inset: 0, overflow: "hidden", background: "linear-gradient(160deg, #FFFFFF 0%, #F3F7F5 55%, #E9F1EE 100%)",
        clipPath: `inset(${(1 - open) * 50}% 0 ${(1 - open) * 50}% 0)` }}>
        {prev && sw < 1 && content(prev, -sw)}
        {content(cur, prev ? 1 - sw : 0)}
        {/* LED-Raster + Glanzstreifen: wirkt wie ein echter Bildschirm in der Stadt */}
        <div style={{ position: "absolute", inset: 0, backgroundImage: "repeating-linear-gradient(0deg, rgba(0,0,0,0.035) 0 2px, transparent 2px 5px)" }} />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(115deg, rgba(255,255,255,0) 30%, rgba(255,255,255,0.28) 42%, rgba(255,255,255,0) 54%)" }} />
        <div style={{ position: "absolute", inset: 0, background: "#FFFFFF", opacity: flash * 0.85 }} />
      </div>
    </div>
  );
};

export const CityShort: React.FC<{ data: CityData; panda: DeskData }> = ({ data: D, panda: RP }) => {
  useFonts();
  OPT.card3d = true; OPT.coin3d = true; OPT.raster = true;
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const have = useMemo(() => new Set(D.have), [D.have]);

  // Hintergrund: gerendertes Frame oder Mischung der Nachbarn (ruhige Halte-Phasen wurden nur jedes 2. Bild gerendert)
  const f1 = frame + 1;
  const bg = (f: number) => staticFile(`${D.name}/bg/f_${String(f).padStart(4, "0")}.jpg`);
  let back: React.ReactNode;
  if (have.has(f1)) back = <Img src={bg(f1)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }} />;
  else {
    let a = f1 - 1; while (a > 1 && !have.has(a)) a--;
    let b = f1 + 1; while (b < D.frames && !have.has(b)) b++;
    back = <>
      {have.has(a) && <Img src={bg(a)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }} />}
      {have.has(b) && <Img src={bg(b)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", opacity: (f1 - a) / (b - a) }} />}
    </>;
  }

  // Billboards: jede Station zeigt ihre Grafiken, sobald die Kamera angekommen ist
  const tr = D.track[Math.min(frame, D.track.length - 1)];
  const screens = D.stations.map((s, k) => {
    const items = D.gfx.filter((g) => g.st === k && g.ts <= t);
    if (!items.length) return null;
    const q = tr[k];
    if (q.some((p) => p[2] <= 0.5)) return null;
    if (q.every((p) => p[0] < -400 || p[0] > 1480) || q.every((p) => p[1] < -400 || p[1] > 2320)) return null;
    return <Screen key={k} q={q} items={items} t={t} on={items[0].ts} />;
  });

  // Panda: fährt im Einstieg von unten rein, sonst fest (Bewegung kommt aus dem Rig)
  const pin = ease((t - D.intro[1] + 0.35) / 0.45);
  const py = (1 - pin) * 700;
  const pf = RP.panda.frames[Math.min(frame, RP.panda.frames.length - 1)];
  const P = RP.panda.poses[pf[0]];
  const headTop = RP.panda.feet - P.body.h + pf[3] + (P.oy ?? 0) + P.head.y + py;
  const capY = Math.min(1040, headTop) - 58;
  const cap = D.caps.find((c) => c.s - 0.03 <= t && t < c.e + 0.12);
  const ck = cap ? spr(t - cap.s, 9, 0.5) : 0;

  // Kapitel-Leiste (Retention): Segmente füllen sich, aktives Kapitel hervorgehoben
  const chs = D.chapters;
  const total = D.frames / fps;
  return (
    <AbsoluteFill style={{ background: "#DCE8F2", overflow: "hidden" }}>
      <Audio src={staticFile(D.audio)} />
      {back}
      {screens}
      {/* weicher Boden-Verlauf hinter dem Panda: verankert die Figur, ohne die Stadt zu verdecken */}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(255,255,255,0) 58%, rgba(255,255,255,0.18) 78%, rgba(255,255,255,0.42) 100%)" }} />
      <AbsoluteFill style={{ transform: `translateY(${py}px)`, filter: "drop-shadow(0 20px 34px rgba(20,30,45,0.35))" }}>
        <RasterPanda data={RP} frame={frame} />
      </AbsoluteFill>
      {cap && pin > 0.6 && (
        <div style={{ position: "absolute", left: 40, right: 40, top: capY - 60, textAlign: "center", transform: `scale(${0.85 + 0.15 * ck})`, opacity: clamp(ck * 3) }}>
          {cap.words.map((w, i) => (
            <span key={i} style={{ display: "inline-block", margin: "0 12px", fontFamily: ANTON, fontSize: 96, lineHeight: 1, letterSpacing: 1,
              color: w.c ?? "#111111", WebkitTextStroke: "14px #FFFFFF", paintOrder: "stroke fill", transform: "skewX(-9deg)",
              filter: "drop-shadow(0 6px 8px rgba(0,0,0,0.25))" }}>{w.w}</span>
          ))}
        </div>
      )}
      <div style={{ position: "absolute", left: 60, right: 150, top: 64, display: "flex", gap: 10 }}>
        {chs.map((c, i) => {
          const end = i + 1 < chs.length ? chs[i + 1].t : total;
          const k = clamp((t - c.t) / (end - c.t));
          const act = t >= c.t && t < end;
          return (
            <div key={i} style={{ flex: 1 }}>
              <div style={{ height: 8, borderRadius: 4, background: "rgba(255,255,255,0.55)", overflow: "hidden", boxShadow: "0 2px 8px rgba(0,0,0,0.12)" }}>
                <div style={{ width: `${k * 100}%`, height: "100%", background: GREEN }} />
              </div>
              <div style={{ marginTop: 10, fontFamily: INTER, fontWeight: 800, fontSize: 24, letterSpacing: 0.3, color: act ? "#111" : "rgba(17,17,17,0.45)",
                textShadow: "0 0 10px rgba(255,255,255,0.9), 0 0 3px rgba(255,255,255,0.9)" }}>{c.label}</div>
            </div>
          );
        })}
      </div>
      <div style={{ position: "absolute", left: 60, top: 140, fontFamily: INTER, fontSize: 19, color: "rgba(17,17,17,0.55)", letterSpacing: 1,
        textShadow: "0 0 8px rgba(255,255,255,0.9)" }}>{D.disclaimer.toUpperCase()}</div>
    </AbsoluteFill>
  );
};
