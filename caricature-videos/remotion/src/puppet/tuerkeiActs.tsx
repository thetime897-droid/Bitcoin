// Regiebuch „Türkei-Skandal“: stemmt sich gegen den Eisblock, schlägt den Hammer, klappt den Geldkoffer auf, sperrt die Ausreise,
// rutscht die Börse hinunter, zerrt am klemmenden Zins-Hebel und stützt am Ende die kippende Plattform.
import React from "react";
import data from "../generated/tuerkei.json";
import { Key, Program, Spec, Walk, pose } from "./acting";
import { ActorState, clamp } from "./PandaActor";
import { spring } from "./PandaPuppet";

const D: any = data, INK = "#080808", M = 821 / 3.5;                     // Panda-Einheiten je Meter
export const E: Record<string, number> = D.E;
export const ST: Record<string, { t0: number; t1: number }> = Object.fromEntries(D.st.map((s: any) => [s.room, s]));
const keys: Key[] = [], walks: Walk[] = [], osc: Program["osc"] = [], hops: Program["hops"] = [];
const k = (t: number, s: Spec) => keys.push({ t: Math.max(0, t), p: pose(s) });
const wob = (a: number, b: number, ch: any, amp: number, hz: number, ph = 0) => osc.push({ a, b, ch, amp, hz, ph });
const WALL: [string, string, number] = ["breit", "flach", -74];

