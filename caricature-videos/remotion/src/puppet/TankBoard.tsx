// Storyboard „Tanken“: Standbilder aus real_tank.py + Panda + Schrift. Je Motiv 2 s, Prüfbild bei 1,5 s.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { ActorState, PandaActor } from "./PandaActor";
import { Key, Spec, pose, simulate } from "./acting";

const RED = "#D3222F", BLUE = "#1F5FD0", SH = "0 2px 5px rgba(8,14,26,.45), 0 6px 30px rgba(8,14,26,.55)", H: any = ["huefte", "faust"];
export type B = { bild: string; titel: React.ReactNode; s?: number; quelle?: string; cap: [string, string, string?]; p?: [number, number, number]; pose?: Spec; extra?: React.ReactNode; schatten?: number; kante?: number; vorn?: boolean };
export const W: React.FC<{ c?: string; children: React.ReactNode }> = ({ c = RED, children }) => <span style={{ background: c, color: "#fff", borderRadius: "0.13em", padding: "0.11em 0.2em 0.13em", textShadow: "none", boxShadow: "0 8px 30px rgba(8,14,26,.35)" }}>{children}</span>;
export const BOARDS: B[] = [
  { bild: "pistole", titel: <W>Zu spät?</W>, s: 128, cap: ["Diese", "3", "Dinge"] },
  { bild: "nacht", titel: <>3 <W>Tank-Tipps</W></>, s: 104, cap: ["jetzt", "wissen"], p: [390, 1740, 0.86], pose: { r: ["zaehl", "drei"], l: H, f: "froh", lean: 2, gx: 0, x: 0 } as any },
  { bild: "anzeige", titel: <>Rabatt <W>endet</W></>, s: 112, cap: ["rund", "8", "Euro"] },
  { bild: "kalender", titel: <>Spätestens <W>Mittwoch</W></>, s: 86, quelle: "Rat vom ADAC", cap: ["spätestens am", "Mittwoch"], p: [330, 1745, 0.86], pose: { r: ["zeig", "eins", -24], l: H, f: "neutral", lean: 3, turn: 4, gx: 0.9, gy: -0.7, x: 0 } as any },
  { bild: "tacho", titel: <>Noch <W c={BLUE}>halb voll?</W></>, s: 104, quelle: "Dann keine Extrafahrt", cap: ["keine", "Extrafahrt"] },
  { bild: "mast", titel: <>12-Uhr-Regel <W>weg</W></>, s: 92, quelle: "ab 1. Januar, Beispielpreise", cap: ["wieder", "jederzeit", "erhöhen"], p: [245, 1745, 0.84], pose: { r: ["zeig", "eins", -30], l: H, f: "sorge", lean: -3, turn: 4, gx: 0.8, gy: -0.9, x: 0 } as any },
  { bild: "deckel_offen", titel: <>Noch kein <W>Deckel</W></>, s: 98, quelle: "1. bis 6. Januar, 12 Uhr", cap: ["weder Rabatt", "noch", "Deckel"] },
  { bild: "deckel_zu", titel: <>Deckel ab <W c={BLUE}>6. Januar</W></>, s: 92, quelle: "ab 12 Uhr", cap: ["6. Januar", "um", "12 Uhr"] },
  { bild: "tanklager", titel: <>Kein <W>fester Preis</W></>, s: 98, quelle: "an Werktagen neu berechnet", cap: ["im", "Großhandel"], p: [300, 1755, 0.86], pose: { r: ["praes", "offen"], l: H, f: "neutral", lean: 3, turn: 4, gx: 0.8, gy: -0.5, x: 0 } as any },
  { bild: "autobahn", titel: <>Autobahn: <W>höher</W></>, s: 98, quelle: "Obergrenze plus 35 Cent, Beispielpreise", cap: ["liegt", "sie", "höher"], p: [600, 1745, 0.80], pose: { r: ["schulter", "offen", -14], l: H, f: "skeptisch", tilt: 4, gx: 0, x: 0 } as any },
  { bild: "bon", titel: <W>Bis 100.000 €</W>, s: 112, quelle: "Bußgeld bei Verstoß", cap: ["bis zu", "100.000", "Euro"] },
];
/** baut aus einer Motivliste ein Storyboard (Bilder aus public/ORDNER) */
export const brett = (BOARDS: B[], ordner: string, datum = "29. Dezember 2026", hell = false): React.FC => {
const N = BOARDS.length * 60; let cache: ActorState[] | null = null;
const actor = () => (cache ??= simulate({ keys: BOARDS.map((b, i): Key => ({ t: i * 2, p: pose((b.pose ?? { f: "neutral", x: 0 }) as Spec) })), osc: [], hops: [], beats: [] } as any, N, 30, new Array(N).fill(0.3), new Array(N).fill("klein"), [], () => 0));
return () => {
  const [h] = useState(() => delayRender("Schriften")); useEffect(() => { new FontFace("Inter", `url(${staticFile("fox/inter.otf")})`).load().then((f) => { (document.fonts as any).add(f); continueRender(h); }); }, [h]);
  const f = useCurrentFrame(), b = BOARDS[Math.min(BOARDS.length - 1, Math.floor(f / 60))], s = actor()[f], zeile: React.CSSProperties = { position: "absolute", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "Inter", fontWeight: 800, whiteSpace: "nowrap" };
  return <AbsoluteFill style={{ background: hell ? "#fff" : "#000" }}><Img src={staticFile(`${ordner}/${b.bild}.jpg`)} style={{ position: "absolute", width: 1080, height: 1920 }} />
    {!hell && <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 330, background: "linear-gradient(rgba(6,9,16,.50) 45%, rgba(6,9,16,0))" }} />}
    <div style={{ position: "absolute", left: 74, top: 162, fontFamily: "Inter", fontWeight: 600, fontSize: 19, color: hell ? "#5A6270" : "#fff", opacity: 0.9, textShadow: hell ? "none" : "0 1px 2px rgba(8,14,26,.85), 0 0 9px rgba(8,14,26,.75)" }}>Panda investiert Talks · {datum} · Keine Anlageberatung · Nachgestellte Animation</div>
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}><defs><radialGradient id="sh"><stop offset="0" stopColor="#05070c" stopOpacity={0.62} /><stop offset="0.55" stopColor="#05070c" stopOpacity={0.3} /><stop offset="1" stopColor="#05070c" stopOpacity={0} /></radialGradient></defs>{!b.vorn && b.extra}
      {b.kante && <clipPath id="kante"><rect x={-200} y={-200} width={1500} height={b.kante + 200} /></clipPath>}{b.p && <g clipPath={b.kante ? "url(#kante)" : undefined}><g transform={`translate(${b.p[0]},${b.p[1]}) scale(${b.p[2]})`}><ellipse cx={s.x + 60} cy={6} rx={330} ry={52} fill="url(#sh)" /><ellipse cx={s.x} cy={-2} rx={190} ry={24} fill="url(#sh)" /><PandaActor s={s} /></g></g>}</svg>
    {b.vorn && <><Img src={staticFile(`${ordner}/${b.bild}_vorn.png`)} style={{ position: "absolute", width: 1080, height: 1920 }} /><svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>{b.extra}</svg></>}
    <div style={{ ...zeile, left: 0, width: 1080, top: 236, height: 220, gap: (b.s ?? 100) * 0.2, fontSize: b.s, letterSpacing: "-0.025em", color: hell ? "#12151B" : "#fff", textShadow: hell ? "none" : SH }}>{b.titel}</div>
    {b.quelle && <div style={{ ...zeile, left: 0, width: 1080, top: 420, height: 80 }}><span style={{ fontSize: 31, color: "#12151B", background: "rgba(255,255,255,.93)", padding: "10px 22px 11px", borderRadius: 10, boxShadow: hell ? "0 4px 18px rgba(20,28,44,.14)" : "none" }}>{b.quelle}</span></div>}
    <div style={{ ...zeile, left: 0, width: 960, top: 1550, height: 130, gap: 18, fontSize: hell ? 71 : 74, letterSpacing: hell ? "0.005em" : "-0.02em", color: "#fff", WebkitTextStroke: hell ? "17px #12151B" : "9px rgba(12,16,24,.88)", paintOrder: "stroke fill", textShadow: hell ? "none" : "0 5px 20px rgba(8,14,26,.5)" } as any}>{b.cap.filter(Boolean).map((w, i) => <span key={i} style={{ color: i === 1 ? "#FFD91F" : "#fff" }}>{w}</span>)}</div>
  </AbsoluteFill>;
};
};
export const N = BOARDS.length * 60;
export const TankBoard = brett(BOARDS, "tank");
