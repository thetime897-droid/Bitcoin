// Kurzvideo im Fuchs-Referenzstil mit dem Vektor-Panda: Brustbild unten, ein Objekt oben, Wort-Untertitel dazwischen,
// Farbschein je Beat, Mimik/Geste je Beat, Mund aus der Stimme (Viseme), Stadt-Kulisse im Einstieg.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { PandaBust, Face, Gesture } from "./PandaBust";
import { ANTON, INTER, spr, MetalCard, BigNumber, BigEmoji, Payment, CapBar, RuleCard, NoTiles, FollowCard, CityBg, Pill } from "./FoxGraphics";

type Beat = { t: number; face: Partial<Face>; g: Gesture; x: number; s: number; glow: string | null; city?: boolean;
  sweat?: number; marks?: number; question?: number };
type Gfx = { t0: number; t1: number; type: string; y?: number; p: any };
type Cap = { s: number; e: number; words: { w: string; c?: string }[] };
export type FoxData = { name: string; fps: number; frames: number; w: number; h: number; audio: string;
  vis: string[]; mouth: [number, number][]; beats: Beat[]; gfx: Gfx[]; caps: Cap[]; blinks: number[]; looks: { t: number; d: number; gaze: [number, number] }[];
  disclaimer?: string };

const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const ease = (u: number) => { const x = clamp(u); return x * x * (3 - 2 * x); };
const BG = "#F8F2E7";
const BASE: Face = { eyes: "open", gaze: [0, 0], lid: 0, brow: 0, browTilt: 0, vis: "X", open: 0, smile: 0.6, shock: 0, blush: 0 };

const useFonts = () => {
  const [h] = useState(() => delayRender("fonts"));
  useEffect(() => {
    Promise.all([new FontFace(ANTON, `url(${staticFile("fox/anton.woff2")})`).load(), new FontFace(INTER, `url(${staticFile("fox/inter.otf")})`).load()])
      .then((fs) => { fs.forEach((f) => (document.fonts as any).add(f)); continueRender(h); }).catch(() => continueRender(h));
  }, [h]);
};

const Graphic: React.FC<{ g: Gfx; t: number; fps: number; face: Face }> = ({ g, t, face }) => {
  const lt = t - g.t0;
  const out = clamp((t - (g.t1 - 0.16)) / 0.16);
  const p = g.p || {};
  let el: React.ReactNode = null;
  switch (g.type) {
    case "card": el = <MetalCard lt={lt} coins={p.coins} label={p.label} w={p.w ?? 600} />; break;
    case "number": el = <BigNumber lt={lt} value={p.value} suffix={p.suffix} prefix={p.prefix} label={p.label} emoji={p.emoji} color={p.color} />; break;
    case "emoji": el = <BigEmoji lt={lt} n={p.n} label={p.label} ring={p.ring} size={p.size} labelColor={p.labelColor} />; break;
    case "payment": el = <Payment lt={lt} />; break;
    case "cap": el = <CapBar lt={lt} />; break;
    case "rule": el = <RuleCard lt={lt} fail={p.fail} />; break;
    case "no": el = <NoTiles lt={lt} at={p.at} />; break;
    case "follow": el = <FollowCard lt={lt} face={face} />; break;
  }
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: g.y ?? 500, height: 0, display: "flex", justifyContent: "center", alignItems: "flex-start" }}>
      <div style={{ transform: `translateY(-50%) scale(${(p.scale ?? 1.12) * (1 - 0.6 * out)}) translateY(${6 * Math.sin(lt * 2.1)}px)`, opacity: 1 - out }}>{el}</div>
    </div>
  );
};