// ---- 1 Einstieg: steht vorm Parlament, zeigt hoch zur Flagge, reißt die Augen auf – und duckt sich, als die Kamera über ihn hinwegfliegt
k(0, { r: ["ganzOben", "eins"], l: ["breit", "offen"], f: "staun", lean: -3, turn: 2, gx: 0, x: 0 }); hops.push({ t: 0.06, h: 34, d: 0.3 }); wob(0.1, 0.7, "ra2", 9, 3.4);
k(0.62, { r: ["breit", "offen"], l: ["breit", "offen"], f: "staun", lean: 4, gx: 0, gy: 0.1, y: 10, x: 0 });
k(E.zwanzig - 0.34, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", gy: -1, nod: -2, y: 74, x: 0 });

// ---- 3 Eisblock: kommt gelaufen, drückt mit aller Kraft, nichts bewegt sich, rauft sich die Haare
const e0 = E.halbe + 0.42;
k(ST.eis.t0, { f: "sorge", x: 20 }); walks.push({ a: e0, b: E.nicht - 0.22, from: -720, to: 20, c: 330 });
k(E.nicht - 0.26, { r: WALL, l: ["schulter", "faust"], f: "wut", lean: 12, turn: 4, gx: 0.8, y: 42, wx: 34, x: 36 }); wob(E.nicht - 0.1, E.geld + 0.0, "lean", 3.2, 3.6); wob(E.nicht - 0.1, E.geld, "ra2", 5, 6);
k(E.geld + 0.02, { r: ["wange", "offen"], l: ["wange", "offen"], f: "panik", lean: -4, gx: 0.6, gy: -0.5, x: -10 });

// ---- 4 Studio: Hammer hoch, Schlag auf „Hammer“, dann der Karte zuhören
export const SLAM = E.hammer + 0.14;
k(ST.studio.t0, { r: ["ganzOben", "greif"], l: ["huefte", "faust"], f: "ernst", lean: -4, gx: 0.6, x: 0 });
k(SLAM - 0.13, { r: ["praesHoch", "greif", 16], l: ["schulter", "faust"], f: "ernst", lean: 7, turn: 2, gx: 0.7, gy: 0.9, nod: 2, y: 34, x: 0 });
k(SLAM + 0.3, { r: ["praesHoch", "greif"], l: ["huefte", "faust"], f: "staun", gx: 0, x: 0 });
k(E.fatma - 0.1, { r: ["praes", "greif"], l: ["praesHoch", "flach"], f: "staun", turn: -3, gx: -0.4, gy: -1, nod: -2, x: 0 });
k(E.erdo - 0.5, { r: ["praes", "greif"], l: ["kinn", "pinz"], f: "denk", tilt: 6, x: 0 });
k(E.erdo + 0.35, { r: ["praes", "greif"], l: ["zaehl", "eins"], f: "skeptisch", tilt: -5, gx: 0, x: 0 }); wob(E.erdo + 0.4, E.erdo + 0.95, "lh", 14, 3);

// ---- 6 Koffer: kommt herein, öffnet ihn auf „20“, springt zurück, reibt Daumen und Finger
const f0 = E.ermittler + 0.08;
k(ST.koffer.t0, { f: "skeptisch", x: 40 }); walks.push({ a: f0, b: E.chef2 + 0.5, from: -760, to: 40, c: 340 });
k(E.chef2 + 0.45, { r: ["kinn", "pinz"], l: ["huefte", "faust"], f: "skeptisch", tilt: 6, gx: 0.8, gy: 0.4, x: 40 });
k(E.lira - 0.34, { r: ["breit", "flach", 20], l: ["huefte", "faust"], f: "schelm", lean: 7, turn: 3, gx: 1, gy: 0.5, y: 24, wx: 22, x: 60 });
k(E.lira - 0.02, { r: ["oben", "flach", -20], l: ["schulter", "offen"], f: "staun", lean: -2, turn: 3, gx: 0.9, gy: -0.3, x: 50 });
k(E.lira + 0.34, { r: ["schulter", "offen"], l: ["wange", "offen"], f: "panik", lean: -7, gx: 0.7, gy: -0.8, nod: -2, x: 6 }); hops.push({ t: E.lira + 0.32, h: 30, d: 0.32 });
k(E.schmier - 0.1, { r: ["zaehl", "pinz"], l: ["huefte", "faust"], f: "skeptisch", tilt: -6, gx: 0, x: 6 }); wob(E.schmier, E.schmier + 0.9, "rA", 26, 5); wob(E.schmier, E.schmier + 0.9, "rI", 0.16, 5);

// ---- 7 Grenze: Beamter hinter dem Schalter – „nicht“ = Stopp-Hand
k(ST.grenze.t0, { r: ["huefte", "faust"], l: ["huefte", "faust"], f: "ernst", x: 0 });
k(E.darf - 0.05, { r: ["huefte", "faust"], l: ["huefte", "faust"], f: "skeptisch", tilt: 5, gx: 0.4, x: 0 });
k(E.nichtaus - 0.16, { r: ["stopp", "offen"], l: ["huefte", "faust"], f: "wut", lean: 3, nod: 1, gx: 0, x: 0 }); wob(E.ausreisen + 0.1, E.ausreisen + 0.6, "turn", 3.8, 2.6);

// ---- 9 Marina: schlendert herein, sieht den Münzregen, reibt sich die Hände – und schaut dann ertappt
const h0 = E.p214 + 0.86;
k(ST.hafen.t0, { f: "froh", x: 0 }); walks.push({ a: h0, b: E.firmen + 0.42, from: -720, to: 0, c: 350 });
k(E.mrd38 - 0.1, { r: ["praesHoch", "offen"], l: ["huefte", "faust"], f: "staun", turn: 4, gx: 0.8, gy: -1, nod: -2, x: 0 });
k(E.mrd38 + 0.95, { r: ["breit", "offen"], l: ["breit", "offen"], f: "staun", gx: 0.4, gy: -0.6, x: 0 });
k(E.abk - 0.15, { r: ["reib", "flach"], l: ["reib", "flach"], f: "schelm", tilt: -4, gx: 0.5, x: 0 }); wob(E.abk, E.abk + 0.8, "ra2", 6, 5); wob(E.abk, E.abk + 0.8, "la2", 6, 5, 3);

// ---- 10 Börse: oben auf 14.467, guckt über die Kante, rutscht auf „25“ ab, bleibt unten sitzen
export const SL: [number, number] = [E.p25 - 0.12, E.p25 + 0.72];
const r0 = ST.rutsche.t0;
k(r0, { r: ["huefte", "faust"], l: ["huefte", "faust"], f: "stolz", x: 0 }); walks.push({ a: r0 + 0.5, b: r0 + 1.35, from: -560, to: 0, c: 340 });
k(r0 + 1.3, { r: ["huefte", "faust"], l: ["huefte", "faust"], f: "stolz", nod: -1, tilt: 4, x: 0 });
k(E.p25 - 0.75, { r: ["breit", "offen"], l: ["breit", "offen"], f: "sorge", lean: 9, gx: 0.7, gy: 1, nod: 3, x: 0 }); wob(E.p25 - 0.65, E.p25 - 0.12, "lean", 5, 3.4); wob(E.p25 - 0.65, E.p25 - 0.12, "ra1", 18, 3.4); wob(E.p25 - 0.65, E.p25 - 0.12, "la1", 18, 3.4);
k(SL[0], { r: ["ganzOben", "offen"], l: ["ganzOben", "offen"], f: "panik", lean: -17, y: 105, gx: 0.6, gy: 0.4, x: 0 }); wob(SL[0], SL[1], "ra1", 10, 6); wob(SL[0], SL[1], "la1", 10, 6, 2);
k(SL[1] + 0.02, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "muede", y: 74, nod: 3, x: 0 }); hops.push({ t: SL[1] + 0.02, h: 26, d: 0.26 });
k(E.unter + 0.35, { r: ["huefte", "faust"], l: ["salut", "flach"], f: "sorge", turn: -4, gx: -0.9, gy: -1, nod: -2, x: 0 });
k(E.keine - 0.1, { r: ["schulter", "flach", -14], l: ["schulter", "flach", -14], f: "sorge", hy: 8, tilt: 5, x: 0 }); wob(E.keine + 0.05, E.keine + 0.8, "turn", 4, 2.3);

