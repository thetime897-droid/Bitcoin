// Regiebuch „Tagesnews 23.12.“: Nachrichten-Inseln, stiller Moment an den Kerzen, Finger auf die Lippen, Rose am Regiestuhl,
// zieht dem Roboter den Chip, stoppt das Förderband, ruft das Robotaxi, fährt ohne Fahrer, Türsteher vor dem Handy, zählt die Umfrage.
import React from "react";
import data from "../generated/news2312.json";
import { Key, Program, Spec, Walk, pose } from "./acting";
import { ActorState } from "./PandaActor";

const D: any = data, INK = "#080808";
export const E: Record<string, number> = D.E;
export const ST: Record<string, { t0: number; t1: number }> = Object.fromEntries(D.st.map((s: any) => [s.room, s]));
const keys: Key[] = [], walks: Walk[] = [], osc: Program["osc"] = [], hops: Program["hops"] = [];
const k = (t: number, s: Spec) => keys.push({ t: Math.max(0, t), p: pose(s) });
const wob = (a: number, b: number, ch: any, amp: number, hz: number, ph = 0) => osc.push({ a, b, ch, amp, hz, ph });
const geh = (a: number, b: number, from = -700, c = 340) => walks.push({ a, b, from, to: 0, c });

// ---- 1 Einstieg: zeigt nach links oben zu Kiew, breitet die Arme aus, duckt sich unter der Kamera weg
k(0, { r: ["breit", "offen"], l: ["ganzOben", "eins"], f: "staun", mood: "ernst", lean: 3, turn: -2, gx: -0.4, gy: -0.6, x: 0 }); wob(0.1, 0.62, "la2", 9, 3.2);
k(E.holly - 0.62, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "staun", gy: -1, nod: -2, y: 74, x: 0 });

// ---- 2 Kiew: steht still an den Kerzen, Kopf gesenkt, Hand auf dem Herz
k(ST.kiew.t0, { r: ["brust", "flach"], l: ["haeng", "locker"], f: "sorge", nod: 3, tilt: 5, lidL: 0.3, lidR: 0.3, gx: 0.7, gy: 0.8, mouth: "traurig", x: 0 });

// ---- 3 Waffenruhe: kommt herein, Blick zum Rohr, legt den Finger auf die Lippen, sieht der Taube zu
const r0 = ST.ruhe.t0 + 0.3;
k(ST.ruhe.t0, { f: "neutral", x: 0 }); geh(r0, r0 + 0.95);
k(E.acht - 0.12, { r: ["zeig", "eins"], l: ["huefte", "faust"], f: "froh", turn: 3, gx: 0.8, gy: -0.9, nod: -1, x: 0 });
k(E.waffen - 0.3, { r: ["mund", "eins"], l: ["huefte", "faust"], f: "froh", mouth: "zu", tilt: 5, turn: 2, gx: 0.7, gy: -0.1, x: 0 });

// ---- 4 Westernstadt: geht langsam mit einer Rose zum leeren Stuhl, senkt den Kopf
const w0 = ST.western.t0 + 0.34;
k(ST.western.t0, { r: ["brust", "greif"], l: ["haeng", "locker"], f: "neutral", x: 0 }); walks.push({ a: w0, b: w0 + 1.15, from: -680, to: 0, c: 290, free: true });
k(E.clint - 0.12, { r: ["praes", "greif"], l: ["haeng", "locker"], f: "sorge", lean: 3, turn: 3, gx: 0.8, gy: 0.1, x: 0 });
k(E.tot - 0.1, { r: ["vorn", "greif"], l: ["brust", "flach"], f: "sorge", nod: 3, tilt: 5, lidL: 0.28, lidR: 0.28, gx: 0.7, gy: 0.7, x: 0 });
k(E.held - 0.05, { r: ["praes", "greif"], l: ["brust", "flach"], f: "neutral", mood: "ernst", turn: 3, tilt: 3, gx: 0.8, gy: -0.1, x: 0 });

// ---- 6 Roboter: greift zum Chip, zieht ihn heraus, hält ihn hoch, erschrickt über den schlappen Roboter
const c0 = ST.robo.t0 + 0.32; export const PULL = E.ohne + 0.02;
k(ST.robo.t0, { r: ["praes", "offen"], l: ["huefte", "faust"], f: "froh", turn: 2, gx: 0.7, x: 0 });
k(E.chips0 - 0.06, { r: ["breit", "pinz"], l: ["huefte", "faust"], f: "schelm", lean: 9, turn: 4, gx: 0.9, gy: 0.1, x: 26 });
k(PULL + 0.02, { r: ["praesHoch", "pinz"], l: ["breit", "offen"], f: "schelm", lean: -7, turn: 1, gx: 0.5, gy: -0.4, x: -18 });
k(E.keine + 0.14, { r: ["praesHoch", "pinz"], l: ["wange", "offen"], f: "staun", lean: -4, turn: 3, gx: 0.9, gy: -0.3, x: -18 });

