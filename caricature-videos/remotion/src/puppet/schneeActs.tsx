// Regiebuch „Schnee in NRW“ (10 Szenen): steckt bis zum Kinn im Schnee, Ladung auf den Kopf, schüttelt sich, zählt drei, springt heraus; Schirm im Regen, Sturm klappt ihn um
import React from "react";
import data from "../generated/schnee.json";
import { Key, Program, Spec, pose } from "./acting";
import { ActorState, clamp } from "./PandaActor";
import { Kappe, Schirm } from "./schneeGraphics";

const D: any = data;
export const E: Record<string, number> = D.E;
export const ST: Record<string, { t0: number; t1: number }> = Object.fromEntries(D.st.map((s: any) => [s.room, s]));
const keys: Key[] = [], osc: Program["osc"] = [], hops: Program["hops"] = [];
const roh = (t: number, s: Spec) => keys.push({ t: Math.max(0, t), p: pose(s) });
let alt: Spec = { f: "neutral", x: 0 };
const g = (t: number, s: Spec) => { roh(t - 0.16, { ...alt, gx: s.gx ?? 0, gy: s.gy ?? 0, lean: -(s.lean ?? 0) * 0.45, tilt: (s.tilt ?? 0) * 0.5, x: ((s.x as number) ?? 0) - 5 }); roh(t, s); alt = s; };
const neu = (t: number, s: Spec) => { roh(t, s); alt = s; };
const wob = (a: number, b: number, ch: any, amp: number, hz: number, ph = 0) => osc.push({ a, b, ch, amp, hz, ph });
const H: ["huefte", "faust"] = ["huefte", "faust"], L: ["haeng", "locker"] = ["haeng", "locker"];
/** Schneeladung trifft den Kopf / Panda schüttelt sie ab / Beine kommen aus dem Schnee */
export const TREFF = 0.13, SCHUETTEL = [0.62, 1.12] as const, FREI = E.sprung + 0.17, LAND = E.sprung + 0.62;

