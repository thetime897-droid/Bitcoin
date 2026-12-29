// Regiebuch „Tanken“ (9 Szenen): redet mit dem Zuschauer, reißt das Kalenderblatt selbst ab, erschrickt bei jedem Preissprung
import data from "../generated/tanken.json";
import { Key, Program, SIGN, Spec, ik, pose } from "./acting";
import { ActorState, HIP_Y, clamp } from "./PandaActor";

const D: any = data;
export const E: Record<string, number> = D.E;
export const ST: Record<string, { t0: number; t1: number }> = Object.fromEntries(D.st.map((s: any) => [s.room, s]));
const keys: Key[] = [], osc: Program["osc"] = [], hops: Program["hops"] = [];
const roh = (t: number, s: Spec) => keys.push({ t: Math.max(0, t), p: pose(s) });
let alt: Spec = { f: "neutral", x: 0 };
const g = (t: number, s: Spec) => { roh(t - 0.16, { ...alt, gx: s.gx ?? 0, gy: s.gy ?? 0, lean: -(s.lean ?? 0) * 0.45, tilt: (s.tilt ?? 0) * 0.5, x: ((s.x as number) ?? 0) - 5 }); roh(t, s); alt = s; };
const neu = (t: number, s: Spec) => { roh(t, s); alt = s; };
const wob = (a: number, b: number, ch: any, amp: number, hz: number, ph = 0) => osc.push({ a, b, ch, amp, hz, ph });
const H: ["huefte", "faust"] = ["huefte", "faust"], G = E.griffzeit;

// 1 Nacht: läuft von links ins Licht, zeigt drei Finger, tippt aufs Handgelenk
neu(0, { r: ["haeng", "locker"], l: ["haeng", "locker"], f: "neutral", gx: 0.4, x: -760 });
neu(2.02, { r: ["zaehl", "drei"], l: H, f: "froh", lean: 3, tilt: 3, gx: 0, x: 0 }); wob(2.2, 2.75, "ra2", 6, 3);
g(E.spaet - 0.08, { r: ["kopf", "offen"], l: H, f: "sorge", lean: -4, tilt: 4, gx: 0, x: 0 });
// 3 Kalender: schaut hoch, springt, reißt ab, zeigt auf den 30.
neu(ST.kalender.t0, { r: ["zeig", "eins", -26], l: H, f: "denk", lean: 2, turn: 3, gx: 0.8, gy: -1, nod: -2, x: 0 });
g(G - 0.42, { r: ["oben", "offen"], l: ["runter", "offen"], f: "begeistert", lean: 3, turn: 3, gx: 0.8, gy: -1, nod: -3, y: 26, x: 0 }); hops.push({ t: G - 0.2, h: 150, d: 0.44 });
g(G + 0.42, { r: ["zeig", "eins", -30], l: H, f: "froh", lean: 3, turn: 4, gx: 0.9, gy: -0.9, x: 0 });
g(E.mittwoch - 0.05, { r: ["stopp", "eins"], l: H, f: "ernst", lean: 4, tilt: 3, gx: 0, x: 0 }); wob(E.mittwoch, E.mittwoch + 0.4, "ra2", 9, 3);
// 5 Preismast
neu(ST.mast.t0, { r: ["zaehl", "zwei"], l: H, f: "neutral", lean: 2, tilt: 3, gx: 0, x: 0 });
g(E.regel, { r: ["zeig", "eins", -30], l: H, f: "neutral", lean: 2, turn: 4, gx: 0.9, gy: -1, nod: -2, x: 0 });
g(E.weg - 0.02, { r: ["stopp", "eins"], l: H, f: "skeptisch", tilt: 5, gx: 0, x: 0 }); wob(E.weg, E.weg + 0.7, "ra2", 10, 2.8);
g(E.jederzeit - 0.05, { r: ["zeig", "offen", -44], l: ["wange", "offen"], f: "staun", lean: -4, turn: 4, gx: 0.9, gy: -1, nod: -3, x: -10 });
g(E.nicht7, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", lean: -4, turn: 3, gx: 0.8, gy: -1, nod: -4, x: 26 });
g(E.tag - 0.12, { r: ["schulter", "offen", -14], l: H, f: "sorge", tilt: 5, gx: 0, x: 14 });

g(E.drittens - 0.1, { r: ["zaehl", "drei"], l: H, f: "neutral", lean: 3, tilt: 3, gx: 0, x: 0 });
g(E.uebersehen, { r: ["mund", "offen"], l: H, f: "schelm", lean: 5, tilt: 5, gx: 0, x: 0 });
// 7 Tanklager: zeigt auf die Grenze, Hand geht mit ihr hoch und runter, zuckt mit den Schultern
const L = [5.35, 4.95, 5.7, 5.25, 5.95], TL = [E.obergrenze - 0.1, E.werktagen - 0.05, E.neu, E.berechnet + 0.15, E.richtet + 0.05];
neu(ST.tanklager.t0, { r: ["stopp", "eins"], l: H, f: "ernst", lean: 3, tilt: 3, gx: 0, x: 0 }); wob(E.kein, E.fester + 0.5, "ra2", 10, 2.8);
TL.forEach((a, i) => g(a + 0.04, { r: ["zeig", "flach", -26 - (L[i] - 5.3) * 26], l: H, f: i % 2 ? "denk" : "staun", lean: 2 - (L[i] - 5.3) * 5, turn: 4, gx: 0.9, gy: -0.7 - (L[i] - 5.3) * 0.4, nod: L[i] > 5.4 ? -2 : -1, x: 0 }));
g(E.einkauf + 0.1, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "neutral", tilt: 5, y: -8, gx: 0, x: 0 });
// 8 Autobahn: schaut hoch zum Mast, erschrickt beim Sprung, dreht sich ernst zum Zuschauer
neu(ST.autobahn.t0, { r: ["zeig", "eins", -28], l: H, f: "neutral", lean: 2, turn: 4, gx: 0.9, gy: -0.9, nod: -2, x: 0 });
g(E.hoeher - 0.04, { r: ["kopf", "offen"], l: H, f: "staun", lean: -4, turn: 3, gx: 0.9, gy: -0.9, nod: -3, x: 0 });
g(E.tankst14 + 0.35, { r: ["stopp", "eins"], l: H, f: "ernst", lean: 4, tilt: 3, gx: 0, x: 0 }); wob(E.tankst14 + 0.5, E.halten + 0.2, "ra2", 9, 2.8);
// 9 Bon: kommt hinter der Theke hervor, staunt über die Summe, zwinkert dir zu
neu(ST.bon.t0, { r: ["haeng", "locker"], l: ["haeng", "locker"], f: "neutral", gx: -0.9, gy: 0.4, x: 520 });
neu(E.euro14 - 0.04, { r: ["wange", "offen"], l: H, f: "staun", lean: -3, turn: -4, gx: -0.9, gy: 0.4, x: 95 });
g(E.bussgeld + 0.02, { r: ["zeig", "eins", -40], l: H, f: "froh", lean: 3, tilt: 5, turn: 0, gx: 0, x: 50 });

