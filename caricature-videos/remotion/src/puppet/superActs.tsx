// Regiebuch „Super-KI“: Blick zuerst, dann Kopf, dann Hand. Gewicht wandert vor jeder Geste aufs Standbein.
import React from "react";
import data from "../generated/super.json";
import { Key, Program, Spec, Walk, pose } from "./acting";
import { ActorState } from "./PandaActor";

const D: any = data;
export const E: Record<string, number> = D.E;
export const ST: Record<string, { t0: number; t1: number }> = Object.fromEntries(D.st.map((s: any) => [s.room, s]));
const keys: Key[] = [], walks: Walk[] = [], osc: Program["osc"] = [], hops: Program["hops"] = [];
const roh = (t: number, s: Spec) => keys.push({ t: Math.max(0, t), p: pose(s) });
let alt: Spec = { f: "neutral", x: 0 };
// g = Geste mit Vorlauf: 0,16 s vorher gehen Blick und Gewicht voraus, die Hände folgen
const g = (t: number, s: Spec) => { if (t > 0.3) roh(t - 0.16, { ...alt, gx: s.gx ?? 0, gy: s.gy ?? 0, lean: -(s.lean ?? 0) * 0.45, tilt: (s.tilt ?? 0) * 0.5, x: ((s.x as number) ?? 0) - 5 }); roh(t, s); alt = s; };
const neu = (t: number, s: Spec) => { roh(t, s); alt = s; };
const wob = (a: number, b: number, ch: any, amp: number, hz: number, ph = 0) => osc.push({ a, b, ch, amp, hz, ph });

// ---- 1 Einstieg: entdeckt den Riesen hinter der Stadt, weicht zurück, dreht sich zu dir
neu(0, { r: ["stopp", "offen"], l: ["huefte", "faust"], f: "ernst", lean: 3, turn: 1, x: 0 }); wob(0, 0.9, "ra2", 6, 2.4);
g(E.super - 0.42, { r: ["zeig", "eins", -26], l: ["huefte", "faust"], f: "staun", lean: -4, turn: 4, gx: 0.8, gy: -0.9, nod: -3, x: 0 });
g(E.super - 0.02, { r: ["breit", "offen", -20], l: ["mund", "flach"], f: "panik", lean: -8, turn: 4, gx: 0.8, gy: -1, nod: -4, x: -14 });
g(E.chef - 0.05, { r: ["ganzOben", "eins"], l: ["huefte", "faust"], f: "skeptisch", lean: 4, tilt: 4, gx: 0, x: 0 });
// ---- 2 Schach: zeigt aufs Brett, Hände an den Kopf, relativiert mit „ein bisschen“
neu(ST.schach.t0, { r: ["zeig", "flach"], l: ["huefte", "faust"], f: "denk", lean: 5, turn: 4, gx: 0.9, gy: 0, x: 0 });
g(E.klueger + 0.16, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", lean: -5, turn: 3, gx: 0.9, gy: 0.1, x: -8 });
g(E.zumind + 0.02, { r: ["praesHoch", "pinz"], l: ["huefte", "faust"], f: "schelm", tilt: 6, turn: 1, gx: 0.1, x: 0 });
// ---- 3 Beitrag: liest mit, dann Alarm
neu(ST.post.t0, { r: ["huefte", "faust"], l: ["kinn", "eins"], f: "denk", tilt: -4, turn: 3, gx: 0.9, gy: -0.6, x: 0 });
g(E.wichtiges - 0.05, { r: ["zeig", "eins", -14], l: ["huefte", "faust"], f: "staun", lean: 6, turn: 4, gx: 0.9, gy: -0.6, x: 0 });
g(E.dringend - 0.04, { r: ["stopp", "offen"], l: ["ganzOben", "eins"], f: "ernst", lean: 3, turn: 1, gx: 0, nod: 3, x: 0 }); wob(E.dringend, E.firma - 0.2, "la2", 7, 2.6);
// ---- 4 Bremse: packt den Hebel, stemmt sich dagegen, atmet auf
neu(ST.bremse.t0, { r: ["zeig", "greif", 8], l: ["huefte", "faust"], f: "sorge", lean: 5, turn: 4, gx: 0.9, gy: -0.3, x: 0 });
g(E.deutlich - 0.34, { r: ["praes", "greif"], l: ["huefte", "faust"], f: "wut", lean: -11, turn: 4, gx: 0.8, gy: 0, y: 14, x: -10 });
g(E.sicher - 0.1, { r: ["like", "daumen"], l: ["kratz", "flach"], f: "stolz", lean: 2, tilt: 4, turn: 1, gx: 0.1, x: 0 });
// ---- 5 Behörde: weist auf das Schild, stoppt den Roboter, Hand aufs Herz beim Zitat
neu(ST.behoerde.t0, { r: ["praesHoch", "flach"], l: ["huefte", "faust"], f: "neutral", turn: 3, gx: 0.8, gy: -0.7, x: 0 });
g(E.grenzen - 0.2, { r: ["stopp", "offen"], l: ["huefte", "faust"], f: "ernst", lean: 7, turn: 4, gx: 0.9, gy: -0.7, x: 0 });
g(E.menschen - 0.1, { r: ["zeig", "flach"], l: ["brust", "flach"], f: "stolz", lean: 2, turn: 2, gx: 0.6, gy: 0, x: 0 });
// ---- 6 Treppe: zählt zum Jahr hoch, verfolgt das Überholen, ruft „stopp“
neu(ST.treppe.t0, { r: ["ganzOben", "eins"], l: ["huefte", "faust"], f: "staun", turn: 3, gx: 0.8, gy: -1, nod: -3, x: 0 });
g(E.wahrsch - 0.05, { r: ["huefte", "faust"], l: ["kinn", "eins"], f: "denk", tilt: -5, turn: 3, gx: 0.9, gy: -0.5, x: 0 });
g(E.uebertr - 0.1, { r: ["breit", "offen", -16], l: ["wange", "offen"], f: "staun", lean: -6, turn: 4, gx: 0.9, gy: -0.8, x: -10 });
g(E.niemand - 0.02, { r: ["stopp", "offen"], l: ["huefte", "faust"], f: "sorge", lean: 5, turn: 2, gx: 0.3, x: 0 });
// ---- 7 Frage an dich
neu(ST.frage.t0, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "skeptisch", tilt: 6, turn: 2, gx: 0.6, x: 0 });
g(E.macht - 0.02, { r: ["huefte", "faust"], l: ["praes", "offen"], f: "sorge", lean: 5, tilt: -5, gx: 0, x: 0 }); wob(E.macht, E.schreib, "la2", 4, 1.6);
g(E.schreib - 0.02, { r: ["like", "daumen"], l: ["huefte", "faust"], f: "begeistert", lean: 2, tilt: 4, gx: 0, x: 0 }); wob(E.komm, 99, "ra2", 5, 1.8);

export const PROGRAM: Program = { keys, hops, osc, walks, alive: true, lead: true, beats: [E.super, E.klueger, E.dringend, E.gebremst, E.grenzen, E.uebertr, E.sorgen], resets: Object.values(ST).slice(1).map((s) => s.t0) };
export const SHOW: [number, number][] = Object.values(ST).map((s) => [s.t0, s.t1 + (s === ST.frage ? 9 : 0)]);
export const base = () => ({ dx: 0, z: 0 });
export const props = (_t: number, _s: ActorState): Partial<ActorState> => ({});
export const Signs: React.FC<{ t: number }> = () => null;
