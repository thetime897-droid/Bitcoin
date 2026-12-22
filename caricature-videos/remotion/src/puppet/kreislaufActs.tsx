// Regiebuch „KI-Geldkreislauf“: verkauft Limo, wirft 30 Geldbündel, kauft Aktien für 1 Cent, wird von der Kurskerze hochgehoben,
// rennt im Hamsterrad, stützt die kippenden Blöcke und liest die Rechnung.
import React from "react";
import data from "../generated/kreislauf.json";
import { Key, Program, Spec, Walk, pose } from "./acting";
import { ActorState, clamp } from "./PandaActor";
import { spring } from "./PandaPuppet";

const D: any = data, INK = "#080808", M = 821 / 3.5;
export const E: Record<string, number> = D.E;
export const ST: Record<string, { t0: number; t1: number }> = Object.fromEntries(D.st.map((s: any) => [s.room, s]));
const keys: Key[] = [], walks: Walk[] = [], osc: Program["osc"] = [], hops: Program["hops"] = [];
const k = (t: number, s: Spec) => keys.push({ t: Math.max(0, t), p: pose(s) });
const wob = (a: number, b: number, ch: any, amp: number, hz: number, ph = 0) => osc.push({ a, b, ch, amp, hz, ph });

// ---- 1 Einstieg: zeigt auf das Geld-Rad, breitet die Arme aus, duckt sich, als die Kamera über ihn hinwegfliegt
k(0, { r: ["ganzOben", "eins"], l: ["breit", "offen"], f: "staun", lean: -3, turn: 2, gx: 0, x: 0 }); hops.push({ t: 0.06, h: 34, d: 0.3 }); wob(0.1, 0.8, "ra2", 9, 3.2);
k(E.milli - 0.15, { r: ["zaehl", "pinz"], l: ["breit", "offen"], f: "schelm", tilt: -5, gx: 0, x: 0 }); wob(E.milli - 0.1, E.milli + 0.7, "rA", 26, 5); wob(E.milli - 0.1, E.milli + 0.7, "rI", 0.16, 5);
k(E.kreis0 - 0.2, { r: ["oben", "eins"], l: ["huefte", "faust"], f: "staun", gx: 0.3, gy: -1, nod: -2, x: 0 }); wob(E.kreis0 - 0.1, E.kreis0 + 0.6, "ra2", 16, 1.9); wob(E.kreis0 - 0.1, E.kreis0 + 0.6, "ra1", 14, 1.9, 1.5);
k(E.etf - 0.78, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", gy: -1, nod: -2, y: 74, x: 0 });

// ---- 2 Limo-Stand: reicht den Hunderter hinüber, zeigt auf sich, jubelt über „Umsatz“
const l0 = ST.limo.t0;
k(l0, { r: ["huefte", "faust"], l: ["huefte", "faust"], f: "froh", x: 0 });
k(E.gebe - 0.25, { r: ["praes", "greif"], l: ["huefte", "faust"], f: "froh", lean: 3, turn: 2, gx: 0.7, x: 0 });
k(E.hundert - 0.15, { r: ["breit", "flach"], l: ["huefte", "faust"], f: "froh", lean: 7, turn: 3, gx: 0.9, x: 14 });
k(E.limo - 0.15, { r: ["praes", "offen"], l: ["huefte", "faust"], f: "schelm", tilt: 4, gx: 0.8, x: 6 });
k(E.mir - 0.2, { r: ["praes", "greif"], l: ["brust", "eins"], f: "schelm", tilt: -5, gx: 0, x: 0 }); wob(E.mir - 0.1, E.mir + 0.4, "la2", 7, 4);
k(E.wow - 0.12, { r: ["ganzOben", "offen"], l: ["ganzOben", "offen"], f: "begeistert", nod: -1, x: 0 }); hops.push({ t: E.wow, h: 46, d: 0.36 }, { t: E.umsatz - 0.05, h: 34, d: 0.32 }); wob(E.wow, E.umsatz + 0.7, "ra2", 13, 3.6); wob(E.wow, E.umsatz + 0.7, "la2", 13, 3.6, 1);

// ---- 3 Nvidia → OpenAI: kommt gelaufen und wirft Bündel um Bündel hinüber
const w0 = ST.wurf.t0 + 0.42, w1 = Math.max(w0 + 0.8, E.nvidia1 - 0.05);
k(ST.wurf.t0, { f: "froh", x: 0 }); walks.push({ a: w0, b: w1, from: -720, to: 0, c: 340 });
k(E.dreissig - 0.55, { r: ["oben", "greif"], l: ["praes", "flach"], f: "begeistert", lean: 4, turn: 3, gx: 0.9, gy: -0.3, x: 0 }); wob(E.dreissig - 0.42, E.dreissig + 1.2, "ra2", 34, 5.2); wob(E.dreissig - 0.42, E.dreissig + 1.2, "lean", 4, 5.2, 1); wob(E.dreissig - 0.42, E.dreissig + 1.2, "la2", 16, 5.2, 3);
k(E.dreissig + 1.25, { r: ["reib", "flach"], l: ["reib", "flach"], f: "stolz", tilt: 4, gx: 0.7, x: 0 }); wob(E.dreissig + 1.3, ST.wurf.t1, "ra2", 6, 5); wob(E.dreissig + 1.3, ST.wurf.t1, "la2", 6, 5, 3);

// ---- 5 Chip-Laden: schaut die Chips an, zuckt mit den Schultern, springt bei der Enthüllung
const c0 = ST.laden.t0 + 0.36;
k(ST.laden.t0, { f: "froh", x: 0 }); walks.push({ a: c0, b: Math.max(c0 + 0.75, E.chips - 0.1), from: -700, to: 0, c: 350 });
k(E.chips - 0.05, { r: ["zeig", "eins"], l: ["huefte", "faust"], f: "staun", turn: 3, gx: 0.8, gy: -0.7, x: 0 });
k(E.wem - 0.28, { r: ["schulter", "flach", -14], l: ["schulter", "flach", -14], f: "skeptisch", hy: 8, tilt: 7, gx: 0, x: 0 });
k(E.nvidia - 0.12, { r: ["ganzOben", "offen"], l: ["wange", "offen"], f: "staun", lean: -5, turn: 2, gx: 0.5, gy: -1, nod: -2, x: 0 }); hops.push({ t: E.nvidia, h: 52, d: 0.38 });

// ---- 7 Aktien-Automat: wirft einen Cent ein, Aktien schießen heraus
const a0 = ST.automat.t0 + 0.4;
k(ST.automat.t0, { f: "froh", x: 0 }); walks.push({ a: a0, b: a0 + 1.0, from: -700, to: 0, c: 340 });
k(a0 + 0.95, { r: ["zaehl", "pinz"], l: ["huefte", "faust"], f: "schelm", tilt: -4, gx: 0.6, gy: -0.3, x: 0 });
k(E.cent - 0.52, { r: ["breit", "pinz"], l: ["huefte", "faust"], f: "schelm", lean: 6, turn: 3, gx: 0.9, x: 10 });
k(E.cent + 0.12, { r: ["schulter", "offen"], l: ["ganzOben", "offen"], f: "begeistert", lean: -6, gx: 0.6, gy: -0.6, nod: -1, x: -16 }); hops.push({ t: E.cent + 0.14, h: 40, d: 0.36 });

// ---- 9 Kurssprung: steht auf der Kerze, wird hochgerissen
export const JUMP = E.springt - 0.12;
k(ST.kurs.t0, { r: ["huefte", "faust"], l: ["huefte", "faust"], f: "neutral", x: 0 });
k(JUMP - 0.02, { r: ["breit", "offen"], l: ["breit", "offen"], f: "panik", y: 60, gy: -0.8, x: 0 }); wob(JUMP, JUMP + 0.6, "ra1", 16, 4); wob(JUMP, JUMP + 0.6, "la1", 16, 4, 2);
k(JUMP + 0.62, { r: ["ganzOben", "faust"], l: ["ganzOben", "faust"], f: "begeistert", nod: -1, x: 0 }); hops.push({ t: E.p20 - 0.05, h: 40, d: 0.36 }, { t: E.p20 + 0.5, h: 30, d: 0.32 }); wob(JUMP + 0.7, ST.kurs.t1, "ra2", 10, 3); wob(JUMP + 0.7, ST.kurs.t1, "la2", 10, 3, 1);

// ---- 10 Hamsterrad: rennt auf der Stelle, wird müde
const h0 = ST.hamster.t0, h1 = ST.hamster.t1;
k(h0, { r: ["schulter", "faust"], l: ["schulter", "faust"], f: "ernst", lean: 7, turn: 4, gx: 0.6, x: 0 }); wob(h0, h1, "ra1", 26, 2.6); wob(h0, h1, "la1", 26, 2.6, Math.PI); wob(h0, h1, "y", 9, 5.2);
k(E.dasselbe + 0.1, { r: ["schulter", "faust"], l: ["schulter", "faust"], f: "sorge", lean: 9, turn: 3, gx: 0.2, x: 0 });

// ---- 11 Blöcke: rennt von rechts herbei und stemmt sich gegen den letzten
const s0 = Math.max(ST.steine.t0 + 0.4, E.zahlen - 0.75);
k(ST.steine.t0, { f: "sorge", x: 0 }); walks.push({ a: s0, b: E.wackeln - 0.12, from: 640, to: 0, c: 360 });
k(E.wackeln - 0.14, { r: ["schulter", "faust"], l: ["breit", "flach", -74], f: "panik", lean: -11, turn: -4, gx: -0.9, y: 36, wx: -20, x: 0 }); wob(E.wackeln, ST.steine.t1, "lean", 3, 3.4); wob(E.wackeln, ST.steine.t1, "y", 8, 4.2);

// ---- 13 Kasse: freut sich über Kunden, dann rollt die Rechnung aus
k(ST.kasse.t0, { r: ["huefte", "faust"], l: ["kinn", "pinz"], f: "denk", tilt: 5, x: 0 });
k(E.kunden - 0.3, { r: ["breit", "offen"], l: ["breit", "offen"], f: "froh", gx: 0, x: 0 });
k(E.rechnung - 0.3, { r: ["praes", "greif"], l: ["wange", "offen"], f: "staun", lean: 4, turn: 2, gx: 0.6, gy: 1, nod: 2, x: 0 });
k(E.bezahlen - 0.05, { r: ["praes", "greif"], l: ["wange", "offen"], f: "panik", lean: -3, gx: 0.2, gy: 0.3, x: 0 }); wob(E.bezahlen, E.bezahlen + 0.7, "turn", 4, 2.6);

// ---- 14 MSCI World: zeigt auf dich, dann auf die fünf Nvidia-Würfel
const m0 = ST.welt.t0 + 0.4;
k(ST.welt.t0, { f: "froh", x: 0 }); walks.push({ a: m0, b: m0 + 0.95, from: -620, to: 0, c: 340 });
k(m0 + 0.9, { r: ["vorn", "eins"], l: ["huefte", "faust"], f: "schelm", lean: 3, tilt: -4, gx: 0, x: 0 });
k(E.msci + 0.25, { r: ["praesHoch", "flach"], l: ["huefte", "faust"], f: "neutral", turn: 3, gx: 0.8, gy: -0.4, x: 0 });
k(E.fuenf - 0.15, { r: ["zeig", "eins"], l: ["wange", "offen"], f: "staun", lean: 4, turn: 3, gx: 0.9, gy: -0.3, x: 0 }); hops.push({ t: E.fuenf, h: 26, d: 0.3 }); wob(E.fuenf + 0.1, E.fuenf + 0.8, "ra2", 6, 3.6);
k(E.nvidia3 + 0.35, { r: ["schulter", "flach", -14], l: ["schulter", "flach", -14], f: "sorge", hy: 6, tilt: 5, gx: 0, x: 0 });

// ---- 15 Finale: links genial, rechts Blase, dann die Kommentare
k(ST.finale.t0, { r: ["huefte", "faust"], l: ["kinn", "pinz"], f: "denk", tilt: 5, x: 0 });
k(E.genial - 0.2, { r: ["huefte", "faust"], l: ["zeig", "eins"], f: "stolz", turn: -3, lean: -3, gx: -0.8, gy: -0.4, x: 0 });
k(E.riesig - 0.2, { r: ["zeig", "eins"], l: ["huefte", "faust"], f: "staun", turn: 3, lean: 3, gx: 0.8, gy: -0.4, x: 0 }); wob(E.riesig, E.blase + 0.4, "lean", 3, 2.6);
k(E.schreib - 0.1, { r: ["runter", "eins"], l: ["runter", "eins"], f: "begeistert", nod: 1, gx: 0, x: 0 }); wob(E.schreib, E.komm + 0.5, "ra2", 11, 3.2); wob(E.schreib, E.komm + 0.5, "la2", 11, 3.2, 0.4);
k(E.komm + 0.62, { r: ["like", "daumen"], l: ["huefte", "faust"], f: "froh", tilt: -5, gx: 0, x: 0 }); hops.push({ t: E.komm + 0.62, h: 24, d: 0.3 });

const pop = (t: number, a: number) => -760 * (1 - clamp(spring(t - a, 2.1, 0.62), 0, 1.12));
const lift: Program["lift"] = (t) => {
  const z = { up: 0, dangle: 0, sway: 0 };
  if (t >= ST.limo.t0 && t < ST.limo.t1) return { ...z, up: pop(t, ST.limo.t0 + 0.2) };
  if (t >= ST.kasse.t0 && t < ST.kasse.t1) return { ...z, up: pop(t, ST.kasse.t0 + 0.34) };
  return z;
};
// Kerze wie in worlds4.kurs („auf z“: 0,24 m Sockel + 3,6 m), gleiche Feder wie storyrender.spr
export const base = (t: number) => {
  if (t < ST.kurs.t0 || t >= ST.kurs.t1) return { dx: 0, z: 0 };
  const u = t - JUMP; return { dx: 0, z: (0.24 + (u <= 0 ? 0 : 3.6 * (1 - Math.exp(-7.5 * u) * Math.cos(12 * u)))) * M };
};
export const SHOW: [number, number][] = [[-1, E.etf + 0.05], [l0 + 0.18, ST.limo.t1], [w0, ST.wurf.t1], [c0, ST.laden.t1], [a0, ST.automat.t1], [ST.kurs.t0, ST.kurs.t1], [h0, h1], [s0, ST.steine.t1], [ST.kasse.t0 + 0.32, ST.kasse.t1], [m0, ST.welt.t1], [ST.finale.t0, 99]];
export const PROGRAM: Program = { keys, hops, osc, walks, lift, run: [{ a: h0, b: h1 }], alive: true, resets: SHOW.map((s) => s[0]), beats: [E.geschl], looks: [] };

// ------------------------------------------------------------------------------------------------ Bündel zum Werfen, Cent zwischen den Fingern
export const props = (t: number, s: ActorState): Partial<ActorState> => {
  const up = -(s.ra2 + s.rh + 90);
  if (t > w1 - 0.1 && t < E.dreissig + 0.95 && t < ST.wurf.t1) return { rProp: <g transform={`translate(4,-70) rotate(${up})`}><rect x={-62} y={-36} width={124} height={72} rx={6} fill="#7ED6A8" stroke={INK} strokeWidth={7} /><rect x={-17} y={-36} width={34} height={72} fill="#fff" stroke={INK} strokeWidth={5} /></g> };
  if (t >= a0 && t < E.cent - 0.16) return { rProp: <g transform={`translate(4,-92) rotate(${up})`}><circle r={40} fill="#E7A56C" stroke={INK} strokeWidth={7} /><circle r={29} fill="none" stroke="#B9703A" strokeWidth={4} /><text textAnchor="middle" y={17} fontFamily="Anton" fontSize={46} fill="#7A3E12">1</text></g> };
  return {};
};

const drops = (t: number, a: number, b: number) => t > a && t < b && [[-250, -640, 0], [246, -680, 0.4], [-262, -560, 0.6]].map(([x, y, d]) => { const u = ((t - a) * 1.5 + d) % 1; return <path key={d} transform={`translate(${x + (x > 0 ? 1 : -1) * u * 34},${y - Math.sin(u * 3) * 30 + u * u * 70}) scale(${0.9 * Math.min(1, u * 5) * (1 - u * u * u)})`} d="M0,-28 C15,-6 20,4 20,13 A20,20 0 0 1 -20,13 C-20,4 -15,-6 0,-28 Z" fill="#7CCBF5" stroke={INK} strokeWidth={6} strokeLinejoin="round" />; });
export const Signs: React.FC<{ t: number }> = ({ t }) => (<g>
  {drops(t, E.dasselbe, h1)}{drops(t, E.wackeln, ST.steine.t1)}{drops(t, E.bezahlen, ST.kasse.t1)}
</g>);
