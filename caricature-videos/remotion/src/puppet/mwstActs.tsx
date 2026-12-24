// Regiebuch „Mehrwertsteuer“: zeigt aufs Versprechen, schaut am Zeiger mit, lauscht den Verbänden, stöhnt an der Schraube, hält die Tüte, rechnet vor, fragt dich.
import React from "react";
import data from "../generated/mwst.json";
import { Key, Program, Spec, Walk, pose } from "./acting";
import { ActorState } from "./PandaActor";

const D: any = data, INK = "#080808";
export const E: Record<string, number> = D.E;
export const ST: Record<string, { t0: number; t1: number }> = Object.fromEntries(D.st.map((s: any) => [s.room, s]));
const keys: Key[] = [], walks: Walk[] = [], osc: Program["osc"] = [], hops: Program["hops"] = [];
const k = (t: number, s: Spec) => keys.push({ t: Math.max(0, t), p: pose(s) });
const wob = (a: number, b: number, ch: any, amp: number, hz: number, ph = 0) => osc.push({ a, b, ch, amp, hz, ph });
const geh = (a: number, b: number, from = -700, c = 340) => walks.push({ a, b, from, to: 0, c });

// ---- 1 Einstieg: Kassenbon in der Hand, zeigt aufs Versprechen; mit jedem kleinen Zoom eine neue Geste, duckt sich beim Bruch
k(0, { r: ["praesHoch", "greif"], l: ["ganzOben", "eins"], f: "staun", lean: 3, turn: 1, x: 0 }); wob(0, 0.8, "la2", 9, 2.8); wob(0, 2, "ra2", 4, 2);
k(E.merz - 0.46, { r: ["praesHoch", "greif", 6], l: ["kinn", "eins"], f: "denk", lean: -4, tilt: -6, gx: 0.3, gy: -0.8, x: 0 });
k(E.merz - 0.12, { r: ["praesHoch", "greif", 6], l: ["stopp", "offen"], f: "skeptisch", lean: 7, tilt: 6, nod: 3, gx: 0, x: 0 });
k(E.versp - 0.14, { r: ["praesHoch", "greif", 6], l: ["wange", "offen"], f: "staun", lean: -5, tilt: -5, gx: 0.4, gy: -0.9, x: 0 });
k(E.brechen - 0.16, { r: ["kopf", "greif"], l: ["kopf", "offen"], f: "panik", nod: -2, gy: -1, y: 20, x: 0 });
k(E.brechen + 0.08, { r: ["kopf", "greif"], l: ["kopf", "offen"], f: "panik", nod: -2, gy: -1, y: 240, x: 0 });   // duckt sich ganz aus dem Bild

// ---- 2 Kanzleramt: kommt herein, folgt dem Zeiger, zuckt mit den Schultern, weicht den Paketen aus
const c0 = ST.kanzler.t0 + 0.12;
k(ST.kanzler.t0, { f: "neutral", x: 0 }); geh(c0, c0 + 0.95, -620, 330);
k(E.nicht + 0.1, { r: ["zeig", "eins"], l: ["huefte", "faust"], f: "staun", lean: 5, turn: 4, gx: 0.9, gy: -0.4, x: 0 });
k(E.legt + 0.12, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "skeptisch", tilt: 6, turn: 1, gx: 0.3, x: 0 });
k(E.wisse - 0.05, { r: ["huefte", "faust"], l: ["kinn", "eins"], f: "denk", tilt: -4, gx: 0.8, gy: -0.8, x: 0 });
k(E.was + 0.12, { r: ["breit", "offen"], l: ["wange", "offen"], f: "staun", lean: -6, turn: 3, gx: 0.9, gy: -0.6, x: -14 });

// ---- 3 Haushalt: tritt erst an der Schraube auf, Hand ans Ohr, dann wird es eng
const h0 = E.mittel + 0.1;
k(ST.haushalt.t0, { f: "neutral", x: 0 }); geh(h0, h0 + 0.9, -640, 330);
k(E.hoert - 0.22, { r: ["huefte", "faust"], l: ["wange", "flach"], f: "denk", lean: -5, tilt: -5, gx: 0.2, gy: -0.9, x: 0 });
k(E.schraube - 0.1, { r: ["zeig", "flach"], l: ["huefte", "faust"], f: "skeptisch", lean: 6, turn: 4, gx: 0.9, gy: 0, x: 0 });
k(E.ruhig - 0.05, { r: ["breit", "offen"], l: ["wange", "offen"], f: "panik", lean: -6, turn: 3, gx: 0.9, gy: 0.2, x: -10 }); wob(E.ruhig, ST.haushalt.t1, "turn", 1.4, 3);

// ---- 4 Kasse: zeigt hoch zur Tafel, hebt dann die Einkaufstüte
k(ST.kasse.t0, { r: ["ganzOben", "eins"], l: ["huefte", "faust"], f: "neutral", turn: 3, gx: 0.8, gy: -1, nod: -2, x: 0 });
k(E.einund + 0.08, { r: ["ganzOben", "eins", 6], l: ["wange", "offen"], f: "staun", lean: -4, turn: 3, gx: 0.8, gy: -1, nod: -2, x: -6 });
k(E.familie - 0.1, { r: ["praes", "greif"], l: ["huefte", "faust"], f: "froh", lean: 3, turn: 2, gx: 0.8, gy: 0, x: 0 }); wob(E.familie, ST.kasse.t1, "ra2", 5, 1.7);
k(E.tausend - 0.06, { r: ["praes", "greif"], l: ["ganzOben", "eins"], f: "ernst", tilt: 3, turn: 1, gx: 0.2, x: 0 });

