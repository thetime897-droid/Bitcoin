// Regiebuch „Bargeld“: Scheinfächer in der Hand, Schreck am toten Handy, Karte ans Gerät, Hand ans Ohr, zählt Scheine, empört im Museum, fragt die Zuschauer.
import React from "react";
import data from "../generated/bargeld.json";
import { Key, Program, Spec, Walk, pose } from "./acting";
import { ActorState } from "./PandaActor";

const D: any = data, INK = "#080808";
export const E: Record<string, number> = D.E;
export const ST: Record<string, { t0: number; t1: number }> = Object.fromEntries(D.st.map((s: any) => [s.room, s]));
const keys: Key[] = [], walks: Walk[] = [], osc: Program["osc"] = [], hops: Program["hops"] = [];
const k = (t: number, s: Spec) => keys.push({ t: Math.max(0, t), p: pose(s) });
const wob = (a: number, b: number, ch: any, amp: number, hz: number, ph = 0) => osc.push({ a, b, ch, amp, hz, ph });
const geh = (a: number, b: number, from = -700, c = 340) => walks.push({ a, b, from, to: 0, c });

// ---- 1 Einstieg: hält einen Fächer Scheine hoch, zeigt auf dich, duckt sich unter der Kamera weg
k(0, { r: ["praesHoch", "greif"], l: ["zeig", "eins"], f: "ernst", mood: "froh", lean: 4, turn: 1, x: 0 }); wob(0.1, 0.9, "la2", 9, 2.6); wob(0.05, 1.6, "ra2", 5, 2.2);
k(E.haus - 0.12, { r: ["praesHoch", "greif", 8], l: ["huefte", "faust"], f: "froh", lean: -2, tilt: 4, gx: 0.7, gy: -0.4, x: 0 });
k(E.kurz - 0.12, { r: ["kopf", "greif"], l: ["kopf", "offen"], f: "staun", gy: -1, nod: -2, y: 74, x: 0 });

// ---- 2 Bank: kommt herein, wenn die Käfer weg sind, zeigt hoch zur Fahne
const a0 = E.gehoert - 0.32;
k(ST.bank.t0, { f: "neutral", x: 0 }); geh(a0, a0 + 0.62, -520, 320);
k(E.staat - 0.3, { r: ["ganzOben", "eins"], l: ["huefte", "faust"], f: "staun", turn: 3, gx: 0.8, gy: -1, nod: -2, x: 0 });

// ---- 3 App tot: tippt ans Handy, schickt den Schein, Schein kommt zurück, Hände an den Kopf
k(ST.app.t0, { r: ["zeig", "eins"], l: ["huefte", "faust"], f: "froh", lean: 5, turn: 3, gx: 0.9, x: 10 });
k(E.tot, { r: ["breit", "offen"], l: ["wange", "offen"], f: "panik", lean: -6, turn: 3, gx: 0.9, x: -12 });
k(E.ueber - 0.1, { r: ["zeig", "flach"], l: ["huefte", "faust"], f: "skeptisch", lean: 8, turn: 4, gx: 0.9, gy: -0.2, x: 14 });
k(E.keine + 0.06, { r: ["wange", "offen"], l: ["wange", "offen"], f: "panik", lean: -5, turn: 2, gx: 0.8, x: -14 }); wob(E.keine + 0.1, E.tagelang - 0.1, "turn", 1.6, 3.2);
k(E.tagelang - 0.08, { r: ["kopf", "offen"], l: ["huefte", "faust"], f: "sorge", tilt: 6, turn: 3, gx: 0.8, gy: 0.1, x: 0 });

// ---- 4 Tresor: zeigt zum Schild, hält die Karte ans Gerät, hebt den Finger
k(ST.tresor.t0, { r: ["praes", "offen"], l: ["huefte", "faust"], f: "neutral", turn: 1, gx: 0.3, gy: -0.6, x: 0 });
k(E.sicher - 0.14, { r: ["huefte", "faust"], l: ["like", "daumen"], f: "froh", lean: -2, tilt: 3, gx: 0.2, gy: -0.5, x: 0 });
k(E.karten - 0.2, { r: ["zeig", "pinz"], l: ["huefte", "faust"], f: "froh", lean: 8, turn: 4, gx: 0.9, gy: 0, x: 20 });
k(E.weiter + 0.05, { r: ["praesHoch", "pinz"], l: ["huefte", "faust"], f: "stolz", lean: -3, turn: 1, gx: 0.3, x: 0 });
k(E.jetzt - 0.14, { r: ["huefte", "faust"], l: ["ganzOben", "eins"], f: "schelm", lean: 5, turn: 0, gx: 0, x: 0 }); wob(E.jetzt, E.jetzt + 0.7, "la2", 8, 2.6);

// ---- 5 Megafon: Hand ans Ohr, dann Hände hoch zu den fallenden Scheinen
const p0 = ST.podium.t0 + 0.26;
k(ST.podium.t0, { f: "neutral", x: 0 }); geh(p0, p0 + 0.86, -640, 330);
k(E.leute - 0.34, { r: ["wange", "flach"], l: ["huefte", "faust"], f: "denk", lean: 7, turn: 3, gx: 0.9, gy: -0.1, x: 0 });
k(E.bar2 - 0.12, { r: ["praesHoch", "offen"], l: ["ganzOben", "offen"], f: "begeistert", lean: -2, gy: -0.8, gx: 0.3, nod: -1, x: 0 }); hops.push({ t: E.bar2 + 0.04, h: 26, d: 0.32 });

