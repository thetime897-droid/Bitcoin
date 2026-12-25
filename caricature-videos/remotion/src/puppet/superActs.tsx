// Regiebuch „Super-KI“: Blick zuerst, dann Kopf, dann Hand. Gewicht wandert vor jeder Geste aufs Standbein.
import React from "react";
import data from "../generated/super.json";
import { Key, Program, SIGN, Spec, Walk, ik, pose } from "./acting";
import { ActorState, HIP_Y, clamp } from "./PandaActor";

const D: any = data;
export const E: Record<string, number> = D.E;
export const ST: Record<string, { t0: number; t1: number }> = Object.fromEntries(D.st.map((s: any) => [s.room, s]));
const keys: Key[] = [], walks: Walk[] = [], osc: Program["osc"] = [], hops: Program["hops"] = [];
const roh = (t: number, s: Spec) => keys.push({ t: Math.max(0, t), p: pose(s) });
let alt: Spec = { f: "neutral", x: 0 };
// g = Geste mit Vorlauf: 0,16 s vorher gehen Blick und Gewicht voraus, die Hände folgen
const g = (t: number, s: Spec) => { if (t > 0.3) roh(t - 0.16, { ...alt, gx: s.gx ?? 0, gy: s.gy ?? 0, lean: -(s.lean ?? 0) * 0.45, tilt: (s.tilt ?? 0) * 0.5, x: ((s.x as number) ?? 0) - 5 }); roh(t, s); alt = s; };
const neu = (t: number, s: Spec) => { roh(t, s); alt = s; };
export const KLOPF = E.macht + 0.12;
const wob = (a: number, b: number, ch: any, amp: number, hz: number, ph = 0) => osc.push({ a, b, ch, amp, hz, ph });