// 1 Einstieg: Augen schon oben, die Ladung kommt, er kneift alles zu, schüttelt sich, Hand mit drei Fingern, Sprung zum Zuschauer
neu(0, { r: L, l: L, f: "staun", gx: 0.25, gy: -1, nod: -2, tilt: 2, x: 0 });
roh(TREFF, { r: L, l: L, f: "panik", lidL: 0.55, lidR: 0.55, low: 0.4, bl: 9, br: 9, ang: 12, nod: 2, tilt: -7, y: 62, gx: 0, x: 0 });
roh(0.40, { r: L, l: L, f: "skeptisch", lidL: 0.3, lidR: 0.5, low: 0.1, nod: 1, tilt: -3, y: 22, gx: 0, gy: -0.7, x: 0 });
roh(SCHUETTEL[0], { r: L, l: L, f: "wut", lidL: 0.55, lidR: 0.55, low: 0.35, y: 12, x: 0 }); wob(SCHUETTEL[0], SCHUETTEL[1], "tilt", 11, 5.2); wob(SCHUETTEL[0], SCHUETTEL[1], "turn", 3.6, 5.2, 0.7); wob(SCHUETTEL[0], SCHUETTEL[1], "hx", 16, 5.2);
neu(E.drei - 0.10, { r: L, l: ["hoch", "drei"], f: "froh", tilt: 5, y: -8, gx: 0, x: 0 }); wob(E.drei + 0.05, E.drei + 0.6, "la2", 6, 3);
g(E.sprung - 0.12, { r: L, l: L, f: "begeistert", y: 40, gx: 0, x: 0 });
roh(E.sprung + 0.08, { r: ["jubel", "offen"], l: ["jubel", "offen"], f: "begeistert", y: -10, gx: 0, x: 0 }); hops.push({ t: E.sprung, h: 215, d: 0.62 });
neu(E.nrw + 0.16, { r: ["zeig", "flach", -14], l: H, f: "froh", lean: 2, turn: 3, gx: 0.7, gy: 0.2, x: 0 });
g(E.lebst + 0.02, { r: ["stopp", "eins"], l: H, f: "schelm", lean: 3, tilt: 5, gx: 0, x: 0 });
// 4 Berge: Riese in der Landschaft, zeigt mit der Hand, wie die Schneegrenze herunterkommt
const Bg = ST.berge.t0;
neu(Bg, { r: ["oben", "flach"], l: H, f: "staun", lean: -2, turn: 3, gx: 0.8, gy: -1, nod: -3, x: 0 });
g(E.rechnet, { r: ["zeig", "flach", -34], l: H, f: "neutral", lean: 1, turn: 4, gx: 0.9, gy: -0.9, nod: -2, x: 0 });
g(E.wetterdienst + 0.1, { r: ["zaehl", "eins"], l: H, f: "ernst", lean: 3, tilt: 3, gx: 0, x: 0 });
g(E.m300 - 0.10, { r: ["zeig", "flach", -20], l: H, f: "froh", lean: 3, turn: 4, gx: 0.9, gy: -0.6, nod: -1, x: 0 });
g(E.schnee4 - 0.04, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "begeistert", lean: -2, tilt: 4, gx: 0.2, gy: -0.8, nod: -2, x: 0 });
g(E.schneeregen + 0.1, { r: ["mund", "offen"], l: H, f: "skeptisch", tilt: 5, gx: 0, x: 0 });
// 5 Tal: steht mit Schirm im Regen, hält die freie Hand hinaus und schaut den Zuschauer an
neu(ST.tal.t0, { r: ["hoch", "faust"], l: ["haeng", "locker"], f: "denk", lean: 1, gx: -0.4, gy: -0.9, nod: -1, x: 0 });
g(E.stellenweise, { r: ["hoch", "faust"], l: ["praes", "offen"], f: "sorge", lean: -3, turn: -3, gx: -0.8, gy: 0.4, tilt: -4, x: 0 });
g(E.eher + 0.12, { r: ["hoch", "faust"], l: ["schulter", "offen", -14], f: "muede", tilt: 6, gx: 0, x: 0 });
// 6 Sturm: stemmt sich gegen den Wind, der Schirm ist umgeklappt und zieht ihn nach rechts
neu(ST.windsack.t0, { r: ["hoch", "faust"], l: ["vorn", "offen"], f: "panik", lean: -13, tilt: 5, turn: -3, gx: -0.7, x: 120 });
neu(E.hoeheren, { r: ["hoch", "faust"], l: ["kopf", "offen"], f: "wut", lean: -15, tilt: 6, turn: -2, gx: -0.5, x: -10 }); wob(ST.windsack.t0, ST.windsack.t1 + 0.3, "ra1", 8, 3.1); wob(ST.windsack.t0, ST.windsack.t1 + 0.3, "tilt", 2.5, 6.3);
// 7 Rakete kippt in der Böe: Schreck, dann klare Stopp-Hand zum Zuschauer
neu(ST.rakete.t0, { r: ["zeig", "eins", -10], l: H, f: "neutral", lean: 2, turn: 3, gx: 0.9, gy: -0.3, x: 0 });
g(E.kipp + 0.10, { r: ["stopp", "offen"], l: ["breit", "offen"], f: "panik", lean: -9, turn: 3, tilt: -4, gx: 0.8, gy: -0.2, x: -46 }); hops.push({ t: E.kipp + 0.06, h: 46, d: 0.26 });
g(E.auf + 0.04, { r: ["stopp", "offen"], l: H, f: "ernst", lean: 3, tilt: 3, gx: 0, x: -46 });
// 9 Schneehöhe schwankt: Blick wandert mit, dann klares Nein mit dem Zeigefinger
neu(ST.schwanken.t0, { r: ["zaehl", "drei"], l: H, f: "neutral", lean: 2, tilt: 3, gx: 0, x: 0 });
g(E.d30 - 0.10, { r: ["zeig", "flach", 10], l: H, f: "staun", lean: 2, turn: 4, gx: 0.9, gy: 0.3, nod: 1, x: 0 });
g(E.zentimeter + 0.12, { r: ["zeig", "flach", -8], l: ["wange", "offen"], f: "staun", lean: -4, turn: 4, gx: 0.9, gy: 0, x: -14 });
g(E.keine - 0.06, { r: ["stopp", "eins"], l: H, f: "skeptisch", lean: 3, tilt: 6, gx: 0, x: 0 }); wob(E.keine, E.vorhersage + 0.25, "ra2", 11, 2.7);
g(E.vorhersage + 0.32, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "neutral", tilt: 5, y: -8, gx: 0, x: 0 });
// 10 Modelle: schaut zwischen den Gläsern durch, vergleicht, zuckt am Ende mit den Schultern
neu(ST.modelle.t0, { r: L, l: L, f: "denk", tilt: -4, turn: -3, gx: -0.9, gy: 0.1, x: -16 });
g(E.wettermodelle, { r: L, l: L, f: "staun", tilt: 4, turn: 3, gx: 0.9, gy: 0.4, x: 16 });
g(E.gebirge, { r: ["kinn", "faust"], l: L, f: "skeptisch", tilt: -5, turn: -3, gx: -0.9, gy: 0.1, x: -12 });
g(E.sauer13 - 0.1, { r: ["kinn", "faust"], l: L, f: "denk", tilt: 5, turn: 3, gx: 0.9, gy: 0.4, x: 12 });
g(E.samstag - 0.06, { r: ["kinn", "faust"], l: L, f: "schelm", tilt: 8, y: -14, gx: 0, x: 0 });