export const FoxShort: React.FC<{ data: FoxData }> = ({ data }) => {
  useFonts();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const D = data;
  let bi = 0;
  D.beats.forEach((b, i) => { if (b.t <= t) bi = i; });
  const B = D.beats[bi], PB = D.beats[Math.max(0, bi - 1)];
  const bt = t - B.t;

  // Gesicht: Beat-Mimik + Mund aus der Stimme + Blinzeln + Blick zur neuen Grafik
  const [vi, op] = D.mouth[Math.min(frame, D.mouth.length - 1)];
  let lid = 0;
  for (const b of D.blinks) { const u = (t - b) / 0.16; if (u >= 0 && u <= 1) lid = Math.max(lid, 0.55 * Math.sin(Math.PI * u)); }
  const f: Face = { ...BASE, ...B.face, vis: D.vis[vi], open: op / 100, lid };
  for (const l of D.looks) {
    const u = t - l.t;
    if (u >= 0 && u < l.d) { const k = Math.min(ease(u / 0.15), ease((l.d - u) / 0.2)); f.gaze = [f.gaze[0] * (1 - k) + l.gaze[0] * k, f.gaze[1] * (1 - k) + l.gaze[1] * k]; }
  }
  const speaking = op > 5 ? 1 : 0;

  // Körper: Position je Beat (weich), Größe = harter Schnitt, kleiner Squash beim Mimikwechsel, Sprech-Wippen
  const xk = ease(bt / 0.28);
  const px = PB.x + (B.x - PB.x) * (bi === 0 ? 1 : xk);
  const pop = Math.exp(-bt * 9) * Math.sin(bt * 26) * 0.035;
  const bob = Math.sin(t * 5.2) * 4 * speaking + Math.sin(t * 1.3) * 3;
  const rot = Math.sin(t * 2.3) * 1.2 + (f.shock > 0 ? Math.sin(t * 40) * 0.6 : 0);
  const S = B.s;
  const PW = 1000 * S;                       // Breite der Figur
  const earTop = 1078 - (S - 1) * 260;       // Ohren-Oberkante im Bild
  const top = earTop - 130 * S;

  // Untertitel
  const cap = D.caps.find((c) => c.s - 0.03 <= t && t < c.e + 0.12);
  const capY = B.city ? 1000 : earTop - 72 - (S - 1) * 120;
  const ck = cap ? spr(t - cap.s, 9, 0.5) : 0;

  // Farbschein
  const gk = ease(bt / 0.4);
  const glow = (c: string | null, a: number) => c ? `radial-gradient(ellipse 62% 34% at 50% 27%, ${c}${Math.round(a * 0.5 * 255).toString(16).padStart(2, "0")} 0%, ${c}00 100%)` : "none";

  const cityK = B.city ? 1 : (PB.city ? 1 - ease(bt / 0.25) : 0);
  const gActive = D.gfx.filter((g) => g.t0 <= t && t < g.t1);

  return (
    <AbsoluteFill style={{ background: BG, overflow: "hidden" }}>
      <Audio src={staticFile(D.audio)} />
      <AbsoluteFill style={{ background: glow(PB.glow, 1 - gk) }} />
      <AbsoluteFill style={{ background: glow(B.glow, gk) }} />
      <AbsoluteFill style={{ backgroundImage: "radial-gradient(rgba(120,100,70,0.10) 1.6px, transparent 1.8px)", backgroundSize: "34px 34px", opacity: 0.5 }} />
      {cityK > 0 && <AbsoluteFill style={{ opacity: cityK }}><CityBg t={t} w={D.w} h={D.h} /></AbsoluteFill>}
      {gActive.map((g, i) => <Graphic key={i} g={g} t={t} fps={fps} face={{ ...BASE, eyes: "happy", smile: 1, vis: "X", open: 0 }} />)}
      {cap && (
        <div style={{ position: "absolute", left: 40, right: 40, top: capY - 60, textAlign: "center", transform: `scale(${0.85 + 0.15 * ck})`, opacity: clamp(ck * 3) }}>
          {cap.words.map((w, i) => (
            <span key={i} style={{ display: "inline-block", margin: "0 12px", fontFamily: ANTON, fontSize: 96, lineHeight: 1, letterSpacing: 1,
              color: w.c ?? "#111111", WebkitTextStroke: "14px #FFFFFF", paintOrder: "stroke fill", transform: "skewX(-9deg)",
              filter: "drop-shadow(0 6px 6px rgba(0,0,0,0.18))" }}>{w.w}</span>
          ))}
        </div>
      )}
      <div style={{ position: "absolute", left: px - PW / 2, top: top + bob, width: PW, height: 1100 * S,
        transformOrigin: "50% 80%", transform: `rotate(${rot}deg) scale(${1 + pop}, ${1 - pop})` }}>
        <PandaBust f={f} g={B.g} gk={spr(bt, 7, 0.5)} t={t} ex={{ sweat: B.sweat, marks: B.marks ? clamp(bt * 4) * (bt < 1.2 ? 1 : 0) : 0, question: B.question }} />
      </div>
      {D.disclaimer && <div style={{ position: "absolute", left: 0, right: 0, top: 70, textAlign: "center" }}>
        <span style={{ fontFamily: INTER, fontSize: 22, color: B.city ? "rgba(255,255,255,0.75)" : "#9A8F80", letterSpacing: 1 }}>{D.disclaimer}</span></div>}
    </AbsoluteFill>
  );
};

export { Pill };
