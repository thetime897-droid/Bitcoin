// Kurzvideo im Fuchs-Referenzstil mit dem Vektor-Panda: Brustbild unten, ein Objekt oben, Wort-Untertitel dazwischen,
// Farbschein je Beat, Mimik/Geste je Beat, Mund aus der Stimme (Viseme), Stadt-Kulisse im Einstieg.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Audio, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { PandaBust, Face, Gesture } from "./PandaBust";
import { PandaCute } from "./PandaCute";
import { Panda as RasterPanda, DeskData } from "../DeskShort";
import { OPT, Card3D, ANTON, INTER, spr, MetalCard, BigNumber, BigEmoji, Payment, CapBar, RuleCard, NoTiles, FollowCard, CityBg, Pill } from "./FoxGraphics";

type Beat = { t: number; face: Partial<Face>; g: Gesture; x: number; s: number; glow: string | null; city?: boolean;
  sweat?: number; marks?: number; question?: number; room?: string | null };
type Gfx = { t0: number; t1: number; type: string; y?: number; p: any };
type Cap = { s: number; e: number; words: { w: string; c?: string }[] };
export type FoxData = { name: string; fps: number; frames: number; w: number; h: number; audio: string;
  vis: string[]; mouth: [number, number][]; beats: Beat[]; gfx: Gfx[]; caps: Cap[]; blinks: number[]; looks: { t: number; d: number; gaze: [number, number] }[];
  disclaimer?: string; style?: { rig?: string; card3d?: boolean; coin3d?: boolean; info?: boolean } };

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

// Info-Fokus (ohne Panda): Grafik groß in der Bildmitte, Untertitel darunter
const INFO_K: Record<string, number> = { card: 1.35, payment: 0.95, rule: 1.0, cap: 1.1, number: 1.25, no: 0.92 };
const Graphic: React.FC<{ g: Gfx; t: number; fps: number; face: Face; info?: boolean }> = ({ g, t, face, info }) => {
  const lt = t - g.t0;
  const out = clamp((t - (g.t1 - 0.16)) / 0.16);
  const p = g.p || {};
  let el: React.ReactNode = null;
  switch (g.type) {
    case "card": el = OPT.card3d ? <Card3D lt={lt} coins={p.coins} label={p.label} w={(p.w ?? 600) * 1.27} />
      : <MetalCard lt={lt} coins={p.coins} label={p.label} w={p.w ?? 600} />; break;
    case "number": el = <BigNumber lt={lt} value={p.value} suffix={p.suffix} prefix={p.prefix} label={p.label} emoji={p.emoji} color={p.color} />; break;
    case "emoji": el = <BigEmoji lt={lt} n={p.n} label={p.label} ring={p.ring} size={p.size} labelColor={p.labelColor} />; break;
    case "payment": el = <Payment lt={lt} />; break;
    case "cap": el = <CapBar lt={lt} />; break;
    case "rule": el = <RuleCard lt={lt} fail={p.fail} />; break;
    case "no": el = <NoTiles lt={lt} at={p.at} />; break;
    case "follow": el = <FollowCard lt={lt} face={face} />; break;
  }
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: info ? 770 + ((g.y ?? 500) - 500) * 0.4 : g.y ?? 500, height: 0, display: "flex", justifyContent: "center", alignItems: "flex-start" }}>
      <div style={{ transform: `translateX(${info && g.type === "no" ? -40 : 0}px) translateY(-50%) scale(${(p.scale ?? 1.12) * (info ? INFO_K[g.type] ?? 1.4 : 1) * (1 - 0.6 * out) * (info ? 1 + 0.015 * Math.min(1, lt / 2.5) : 1)}) translateY(${6 * Math.sin(lt * 2.1)}px)`, opacity: 1 - out }}>{el}</div>
    </div>
  );
};

