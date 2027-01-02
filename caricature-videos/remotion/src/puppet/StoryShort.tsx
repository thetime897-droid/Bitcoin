// Allgemeiner Story-Short (Originalton + Orte aus storyrender.py + Panda-Schauspieler). Ein neues Video liefert nur Daten, Regiebuch und Grafiken.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Audio, Img, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { Mouth, spring } from "./PandaPuppet";
import { ActorState, PandaActor } from "./PandaActor";
import { Program, simulate } from "./acting";

export type Story = {
  name: string; data: any; program: Program; show: [number, number][];
  base?: (t: number) => { dx: number; z: number };                       // steht auf einem Podest / rutscht: Versatz in Panda-Einheiten
  props?: (t: number, s: ActorState) => Partial<ActorState>;
  maske?: (t: number, K: any) => string | null;                          // Pfad der sichtbaren Fläche: was darunter liegt, steckt z. B. im Schnee
  kopf?: (t: number, s: ActorState) => React.ReactNode;                  // sitzt fest auf dem Kopf (Schneehaube)
  Signs?: React.FC<{ t: number }>; Graphics: React.FC<{ t: number; E: Record<string, number>; K: any }>;
  Caption?: React.FC<{ D: any; t: number; x: number; y: number; w: number }>;          // eigener Untertitel-Stil statt Bangers
};
const MOUTHS: Mouth[] = ["zu", "klein", "mittel", "gross", "oh"];

const Cap: React.FC<{ D: any; t: number; x: number; y: number; w: number }> = ({ D, t, x, y, w }) => {
  const c = D.caps.find((q: any) => t >= q.s - 0.04 && t < q.x); if (!c) return null;
  const k = c.s < 0.05 ? 1 : spring(t - c.s + 0.06, 3.2, 0.6), s = Math.min(1, w / (c.w.length * 38));
  return <text transform={`translate(${x},${y}) skewX(-7) scale(${(0.8 + 0.2 * k) * s})`} textAnchor="middle" fontFamily="Bangers" fontSize={84} letterSpacing={2} fill="#FFE81A" stroke="#0B0B0D" strokeWidth={16} strokeLinejoin="round" paintOrder="stroke">{c.w}</text>;
};

/** Echt-Look: enger Kontaktschatten unter jedem Schuh, weicher Schatten der Figur; auf nassem Boden dazu eine schwache Spiegelung */
const Boden: React.FC<{ s: ActorState; nass: number; schmal?: boolean }> = ({ s, nass, schmal }) => { const ar = Math.max(0, s.air), o = 1 - Math.min(0.75, ar / 200);
  return <g><defs><radialGradient id="bsh"><stop offset="0" stopColor="#04060A" stopOpacity={0.62} /><stop offset="0.55" stopColor="#04060A" stopOpacity={0.3} /><stop offset="1" stopColor="#04060A" stopOpacity={0} /></radialGradient><linearGradient id="spg" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor="#fff" stopOpacity={1} /><stop offset="1" stopColor="#fff" stopOpacity={0} /></linearGradient><mask id="spm"><rect x={-900} y={0} width={1800} height={420} fill="url(#spg)" /></mask><filter id="spb" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="3 9" /></filter></defs>
    {nass > 0 && <g mask="url(#spm)" opacity={nass * o}><g filter="url(#spb)"><g transform="translate(0,14) scale(1,-1)"><PandaActor s={s} id="spiegel" /></g></g></g>}
    {!schmal && <ellipse cx={s.x + s.wx * 0.5 + 40} cy={8} rx={330} ry={50} fill="url(#bsh)" opacity={o * 0.9} />}{[s.flx, s.frx].map((x, i) => <ellipse key={i} cx={x} cy={0} rx={96} ry={17} fill="url(#bsh)" opacity={o * Math.max(0, 1 - (i ? s.fry : s.fly) / 60)} />)}</g>; };

