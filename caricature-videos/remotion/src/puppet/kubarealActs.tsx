// Regiebuch „Kuba-Angriff, echt“ (fotorealistisch, gleiche Schauspielerei wie kubanews): ernst, sachlich, redet mit dem Zuschauer. Blick zuerst, dann Kopf, dann Hand.
import React from "react";
import data from "../generated/kubareal.json";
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

// 1 Karte
neu(0, { r: ["kopf", "offen"], l: H, f: "sorge", lean: -4, turn: 2, gx: 0.6, gy: -1, x: 0 });
g(E.angriff, { r: ["zeig", "eins", -24], l: ["wange", "offen"], f: "sorge", lean: 3, turn: 4, gx: 0.8, gy: -0.8, x: 0 });
g(E.ersten + 0.1, { r: ["stopp", "eins"], l: H, f: "ernst", tilt: 4, gx: 0, x: 0 });
// 2 Post
neu(ST.post.t0, { r: ["praesHoch", "flach"], l: H, f: "skeptisch", turn: 3, gx: 0.8, gy: -0.8, x: 0 });
g(E.selber1 + 0.1, { r: ["praes", "offen"], l: H, f: "schelm", tilt: 5, gx: 0, x: 0 });
g(E.praez, { r: ["zeig", "eins", -20], l: ["kinn", "eins"], f: "ernst", lean: 3, turn: 4, gx: 0.9, gy: -0.5, x: 0 });
g(E.raketen, { r: ["zeig", "flach", -14], l: ["wange", "offen"], f: "sorge", lean: -3, turn: 4, gx: 0.9, gy: -0.4, x: -4 });
// 3 Hafen
neu(ST.hafen.t0, { r: ["zeig", "flach", -18], l: H, f: "staun", lean: -3, turn: 3, gx: 0.8, gy: -1, nod: -4, x: 0 });
g(E.getroffen + 0.1, { r: ["brust", "flach"], l: ["haeng", "locker"], f: "sorge", lean: -4, turn: 3, gx: 0.8, gy: -0.6, x: -6 });
// 4 Beweis
neu(ST.beweis.t0, { r: ["zeig", "eins", -24], l: H, f: "neutral", lean: 3, turn: 4, gx: 0.9, gy: -0.7, x: 0 });
g(E.laut + 0.05, { r: ["stopp", "eins"], l: H, f: "skeptisch", tilt: 4, gx: 0, x: 0 });
g(E.bestaetigt, { r: ["zeig", "eins", -24], l: ["kinn", "eins"], f: "skeptisch", lean: 7, turn: 4, gx: 0.9, gy: 0.3, x: 0 });
g(E.nicht - 0.25, { r: ["zaehl", "eins"], l: H, f: "ernst", tilt: 3, gx: 0, x: 0 }); wob(E.nicht - 0.2, E.nicht + 0.25, "ra2", 12, 3);
// 5 Nähe: Frage nah an dich, geht zurück, folgt dem Maßband
neu(ST.naehe.t0, { r: ["schulter", "offen", -14], l: ["kinn", "eins"], f: "skeptisch", tilt: 6, gx: 0, x: 0 });
g(E.florida + 0.1, { r: ["praesHoch", "flach"], l: H, f: "neutral", turn: 3, gx: 0.2, gy: -0.7, x: 0 });
g(E.rund, { r: ["zeig", "eins", -20], l: H, f: "staun", lean: 4, turn: 4, gx: 0.9, gy: -0.6, x: 6 });
// 6 Schiffe
neu(ST.schiffe.t0, { r: ["praes", "offen"], l: H, f: "neutral", turn: 2, gx: 0.6, gy: -0.4, x: 0 });
g(E.blockade - 0.05, { r: ["stopp", "offen"], l: H, f: "ernst", lean: 5, turn: 3, gx: 0.7, gy: -0.2, x: 0 });
g(E.schiff - 0.05, { r: ["zeig", "flach", -8], l: ["wange", "offen"], f: "sorge", lean: -3, turn: 4, gx: 0.9, gy: -0.3, x: -5 });
g(E.jetzt + 0.05, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "sorge", lean: -4, turn: 3, gx: 0.7, gy: -1, nod: -4, x: -4 });
// 7 Kuba kontert
neu(ST.kontert.t0, { r: ["zeig", "eins", -14], l: H, f: "ernst", lean: 3, turn: 4, gx: 0.9, gy: -0.3, x: 0 });
g(E.kontert, { r: ["praesHoch", "flach"], l: H, f: "staun", lean: -4, turn: 3, gx: 0.8, gy: -0.7, x: -6 });
g(E.tod, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "sorge", tilt: 4, gx: 0, x: 0 });
// 8 Kreml
neu(ST.kreml.t0, { r: ["praesHoch", "flach"], l: H, f: "neutral", turn: 3, gx: 0.8, gy: -0.9, x: 0 });
g(E.scharf - 0.5, { r: ["stopp", "eins"], l: H, f: "ernst", lean: 3, tilt: -3, gx: 0, x: 0 });
// 9 Drohung
neu(ST.drohung.t0, { r: ["zeig", "eins", -22], l: H, f: "ernst", turn: 3, gx: 0.8, gy: -0.6, x: 0 });
g(E.viel, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", lean: -6, turn: 3, gx: 0.6, gy: -1, nod: -5, x: -8 });
g(E.weitere + 0.15, { r: ["praes", "offen"], l: H, f: "neutral", lean: 2, gx: 0, x: 0 });
g(E.aktuell, { r: ["zaehl", "eins"], l: H, f: "ernst", tilt: 4, gx: 0, x: 0 }); wob(E.aktuell + 0.1, E.nicht3 + 0.35, "ra2", 12, 3);
// 10 Waage
neu(ST.waage.t0, { r: ["zaehl", "zwei"], l: H, f: "ernst", tilt: 3, gx: 0, x: 0 });
g(E.schlaegt2, { r: ["zeig", "eins", -22], l: ["wange", "offen"], f: "sorge", lean: 3, turn: 4, gx: 0.9, gy: -0.7, x: 0 });
g(E.verhandelt - 0.05, { r: ["praesHoch", "flach"], l: H, f: "froh", turn: 3, gx: 0.6, gy: -0.8, x: 0 });
g(E.reden, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "skeptisch", tilt: 6, gx: 0, x: 0 });
// 11 Schluss: kommt nah, schüttelt den Kopf
neu(ST.ende.t0, { r: ["kopf", "offen"], l: H, f: "staun", lean: -3, turn: 1, gx: 0.3, gy: -0.4, x: 0 }); wob(E.verrueckt - 0.1, E.verrueckt + 0.7, "turn", 2.2, 2.2);
g(E.was2 + 0.1, { r: ["schulter", "offen", -14], l: H, f: "skeptisch", tilt: 6, gx: 0, x: 0 });
g(E.dass + 0.05, { r: ["zeig", "offen", -10], l: H, f: "schelm", lean: 3, tilt: -3, gx: 0, x: 0 });