// Blender-Raum hinter dem Panda: langsame Kamerafahrt, Parallaxe zur Panda-Position, Tiefenschärfe,
// Raumwechsel als Wischschwenk (alter Raum fliegt mit Unschärfe raus, neuer kommt von rechts).
const RoomLayer: React.FC<{ room: string; age: number; px: number; slide: number; blur: number }> = ({ room, age, px, slide, blur }) => (
  <AbsoluteFill style={{ transform: `translateX(${slide * 1080 - (px - 540) * 0.05}px) scale(${1.1 - 0.05 * Math.min(1, age / 7)})`,
    filter: `blur(${blur}px) saturate(1.06)` }}>
    <Img src={staticFile(`fox/3d/rooms/${room}.jpg`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
  </AbsoluteFill>
);

export const FoxShort: React.FC<{ data: FoxData; panda?: DeskData }> = ({ data, panda: RP }) => {
  useFonts();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const D = data;
  const ST = D.style ?? {};
  OPT.card3d = !!ST.card3d; OPT.coin3d = !!ST.coin3d; OPT.cute = ST.rig === "cute"; OPT.raster = ST.rig === "raster";
  const Rig = OPT.cute ? PandaCute : PandaBust;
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
  const top = earTop - 130 * S + (OPT.cute ? 46 * S : 0);   // v2-Kopf ist größer → etwas tiefer setzen

  // Untertitel
  const cap = D.caps.find((c) => c.s - 0.03 <= t && t < c.e + 0.12);
  const capY = B.city ? 1000 : earTop - 72 - (S - 1) * 120 - (OPT.cute ? 34 * S : 0);
  const INFO = !!ST.info;
  let capYR = INFO ? 1345 : capY;
  if (RP && !INFO) {
    const pf = RP.panda.frames[Math.min(frame, RP.panda.frames.length - 1)];
    const P = RP.panda.poses[pf[0]];
    const headTop = RP.panda.feet - P.body.h + pf[3] + (P.oy ?? 0) + P.head.y;
    capYR = Math.min(1040, 1920 + (headTop - 1920) * S) - 58;
  }
  const ck = cap ? spr(t - cap.s, 9, 0.5) : 0;

  // Farbschein
  const gk = ease(bt / 0.4);
  const glow = (c: string | null, a: number) => c ? `radial-gradient(ellipse 62% 34% at 50% 27%, ${c}${Math.round(a * 0.5 * 255).toString(16).padStart(2, "0")} 0%, ${c}00 100%)` : "none";

  const cityK = B.city ? 1 : (PB.city ? 1 - ease(bt / 0.25) : 0);
  // Räume: Beginn des aktuellen Raum-Abschnitts + Schwenk beim Wechsel
  let roomStart = 0;
  for (let i = 0; i <= bi; i++) if (i === 0 || D.beats[i].room !== D.beats[i - 1].room) roomStart = D.beats[i].t;
  const room = B.room, prevRoom = bi > 0 ? D.beats[bi - 1].room : null;
  const swK = room && prevRoom && room !== prevRoom && roomStart === B.t ? ease(bt / 0.34) : 1;
  const swBlur = Math.sin(Math.PI * swK) * 14;
  const RB = RP || ST.info ? 16 : 3;                     // Raum stark weich gezeichnet → ruhiger, cleaner Hintergrund
  const gActive = D.gfx.filter((g) => g.t0 <= t && t < g.t1);

  return (
    <AbsoluteFill style={{ background: BG, overflow: "hidden" }}>
      <Audio src={staticFile(D.audio)} />
      <AbsoluteFill style={{ background: glow(PB.glow, 1 - gk) }} />
      <AbsoluteFill style={{ background: glow(B.glow, gk) }} />
      <AbsoluteFill style={{ backgroundImage: "radial-gradient(rgba(120,100,70,0.10) 1.6px, transparent 1.8px)", backgroundSize: "34px 34px", opacity: 0.5 }} />
      {cityK > 0 && <AbsoluteFill style={{ opacity: cityK }}><CityBg t={t} w={D.w} h={D.h} /></AbsoluteFill>}
      {room && swK < 1 && prevRoom && <RoomLayer room={prevRoom} age={t - roomStart + 7} px={px} slide={-swK} blur={RB + swBlur} />}
      {room && <RoomLayer room={room} age={t - roomStart} px={px} slide={1 - swK} blur={RB + swBlur} />}
      {room && <>
        {/* Licht-Stimmung je Beat + heller Schleier oben, damit Grafik und Untertitel klar stehen */}
        <AbsoluteFill style={{ background: glow(PB.glow, (1 - gk) * 0.8), mixBlendMode: "soft-light" }} />
        <AbsoluteFill style={{ background: glow(B.glow, gk * 0.8), mixBlendMode: "soft-light" }} />
        <AbsoluteFill style={{ background: RP || ST.info ? "linear-gradient(180deg, rgba(255,255,255,0.62) 0%, rgba(255,255,255,0.42) 50%, rgba(255,255,255,0.22) 100%)"
          : "linear-gradient(180deg, rgba(255,251,244,0.55) 0%, rgba(255,251,244,0.28) 38%, rgba(255,251,244,0) 60%)" }} />
        <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 60% at 50% 45%, rgba(0,0,0,0) 60%, rgba(40,30,20,0.18) 100%)" }} />
      </>}
      {gActive.map((g, i) => <Graphic key={i} g={g} t={t} fps={fps} info={INFO} face={{ ...BASE, eyes: "happy", smile: 1, vis: "X", open: 0 }} />)}
      {cap && (
        <div style={{ position: "absolute", left: 40, right: 40, top: capYR - 60, textAlign: "center", transform: `scale(${0.85 + 0.15 * ck})`, opacity: clamp(ck * 3) }}>
          {cap.words.map((w, i) => (
            <span key={i} style={{ display: "inline-block", margin: "0 12px", fontFamily: ANTON, fontSize: 96, lineHeight: 1, letterSpacing: 1,
              color: w.c ?? "#111111", WebkitTextStroke: "14px #FFFFFF", paintOrder: "stroke fill", transform: "skewX(-9deg)",
              filter: "drop-shadow(0 6px 6px rgba(0,0,0,0.18))" }}>{w.w}</span>
          ))}
        </div>
      )}
      {INFO ? null : RP ? (
        <AbsoluteFill style={{ transformOrigin: "540px 1920px", transform: `translateX(${px - 540}px) scale(${S * (1 + 0.012 * Math.min(1, bt / 3))})`,
          filter: room ? "drop-shadow(0 16px 26px rgba(30,20,10,0.22))" : undefined }}>
          <RasterPanda data={RP} frame={frame} />
        </AbsoluteFill>
      ) : <div style={{ position: "absolute", left: px - PW / 2, top: top + bob, width: PW, height: 1100 * S,
        transformOrigin: "50% 80%", transform: `rotate(${rot}deg) scale(${1 + pop}, ${1 - pop})`,
        filter: room ? "drop-shadow(0 18px 30px rgba(30,20,10,0.30))" : undefined }}>
        <Rig f={f} g={B.g} gk={spr(bt, 7, 0.5)} t={t} ex={{ sweat: B.sweat, marks: B.marks ? clamp(bt * 4) * (bt < 1.2 ? 1 : 0) : 0, question: B.question }} />
      </div>}
      {INFO && <div style={{ position: "absolute", left: 0, top: 0, height: 8, width: `${(100 * frame) / D.frames}%`, background: "#17B26A" }} />}
      {D.disclaimer && <div style={{ position: "absolute", left: 0, right: 0, top: 70, textAlign: "center" }}>
        <span style={{ fontFamily: INTER, fontSize: 22, color: B.city ? "rgba(255,255,255,0.75)" : "#9A8F80", letterSpacing: 1 }}>{D.disclaimer}</span></div>}
    </AbsoluteFill>
  );
};

export { Pill };