// ---- 7 Zählung: kommt zum Rat herein, hält den Schein hoch
const z0 = E.vorjahr + 0.24;
k(ST.zaehl.t0, { f: "neutral", x: 0 }); geh(z0, z0 + 0.62, -620, 330);
k(E.raet - 0.02, { r: ["praesHoch", "greif"], l: ["huefte", "faust"], f: "stolz", lean: 2, tilt: 3, gx: 0.3, gy: -0.2, x: 0 }); wob(E.raet + 0.1, ST.zaehl.t1, "ra2", 6, 2);

// ---- 8 Küche: zuckt fragend, zeigt auf die Scheine, zählt mit den Fingern bis drei
k(ST.kueche.t0, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "denk", tilt: 6, gx: 0.2, x: 0 });
k(E.oester - 0.1, { r: ["ganzOben", "flach"], l: ["huefte", "faust"], f: "froh", turn: 2, gx: 0.4, gy: -1, nod: -1, x: 0 });
k(E.siebzig - 0.14, { r: ["zeig", "eins"], l: ["huefte", "faust"], f: "froh", lean: 6, turn: 4, gx: 1, gy: 0.4, x: 0 }); wob(E.siebzig, E.hundert + 0.2, "ra2", 8, 1.8);
k(E.hundert + 0.3, { r: ["huefte", "faust"], l: ["like", "daumen"], f: "stolz", turn: 2, gx: 0.6, x: 0 });
k(E.drei - 0.12, { r: ["huefte", "faust"], l: ["ganzOben", "drei"], f: "begeistert", lean: -2, gx: 0, x: 0 });

// ---- 9 Museum: ungläubiger Blick, Stopp-Hand, dann die Frage an dich
const m0 = ST.museum.t0 + 0.24;
k(ST.museum.t0, { f: "neutral", x: 0 }); geh(m0, m0 + 0.72, -600, 330);
k(E.bar4 - 0.06, { r: ["praes", "offen"], l: ["kinn", "eins"], f: "skeptisch", lean: 5, turn: 3, gx: 0.9, gy: 0, x: 0 });
k(E.abschaffen - 0.08, { r: ["breit", "offen"], l: ["wange", "offen"], f: "staun", lean: -5, turn: 3, gx: 0.8, x: -6 });
k(E.frage - 0.12, { r: ["praesHoch", "greif"], l: ["zeig", "eins"], f: "schelm", lean: 5, tilt: -4, gx: 0, x: 0 }); wob(E.frage + 0.1, 99, "la2", 7, 2.2);

export const PROGRAM: Program = { keys, hops, osc, walks, alive: true, lead: true, beats: [E.ploetz, E.angegr, E.keine, E.bar2, E.doppelt], resets: Object.values(ST).slice(1).map((s) => s.t0) };
export const SHOW: [number, number][] = [[0, E.kurz + 0.42], [a0, ST.bank.t1], [ST.app.t0, ST.app.t1], [ST.tresor.t0, ST.tresor.t1], [p0, ST.podium.t1], [z0, ST.zaehl.t1], [ST.kueche.t0, ST.kueche.t1], [m0, 99]];
export const base = () => ({ dx: 0, z: 0 });

// ------------------------------------------------------------------------------------------------ Requisiten in der Hand
const Schein: React.FC<{ c: string; n: string }> = ({ c, n }) => <g><rect x={-58} y={-30} width={116} height={60} rx={5} fill={c} stroke={INK} strokeWidth={6} /><rect x={-48} y={-21} width={96} height={42} rx={3} fill="none" stroke="#fff" strokeWidth={3} opacity={0.8} /><circle cx={26} r={14} fill="#FFFDF4" stroke={INK} strokeWidth={3} /><text x={26} y={7} textAnchor="middle" fontFamily="Inter, sans-serif" fontWeight={800} fontSize={20} fill={INK}>€</text><text x={-18} y={13} textAnchor="middle" fontFamily="Anton" fontSize={36} fill="#fff">{n}</text></g>;
const Faecher = () => <g>{([[-34, "#E2574C", "10"], [-6, "#3F8CF0", "20"], [22, "#F08A3C", "50"]] as const).map(([a, c, n]) => <g key={n} transform={`rotate(${a}) translate(0,-86) rotate(-90)`}><Schein c={c} n={n} /></g>)}</g>;
const Karte = () => <g><rect x={-62} y={-40} width={124} height={80} rx={11} fill="#2F6FDB" stroke={INK} strokeWidth={7} /><rect x={-62} y={-22} width={124} height={15} fill="#1C2B52" /><rect x={-46} y={8} width={28} height={20} rx={4} fill="#F2B632" stroke={INK} strokeWidth={3} /><path d="M2,18 H44" stroke="#CFE0FF" strokeWidth={6} strokeLinecap="round" /></g>;
export const props = (t: number, s: ActorState): Partial<ActorState> => {
  const up = -(s.ra2 + s.rh + 90);
  if (t < E.kurz + 0.5) return { rProp: <g transform={`translate(-4,-40) rotate(${up + 6}) scale(1.12)`}><Faecher /></g> };
  if (t >= ST.app.t0 && t < E.ueber - 0.02) return {};
  if (t >= E.karten - 0.22 && t < E.jetzt - 0.1) return { rProp: <g transform={`translate(-6,-126) rotate(${up})`}><Karte /></g> };
  if (t >= z0 && t < ST.zaehl.t1) return { rProp: <g transform={`translate(-4,-134) rotate(${up - 4}) scale(1.25)`}><Schein c="#F08A3C" n="50" /></g> };
  if (t >= E.frage - 0.1) return { rProp: <g transform={`translate(-4,-40) rotate(${up + 6}) scale(1.12)`}><Faecher /></g> };
  return {};
};
export const Signs: React.FC<{ t: number }> = () => null;