// ---- 5 Jahr: Hände rechnen mit, dann besorgter Blick auf die Preisschilder
k(ST.jahr.t0, { r: ["ganzOben", "flach"], l: ["huefte", "faust"], f: "denk", turn: 3, gx: 0.8, gy: -0.8, x: 0 });
k(E.dreihundert - 0.06, { r: ["breit", "offen"], l: ["kopf", "offen"], f: "staun", lean: -5, turn: 3, gx: 0.8, gy: -0.6, x: -8 });
k(E.wenn, { r: ["zeig", "eins"], l: ["huefte", "faust"], f: "sorge", lean: 6, turn: 4, gx: 0.9, gy: 0.2, x: 0 });

// ---- 6 Tür: beruhigende Hand, dann Finger zum Spalt, am Ende die Frage an dich
k(ST.tuer.t0, { r: ["stopp", "offen"], l: ["huefte", "faust"], f: "stolz", turn: 1, gx: 0.2, x: 0 });
k(E.aber + 0.02, { r: ["zeig", "eins"], l: ["mund", "flach"], f: "skeptisch", lean: 8, turn: 4, gx: 1, gy: -0.2, x: 12 });
k(E.wuerdest - 0.05, { r: ["huefte", "faust"], l: ["zeig", "eins"], f: "schelm", lean: 5, tilt: -4, gx: 0, x: 0 }); wob(E.wuerdest, E.schreib, "la2", 7, 2.2);
k(E.schreib - 0.05, { r: ["like", "daumen"], l: ["huefte", "faust"], f: "begeistert", lean: 2, tilt: 4, gx: 0, x: 0 }); wob(E.komm, 99, "ra2", 5, 1.8);

export const PROGRAM: Program = { keys, hops, osc, walks, alive: true, lead: true, beats: [E.merz, E.brechen, E.nicht, E.grosse, E.einund, E.dreihundert, E.tuer], resets: Object.values(ST).slice(1).map((s) => s.t0) };
export const SHOW: [number, number][] = [[0, E.brechen + 0.9], [c0, ST.kanzler.t1], [h0, ST.haushalt.t1], [ST.kasse.t0, ST.kasse.t1], [ST.jahr.t0, ST.jahr.t1], [ST.tuer.t0, 99]];
export const base = () => ({ dx: 0, z: 0 });

// ------------------------------------------------------------------------------------------------ Requisiten in der Hand
const Bon = () => <g><path d="M-52,-8 L-39,4 L-26,-8 L-13,4 L0,-8 L13,4 L26,-8 L39,4 L52,-8 V-268 H-52 Z" fill="#FFFEFA" stroke={INK} strokeWidth={6} strokeLinejoin="round" /><text y={-228} textAnchor="middle" fontFamily="Inter, sans-serif" fontWeight={800} fontSize={24} fill={INK}>BON</text>{[-204, -180, -156].map((y, i) => <g key={y}><path d={`M-38,${y} H${[2, -8, 6][i]}`} stroke="#8A90A0" strokeWidth={6} /><path d={`M20,${y} H38`} stroke="#8A90A0" strokeWidth={6} /></g>)}<path d="M-38,-134 H38" stroke={INK} strokeWidth={3} strokeDasharray="8 6" /><text y={-98} textAnchor="middle" fontFamily="Inter, sans-serif" fontWeight={800} fontSize={24} fill={INK}>MwSt.</text><text y={-46} textAnchor="middle" fontFamily="Anton" fontSize={46} fill="#2F6FDB">19 %</text></g>;
const Tuete = () => <g><path d="M-26,34 V8 Q-26,-6 0,-6 Q26,-6 26,8 V34" fill="none" stroke={INK} strokeWidth={8} /><path d="M-66,30 H66 L76,190 H-76 Z" fill="#E8773C" stroke={INK} strokeWidth={8} strokeLinejoin="round" /><circle cy={112} r={36} fill="#fff" stroke={INK} strokeWidth={6} /><text y={129} textAnchor="middle" fontFamily="Inter, sans-serif" fontWeight={800} fontSize={48} fill={INK}>€</text></g>;
export const props = (t: number, s: ActorState): Partial<ActorState> => {
  const up = -(s.ra2 + s.rh + 90);
  if (t < E.brechen + 0.95) return { rProp: <g transform={`translate(-4,-34) rotate(${up + 6}) scale(1.0)`}><Bon /></g> };
  if (t >= E.familie - 0.12 && t < ST.kasse.t1) return { rProp: <g transform={`translate(0,-40) rotate(${up + 4 * Math.sin(t * 5)})`}><Tuete /></g> };
  return {};
};
export const Signs: React.FC<{ t: number }> = () => null;