// ---- 7 Kapitol: zeigt aufs Band, hebt beide Hände zum Stopp
const p0 = ST.kongress.t0 + 0.34;
k(ST.kongress.t0, { f: "froh", x: 0 }); geh(p0, p0 + 0.95);
k(E.verkauf - 0.1, { r: ["zeig", "eins"], l: ["huefte", "faust"], f: "skeptisch", turn: 3, gx: 0.8, gy: 0.2, x: 0 }); wob(E.verkauf, E.china + 0.1, "ra1", 7, 1.5);
k(E.verbieten - 0.2, { r: ["stopp", "vier"], l: ["huefte", "faust"], f: "ernst", lean: 5, turn: 3, gx: 0.8, x: 10 });

// ---- 8 Gesetz: beugt sich zur leeren Zeile, schaut ratlos, zuckt mit den Schultern
k(ST.unterschrift.t0, { r: ["huefte", "faust"], l: ["kinn", "eins"], f: "denk", turn: 3, gx: 0.8, gy: 0, x: 0 });
k(E.noch - 0.05, { r: ["zeig", "eins", 10], l: ["huefte", "faust"], f: "skeptisch", lean: 6, turn: 3, gx: 0.9, gy: 0.6, x: 8 }); wob(E.noch + 0.1, E.unter + 0.4, "ra2", 8, 2.4);
k(E.mal - 0.16, { r: ["schulter", "flach", -14], l: ["schulter", "flach", -14], f: "skeptisch", hy: 8, tilt: 7, gx: 0, x: 0 });

// ---- 9 Berlin: winkt das Taxi heran, freut sich, hält die Münze hin, bekommt eine Abfuhr
const b0 = ST.berlin.t0 + 0.28;
k(ST.berlin.t0, { f: "froh", x: 0 }); geh(b0, b0 + 0.72, -560, 320);
k(E.robotaxis - 0.1, { r: ["ganzOben", "eins"], l: ["huefte", "faust"], f: "begeistert", turn: 3, gx: 1, x: 0 }); wob(E.robotaxis, E.robotaxis + 0.95, "ra2", 14, 2.6);
k(E.fruehjahr + 0.1, { r: ["praes", "offen"], l: ["praesHoch", "offen"], f: "begeistert", tilt: -4, gx: 0.8, x: 0 }); hops.push({ t: E.fruehjahr + 0.16, h: 30, d: 0.34 });
k(E.testfahrten - 0.1, { r: ["breit", "pinz"], l: ["huefte", "faust"], f: "froh", lean: 5, turn: 3, gx: 0.9, x: 8 });
k(E.gaeste - 0.42, { r: ["haeng", "pinz"], l: ["huefte", "faust"], f: "sorge", y: 24, nod: 2, tilt: -5, gx: 0.6, gy: 0.4, x: -6 });

// ---- 10 Fahrt: Hände in die Luft, Blick zum leeren Fahrersitz, dann entspannt
const f0 = ST.fahrt.t0, f1 = ST.fahrt.t1;
k(f0, { r: ["praes", "offen"], l: ["ganzOben", "offen"], f: "begeistert", gx: 0, x: 0 }); wob(f0, f1, "lean", 2.2, 0.55); wob(f0, f1, "y", 3, 3.4);
k(E.ganz - 0.14, { r: ["zeig", "eins"], l: ["wange", "offen"], f: "staun", turn: 4, gx: 1, gy: 0.4, x: 0 });
k(E.fahrer + 0.2, { r: ["ganzOben", "offen"], l: ["ganzOben", "offen"], f: "begeistert", nod: -1, gx: 0, x: 0 }); wob(E.fahrer + 0.3, f1, "ra2", 12, 2.8); wob(E.fahrer + 0.3, f1, "la2", 12, 2.8, 1);

// ---- 11 Handy: stellt sich als Türsteher davor
const h0 = ST.handy.t0 + 0.3;
k(ST.handy.t0, { f: "neutral", x: 0 }); geh(h0, h0 + 0.8, -640, 330);
k(E.dreizehn - 0.16, { r: ["stopp", "vier"], l: ["huefte", "faust"], f: "ernst", lean: 4, turn: 3, gx: 0.9, gy: 0.3, x: 0 });