// ---- 12 Zins-Hebel: zerrt, nichts rührt sich, zuckt mit den Schultern
k(ST.zins.t0, { r: ["breit", "greif"], l: ["huefte", "faust"], f: "ernst", gx: 0.8, lean: 3, x: 40 });
k(E.bleibt - 0.2, { r: ["breit", "greif"], l: ["schulter", "faust"], f: "wut", lean: -9, turn: 2, gx: 0.8, gy: 0.3, y: 26, x: 40 }); wob(E.bleibt - 0.1, E.p36 + 0.1, "lean", 4, 3.8);
k(E.p36 + 0.16, { r: ["schulter", "flach", -14], l: ["schulter", "flach", -14], f: "muede", hy: 8, tilt: 6, gx: 0, x: 20 });

// ---- 13 Plattform: kommt gelaufen, schaut hoch, stützt sie im letzten Moment
const u0 = E.msci - 0.42;
k(ST.uhr.t0, { f: "sorge", x: 0 }); walks.push({ a: u0, b: E.msci + 0.42, from: -760, to: 0, c: 380 });
k(E.msci + 0.4, { r: ["salut", "flach"], l: ["huefte", "faust"], f: "sorge", turn: 3, gx: 0.6, gy: -1, nod: -2, x: 0 });
k(E.sonst - 0.1, { r: ["ganzOben", "flach"], l: ["ganzOben", "flach"], f: "ernst", gy: -1, nod: -2, y: 4, toe: 0.6, x: 20 });
k(E.droht - 0.02, { r: ["ganzOben", "flach"], l: ["ganzOben", "flach"], f: "panik", y: 62, gy: -0.6, wx: 14, lean: 3, x: 26 }); wob(E.droht, E.droht + 2, "wx", 9, 3.2); wob(E.droht, E.droht + 2, "y", 9, 4.1);
k(E.herab + 0.3, { r: ["ganzOben", "flach"], l: ["ganzOben", "flach"], f: "sorge", y: 54, gx: 0, gy: 0, wx: 10, tilt: 5, x: 26 });