// ---- 1 Einstieg: entdeckt den Riesen hinter der Stadt, weicht zurück, dreht sich zu dir
neu(0, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", lean: -4, turn: 2, gx: 0.5, gy: -1, x: 0 });
g(E.super + 0.1, { r: ["breit", "offen", -20], l: ["mund", "flach"], f: "panik", lean: -8, turn: 4, gx: 0.8, gy: -1, nod: -4, x: -14 });
g(E.chef - 0.22, { r: ["huefte", "faust"], l: ["mund", "flach"], f: "schelm", lean: 6, tilt: 5, gx: 0, x: 0 });                     // kommt ganz nah und flüstert dir zu
// ---- 2 Schach: zeigt aufs Brett, Hände an den Kopf, relativiert mit „ein bisschen“
neu(ST.schach.t0, { r: ["zeig", "flach"], l: ["huefte", "faust"], f: "denk", lean: 5, turn: 4, gx: 0.9, gy: 0, x: 0 });
g(E.klueger + 0.16, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", lean: -5, turn: 3, gx: 0.9, gy: 0.1, x: -8 });
g(E.zumind + 0.02, { r: ["praesHoch", "pinz"], l: ["huefte", "faust"], f: "schelm", tilt: 6, lean: 4, gx: 0, x: 0 });
// ---- 3 Beitrag: liest mit, dann Alarm
neu(ST.post.t0, { r: ["huefte", "faust"], l: ["kinn", "eins"], f: "denk", tilt: -4, turn: 3, gx: 0.9, gy: -0.6, x: 0 });
g(E.wichtiges - 0.05, { r: ["zeig", "eins", -14], l: ["huefte", "faust"], f: "staun", lean: 6, turn: 4, gx: 0.9, gy: -0.6, x: 0 });
g(E.dringend - 0.04, { r: ["stopp", "offen"], l: ["ganzOben", "eins"], f: "ernst", lean: 3, turn: 1, gx: 0, nod: 3, x: 0 }); wob(E.dringend, E.firma - 0.2, "la2", 7, 2.6);
// ---- 4 Bremse: packt den Hebel, stemmt sich dagegen, atmet auf
neu(ST.bremse.t0, { r: ["zeig", "offen", 8], l: ["huefte", "faust"], f: "sorge", lean: 5, turn: 4, gx: 0.9, gy: -0.3, x: 0 });
g(E.deutlich - 0.34, { r: ["praes", "greif"], l: ["huefte", "faust"], f: "wut", lean: -11, turn: 4, gx: 0.8, gy: 0, y: 14, x: -10 });
g(E.sicher - 0.1, { r: ["like", "daumen"], l: ["kratz", "flach"], f: "stolz", lean: 2, tilt: 4, turn: 1, gx: 0.1, x: 0 });
// ---- 5 Behörde: weist auf das Schild, stoppt den Roboter, Hand aufs Herz beim Zitat
neu(ST.behoerde.t0, { r: ["praesHoch", "flach"], l: ["huefte", "faust"], f: "neutral", turn: 3, gx: 0.8, gy: -0.7, x: 0 });
g(E.grenzen - 0.2, { r: ["stopp", "offen"], l: ["huefte", "faust"], f: "ernst", lean: 7, turn: 4, gx: 0.9, gy: -0.7, x: 0 });
g(E.zitat - 0.4, { r: ["haeng", "locker"], l: ["haeng", "locker"], f: "ernst", gx: 0, x: 0 });                                       // geht auf dich zu, Arme schwingen mit
g(E.menschen, { r: ["praes", "offen"], l: ["haeng", "locker"], f: "neutral", lean: 1, gx: 0, x: 0 });                               // redet im Gehen mit der Hand
g(E.kontrolle + 0.05, { r: ["praes", "offen"], l: ["brust", "flach"], f: "stolz", lean: 2, tilt: 3, gx: 0, x: 0 });                 // steht vor dir, Hand aufs Herz
// ---- 6 Treppe: zählt zum Jahr hoch, verfolgt das Überholen, ruft „stopp“
g(ST.treppe.t0 + 0.12, { r: ["ganzOben", "eins"], l: ["huefte", "faust"], f: "staun", turn: 3, gx: 0.8, gy: -1, nod: -3, x: 0 });
g(E.wahrsch - 0.05, { r: ["huefte", "faust"], l: ["kinn", "eins"], f: "denk", tilt: -5, turn: 3, gx: 0.9, gy: -0.5, x: 0 });
g(E.uebertr - 0.1, { r: ["breit", "offen", -16], l: ["wange", "offen"], f: "staun", lean: -6, turn: 4, gx: 0.9, gy: -0.8, x: -10 });
g(E.niemand - 0.16, { r: ["stopp", "offen"], l: ["huefte", "faust"], f: "ernst", lean: 6, gx: 0, x: 0 });
// ---- 7 Frage an dich
neu(ST.frage.t0, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "skeptisch", tilt: 6, turn: 2, gx: 0.6, x: 0 });
g(E.macht - 0.2, { r: ["stopp", "faust"], l: ["huefte", "faust"], f: "schelm", lean: 6, tilt: -4, gx: 0, x: 0 }); wob(KLOPF, KLOPF + 0.44, "ra2", 13, 4.5);      // klopft zweimal an die Scheibe
g(E.schreib - 0.02, { r: ["like", "daumen"], l: ["huefte", "faust"], f: "begeistert", lean: 2, tilt: 4, gx: 0, x: 0 }); wob(E.komm, 99, "ra2", 5, 1.8);

const NAH: [number, number, number, number?][] = [[E.chef - 0.45, 0.95, 3], [E.zumind - 0.25, 0.95, 3], [E.zitat - 0.35, 1.75, 5], [ST.treppe.t0 - 0.5, 1.3, 4, 0.6], [E.macht - 0.55, 1.15, 3]];   // Beginn, Dauer, Schritte (gleiche Zeiten wie "vor" in super.json)
export const PROGRAM: Program = {
  run: [{ a: E.super - 0.36, b: E.super + 0.39 }], nah: NAH.map(([a, d, n, amp]) => ({ a, b: a + d, n, amp })), zwinker: [E.wichtig + 0.12, E.komm + 0.12],
  kontakt: [[E.chef - 0.3, ST.start.t1], [E.zumind - 0.1, ST.schach.t1], [E.dringend - 0.1, E.moment + 0.3], [E.zitat - 0.3, ST.behoerde.t1 - 0.2], [E.niemand - 0.2, ST.treppe.t1], [E.macht - 0.3, 99]],
  keys, hops, osc, walks, alive: true, lead: true, beats: [E.super, E.niemand, E.klueger, E.dringend, E.gebremst, E.grenzen, E.uebertr, E.sorgen], resets: Object.values(ST).slice(1).filter((s) => s !== ST.treppe).map((s) => s.t0) };
export const SHOW: [number, number][] = Object.values(ST).map((s) => [s.t0, s.t1 + (s === ST.frage ? 9 : 0)]);
export const base = () => ({ dx: 0, z: 0 });
// Hand am Bremshebel: der Griff wird je Bild aus der 3D-Welt geholt, der Arm rechnet sich dorthin; losgelassen wird erst nach dem Bremsen
const weich = (u: number) => { const q = clamp(u); return q * q * (3 - 2 * q); };
export const props = (t: number, s: ActorState): Partial<ActorState> => {
  const w = weich((t - ST.bremse.t0 - 0.3) / 0.35) * (1 - weich((t - E.sicher + 0.12) / 0.22)); if (w <= 0) return {};
  const f = Math.min(D.frames - 1, Math.round(t * D.fps)), P = D.panda[f], G = D.anker.griff[f], U = D.anker.drehpunkt[f]; if (!G || !U) return {};
  const a = (-(s.lean + s.sway) * Math.PI) / 180, lok = ([X, Y]: number[]) => { const x = (X - P[0]) / P[2] - s.x - s.wx, y = (Y - P[1]) / P[2] - (s.y - s.air - s.toe * 16) - HIP_Y; return [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a) + HIP_Y]; };
  const g = lok(G), u = lok(U), r = Math.atan2(g[1] - u[1], g[0] - u[0]) + Math.PI / 2, q = ik(g[0] - 46 * Math.cos(r), g[1] - 46 * Math.sin(r)), m = (x: number, y: number) => x + (y - x) * w, F = SIGN.faust, z = w > 0.75 ? 1 : 0;
  return { ra1: m(s.ra1, q.a1), ra2: m(s.ra2, q.a2), rk: m(s.rk, q.k), rh: m(s.rh, (r * 180) / Math.PI - q.a2), ...(z ? { rT: 0.8, rI: 0.1, rM: 0.1, rR: 0.1, rP: 0.1, rA: F[5], rS: F[6] } : {}) };
};
export const Signs: React.FC<{ t: number }> = () => null;