// ---- 12 Umfrage: hebt die Hand, zeigt auf die grüne Mehrheit, fragt die Zuschauer
k(ST.umfrage.t0, { r: ["praes", "offen"], l: ["huefte", "faust"], f: "froh", turn: 2, gx: 0.7, x: 0 });
k(E.einund - 0.14, { r: ["praesHoch", "offen"], l: ["huefte", "faust"], f: "staun", turn: 3, gx: 0.9, gy: -0.2, x: 0 }); hops.push({ t: E.einund + 0.02, h: 26, d: 0.32 });
k(E.verbot - 0.1, { r: ["ganzOben", "flach"], l: ["huefte", "faust"], f: "froh", tilt: 4, gx: 0.2, x: 0 });
k(E.darunter + 0.42, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "schelm", hy: 6, tilt: -6, gx: 0, x: 0 });

export const PROGRAM: Program = { keys, hops, osc, walks, alive: true, lead: true, beats: [E.schwer, E.verbieten, E.unter, E.einund], resets: Object.values(ST).slice(1).map((s) => s.t0) };
export const SHOW: [number, number][] = [[0, E.holly + 0.45], [E.schwer + 0.4, ST.kiew.t1], [r0, ST.ruhe.t1], [w0, ST.western.t1], [ST.robo.t0, ST.robo.t1], [p0, ST.kongress.t1], [ST.unterschrift.t0, ST.unterschrift.t1], [b0, ST.berlin.t1], [f0, f1], [h0, ST.handy.t1], [ST.umfrage.t0, 99]];
export const base = (t: number) => (t >= f0 && t < f1 ? { dx: 0, z: 14 + 5 * Math.sin(t * 10.7) } : { dx: 0, z: 0 });

// ------------------------------------------------------------------------------------------------ Requisiten in der Hand
export const ChipG: React.FC<{ s?: number }> = ({ s = 1 }) => <g transform={`scale(${s})`}>{[-1, 1].map((q) => [-24, -8, 8, 24].map((a) => <g key={`${q}${a}`}><rect x={a - 4} y={q * 50 - 9} width={8} height={18} fill="#F2B632" stroke={INK} strokeWidth={3} /><rect x={q * 50 - 9} y={a - 4} width={18} height={8} fill="#F2B632" stroke={INK} strokeWidth={3} /></g>))}<rect x={-46} y={-46} width={92} height={92} rx={8} fill="#2F3B5C" stroke={INK} strokeWidth={7} /><rect x={-26} y={-26} width={52} height={52} rx={5} fill="#3FA7D6" stroke={INK} strokeWidth={4} /><text textAnchor="middle" y={13} fontFamily="Anton" fontSize={34} fill="#fff">KI</text></g>;
const Rose = () => <g><path d="M0,34 Q8,-30 0,-92" fill="none" stroke={INK} strokeWidth={13} strokeLinecap="round" /><path d="M0,34 Q8,-30 0,-92" fill="none" stroke="#4FA065" strokeWidth={6} strokeLinecap="round" /><path d="M4,-34 q30,-22 40,2 q-24,12 -40,-2 Z" fill="#5CC08A" stroke={INK} strokeWidth={5} /><path d="M0,-88 C-34,-92 -36,-128 -16,-138 C-6,-150 10,-150 18,-138 C38,-126 32,-92 0,-88 Z" fill="#E2434F" stroke={INK} strokeWidth={6} /><path d="M-14,-122 q14,14 28,-4 M-6,-134 q8,8 14,-2" fill="none" stroke={INK} strokeWidth={4} strokeLinecap="round" /></g>;
export const props = (t: number, s: ActorState): Partial<ActorState> => {
  const up = -(s.ra2 + s.rh + 90);
  if (t >= ST.western.t0 && t < ST.western.t1) return { rProp: <g transform={`translate(2,-44) rotate(${up + 8})`}><Rose /></g> };
  if (t >= PULL && t < ST.robo.t1) return { rProp: <g transform={`translate(-8,-118) rotate(${up})`}><ChipG s={1.25} /></g> };
  if (t >= E.testfahrten - 0.14 && t < ST.berlin.t1) return { rProp: <g transform={`translate(-6,-96) rotate(${up})`}><circle r={36} fill="#FFCB3D" stroke={INK} strokeWidth={7} /><circle r={25} fill="none" stroke="#B97707" strokeWidth={4} /><text textAnchor="middle" y={16} fontFamily="Anton" fontSize={42} fill="#8A5A08">€</text></g> };
  return {};
};
export const Signs: React.FC<{ t: number }> = () => null;