export const PROGRAM: Program = {
  run: [{ a: 1.02, b: 1.95 }], walks: [{ a: 0.98, b: 2.0, from: -760, to: 0, c: 330 }, { a: E.hundert + 0.35, b: E.euro14 + 0.06, from: 460, to: 95, c: 300 }], zwinker: [E.bussgeld + 0.1],
  kontakt: [[2.0, E.donnerstag - 0.1], [E.spaet - 0.1, ST.nacht.t1], [E.mittwoch - 0.1, ST.kalender.t1], [ST.mast.t0, E.regel - 0.15], [E.weg, E.jederzeit - 0.2], [E.tag - 0.1, ST.mast.t1], [ST.tanklager.t0, E.obergrenze - 0.3], [E.einkauf, ST.tanklager.t1], [E.tankst14 + 0.2, ST.autobahn.t1], [E.bussgeld - 0.05, 99]],
  keys, hops, osc, alive: true, lead: true, beats: [E.spaet, E.mittwoch, E.regel, E.weg, E.jederzeit, E.erhoehen, E.nicht7, E.einmal, E.drittens, E.viele, E.fester, ...TL, E.gross, E.hoeher, E.halten, E.hundert, E.bussgeld], resets: [ST.kalender.t0, ST.mast.t0, ST.tanklager.t0, ST.autobahn.t0, ST.bon.t0] };
export const SHOW: [number, number][] = [[1.0, ST.nacht.t1], [ST.kalender.t0, ST.kalender.t1], [ST.mast.t0, ST.mast.t1], [ST.tanklager.t0, 99]];
export const base = () => ({ dx: 0, z: 0 });
// Hand am Kalenderblatt: der Griffpunkt kommt je Bild aus derselben Formel wie das Papier (tank_blatt.py)
const weich = (u: number) => { const q = clamp(u); return q * q * (3 - 2 * q); };
export const props = (t: number, s: ActorState): Partial<ActorState> => {
  const w = weich((t - G + 0.2) / 0.17) * (1 - weich((t - G - 0.27) / 0.2)); if (w <= 0) return {};
  const f = Math.min(D.frames - 1, Math.round(t * D.fps)), P = D.panda[f], Z = D.anker.griff[f]; if (!P || !Z) return {};
  const a = (-(s.lean + s.sway) * Math.PI) / 180, x = (Z[0] - P[0]) / P[2] - s.x - s.wx, y = (Z[1] - P[1]) / P[2] - (s.y - s.air - s.toe * 16) - HIP_Y, h = [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a) + HIP_Y];
  const r = Math.atan2(h[1] + 410, h[0] - 115), q = ik(h[0] - 62 * Math.cos(r), h[1] - 62 * Math.sin(r)), m = (p: number, z: number) => p + (z - p) * w, zu = w > 0.8 && t < G + 0.29, S = SIGN[zu ? "greif" : "offen"];
  return { ra1: m(s.ra1, q.a1), ra2: m(s.ra2, q.a2), rk: m(s.rk, q.k), rh: m(s.rh, (r * 180) / Math.PI - q.a2), rOver: true, rT: S[0], rI: S[1], rM: S[2], rR: S[3], rP: S[4], rA: S[5], rS: S[6] };
};