const NAH: [number, number, number, number?][] = [[E.unabh - 0.3, 0.9, 2, 0.6], [E.florida - 0.2, 0.9, 3, 0.7], [E.weitere - 0.15, 1.0, 3, 0.7], [E.verrueckt - 0.2, 1.2, 4]];
export const PROGRAM: Program = {
  run: [{ a: E.usa, b: E.usa + 0.95 }], nah: NAH.map(([a, d, n, amp]) => ({ a, b: a + d, n, amp })), zwinker: [E.postet + 0.1],
  kontakt: [[E.ersten, ST.karte.t1], [E.selber1, E.praez - 0.1], [E.laut, E.unabh - 0.1], [E.nicht - 0.25, ST.beweis.t1], [ST.naehe.t0, E.florida], [E.tod, ST.kontert.t1], [E.scharf - 0.5, ST.kreml.t1], [E.weitere, ST.drohung.t1], [ST.waage.t0, E.schlaegt2 - 0.1], [E.reden, ST.waage.t1], [E.verrueckt, 99]],
  keys, hops, osc, walks: [], alive: true, lead: true, beats: [E.angriff, E.praez, E.getroffen, E.nicht, E.hundert, E.schiff, E.tod, E.scharf, E.staerker, E.zurueck2, E.verhandelt, E.sogar], resets: Object.values(ST).slice(1).map((s) => s.t0) };
export const SHOW: [number, number][] = Object.values(ST).map((s) => [s.t0, s.t1 + (s === ST.ende ? 9 : 0)]);
export const base = () => ({ dx: 0, z: 0 });
export const props = (_t: number, _s: ActorState): Partial<ActorState> => ({});
export const Signs: React.FC<{ t: number }> = () => null;