const pop = (t: number, a: number) => -760 * (1 - clamp(spring(t - a, 2.1, 0.62), 0, 1.12));
const lift: Program["lift"] = (t) => {
  const z = { up: 0, dangle: 0, sway: 0 };
  if (t >= ST.studio.t0 && t < ST.studio.t1) return { ...z, up: pop(t, ST.studio.t0 + 0.22) };
  if (t >= ST.grenze.t0 && t < ST.grenze.t1) return { ...z, up: pop(t, ST.grenze.t0 + 0.42) };
  if (t >= ST.zins.t0 && t < ST.zins.t1) return { ...z, up: pop(t, ST.zins.t0 + 0.4) };
  return z;
};
// Podest-Höhe und Rutschweg (Meter wie in worlds3.rutsche)
export const base = (t: number) => {
  if (t < r0 || t >= ST.rutsche.t1) return { dx: 0, z: 0 };
  const u = clamp((t - SL[0]) / (SL[1] - SL[0])), q = u * u * (1.6 - 0.6 * u), X = -1.75 + (2.75 + 1.75) * q, v = clamp((X + 0.9) / 2.8), z = 5 - 3.5 * v * v * (3 - 2 * v);
  return { dx: X * M, z: z * M };
};
export const SHOW: [number, number][] = [[-1, E.zwanzig + 0.6], [e0, ST.eis.t1], [ST.studio.t0 + 0.2, ST.studio.t1], [f0, ST.koffer.t1], [ST.grenze.t0 + 0.4, ST.grenze.t1], [h0, E.jets + 0.15], [r0 + 0.5, ST.rutsche.t1], [ST.zins.t0 + 0.38, ST.zins.t1], [u0, 99]];
export const PROGRAM: Program = { keys, hops, osc, walks, lift, alive: true, resets: SHOW.map((s) => s[0]), beats: [E.erdo + 0.5, E.ausreisen], looks: [] };

// ------------------------------------------------------------------------------------------------ Hammer in der Hand
export const props = (t: number, s: ActorState): Partial<ActorState> => {
  if (t < ST.studio.t0 || t >= ST.studio.t1) return {};
  const u = clamp((t - SLAM + 0.12) / 0.12), a = t < SLAM ? 14 + 76 * u * u : 90 - 62 * clamp(spring(t - SLAM - 0.3, 2.2, 0.7), 0, 1.1) * (t > SLAM + 0.3 ? 1 : 0), inv = -(s.ra2 + s.rh + 90);
  return { rProp: <g transform={`translate(4,-56) rotate(${inv + a})`}><rect x={-11} y={-128} width={22} height={170} rx={9} fill="#A8633F" stroke={INK} strokeWidth={7} /><rect x={-74} y={-186} width={148} height={78} rx={13} fill="#8A4B2E" stroke={INK} strokeWidth={8} /><path d="M-46,-184 v74 M46,-184 v74" stroke="#F2B632" strokeWidth={11} /></g> };
};

const drops = (t: number, a: number, b: number) => t > a && t < b && [[-250, -640, 0], [246, -680, 0.4], [-262, -560, 0.6]].map(([x, y, d]) => { const u = ((t - a) * 1.5 + d) % 1; return <path key={d} transform={`translate(${x + (x > 0 ? 1 : -1) * u * 34},${y - Math.sin(u * 3) * 30 + u * u * 70}) scale(${0.9 * Math.min(1, u * 5) * (1 - u * u * u)})`} d="M0,-28 C15,-6 20,4 20,13 A20,20 0 0 1 -20,13 C-20,4 -15,-6 0,-28 Z" fill="#7CCBF5" stroke={INK} strokeWidth={6} strokeLinejoin="round" />; });
const Mark: React.FC<{ t: number; a: number; b: number; x: number; y: number; r?: number; children: string; c?: string }> = ({ t, a, b, x, y, r = 0, children, c = "#DB2B45" }) => { if (t < a || t > b) return null; const q = Math.min(1.1, spring(t - a, 3, 0.55)) * clamp((b - t) / 0.12); return <g transform={`translate(${x},${y + 4 * Math.sin(t * 6)}) rotate(${r + 4 * Math.sin(t * 5)}) scale(${q})`}><text textAnchor="middle" fontFamily="Bangers" fontSize={150} y={52} fill={c} stroke={INK} strokeWidth={18} strokeLinejoin="round" paintOrder="stroke">{children}</text></g>; };
export const Signs: React.FC<{ t: number }> = ({ t }) => (<g>
  {drops(t, E.nicht, ST.eis.t1)}{drops(t, E.p25 - 0.6, SL[1])}{drops(t, E.bleibt, E.p36 + 0.1)}{drops(t, E.droht - 0.1, 99)}
  <Mark t={t} a={E.erdo + 0.3} b={ST.studio.t1 - 0.2} x={290} y={-600} r={10} c="#F2A516">?</Mark>
</g>);
