// Regiebuch „Tauben-Drohne“: Blick zuerst, dann Kopf, dann Hand. Der Panda reagiert auf die Taube und redet mit dem Zuschauer.
import React from "react";
import data from "../generated/taube.json";
import { Key, Program, Spec, pose } from "./acting";
import { ActorState } from "./PandaActor";

const D: any = data;
export const E: Record<string, number> = D.E;
export const ST: Record<string, { t0: number; t1: number }> = Object.fromEntries(D.st.map((s: any) => [s.room, s]));
const keys: Key[] = [], osc: Program["osc"] = [], hops: Program["hops"] = [];
const roh = (t: number, s: Spec) => keys.push({ t: Math.max(0, t), p: pose(s) });
let alt: Spec = { f: "neutral", x: 0 };
// g = Geste mit Vorlauf: 0,16 s vorher gehen Blick und Gewicht voraus, die Hände folgen
const g = (t: number, s: Spec) => { if (t > 0.3) roh(t - 0.16, { ...alt, gx: s.gx ?? 0, gy: s.gy ?? 0, lean: -(s.lean ?? 0) * 0.45, tilt: (s.tilt ?? 0) * 0.5, x: ((s.x as number) ?? 0) - 5 }); roh(t, s); alt = s; };
const neu = (t: number, s: Spec) => { roh(t, s); alt = s; };
const wob = (a: number, b: number, ch: any, amp: number, hz: number, ph = 0) => osc.push({ a, b, ch, amp, hz, ph });