export const story = ({ name, data: D, program, show, base, props, maske, kopf, Signs, Graphics, Caption = Cap }: Story): React.FC => {
  let cache: ActorState[] | null = null;
  const actor = () => (cache ??= simulate(program, D.frames, D.fps, D.lev, D.mouth.map((m: number) => MOUTHS[m]), D.blinks, () => 0).map((s, f, A) => { if (!D.mund) return s;                       // Mund folgt der Aufnahme (tools/mundsync.py); Lächeln ↔ ernst geht weich über
    const n = Math.round(D.fps * 0.1); let a = 0, b = 0; for (let k = -n; k <= n; k++) { const w = n + 1 - Math.abs(k); a += w * ((A[Math.max(0, Math.min(A.length - 1, f + k))] as any).mf ?? 0); b += w; } return { ...s, mo: D.mund[f][0], mr: D.mund[f][1], mf2: a / b } as any; }).map((s: any) => (s.mf2 === undefined ? s : { ...s, mf: s.mf2 })));
  return () => {
    const [h] = useState(() => delayRender("Schriften")), [VORN, setVorn] = useState<Set<number> | null>(null);
    useEffect(() => { if (!D.hell) return; const w = delayRender("Vordergrund"); fetch(staticFile(`${name}/bg/vorn.json`)).then((r) => r.json()).then((q) => { setVorn(new Set(q)); continueRender(w); }); }, []);
    useEffect(() => { Promise.all([["Anton", "fox/anton.woff2"], ["Inter", "fox/inter.otf"], ["Bangers", "quant/bangers.woff2"], ["Bangers", "quant/bangers-ext.woff2", "U+0100-024F"]].map(async ([n, u, r]) => (document.fonts as any).add(await new FontFace(n, `url(${staticFile(u)})`, r ? { unicodeRange: r } : {}).load()))).then(() => continueRender(h)); }, [h]);
    const f = Math.min(useCurrentFrame(), D.frames - 1), t = f / D.fps, st = D.st.find((s: any) => t < s.t1) ?? D.st[D.st.length - 1], P = D.panda[f], s = actor()[f];
    const on = P && show.some(([a, b]) => t >= a && t < b), K = Object.fromEntries(Object.entries(D.anker).map(([k, v]: any) => [k, v[f]])), b = base?.(t) ?? { dx: 0, z: 0 };
    const vorn = on && st.vorn && VORN?.has(f), ar = Math.max(0, s.air), cv = st.caps.find((q: any) => t >= q[0] && t < q[1]), mk = maske?.(t, K), cap = cv ? cv.slice(2) : st.cap === "kopf" ? [st.capx?.[0] ?? 540, Math.max(955, P ? P[1] - 850 * P[2] : 955), st.capx?.[1] ?? 800] : D.fluss && P ? [Math.min(P[0], 540), Math.max(288, P[1] - (842 + ar - Math.min(0, s.y)) * P[2] - 18), 540] : Array.isArray(st.cap) ? st.cap : [540, st.cap, 800];
    return (
      <AbsoluteFill style={{ background: "#FBFBFD" }}>
        <Img src={staticFile(`${name}/bg/f_${String(f).padStart(4, "0")}.jpg`)} style={{ position: "absolute", width: 1080, height: 1920 }} />
        <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
          <defs><radialGradient id="sh"><stop offset="0" stopColor="#3a3a58" stopOpacity={0.34} /><stop offset="0.6" stopColor="#3a3a58" stopOpacity={0.16} /><stop offset="1" stopColor="#3a3a58" stopOpacity={0} /></radialGradient>
            <linearGradient id="veil" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor="#fff" stopOpacity={0.5} /><stop offset="0.55" stopColor="#fff" stopOpacity={0.34} /><stop offset="1" stopColor="#fff" stopOpacity={0} /></linearGradient>
            {on && P[3] !== undefined && <clipPath id="kante"><rect x={-200} y={-200} width={1500} height={P[3] + 200} /></clipPath>}</defs>
          <rect width={1080} height={820} fill="url(#veil)" fillOpacity={D.licht === "kino" ? 0.25 : 1} opacity={st.veil} />
          {D.kopf && <><defs><linearGradient id="kopfband" x1="0" x2="0" y1="0" y2="1"><stop offset="0.45" stopColor="#06090F" stopOpacity={0.46} /><stop offset="1" stopColor="#06090F" stopOpacity={0} /></linearGradient></defs><rect width={1080} height={340} fill="url(#kopfband)" /></>}
          {D.safe ? <text x={74} y={184} fontFamily="Inter" fontWeight={600} fontSize={19} fill={D.hell ? "#4C5462" : Caption === Cap ? "#3E4250" : "#fff"} opacity={D.hell ? 0.9 : Caption === Cap ? 0.55 : 0.85} style={D.hell ? { paintOrder: "stroke", stroke: "rgba(255,255,255,.88)", strokeWidth: 5, strokeLinejoin: "round" } : Caption === Cap ? undefined : { textShadow: "0 1px 2px rgba(8,14,26,.85), 0 0 9px rgba(8,14,26,.75)" }}>{D.kanal ?? "Panda investiert Talks"} · {D.date} · Keine Anlageberatung{D.hinweis ? ` · ${D.hinweis}` : ""}</text> : <><text x={540} y={142} textAnchor="middle" fontFamily="Inter" fontWeight={800} fontSize={34} fill="#4A4E5A" stroke="#FBFBFD" strokeWidth={12} paintOrder="stroke">{D.date}</text>
          <text x={540} y={176} textAnchor="middle" fontFamily="Inter" fontWeight={600} fontSize={21} fill="#7A7F8C" stroke="#FBFBFD" strokeWidth={10} paintOrder="stroke">Keine Anlageberatung</text></>}
          {on && mk && <mask id="steckt" maskUnits="userSpaceOnUse" x={-200} y={-200} width={1500} height={2400}><path d={mk} fill="#fff" style={{ filter: "blur(1.6px)" }} /></mask>}
          {on && <g mask={mk ? "url(#steckt)" : undefined}><g clipPath={P[3] !== undefined ? "url(#kante)" : undefined}><g transform={`translate(${P[0] + b.dx * P[2]},${P[1] - b.z * P[2]}) scale(${P[2]})`}>
            {D.licht === "kino" && <g transform={`translate(${s.x + s.wx * 0.5},-6) skewX(-58) scale(1,${0.34 * (1 - Math.min(0.5, ar / 260))})`} opacity={Math.max(0, 1 - ar / 300)}><ellipse cx={0} cy={-250} rx={205} ry={300} fill="url(#sh)" /><ellipse cx={0} cy={-560} rx={215} ry={215} fill="url(#sh)" /></g>}
            {P[3] === undefined && D.boden?.[st.room] !== -1 && <ellipse cx={s.x + s.wx * 0.5} cy={-4} rx={250 * (1 - Math.min(0.45, ar / 260))} ry={34 * (1 - Math.min(0.45, ar / 260))} fill="url(#sh)" opacity={Math.max(0, 1 - ar / 300)} />}
            {D.boden && <Boden s={s} nass={D.boden[st.room] ?? 0} schmal={D.boden[st.room] === -1} />}
            <PandaActor s={{ ...s, ...(props?.(t, s) ?? {}) }} head={kopf?.(t, s)} />
            {Signs && <g transform={`translate(${s.x},${-Math.min(0, s.air)})`}><Signs t={t} /></g>}
          </g></g></g>}
          {vorn && <image href={staticFile(`${name}/bg/v_${String(f).padStart(4, "0")}.png`)} x={0} y={0} width={1080} height={1920} />}
          <Graphics t={t} E={D.E} K={K} />
          <Caption D={D} t={t} x={cap[0]} y={cap[1]} w={cap[2]} />
        </svg>
        <Audio src={staticFile(`${name}/audio.wav`)} />
      </AbsoluteFill>
    );
  };
};
