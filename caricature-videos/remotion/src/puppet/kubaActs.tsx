// Regiebuch „Kuba-Angriff“: ernst und sachlich. Blick zuerst, dann Kopf, dann Hand; der Panda redet mit dem Zuschauer.
import React from "react";
import data from "../generated/kuba.json";
import { Key, Program, Spec, pose } from "./acting";
import { ActorState } from "./PandaActor";

const D: any = data;
export const E: Record<string, number> = D.E;
export const ST: Record<string, { t0: number; t1: number }> = Object.fromEntries(D.st.map((s: any) => [s.room, s]));
const keys: Key[] = [], osc: Program["osc"] = [], hops: Program["hops"] = [];
const roh = (t: number, s: Spec) => keys.push({ t: Math.max(0, t), p: pose(s) });
let alt: Spec = { f: "neutral", x: 0 };
const g = (t: number, s: Spec) => { if (t > 0.3) roh(t - 0.16, { ...alt, gx: s.gx ?? 0, gy: s.gy ?? 0, lean: -(s.lean ?? 0) * 0.45, tilt: (s.tilt ?? 0) * 0.5, x: ((s.x as number) ?? 0) - 5 }); roh(t, s); alt = s; };
const neu = (t: number, s: Spec) => { roh(t, s); alt = s; };
const wob = (a: number, b: number, ch: any, amp: number, hz: number, ph = 0) => osc.push({ a, b, ch, amp, hz, ph });
const H: ["huefte", "faust"] = ["huefte", "faust"];