// ---- 1 Einstieg: rennt ins Bild, sieht die Riesentaube, kommt zu dir
neu(0, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", lean: -4, turn: 2, gx: 0.5, gy: -1, x: 0 });
g(E.brust + 0.05, { r: ["zeig", "eins", -26], l: ["mund", "flach"], f: "panik", lean: -7, turn: 4, gx: 0.8, gy: -1, nod: -4, x: -10 });
g(E.fern - 0.2, { r: ["praes", "offen"], l: ["huefte", "faust"], f: "schelm", lean: 3, tilt: 4, gx: 0, x: 0 });
g(E.drohnen - 0.05, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "skeptisch", tilt: 6, gx: 0, x: 0 });
// ---- 2 Labor: stellt die Firma vor, zeigt dann auf den Kopf der Taube
neu(ST.labor.t0, { r: ["praesHoch", "flach"], l: ["huefte", "faust"], f: "neutral", turn: 3, gx: 0.8, gy: -0.6, x: 0 });
g(E.setzt - 0.05, { r: ["huefte", "faust"], l: ["kinn", "eins"], f: "denk", tilt: -4, turn: 3, gx: 0.9, gy: -0.6, x: 0 });
g(E.elektroden - 0.05, { r: ["zeig", "eins", -24], l: ["wange", "offen"], f: "sorge", lean: 4, turn: 4, gx: 0.9, gy: -0.9, x: 0 });
// ---- 3 Steuern: hat die Fernbedienung in der Hand und legt sich mit in die Kurve
neu(ST.steuer.t0, { r: ["praes", "greif"], l: ["huefte", "faust"], f: "staun", turn: 3, gx: 0.7, gy: -0.9, nod: -3, x: 0 });
g(E.sendet, { r: ["praes", "greif"], l: ["zeig", "eins"], f: "denk", lean: 2, turn: 2, gx: 0.3, gy: 0.5, nod: 3, x: 0 });
g(E.links - 0.06, { r: ["praes", "greif"], l: ["huefte", "faust"], f: "begeistert", lean: -11, tilt: -8, turn: -2, gx: -0.5, gy: -0.8, x: -18 });
g(E.rechts - 0.06, { r: ["praes", "greif"], l: ["huefte", "faust"], f: "begeistert", lean: 11, tilt: 8, turn: 4, gx: 0.9, gy: -0.8, x: 18 });
// ---- 4 Strecke: verfolgt das Rennen, staunt über 400, die Drohne hat keinen Saft mehr
neu(ST.strecke.t0, { r: ["zeig", "offen", -10], l: ["huefte", "faust"], f: "froh", turn: 3, gx: 0.9, gy: -0.6, x: 0 });
g(E.laut, { r: ["stopp", "eins"], l: ["huefte", "faust"], f: "skeptisch", tilt: 4, gx: 0, x: 0 });                                 // „laut Firma“: hebt den Finger zu dir
g(E.vierh - 0.05, { r: ["breit", "offen", -16], l: ["breit", "offen", -16], f: "staun", lean: -4, turn: 3, gx: 0.8, gy: -0.7, x: -6 });
g(E.akku - 0.05, { r: ["zeig", "flach", 14], l: ["mund", "flach"], f: "schelm", lean: 5, turn: 4, gx: 0.9, gy: 0.2, x: 0 });
// ---- 5 Verbot: stoppt die Drohne, winkt der Taube nach, erzählt dir vom Angebot
neu(ST.verbot.t0, { r: ["zeig", "eins", -20], l: ["huefte", "faust"], f: "staun", turn: 3, gx: 0.8, gy: -0.8, x: 0 });
g(E.verboten - 0.1, { r: ["stopp", "offen"], l: ["huefte", "faust"], f: "ernst", lean: 6, turn: 3, gx: 0.7, gy: -0.1, x: 0 });
g(E.november - 0.05, { r: ["praes", "offen"], l: ["huefte", "faust"], f: "neutral", lean: 2, gx: 0, x: 0 });
g(E.luft, { r: ["praesHoch", "flach"], l: ["wange", "offen"], f: "staun", lean: 4, turn: 4, gx: 0.9, gy: -0.7, x: 0 });
// ---- 6 Ratte: stellt dir ganz nah die Frage, geht zurück, fiebert bei Ja/Nein mit
neu(ST.ratte.t0, { r: ["schulter", "offen", -14], l: ["kinn", "eins"], f: "skeptisch", tilt: 6, gx: 0, x: 0 });
g(E.dieselbe + 0.5, { r: ["praesHoch", "flach"], l: ["huefte", "faust"], f: "staun", turn: 3, gx: 0.8, gy: -0.7, x: 0 });
g(E.kiR, { r: ["zeig", "eins", -24], l: ["huefte", "faust"], f: "staun", lean: 4, turn: 4, gx: 0.9, gy: -1, nod: -4, x: 0 });
g(E.jaR - 0.05, { r: ["like", "daumen"], l: ["huefte", "faust"], f: "froh", tilt: 5, turn: 2, gx: 0.7, x: 0 });
g(E.neinR + 0.02, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "sorge", tilt: -4, turn: 2, gx: 0.7, gy: 0, x: 0 });
// ---- 7 Zweifel: Stopp, ernst zu dir, dann Kopfschütteln und Blick auf die Leute
neu(ST.zweifel.t0, { r: ["stopp", "offen"], l: ["huefte", "faust"], f: "ernst", lean: 5, gx: 0, x: 0 });
g(E.steuerung - 0.1, { r: ["zeig", "flach", -6], l: ["huefte", "faust"], f: "ernst", lean: 2, turn: 2, gx: 0.6, gy: -0.3, x: 0 });
g(E.nicht - 0.05, { r: ["zaehl", "eins"], l: ["huefte", "faust"], f: "ernst", gx: 0, tilt: 3, x: 0 }); wob(E.nicht, E.nicht + 0.7, "ra2", 13, 3);      // „nein, nein“ mit dem Finger
g(E.tiers, { r: ["brust", "flach"], l: ["haeng", "locker"], f: "sorge", tilt: 5, turn: 2, gx: 0.7, gy: -0.2, x: 0 });
// ---- 8 Kopf: staunt über die Büste, geht auf dich zu und tippt sich an den Kopf
neu(ST.kopf.t0, { r: ["praesHoch", "flach"], l: ["huefte", "faust"], f: "skeptisch", turn: 3, gx: 0.8, gy: -0.7, x: 0 });
g(E.verbess, { r: ["praes", "offen"], l: ["haeng", "locker"], f: "skeptisch", gx: 0, x: 0 });
g(E.computern + 0.05, { r: ["kratz", "eins"], l: ["huefte", "faust"], f: "staun", lean: 3, tilt: 6, gx: 0, x: 0 });