export const PROGRAM: Program = {
  walks: [{ a: ST.windsack.t0 + 0.05, b: E.hoeheren + 0.1, from: 120, to: -10, c: 170, free: true, sneak: true }], zwinker: [E.lebst + 0.16],
  kontakt: [[E.drei - 0.1, E.nrw - 0.05], [E.lebst - 0.05, ST.pegel.t1], [E.wetterdienst, E.m300 - 0.3], [E.schneeregen + 0.05, ST.berge.t1], [E.eher + 0.1, ST.tal.t1], [E.auf, ST.rakete.t1], [ST.schwanken.t0, E.d30 - 0.3], [E.keine - 0.1, ST.schwanken.t1], [E.samstag - 0.1, 99]],
  keys, hops, osc, alive: true, lead: true, beats: [E.wetterdienst, E.m300, E.m400, E.schnee4, E.regen, E.auf, E.zentimeter, E.keine, E.sichere, E.vorhersage, E.samstag], resets: [ST.berge.t0, ST.tal.t0, ST.windsack.t0, ST.rakete.t0, ST.schwanken.t0, ST.modelle.t0] };
export const SHOW: [number, number][] = [[0, ST.pegel.t1], [ST.berge.t0, ST.strasse.t0], [ST.schwanken.t0, 99]];
const weich = (u: number) => { const q = clamp(u); return q * q * (3 - 2 * q); };
/** steckt im Schnee: Füße 0,43 m unter der Oberfläche, beim Sprung kommt er heraus */
export const base = (t: number) => ({ dx: 0, z: t < ST.pegel.t1 ? -(348 - 92 * weich((t - E.drei + 0.25) / 0.25)) * (1 - weich((t - E.sprung + 0.02) / 0.42)) : 0 });
export const maske = (t: number, K: any): string | null => { const k: number[][] | null = K.kamm; if (!k || t > FREI) return null; return `M-200,-200 H1300 V${k[k.length - 1][1]} ` + [...k].reverse().map((p) => `L${p[0]},${p[1]}`).join(" ") + ` L-200,${k[0][1]} Z`; };
export const kopf = (t: number, s: ActorState): React.ReactNode => <Kappe t={t} treff={TREFF} ab={SCHUETTEL} />;
export const props = (t: number, s: ActorState): Partial<ActorState> => {
  if (t >= ST.tal.t0 && t < ST.tal.t1) return { rProp: <Schirm dreh={-33 - s.rh + 3 * Math.sin(t * 2.1)} um={weich((t - ST.tal.t1 + 0.16) / 0.14)} /> };
  if (t >= ST.windsack.t0 && t < ST.windsack.t1) return { rProp: <Schirm dreh={40 - s.rh + 9 * Math.sin(t * 9.7) + 5 * Math.sin(t * 17)} um={1} /> };
  return {};
};
