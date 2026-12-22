// Regiebuch „Kipp-Turm“: Panda kommt nur, wenn er etwas tut – stemmt sich gegen den Turm, taucht hinter dem Tisch auf, schreitet in die Bank,
// stempelt, schleicht sich an, rennt zum Knopf, hängt am Inflations-Ballon, zieht den letzten Stein und flieht.
import React from "react";
import data from "../generated/kipp.json";
import { Key, Program, Spec, Walk, pose } from "./acting";
import { ActorState, clamp } from "./PandaActor";
import { spring } from "./PandaPuppet";

const D: any = data, INK = "#080808";
export const E: Record<string, number> = D.E;
export const ST: Record<string, { t0: number; t1: number }> = Object.fromEntries(D.st.map((s: any) => [s.room, s]));
const keys: Key[] = [], walks: Walk[] = [], osc: Program["osc"] = [], hops: Program["hops"] = [];
const k = (t: number, s: Spec) => keys.push({ t: Math.max(0, t), p: pose(s) });
const wob = (a: number, b: number, ch: any, amp: number, hz: number, ph = 0) => osc.push({ a, b, ch, amp, hz, ph });

// ---- 1 Turm-Platz: stemmt sich gegen den schwankenden Turm, winkt ab („keine Bank“), erschrickt, tritt zurück und zeigt ihn
const WALL: [string, string, number] = ["breit", "flach", -74];
k(0, { r: WALL, l: ["huefte", "faust"], f: "sorge", lean: 7, turn: 3, gx: 0.8, gy: -0.7, y: 22, wx: 22, x: 20 });
k(1.0, { r: WALL, l: ["huefte", "faust"], f: "skeptisch", lean: 4, turn: -1, gx: 0, gy: 0, y: 12, wx: 10, x: 20 });
k(E.kippen - 0.4, { r: WALL, l: ["schulter", "offen"], f: "panik", lean: 11, turn: 4, gx: 0.8, gy: -0.9, nod: -1, y: 44, wx: 34, x: 34 }); wob(E.kippen - 0.3, E.kippen + 1.0, "lean", 3.4, 2.6); wob(E.kippen - 0.3, E.kippen + 1.0, "ra2", 5, 5.2);
k(E.bank - 0.5, { r: WALL, l: ["zaehl", "eins"], f: "ernst", lean: 5, turn: -2, gx: -0.1, y: 14, wx: 14, x: 26 }); wob(E.bank - 0.35, E.bank + 0.35, "lh", 23, 3.1); wob(E.bank - 0.35, E.bank + 0.3, "turn", 3.6, 2.5);
k(E.ki - 0.12, { r: WALL, l: ["wange", "offen"], f: "staun", lean: 2, turn: -4, gx: -0.7, gy: -0.7, nod: -1, x: 20 });
k(E.turm - 0.6, { r: ["huefte", "faust"], l: ["huefte", "faust"], f: "froh", turn: 1, gx: 0.2, x: -36 });
k(E.turm - 0.12, { r: ["praesHoch", "flach"], l: ["huefte", "faust"], f: "froh", turn: 4, gx: 0.8, gy: -0.9, nod: -1, lean: -3, wx: -16, x: -36 });
k(E.wirtschaft - 0.1, { r: ["oben", "offen"], l: ["schulter", "flach", -14], f: "stolz", turn: 1, gx: 0, tilt: 5, x: -36 });

