// Quanten-Short: weiße Linien-Welt aus Blender, Gelenk-Panda steht im Raum, Grafiken darüber, gelbe Comic-Untertitel am Kopf.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Audio, Img, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { GEST, Gesture, Mouth, PandaPuppet, mixGesture, spring } from "./PandaPuppet";
import { Graphics, cl, io } from "./graphics";
import data from "../generated/quant.json";

const D: any = data;
const MOUTHS: Mouth[] = ["zu", "klein", "mittel", "gross", "oh"];
export const QUANT = { frames: D.frames as number, fps: D.fps as number };

const useFonts = () => {
  const [h] = useState(() => delayRender("Schriften"));
  useEffect(() => {
    Promise.all([["Anton", "fox/anton.woff2"], ["Inter", "fox/inter.otf"], ["Bangers", "quant/bangers.woff2"]].map(async ([n, f]) => {
      const ff = new FontFace(n, `url(${staticFile(f)})`); (document.fonts as any).add(await ff.load());
    })).then(() => continueRender(h));
  }, [h]);
};

const Spark: React.FC<{ x: number; y: number; s: number; t: number; p: number }> = ({ x, y, s, t, p }) => {
  const k = s * (0.55 + 0.45 * Math.sin(t * 3.1 + p));
  return <path transform={`translate(${x},${y + Math.sin(t * 1.7 + p) * 4}) scale(${k})`} d="M0,-20 Q3,-3 20,0 Q3,3 0,20 Q-3,3 -20,0 Q-3,-3 0,-20 Z" fill="#7BE3B8" stroke="#12A66E" strokeWidth={3} strokeLinejoin="round" />;
};

const stateAt = (t: number, f: number) => {
  const gs: [number, string][] = D.gest;
  let i = 0;
  while (i < gs.length - 1 && gs[i + 1][0] <= t) i++;
  const cur = GEST[gs[i][1]], prev = i ? GEST[gs[i - 1][1]] : GEST.ruhe;
  const m = mixGesture(prev, cur, i ? t - gs[i][0] : 9);
  const lev = D.lev[f] ?? 0, fly = io(D.fly[f] ?? 0);
  // Im Flug: Arme schwingen im Laufschritt, Hände locker
  const ph = t * Math.PI * 2 * 1.7, sw = Math.sin(ph);
  const L = (a: number, b: number) => a + (b - a) * fly;
  const beat = -9 * lev + 1.6 * Math.sin(t * 2.3), beat2 = -5 * lev + 1.4 * Math.sin(t * 1.9 + 1);
  const g: Gesture = {
    r: { ...m.g.r, a1: L(m.g.r.a1 + beat * 0.35, 74 + sw * 16), a2: L(m.g.r.a2 + (m.g.r.a2 > 60 && !m.g.r.prop ? beat * 0.3 : beat), 86 + sw * 22), h: fly > 0.5 ? "faust" : m.g.r.h, prop: fly > 0.5 ? undefined : m.g.r.prop },
    l: { ...m.g.l, a1: L(m.g.l.a1 + beat2 * 0.35, 74 - sw * 16), a2: L(m.g.l.a2 + (m.g.l.a2 > 60 ? beat2 * 0.3 : beat2), 86 - sw * 22), h: fly > 0.5 ? "faust" : m.g.l.h },
  };
  const lid = D.blinks.reduce((a: number, b: number) => Math.max(a, 0.55 * cl(1 - Math.abs(t - b - 0.07) / 0.09)), 0);
  return {
    g, hsR: m.hsR, hsL: m.hsL, mouth: MOUTHS[D.mouth[f] ?? 0], lid,
    turn: L((m.g.turn ?? 0) + 0.8 * Math.sin(t * 0.9), 1), tilt: L((m.g.tilt ?? 0) + 1.3 * Math.sin(t * 1.3) + 1.8 * lev, sw * 2), lean: L((m.g.lean ?? 0) + 0.8 * Math.sin(t * 1.05 + 0.6), sw * 1.5),
    walk: ph, walkK: fly, breath: Math.sin(t * 2.1), bob: -5 * lev * (1 - fly),
  };
};

const Cap: React.FC<{ t: number; y: number }> = ({ t, y }) => {
  const c = D.caps.find((q: any) => t >= q.s - 0.04 && t < q.x);
  if (!c) return null;
  const k = spring(t - c.s + 0.06, 3.2, 0.6), s = Math.min(1, 21 / c.w.length);
  return <text transform={`translate(540,${y}) skewX(-7) scale(${(0.8 + 0.2 * k) * s})`} textAnchor="middle" fontFamily="Bangers" fontSize={84} letterSpacing={2} fill="#FFE81A" stroke="#0B0B0D" strokeWidth={16} strokeLinejoin="round" paintOrder="stroke">{c.w}</text>;
};

export const QuantShort: React.FC = () => {
  useFonts();
  const f = useCurrentFrame(), t = f / D.fps;
  const [px, py, ph] = D.panda[f] ?? D.panda[D.panda.length - 1], k = ph / 821, s = stateAt(t, f);
  const top = py - ph;
  return (
    <AbsoluteFill style={{ background: "#FBFBFD" }}>
      <Img src={staticFile(`quant/bg/f_${String(Math.min(f, D.frames - 1)).padStart(4, "0")}.jpg`)} style={{ position: "absolute", width: 1080, height: 1920 }} />
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <defs><radialGradient id="sh"><stop offset="0" stopColor="#3a3a58" stopOpacity={0.34} /><stop offset="0.6" stopColor="#3a3a58" stopOpacity={0.16} /><stop offset="1" stopColor="#3a3a58" stopOpacity={0} /></radialGradient></defs>
        <text x={540} y={142} textAnchor="middle" fontFamily="Inter" fontWeight={800} fontSize={34} fill="#4A4E5A" stroke="#FBFBFD" strokeWidth={12} paintOrder="stroke">{D.date}</text>
        <text x={540} y={176} textAnchor="middle" fontFamily="Inter" fontWeight={600} fontSize={21} fill="#7A7F8C" stroke="#FBFBFD" strokeWidth={10} paintOrder="stroke">Keine Anlageberatung</text>
        <g transform={`translate(${px},${py}) scale(${k})`}>
          <ellipse cy={-4} rx={(250 + 60 * s.walkK)} ry={34} fill="url(#sh)" />
          <Spark x={-268} y={-560} s={1.15} t={t} p={0} /><Spark x={-296} y={-508} s={0.65} t={t} p={2} /><Spark x={262} y={-700} s={1.05} t={t} p={1.2} /><Spark x={300} y={-648} s={0.7} t={t} p={3.4} />
          <PandaPuppet s={s} />
        </g>
        <Graphics t={t} E={D.E} cuts={D.cuts} />
        <Cap t={t} y={Math.max(960, top - 28)} />
      </svg>
      <Audio src={staticFile("quant/audio.wav")} />
    </AbsoluteFill>
  );
};
