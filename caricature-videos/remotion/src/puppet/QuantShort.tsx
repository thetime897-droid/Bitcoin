// Quanten-Short: weiße Linien-Welt aus Blender, Gelenk-Panda steht im Raum, Grafiken darüber, gelbe Comic-Untertitel am Kopf.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Audio, Img, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { Mouth, spring } from "./PandaPuppet";
import { ActorState, PandaActor } from "./PandaActor";
import { simulate } from "./acting";
import { Car, Confetti, CraneHook, Gum, PROGRAM, Rails, Signs, props, ride } from "./quantActs";
import { FlyClouds, Graphics, cl, io } from "./graphics";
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

// Schleier hinter den Grafiken: weg, wenn die Kulisse selbst die Hauptrolle spielt
const veil = (t: number) => { const E = D.E, w = (a: number, b: number) => io((t - a) / 0.35) * (1 - io((t - b) / 0.35)); return 1.12 - 1.0 * w(E.titel - 0.25, E.markt - 0.35) - 0.95 * w(D.cuts[10], E.folg - 0.3) - 0.5 * w(E.haken - 0.6, E.aus - 0.75); };
let CACHE: ActorState[] | null = null;
const actor = () => (CACHE ??= simulate(PROGRAM, D.frames, D.fps, D.lev, D.mouth.map((m: number) => MOUTHS[m]), D.blinks, (f) => io(D.fly[f] ?? 0)));

const Cap: React.FC<{ t: number; y: number }> = ({ t, y }) => {
  const c = D.caps.find((q: any) => t >= q.s - 0.04 && t < q.x);
  if (!c) return null;
  const k = spring(t - c.s + 0.06, 3.2, 0.6), s = Math.min(1, 21 / c.w.length);
  return <text transform={`translate(540,${y}) skewX(-7) scale(${(0.8 + 0.2 * k) * s})`} textAnchor="middle" fontFamily="Bangers" fontSize={84} letterSpacing={2} fill="#FFE81A" stroke="#0B0B0D" strokeWidth={16} strokeLinejoin="round" paintOrder="stroke">{c.w}</text>;
};

export const QuantShort: React.FC = () => {
  useFonts();
  const f = useCurrentFrame(), t = f / D.fps;
  const [px, py, ph] = D.panda[f] ?? D.panda[D.panda.length - 1], k = ph / 821, s = actor()[Math.min(f, D.frames - 1)], P = props(t, s), rd = ride(t);
  const top = py - ph;
  return (
    <AbsoluteFill style={{ background: "#FBFBFD" }}>
      <Img src={staticFile(`quant/bg/f_${String(Math.min(f, D.frames - 1)).padStart(4, "0")}.jpg`)} style={{ position: "absolute", width: 1080, height: 1920 }} />
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <defs><radialGradient id="sh"><stop offset="0" stopColor="#3a3a58" stopOpacity={0.34} /><stop offset="0.6" stopColor="#3a3a58" stopOpacity={0.16} /><stop offset="1" stopColor="#3a3a58" stopOpacity={0} /></radialGradient>
          <linearGradient id="veil" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor="#fff" stopOpacity={0.6} /><stop offset="0.12" stopColor="#fff" stopOpacity={0.6} /><stop offset="0.72" stopColor="#fff" stopOpacity={0.6} /><stop offset="1" stopColor="#fff" stopOpacity={0} /></linearGradient>
          <linearGradient id="kg" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="196" y2="250"><stop offset="0" stopColor="#000" /><stop offset="1" stopColor="#fff" /></linearGradient><mask id="unter" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920"><rect width={1080} height={1920} fill="url(#kg)" /></mask></defs>
        <rect width={1080} height={1080} fill="url(#veil)" opacity={veil(t) * (1 - 0.7 * io(D.fly[f] ?? 0))} />
        <FlyClouds t={t} cuts={D.cuts} fl={0.9} />
        <text x={540} y={142} textAnchor="middle" fontFamily="Inter" fontWeight={800} fontSize={34} fill="#4A4E5A" stroke="#FBFBFD" strokeWidth={12} paintOrder="stroke">{D.date}</text>
        <text x={540} y={176} textAnchor="middle" fontFamily="Inter" fontWeight={600} fontSize={21} fill="#7A7F8C" stroke="#FBFBFD" strokeWidth={10} paintOrder="stroke">Keine Anlageberatung</text>
        <g mask="url(#unter)"><g transform={`translate(${px},${py}) scale(${k})`}><CraneHook t={t} /></g></g>
        <g transform={`translate(${px},${py}) scale(${k})`}>
          <ellipse cx={s.x + s.wx * 0.5} cy={-4} rx={250 * (1 - Math.min(0.45, s.air / 260))} ry={34 * (1 - Math.min(0.45, s.air / 260))} fill="url(#sh)" opacity={(1 - s.air / 300) * (rd ? 1 - rd.on : 1)} />
          <Confetti t={t} />
          <g transform={rd ? `rotate(${rd.ang},0,-60) translate(0,${rd.sh - 34 * rd.on})` : undefined}>
            {rd && <Rails r={rd} />}
            <PandaActor s={{ ...s, rProp: P.rProp, lProp: P.lProp, rTop: P.rTop, lTop: P.lTop }} beard={P.beard} helmet={P.helmet} head={<Gum t={t} />} />
            {rd && <Car r={rd} />}
          </g>
          <Signs t={t} />
        </g>
        <Graphics t={t} E={D.E} cuts={D.cuts} />
        <Cap t={t} y={Math.max(950, Math.max(960, top - 28) - Math.min(26, s.air * 0.4))} />
      </svg>
      <Audio src={staticFile("quant/audio.wav")} />
    </AbsoluteFill>
  );
};