// ---- 2 Büro: erst nur das Büro; bei „Einstiegsjobs“ schießt er hinter dem Tisch hoch, sieht links/rechts die Roboter
k(ST.buero.t0, { r: ["haeng", "locker"], l: ["haeng", "locker"], f: "staun", x: 0 });
k(E.jobs + 0.05, { r: ["schulter", "offen", -10], l: ["schulter", "offen", -10], f: "staun", turn: 5, gx: 1, gy: -0.3, x: 0 });
k(E.jobs + 0.5, { r: ["schulter", "offen", -10], l: ["schulter", "offen", -10], f: "panik", turn: -5, gx: -1, gy: -0.3, x: 0 });
k(E.vernichten - 0.12, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", nod: 1, y: 26, gx: 0, x: 0 }); wob(E.vernichten, E.vernichten + 0.5, "turn", 3, 3.4);

// ---- 4 Bankhalle: schreitet herein, rückt die Krawatte zurecht, ist stolz – dann schlagen hinter ihm drei riesige A ein
const h0 = E.mensch - 0.8;
k(ST.halle.t0, { f: "stolz", x: 0 }); walks.push({ a: h0, b: E.mensch + 0.55, from: -1000, to: 0, c: 380 });
k(E.mensch + 0.5, { r: ["brust", "greif"], l: ["huefte", "faust"], f: "stolz", nod: -1, tilt: -4, x: 0 }); wob(E.mensch + 0.75, E.schuldner + 0.2, "rh", 9, 2.2);
k(E.schuldner + 0.05, { r: ["like", "daumen"], l: ["huefte", "faust"], f: "stolz", lean: -3, tilt: 5, wx: -16, x: 0 });
k(E.gut - 0.15, { r: ["zaehl", "pinz"], l: ["huefte", "faust"], f: "schelm", tilt: -5, wx: 14, x: 0 }); wob(E.gut - 0.05, E.gut + 0.6, "rA", 26, 5); wob(E.gut - 0.05, E.gut + 0.6, "rI", 0.16, 5);
k(E.gut + 0.75, { r: ["breit", "offen"], l: ["breit", "offen"], f: "froh", y: 2, x: 0 });
k(E.aaa - 0.9, { r: ["praes", "flach", -26], l: ["praes", "flach", -26], f: "schelm", tilt: 4, gy: 0.2, x: 0 });
k(E.aaa + 0.22, { r: ["schulter", "offen"], l: ["schulter", "offen"], f: "staun", turn: -4, gx: -0.6, gy: -1, nod: -2, hy: 8, x: 0 }); hops.push({ t: E.aaa + 0.27, h: 26, d: 0.26 });

// ---- 6 Fabrik: stempelt Pakete, macht Gänsefüßchen bei „angeblich“
k(ST.paket.t0, { r: ["ganzOben", "greif"], l: ["huefte", "faust"], f: "ernst", gx: 0.6, gy: 0.9, nod: 1, turn: 2, x: 0 });
k(E.gebuendelt - 0.2, { r: ["praesHoch", "greif"], l: ["huefte", "faust"], f: "ernst", gx: 0.7, gy: 1, nod: 2, y: 22, lean: 3, turn: 2, x: 0 });
k(E.gebuendelt + 0.32, { r: ["ganzOben", "greif"], l: ["huefte", "faust"], f: "froh", gx: 0.4, x: 0 });
k(E.fonds - 0.1, { r: ["schulter", "greif"], l: ["huefte", "faust"], f: "skeptisch", turn: 4, gx: 1, gy: -0.8, tilt: 6, x: 0 });
k(E.angeblich - 0.12, { r: ["oben", "zwei"], l: ["oben", "zwei"], f: "skeptisch", gx: 0, tilt: -6, x: 0 }); for (const c of ["rI", "rM", "lI", "lM"] as const) wob(E.angeblich, E.angeblich + 0.42, c, 0.34, 4.6);
k(E.sicher - 0.46, { r: ["ganzOben", "greif"], l: ["huefte", "faust"], f: "ernst", gx: 0.6, gy: 0.8, toe: 0.7, x: 0 });
k(E.sicher - 0.18, { r: ["praesHoch", "greif"], l: ["huefte", "faust"], f: "ernst", gx: 0.7, gy: 1, nod: 2, y: 34, lean: 4, x: 0 });

// ---- 7 Turm nah: schleicht an, packt den Stein, zieht ihn rückwärts heraus, erstarrt
k(ST.garten.t0, { r: ["praes", "greif"], l: ["praes", "greif"], f: "schelm", x: 45, gx: 0.8 }); walks.push({ a: ST.garten.t0 + 0.36, b: E.zieht + 0.08, from: -760, to: 45, c: 250, sneak: true });
k(E.zieht + 0.02, { r: ["breit", "greif"], l: ["huefte", "faust"], f: "ernst", lean: 6, turn: 3, gx: 1, gy: 0.2, y: 26, wx: 26, x: 45 });
k(E.stein - 0.1, { r: ["breit", "greif"], l: ["schulter", "faust"], f: "wut", lean: -10, turn: 2, gx: 0.8, y: 34, x: -240 }); walks.push({ a: E.stein - 0.08, b: E.stein + 0.72, from: 45, to: -240, c: 230, free: true });
k(E.stein + 0.72, { r: ["breit", "greif"], l: ["wange", "offen"], f: "panik", lean: -4, turn: 3, gx: 0.7, gy: -1, nod: -2, x: -240 }); hops.push({ t: E.stein + 0.75, h: 14, d: 0.2 });

// ---- 8 Notenbank: Ort baut sich allein auf; er rennt herein, haut auf den Knopf, freut sich über den Geldregen
k(ST.notenbank.t0, { f: "begeistert", x: 85 }); walks.push({ a: E.drucken - 1.25, b: E.drucken - 0.42, from: -1120, to: 85, c: 470 });
k(E.drucken - 0.5, { r: ["ganzOben", "faust"], l: ["schulter", "faust"], f: "schelm", toe: 1, gx: 0.8, gy: 0.4, lean: -3, x: 85 });
k(E.drucken - 0.17, { r: ["praes", "faust", 20], l: ["schulter", "locker"], f: "schelm", y: 40, lean: 7, gx: 0.8, gy: 1, nod: 2, x: 85 });
k(E.drucken + 0.42, { r: ["ganzOben", "offen"], l: ["ganzOben", "offen"], f: "begeistert", toe: 0.8, gy: -1, nod: -2, x: 40 }); hops.push({ t: E.drucken + 0.55, h: 30, d: 0.36 }, { t: E.drucken + 1.0, h: 20, d: 0.3 });
k(E.qe + 0.1, { r: ["praesHoch", "flach"], l: ["huefte", "faust"], f: "schelm", tilt: 6, gx: 0.4, gy: -0.8, x: 40 });

// ---- 10 Markt: kommt mit Ballon, wird hochgezogen, Schuldenkugel reißt ihn herunter, zählt Münzen, springt der fünften nach
const m0 = ST.markt.t0;
k(m0, { r: ["haeng", "locker"], l: ["hoch", "faust"], f: "froh", x: 0 }); walks.push({ a: m0 + 0.26, b: E.inflation - 0.08, from: 1050, to: 0, c: 420, free: true });
k(E.inflation - 0.05, { r: ["huefte", "faust"], l: ["ganzOben", "faust"], f: "staun", gx: -0.8, gy: -1, nod: -2, turn: -4, x: 0 });
k(E.inflation + 0.35, { r: ["breit", "offen"], l: ["ganzOben", "faust"], f: "panik", gx: 0, gy: 1, nod: 2, x: 0 }); wob(E.inflation + 0.35, E.schulden, "ra1", 16, 3.2);
k(E.schulden + 0.1, { r: ["runter", "offen"], l: ["ganzOben", "faust"], f: "sorge", gx: 0.6, gy: 1, nod: 2, y: 46, lean: 4, x: 0 });
k(E.schulden + 0.6, { r: ["huefte", "faust"], l: ["haeng", "locker"], f: "muede", gx: 0.4, gy: 0.7, tilt: 6, y: 16, x: 0 });
k(E.zinsen - 0.95, { r: ["schulter", "offen"], l: ["schulter", "offen"], f: "staun", gy: -1, nod: -2, x: 0 });
k(E.zinsen + 0.1, { r: ["reib", "flach"], l: ["reib", "flach"], f: "sorge", gy: -0.8, tilt: -4, x: 0 });
k(E.fuenfte - 0.45, { r: ["zaehl", "offen"], l: ["huefte", "faust"], f: "ernst", gx: 0.5, gy: -0.7, x: 0 }); wob(E.fuenfte - 0.35, E.fuenfte + 0.05, "rh", 10, 3.4);
k(E.fuenfte + 0.12, { r: ["ganzOben", "offen"], l: ["ganzOben", "offen"], f: "panik", gx: 0.7, gy: -1, nod: -2, toe: 1.2, x: 30 }); hops.push({ t: E.fuenfte + 0.3, h: 62, d: 0.44 });
k(E.fuenfte + 0.92, { r: ["schulter", "flach", -14], l: ["schulter", "flach", -14], f: "sorge", hy: 10, tilt: 6, x: 0 });

// Regel: Der Panda kommt erst, wenn die Kamera am neuen Ort angekommen ist (nie mit dem Schwenk durchs Bild).
// ---- 11 Turm kippt: Last kracht oben drauf, er duckt sich, entdeckt die Lücken, zieht den EINEN Stein – Flucht – Band zurück
const z0 = ST.kipp.t0;
k(z0, { r: ["salut", "flach"], l: ["huefte", "faust"], f: "staun", turn: 3, gx: 0.6, gy: -1, nod: -2, x: 0 }); walks.push({ a: z0 + 0.42, b: z0 + 0.98, from: -640, to: 0, c: 380 });
k(E.schwerer - 0.72, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", y: 58, hy: 10, gx: 0.6, gy: -0.9, x: -10 }); hops.push({ t: E.schwerer - 0.66, h: 16, d: 0.2 });
k(E.schwerer + 0.17, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", y: 82, hy: 14, gx: 0.6, gy: -0.6, x: -20 }); hops.push({ t: E.schwerer + 0.2, h: 18, d: 0.2 });
k(E.unten - 0.05, { r: ["runter", "eins", -50], l: ["huefte", "faust"], f: "skeptisch", y: 40, lean: 6, turn: 3, gx: 0.9, gy: 0.9, nod: 2, x: 0 });
k(E.fehlen + 0.55, { r: ["kinn", "pinz"], l: ["huefte", "faust"], f: "schelm", tilt: 6, gx: 0.8, gy: 0, x: 0 });
walks.push({ a: E.zug - 0.72, b: E.zug - 0.12, from: 0, to: 105, c: 210, sneak: true });
k(E.zug - 0.16, { r: ["breit", "greif"], l: ["huefte", "faust"], f: "schelm", lean: 5, gx: 0.9, gy: 0.2, y: 22, x: 105 });
k(E.zug, { r: ["breit", "greif"], l: ["schulter", "faust"], f: "ernst", lean: -9, gx: 0.9, y: 30, x: -190 }); walks.push({ a: E.zug, b: E.zug + 0.34, from: 105, to: -190, c: 300, free: true });
k(E.zug + 0.36, { r: ["breit", "greif"], l: ["huefte", "faust"], f: "stolz", gx: 0, x: -190 });
k(E.zug + 0.56, { r: ["schulter", "offen"], l: ["schulter", "offen"], f: "panik", gx: 0.5, gy: -1, nod: -2, x: -190 });
walks.push({ a: E.zug + 0.72, b: E.stopp - 0.02, from: -190, to: -900, c: 420 });
k(E.stopp, { r: ["kopf", "flach"], l: ["huefte", "faust"], f: "froh", x: -10 }); walks.push({ a: E.szenario - 0.12, b: E.szenario + 0.62, from: -760, to: -10, c: 360 });
k(E.szenario + 0.6, { r: ["zaehl", "eins"], l: ["huefte", "faust"], f: "ernst", ang: 6, gx: 0, x: -10 }); wob(E.szenario + 0.68, E.szenario + 1.25, "rh", 22, 3.1); wob(E.szenario + 0.68, E.szenario + 1.2, "turn", 3.6, 2.5);
k(E.szenario + 1.2, { r: ["like", "daumen"], l: ["huefte", "faust"], f: "froh", tilt: -4, x: -10 });

// ---- 12 Büro: alle arbeiten weiter – taucht gemütlich auf, zeigt nach hinten, Daumen hoch zum Schluss
k(ST.buero2.t0, { r: ["huefte", "faust"], l: ["hinten", "daumen", -64], f: "froh", turn: -4, gx: -0.6, tilt: -5, x: 0 });
k(E.oekonomen - 0.1, { r: ["kinn", "pinz"], l: ["huefte", "faust"], f: "denk", tilt: 5, x: 0 });
k(E.kaum - 0.1, { r: ["praes", "flach", -26], l: ["praes", "flach", -26], f: "froh", tilt: -4, gy: -0.4, x: 0 }); wob(E.kaum, E.kaum + 0.8, "rh", 7, 2.2);
k(E.kaum + 0.95, { r: ["like", "daumen"], l: ["like", "daumen"], f: "stolz", lean: -2, nod: -1, x: 0 });

// senkrechte Wege: hinter dem Tisch hoch-/abtauchen, Ballon-Fahrt
const pop = (t: number, a: number) => -760 * (1 - clamp(spring(t - a, 2.1, 0.62), 0, 1.12));
const lift: Program["lift"] = (t) => {
  if (t >= ST.buero.t0 && t < ST.buero.t1) return { up: pop(t, E.jobs - 0.08), dangle: 0, sway: 0 };
  if (t >= ST.paket.t0 && t < ST.paket.t1) return { up: pop(t, ST.paket.t0 + 0.34), dangle: 0, sway: 0 };
  if (t >= ST.buero2.t0) return { up: pop(t, ST.buero2.t0 + 0.42), dangle: 0, sway: 0 };
  if (t > E.inflation && t < E.schulden + 0.6) { const u = t < E.schulden + 0.08 ? 190 * (1 - Math.exp(-Math.max(0, t - E.inflation - 0.12) * 2.6)) : 0, last = 190 * (1 - Math.exp(-(E.schulden + 0.08 - E.inflation - 0.12) * 2.6)), q = clamp((t - E.schulden - 0.08) / 0.16); const up = t < E.schulden + 0.08 ? u : last * (1 - q * q); return { up, dangle: clamp(up / 60), sway: clamp(up / 60) * 4 * Math.sin(t * 5.5) }; }
  return { up: 0, dangle: 0, sway: 0 };
};
export const SHOW: [number, number][] = [[0, ST.turm.t1], [E.jobs - 0.1, ST.buero.t1], [h0, ST.halle.t1], [ST.paket.t0 + 0.32, ST.paket.t1], [ST.garten.t0 + 0.5, ST.garten.t1], [E.drucken - 1.25, ST.notenbank.t1], [m0 + 0.42, ST.markt.t1], [z0 + 0.4, E.stopp], [E.szenario - 0.12, ST.kipp.t1], [ST.buero2.t0 + 0.4, 99]];
export const PROGRAM: Program = { keys, hops, osc, walks, lift, alive: true, resets: SHOW.slice(1).map((s) => s[0]), beats: [E.wirtschaft, E.gut + 0.15, E.sicher + 0.3, E.qe + 0.5, E.kaum + 0.2], looks: [E.zinsen - 0.7, E.szenario - 0.06] };

// ------------------------------------------------------------------------------------------------ Requisiten in der Hand (aufrecht gehalten)
export const props = (t: number, s: ActorState): Partial<ActorState> => {
  if (t >= ST.paket.t0 && t < ST.paket.t1 && !(t > E.angeblich - 0.1 && t < E.sicher - 0.42)) {
    const inv = -(s.ra2 + s.rh + 90);
    return { rProp: <g transform={`translate(4,-58) rotate(${inv})`}><path d="M-13,-8 h26 l6,64 h-38 Z" fill="#C98B52" stroke={INK} strokeWidth={7} strokeLinejoin="round" /><rect x={-60} y={52} width={120} height={32} rx={7} fill="#DB2B45" stroke={INK} strokeWidth={7} /></g> };
  }
  return {};
};

const O = (c: string, w = 15) => ({ fill: c, stroke: INK, strokeWidth: w, strokeLinejoin: "round" as const, paintOrder: "stroke" });
const drops = (t: number, a: number, b: number) => t > a && t < b && [[-250, -640, 0], [246, -680, 0.4], [-262, -560, 0.6]].map(([x, y, d]) => { const u = ((t - a) * 1.5 + d) % 1; return <path key={d} transform={`translate(${x + (x > 0 ? 1 : -1) * u * 34},${y - Math.sin(u * 3) * 30 + u * u * 70}) scale(${0.9 * Math.min(1, u * 5) * (1 - u * u * u)})`} d="M0,-28 C15,-6 20,4 20,13 A20,20 0 0 1 -20,13 C-20,4 -15,-6 0,-28 Z" fill="#7CCBF5" stroke={INK} strokeWidth={6} strokeLinejoin="round" />; });
const Mark: React.FC<{ t: number; a: number; b: number; x: number; y: number; r?: number; children: string; c?: string }> = ({ t, a, b, x, y, r = 0, children, c = "#DB2B45" }) => { if (t < a || t > b) return null; const q = Math.min(1.1, spring(t - a, 3, 0.55)) * clamp((b - t) / 0.12); return <g transform={`translate(${x},${y + 4 * Math.sin(t * 6)}) rotate(${r + 4 * Math.sin(t * 5)}) scale(${q})`}><text textAnchor="middle" fontFamily="Bangers" fontSize={150} y={52} {...O(c, 18)}>{children}</text></g>; };
export const Signs: React.FC<{ t: number }> = ({ t }) => (<g>
  {drops(t, E.kippen - 0.35, E.kippen + 1.1)}{drops(t, E.jobs + 0.35, ST.buero.t1)}{drops(t, E.stein + 0.78, ST.garten.t1)}{drops(t, E.schwerer - 0.6, E.schwerer + 0.55)}
  <Mark t={t} a={E.ki - 0.08} b={E.ki + 0.7} x={-300} y={-640} r={-10}>!</Mark><Mark t={t} a={E.zug + 0.56} b={E.zug + 0.9} x={-250} y={-760} r={-8}>!</Mark>
  <Mark t={t} a={E.fonds - 0.05} b={E.angeblich - 0.2} x={-300} y={-640} r={-12} c="#F2A516">?</Mark>
  {t > ST.kipp.t0 && t > E.zug + 0.75 && t < E.stopp && Array.from({ length: 4 }).map((_, i) => { const u = ((t * 3.2 + i * 0.25) % 1); return <ellipse key={i} cx={130 + u * 150} cy={-18 - u * 34} rx={18 + 26 * u} ry={13 + 18 * u} fill="#fff" stroke={INK} strokeWidth={5} opacity={1 - u} />; })}
</g>);

// Ballon „INFLATION“ an der linken Hand + Schuldenkugel am rechten Fuß (im Panda-Maß, hinter der Figur)
export const Balloon: React.FC<{ t: number; s: ActorState }> = ({ t, s }) => {
  const a = ST.markt.t0, los = E.schulden + 0.62;
  if (t < a || t > los + 1.4) return null;
  const R = Math.PI / 180, k = s.lk ?? 1, hx = s.x + s.wx - (115 + 92 * k * Math.cos(s.la1 * R) + 78 * k * Math.cos(s.la2 * R)), hy = s.y - s.air - 410 + 92 * k * Math.sin(s.la1 * R) + 78 * k * Math.sin(s.la2 * R) - 40;
  const g = clamp((t - E.inflation + 0.1) / 0.75), r = 74 + 132 * (g * g * (3 - 2 * g)) + 3 * Math.sin(t * 9), f = Math.max(0, t - los), up = 1500 * f * f + 260 * f;
  const X = (t > los ? -300 : hx) - 20 + 22 * Math.sin(t * 2.1) - f * 60, Y = (t > los ? -640 : hy) - 120 - r - up, bx = t > los ? X - 14 : hx, by = t > los ? Y + r + 150 : hy;
  return (<g><path d={`M${bx},${by} Q${(bx + X) / 2 + 26 * Math.sin(t * 3)},${(by + Y + r) / 2} ${X},${Y + r + 12}`} fill="none" stroke={INK} strokeWidth={6} />
    <g transform={`translate(${X},${Y}) rotate(${5 * Math.sin(t * 2.1)})`}><path d={`M0,${r * 1.02} l-15,24 h30 Z`} fill="#C42338" stroke={INK} strokeWidth={7} strokeLinejoin="round" /><ellipse rx={r * 0.94} ry={r * 1.06} fill="#EF4257" stroke={INK} strokeWidth={9} /><ellipse cx={-r * 0.42} cy={-r * 0.5} rx={r * 0.15} ry={r * 0.24} fill="#fff" opacity={0.75} transform={`rotate(28,${-r * 0.42},${-r * 0.5})`} />
      <text textAnchor="middle" y={r * 0.13} fontSize={r * 0.38} fontFamily="Anton" fill="#fff" opacity={clamp((t - E.inflation) / 0.15)}>INFLATION</text></g></g>);
};
export const Ball: React.FC<{ t: number; s: ActorState }> = ({ t, s }) => {
  const a = E.schulden - 0.16; if (t < a || t > E.zinsen - 0.95 + 0.4) return null;
  const u = clamp((t - a) / 0.3), o = clamp((t - E.zinsen + 0.95) / 0.35), y = -118 - 1500 * (1 - u * u) - 14 * Math.max(0, Math.sin((t - a - 0.3) * 14)) * Math.exp(-(t - a - 0.3) * 6), x = 330 + 760 * o * o;
  return (<g transform={`translate(${x},${y}) rotate(${o * 150})`}>{o < 0.02 && u >= 1 && <path d={`M-108,60 Q-170,112 ${s.frx - x + 20},78`} fill="none" stroke={INK} strokeWidth={17} strokeDasharray="20 9" />}<circle r={122} fill="#3A4256" stroke={INK} strokeWidth={9} /><path d="M-78,-58 A98,98 0 0 1 -14,-98" stroke="#fff" strokeWidth={11} strokeLinecap="round" fill="none" opacity={0.6} /><text textAnchor="middle" y={18} fontSize={50} fontFamily="Anton" fill="#fff" letterSpacing={1}>SCHULDEN</text></g>);
};
// Paket auf dem Stempel-Tisch (Maß: Panda-Einheiten, 0 = Tischkante)
export const Parcel: React.FC<{ t: number }> = ({ t }) => {
  if (t < ST.paket.t0 || t >= ST.paket.t1) return null;
  const hit = [E.gebuendelt, E.sicher].reduce((q, e) => q + (t > e ? Math.exp(-(t - e) * 12) * Math.sin((t - e) * 40) : 0), 0), st = t > E.sicher + 0.02;
  return (<g transform={`translate(262,6) scale(${1 + 0.06 * hit},${1 - 0.12 * hit})`}><rect x={-128} y={-138} width={256} height={138} rx={8} fill="#E3B87C" stroke={INK} strokeWidth={8} /><rect x={-20} y={-138} width={40} height={138} fill="#DB2B45" stroke={INK} strokeWidth={6} />
    {!st && <text textAnchor="middle" y={-52} fontSize={50} fontFamily="Anton" fill="#fff" stroke={INK} strokeWidth={9} paintOrder="stroke">KREDITE</text>}
    {st && <g transform={`translate(0,-68) rotate(-7) scale(${1 + 0.5 * Math.exp(-(t - E.sicher) * 16)})`}><rect x={-112} y={-40} width={224} height={80} rx={8} fill="#fff" stroke="#DB2B45" strokeWidth={8} /><text textAnchor="middle" y={21} fontSize={58} fontFamily="Anton" fill="#DB2B45" letterSpacing={2}>„SICHER“</text></g>}</g>);
};