// 1 Karte: kommt herein, sieht den Jet, Hände an den Kopf
neu(0, { r: ["kopf", "offen"], l: H, f: "sorge", lean: -4, turn: 2, gx: 0.6, gy: -1, x: 0 });
g(E.angriff - 0.02, { r: ["zeig", "eins", -24], l: ["wange", "offen"], f: "sorge", lean: 3, turn: 4, gx: 0.8, gy: -0.8, x: 0 });
// 2 Börse: stellt die Frage, zuckt mit den Schultern
neu(ST.boerse.t0, { r: ["kinn", "eins"], l: H, f: "skeptisch", turn: 3, gx: 0.8, gy: -0.7, x: 0 });
g(E.zuckt - 0.03, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "skeptisch", tilt: 6, gx: 0, x: 0 });
g(E.dax, { r: ["praesHoch", "flach"], l: H, f: "neutral", turn: 3, gx: 0.7, gy: -0.4, x: 0 });
// 3 Hafen: schaut den Jets nach, dann ernst auf die Werft
neu(ST.hafen.t0, { r: ["wange", "offen"], l: H, f: "staun", lean: -3, turn: 3, gx: 0.8, gy: -1, nod: -4, x: 0 });
g(E.hafen, { r: ["zeig", "flach", -16], l: H, f: "ernst", lean: 3, turn: 4, gx: 0.9, gy: -0.6, x: 0 });
g(E.getroffen + 0.05, { r: ["brust", "flach"], l: ["haeng", "locker"], f: "sorge", lean: -4, turn: 3, gx: 0.8, gy: -0.6, x: -6 });
// 4 Beweis: zeigt auf die Drohnen, dann Blick in die leere Kiste, dann zu dir
neu(ST.beweis.t0, { r: ["zeig", "eins", -24], l: H, f: "neutral", lean: 3, turn: 4, gx: 0.9, gy: -0.7, x: 0 });
g(E.bestaetigt, { r: ["praes", "offen"], l: ["kinn", "eins"], f: "skeptisch", lean: 7, turn: 4, gx: 0.9, gy: 0.3, x: 0 });
g(E.nicht - 0.1, { r: ["zaehl", "eins"], l: H, f: "ernst", tilt: 3, gx: 0, x: 0 }); wob(E.nicht - 0.05, E.nicht + 0.4, "ra2", 12, 3);
// 5 Antwort
neu(ST.antwort.t0, { r: ["praesHoch", "flach"], l: H, f: "ernst", turn: 3, gx: 0.8, gy: -0.8, x: 0 });
g(E.bruch, { r: ["zeig", "eins", -14], l: H, f: "ernst", lean: 3, turn: 4, gx: 0.9, gy: -0.3, x: 0 });
g(E.opfer, { r: ["brust", "flach"], l: ["haeng", "locker"], f: "sorge", tilt: 5, gx: 0, x: 0 });
// 6 Blockade
neu(ST.blockade.t0, { r: ["praes", "offen"], l: H, f: "neutral", turn: 2, gx: 0.6, gy: -0.4, x: 0 });
g(E.blockieren - 0.05, { r: ["stopp", "offen"], l: H, f: "ernst", lean: 5, turn: 3, gx: 0.7, gy: -0.2, x: 0 });
g(E.waren - 0.05, { r: ["zeig", "eins", -20], l: ["wange", "offen"], f: "sorge", lean: 2, turn: 4, gx: 0.9, gy: -0.7, x: 0 });
// 7 Strom
neu(ST.strom.t0, { r: ["praesHoch", "flach"], l: H, f: "staun", turn: 3, gx: 0.8, gy: -0.9, nod: -3, x: 0 });
g(E.stunden, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "sorge", lean: -3, turn: 2, gx: 0.6, gy: -0.7, x: 0 });
// 8 Fass: fragt dich, dann Staunen über die Wand
neu(ST.fass.t0, { r: ["schulter", "offen", -14], l: ["kinn", "eins"], f: "skeptisch", tilt: 6, gx: 0, x: 0 });
g(E.welt + 0.1, { r: ["breit", "offen", -16], l: ["breit", "offen", -16], f: "staun", lean: -4, turn: 3, gx: 0.8, gy: -0.9, x: 0 });
g(E.fass - 0.05, { r: ["zaehl", "eins"], l: H, f: "schelm", tilt: 4, gx: 0, x: 0 });
// 9 Waage: Reden oder Angriff, Frage direkt an dich
neu(ST.waage.t0, { r: ["praes", "offen"], l: H, f: "neutral", turn: 3, gx: 0.7, gy: -0.6, x: 0 });
g(E.schlaegt, { r: ["zeig", "eins", -24], l: ["wange", "offen"], f: "sorge", lean: 3, turn: 4, gx: 0.9, gy: -0.7, x: 0 });
g(E.was + 0.05, { r: ["zeig", "offen", 4], l: H, f: "neutral", lean: 3, gx: 0, x: 0 });
g(E.knallt, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "skeptisch", tilt: 6, gx: 0, x: 0 });

const NAH: [number, number, number, number?][] = [[E.unabh - 0.3, 0.9, 2, 0.6], [E.was - 0.2, 1.2, 4]];
export const PROGRAM: Program = {
  run: [{ a: E.usa + 0.1, b: E.usa + 0.85 }], nah: NAH.map(([a, d, n, amp]) => ({ a, b: a + d, n, amp })), zwinker: [E.fass + 0.3],
  kontakt: [[E.zuckt - 0.1, E.dax - 0.1], [E.nicht - 0.1, ST.beweis.t1], [E.opfer, ST.antwort.t1], [ST.fass.t0, E.nurK], [E.fass - 0.1, ST.fass.t1], [E.was - 0.1, 99]],
  keys, hops, osc, walks: [], alive: true, lead: true, beats: [E.angriff, E.getroffen, E.nicht, E.blockieren, E.stunden, E.fass, E.geredet, E.knallt], resets: Object.values(ST).slice(1).map((s) => s.t0) };
export const SHOW: [number, number][] = Object.values(ST).map((s) => [s.t0, s.t1 + (s === ST.waage ? 9 : 0)]);
export const base = () => ({ dx: 0, z: 0 });
export const props = (_t: number, _s: ActorState): Partial<ActorState> => ({});
export const Signs: React.FC<{ t: number }> = () => null;