const NAH: [number, number, number, number?][] = [[E.fern - 0.35, 1.0, 3], [E.seit - 0.3, 1.0, 2, 0.6], [E.tun + 0.02, 1.15, 4, 0.8], [E.unabh - 0.35, 1.2, 3], [E.hirnf - 0.3, 1.2, 3, 0.8], [E.verbess - 0.1, 1.3, 4]];   // Beginn, Dauer, Schritte (gleiche Zeiten wie "vor" in taube.json)
export const PROGRAM: Program = {
  run: [{ a: E.gehirn - 0.05, b: E.gehirn + 0.75 }], nah: NAH.map(([a, d, n, amp]) => ({ a, b: a + d, n, amp })), zwinker: [E.lenken + 0.2, E.akku + 0.42],
  kontakt: [[E.fern - 0.2, ST.start.t1], [E.laut - 0.1, E.schafft], [E.november - 0.15, E.luft - 0.2], [ST.ratte.t0, E.dieselbe], [ST.zweifel.t0, E.steuerung - 0.2], [E.nicht - 0.1, E.zweifeln], [E.verbess - 0.2, 99]],
  keys, hops, osc, walks: [], alive: true, lead: true, beats: [E.brust, E.elektroden, E.vierh, E.verboten, E.jaR, E.neinR, E.nicht, E.computern], resets: Object.values(ST).slice(1).map((s) => s.t0) };
export const SHOW: [number, number][] = Object.values(ST).map((s) => [s.t0, s.t1 + (s === ST.kopf ? 9 : 0)]);
export const base = () => ({ dx: 0, z: 0 });
const INK = "#111318";
const Fern: React.FC<{ q: number }> = ({ q }) => <g strokeLinejoin="round"><path d="M46,-34 V-104" stroke={INK} strokeWidth={9} strokeLinecap="round" /><circle cx={46} cy={-108} r={9} fill="#E2434F" stroke={INK} strokeWidth={5} /><rect x={-76} y={-40} width={152} height={84} rx={24} fill="#3A4A70" stroke={INK} strokeWidth={7} /><circle cx={-36} cy={4} r={21} fill="#1B2233" stroke={INK} strokeWidth={4} /><path d={`M-36,4 L${-36 + 26 * q},-24`} stroke="#DCE3EE" strokeWidth={9} strokeLinecap="round" /><circle cx={-36 + 26 * q} cy={-26} r={12} fill="#58D3FF" stroke={INK} strokeWidth={5} /><circle cx={24} cy={-6} r={10} fill="#5FD0A4" stroke={INK} strokeWidth={4} /><circle cx={48} cy={14} r={10} fill="#F2A516" stroke={INK} strokeWidth={4} /></g>;
const weich = (u: number) => { const q = Math.min(1, Math.max(0, u)); return q * q * (3 - 2 * q); };
export const props = (t: number, s: ActorState): Partial<ActorState> => {
  if (t < ST.steuer.t0 - 0.02 || t >= ST.steuer.t1) return {}; const q = -weich((t - E.links + 0.1) / 0.15) + 2 * weich((t - E.rechts + 0.1) / 0.2) - weich((t - E.lenken - 0.2) / 0.3), up = -(s.ra2 + s.rh + 90) - (s.lean + s.sway);
  return { rProp: <g transform={`translate(4,-62) rotate(${up})`}><Fern q={q} /></g> };
};
export const Signs: React.FC<{ t: number }> = () => null;
