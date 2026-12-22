// Regiebuch des Quanten-Shorts: jede Handlung hängt an einem gesprochenen Wort („Satz:Wortanfang“), dazu Requisiten und Comic-Zeichen.
import React from "react";
import data from "../generated/quant.json";
import { Key, Program, Spec, pose } from "./acting";
import { clamp } from "./PandaActor";
import { spring } from "./PandaPuppet";

const D: any = data, INK = "#080808";
export const W = (ref: string): number => {
  const [n, k] = ref.split(":"), q = D.words.find((w: any) => w[0] === +n && w[1].toLowerCase().startsWith(k.toLowerCase()));
  if (!q) throw new Error(`Wort fehlt: ${ref}`);
  return q[2];
};
const keys: Key[] = [];
const k = (ref: string | number, lead: number, s: Spec) => { keys.push({ t: Math.max(0, (typeof ref === "number" ? ref : W(ref)) - lead), p: pose(s) }); };
const osc: Program["osc"] = [], hops: Program["hops"] = [];
const wob = (a: number, b: number, ch: any, amp: number, hz: number, ph = 0) => osc.push({ a, b, ch, amp, hz, ph });

// 0 „Steckt hier das nächste große Börsenthema?“ – grübelt, geht einen Schritt, sieht zur Frage hoch
k(0, 0, { r: ["kinn", "pinz"], f: "skeptisch", gx: 0.5, gy: -0.8, tilt: 6, wx: 16, x: 0 });
k("0:nächste", 0.12, { r: ["kinn", "pinz"], f: "denk", tilt: -5, turn: 3, wx: -14, x: -34 }); wob(0.5, 2.0, "rI", 0.22, 2.2);
k("0:Börsen", 0.1, { r: ["schulter", "flach", -14], l: ["schulter", "flach", -14], f: "skeptisch", gy: -0.5, hy: 8, tilt: 5, x: -34 });
// 1 Geistesblitz „Quantencomputer!“
k("1:Quant", 0.2, { r: ["ganzOben", "eins"], f: "begeistert", toe: 1, tilt: -4, gy: -0.5, x: 0 }); hops.push({ t: W("1:Quant") - 0.02, h: 34 });
k("1:Quant", -0.55, { r: ["praesHoch", "flach"], l: ["praesHoch", "flach"], f: "froh", gy: -0.9, nod: -2, x: 0 });
// 2 Markt +42 %
k("2:Markt", 0.2, { r: ["praesHoch", "flach"], f: "froh", turn: 3, gx: 0.6, gy: -0.8, x: -46, lean: 2 });
k("2:2030", 0.15, { r: ["oben", "eins"], f: "froh", turn: 1, x: -46 });
k("2:42", 0.2, { r: ["oben", "eins"], l: ["huefte", "faust"], f: "staun", gx: -0.4, gy: -0.9, nod: -1, x: -46, tilt: 4 });
k("2:wachsen", 0.15, { r: ["praes", "flach", -26], l: ["praes", "flach", -26], f: "froh", y: 34, x: 0 });
// 3 schiebt die Balken hoch, streckt sich
k("3:Dann", 0.1, { r: ["praes", "flach", -36], l: ["praes", "flach", -36], f: "schelm", y: 44, x: 0, gy: -0.7 });
k("3:fast", 0.05, { r: ["ganzOben", "offen", 6], l: ["ganzOben", "offen", 6], f: "begeistert", toe: 1.2, nod: -2, gy: -0.9, x: 0 }); hops.push({ t: W("3:sechs"), h: 30, d: 0.36 });
k("3:groß", 0.1, { r: ["breit", "offen"], l: ["breit", "offen"], f: "staun", x: 0 });
k("3:2025", 0.1, { r: ["huefte", "faust"], l: ["huefte", "faust"], f: "stolz", tilt: -5, wx: -14, x: 0 });
// 4 Chip: hält ihn hoch, staunt, zeigt fünf Finger, OK
k("4:Chip", 0.25, { r: ["oben", "pinz"], f: "staun", turn: 3, gx: 1, gy: -0.1, lean: -2, x: 20 });
k("4:Rechnung", 0.15, { r: ["oben", "pinz"], l: ["zaehl", "eins"], f: "schelm", gx: 0, x: 20 });
k("4:unter", 0.1, { r: ["oben", "pinz"], l: ["zaehl", "offen"], f: "begeistert", gx: -0.6, gy: -0.3, turn: -3, x: 20 }); wob(W("4:fünf") - 0.05, W("4:fünf") + 0.55, "lh", 12, 3.4);
k("4:geschafft", 0.12, { r: ["like", "daumen"], f: "stolz", lean: -3, tilt: -4, x: 0 });
// 5 Schwerelos im All: Uhr, Langeweile, der Bart wächst
k("5:Super", 0.1, { r: ["haeng", "locker"], l: ["uhr", "faust"], f: "neutral", gx: 0.4, gy: 1, nod: 2, tilt: 6, x: 0 });
k("5:daran", 0.1, { r: ["huefte", "faust"], l: ["uhr", "faust"], f: "muede", gx: 0.3, gy: 1, nod: 2, tilt: -5, x: 0 });
k("5:als", 0.1, { r: ["huefte", "faust"], l: ["haeng", "locker"], f: "muede", gy: -0.8, nod: -2, tilt: 7, x: 0 });
k("5:alt", 0.1, { r: ["schulter", "flach", -14], l: ["schulter", "flach", -14], f: "muede", hy: 10, x: 0 });
// 6 zieht das Pichai-Blatt aus der Tasche, liest vor, steckt es weg
k("6:Google", 0.1, { r: ["tasche", "greif"], f: "schelm", gx: 0.7, gy: 0.9, nod: 1, x: 24 });
k("6:Sundar", 0.12, { r: ["lesen", "greif"], rOver: true, f: "ernst", gx: 0.1, gy: 1, nod: 2, x: 24, lean: 1 });
k("6:Quanten", 0.12, { r: ["lesen", "greif"], rOver: true, l: ["oben", "eins"], f: "froh", turn: -2, x: 24 });
k("6:KI", 0.15, { r: ["lesen", "greif"], rOver: true, l: ["zaehl", "offen"], f: "staun", gy: -0.6, turn: -2, x: 0 });
k("6:war", 0.15, { r: ["tasche", "greif"], f: "schelm", low: 0.1, gx: 0.7, gy: 0.7, x: 0 });
// 7 „Damals“ – Daumen nach hinten; „kein“ – Finger wedelt, Kopf schüttelt
k("7:Damals", 0.15, { r: ["huefte", "faust"], l: ["hinten", "daumen", -64], f: "froh", turn: -5, gx: -0.8, tilt: -6, lean: -4, x: -20 }); wob(W("7:Damals") + 0.1, W("7:Damals") + 0.75, "lh", 13, 3);
k("7:kein", 0.2, { r: ["zaehl", "eins"], f: "ernst", ang: 6, tilt: 2, x: 0 }); wob(W("7:kein") - 0.12, W("7:ChatGPT") + 0.6, "rh", 24, 3.2); wob(W("7:kein") - 0.12, W("7:ChatGPT") + 0.55, "turn", 4.2, 2.6);
// 8 „in fünf Jahren … richtig spannend“ – fünf Finger, dann Hände reiben und auf der Stelle zappeln
k("8:fünf", 0.25, { r: ["zaehl", "offen"], f: "froh", turn: 2, x: 0 }); wob(W("8:fünf") - 0.05, W("8:fünf") + 0.45, "rh", 11, 3.2);
k("8:richtig", 0.15, { r: ["reib", "flach"], l: ["reib", "flach"], f: "schelm", gx: 0, y: 18, hy: 8, x: 0 }); for (const [c, p] of [["ra2", 0], ["la2", Math.PI]] as any) wob(W("8:richtig"), W("8:werden") + 0.25, c, 13, 4.4, p);
hops.push({ t: W("8:spann") + 0.05, h: 15, d: 0.24 }, { t: W("8:spann") + 0.33, h: 15, d: 0.24 });
// 9 zählt die drei Firmen an den Fingern ab
k("9:Diese", 0.1, { r: ["zaehl", "eins"], f: "froh", gx: 0.6, turn: 2, x: -20 }); k("9:drei", 0.12, { r: ["zaehl", "zwei"], f: "froh", gx: 0.6, turn: 2, x: -20 }); k("9:Firmen", 0.12, { r: ["zaehl", "drei"], f: "begeistert", x: -20 });
k("9:kennen", 0.25, { r: ["zeig", "eins", 10], f: "schelm", gx: 0, lean: 4, nod: 1, x: 0 });
// 10–12 IonQ: Nummer eins, Geld reiben, vier Finger, Bauhelm fällt auf den Kopf
k("10:eins", 0.2, { r: ["ganzOben", "eins"], f: "froh", x: -20 });
k("10:IonQ", 0.15, { r: ["praesHoch", "flach"], f: "froh", turn: 2, gx: -0.4, gy: -0.9, x: -40 });
k("11:halbe", 0.25, { r: ["zaehl", "pinz"], l: ["zaehl", "pinz"], f: "schelm", gx: 0, x: 0 }); for (const c of ["rA", "lA"] as const) wob(W("11:halbe") - 0.1, W("11:Umsatz") + 0.4, c, 26, 5); for (const c of ["rI", "lI"] as const) wob(W("11:halbe") - 0.1, W("11:Umsatz") + 0.4, c, 0.16, 5);
k("11:plant", 0.12, { r: ["huefte", "faust"], l: ["praesHoch", "flach"], f: "froh", turn: -2, gx: -0.5, gy: -0.8, x: 26 });
k("12:Fast", 0.15, { r: ["zaehl", "vier"], f: "staun", gx: 0.4, x: 0 }); hops.push({ t: W("12:viermal"), h: 20, d: 0.3 });
k("12:wie", 0.1, { r: ["huefte", "faust"], l: ["hinten", "daumen", -64], f: "froh", turn: -4, x: 0 });
k("12:zugekauften", 0.2, { r: ["schulter", "locker"], l: ["schulter", "locker"], f: "staun", gy: -1, nod: -2, x: 0 });
k("12:Chipfabrik", 0.02, { r: ["like", "daumen"], f: "stolz", y: 20, x: 0 });
// 13–16 Quantinuum: zwei Finger, Börsenglocke, Staunen, Jubelsprung, Flüstern
k("13:zwei", 0.2, { r: ["zaehl", "zwei"], f: "froh", x: 20 }); k("13:Quantinuum", 0.15, { r: ["praesHoch", "flach"], f: "froh", gx: 0, gy: -0.9, x: 0 });
k("14:Seit", 0.1, { r: ["tasche", "greif"], f: "schelm", gx: 0.6, gy: 0.8, x: 0 });
k("14:Juni", 0.12, { r: ["oben", "greif"], f: "begeistert", gx: 0.7, turn: 2, x: 0 }); wob(W("14:Juni") - 0.02, W("14:Börse") + 0.45, "rh", 34, 3.6);
k("15:Start", 0.05, { r: ["praesHoch", "flach"], l: ["praesHoch", "flach"], f: "froh", gy: -0.9, x: -30 });
k("15:Milliarden", 0.3, { r: ["breit", "offen"], l: ["breit", "offen"], f: "staun", mouth: undefined, x: -30 });
k("15:Rekord", 0.22, { r: ["jubel", "faust"], l: ["jubel", "faust"], f: "begeistert", nod: -1, x: 0 }); hops.push({ t: W("15:Rekord"), h: 72, d: 0.5 }, { t: W("15:Rekord") + 0.72, h: 34, d: 0.36 });
k("15:Quantenfirma", -0.05, { r: ["huefte", "faust"], l: ["huefte", "faust"], f: "stolz", lean: -3, x: 0 });
k("16:Dahinter", 0.15, { r: ["mund", "flach"], f: "schelm", gx: -0.9, lean: 7, tilt: 7, nod: 1, x: 24 });
k("16:Industrie", 0.15, { r: ["mund", "flach"], l: ["hinten", "daumen", -64], f: "schelm", gx: 0, lean: 7, tilt: 7, x: 24 });
k("16:Honeywell", 0.1, { r: ["praesHoch", "flach"], l: ["huefte", "faust"], f: "froh", gy: -0.8, x: 0 });
// 17–19 D-Wave: drei Finger, Verkaufs-Pose, OK, Fähnchen „hier!“
k("17:drei", 0.2, { r: ["zaehl", "drei"], f: "froh", x: -20 }); k("17:D", 0.12, { r: ["praesHoch", "flach"], f: "froh", gx: 0.5, gy: -0.8, x: -20 });
k("18:verkaufen", 0.2, { r: ["praes", "flach", -20], l: ["praes", "flach", -20], f: "froh", lean: 0, nod: 1, y: 22, x: 0 });
k("18:heute", 0.1, { r: ["zaehl", "offen"], rOk: true, f: "stolz", tilt: -6, x: 0 });
k("19:Einer", 0.12, { r: ["tasche", "greif"], l: ["zaehl", "eins"], f: "schelm", gx: 0, x: 0 });
k("19:Jülich", 0.2, { r: ["oben", "greif"], f: "begeistert", gx: 0.4, x: -24 }); wob(W("19:Jülich") - 0.05, W("19:Deutschland") + 0.35, "rh", 17, 2.7);
// 20 USA: salutiert, reibt Geld, bekommt die Aktie und freut sich
k("20:die", 0.1, { r: ["salut", "flach"], l: ["haeng", "flach"], f: "ernst", ang: 5, y: 0, fs: 52, x: 0, nod: -1 });
k("20:mit", 0.12, { r: ["zaehl", "pinz"], f: "schelm", gx: 0, x: 0 }); wob(W("20:mit"), W("20:Millionen") + 0.1, "rA", 26, 5);
k("20:Millionen", 0.12, { r: ["breit", "offen"], l: ["breit", "offen"], f: "staun", gy: -0.8, x: 0 });
k("20:und", 0.05, { r: ["vorn", "offen"], l: ["huefte", "faust"], f: "froh", gx: 0.7, gy: 0.2, turn: 3, x: 0 });
k("20:bekommen", -0.05, { r: ["oben", "greif"], f: "begeistert", gx: 0.8, gy: -0.3, turn: 3, x: 0 }); hops.push({ t: W("20:Aktien") + 0.05, h: 28, d: 0.36 });
// 21 Haken: Stopp-Hand, schaut hoch, wird am Kragen hochgezogen, zappelt, fällt
k("21:Aber", 0.15, { r: ["stopp", "offen"], l: ["haeng", "flach"], f: "ernst", lean: -3, tilt: -3, x: 0 });
k("21:kommt", 0.1, { r: ["haeng", "locker"], l: ["haeng", "locker"], f: "skeptisch", gx: 0.9, gy: -1, turn: 4, nod: -2, x: 0 });
k("21:Haken", 0.02, { r: ["offen", "kralle", -30], l: ["offen", "kralle", -30], f: "panik", mouth: "oh", gy: 0.6, x: 0 }); for (const [c, p] of [["ra2", 0], ["la2", 2]] as any) wob(W("21:Haken") + 0.05, W("22:Alle") - 0.05, c, 24, 3.4, p);
// 22 wirft Geld raus, zeigt leere Hände
k("22:Alle", -0.1, { r: ["zaehl", "drei"], f: "ernst", x: 0 });
k("22:geben", 0.05, { r: ["brust", "greif", 20], l: ["brust", "greif", 20], f: "ernst", y: 26, x: 0 });
k("22:mehr", 0.12, { r: ["breit", "offen"], l: ["breit", "offen"], f: "panik", x: 0, gy: 0.2 }); k("22:Geld", -0.08, { r: ["brust", "greif", 20], l: ["brust", "greif", 20], f: "panik", y: 18, x: 0 }); k("22:aus", 0.02, { r: ["breit", "offen"], l: ["breit", "offen"], f: "panik", x: 0 });
k("22:sie", 0.02, { r: ["runter", "flach", -30], l: ["runter", "flach", -30], f: "sorge", nod: 2, gy: 0.9, tilt: 5, y: 16, x: 0 });
// 23 Achterbahn: sitzt im Wagen, tuckert hoch, kippt „steil nach unten“
k("23:Und", 0.02, { r: ["vorn", "greif", 60], l: ["vorn", "greif", 60], f: "froh", y: 44, gx: 0.5, x: 0 });
k("23:ging", 0.1, { r: ["vorn", "greif", 60], l: ["vorn", "greif", 60], f: "sorge", y: 44, gx: 0.8, gy: 0.4, turn: 3, x: 0 });
k("23:Quantenaktien", 0.1, { r: ["wange", "kralle"], l: ["wange", "kralle"], f: "panik", y: 44, gx: 0.8, gy: 0.9, turn: 3, x: 0 });
k("23:steil", 0.1, { r: ["hoch", "kralle"], l: ["hoch", "kralle"], f: "panik", mouth: "gross", y: 30, gx: 0.5, gy: 0.5, hy: -8, x: 0 }); for (const [c, p] of [["ra2", 0], ["la2", 1.6]] as any) wob(W("23:steil"), W("23:unten") + 0.3, c, 14, 6, p);
// 24 Boom: schaut der Rakete nach, Faust hoch · 25 Blase: Kaugummi platzt
k("24:einen", 0.1, { r: ["praesHoch", "flach"], l: ["huefte", "faust"], f: "froh", turn: -4, gx: -0.8, gy: -0.7, x: 40 });
k("24:nächste", 0.02, { r: ["huefte", "faust"], l: ["ganzOben", "eins"], f: "begeistert", turn: -3, gx: -0.7, gy: -1, nod: -2, toe: 0.8, x: 40 }); hops.push({ t: W("24:KI"), h: 40, d: 0.42 });
k("25:Für", 0.1, { r: ["praesHoch", "flach"], f: "skeptisch", turn: 4, gx: 0.8, gy: -0.7, x: -30 });
k("25:nächste", 0.1, { r: ["huefte", "faust"], l: ["huefte", "faust"], f: "denk", gx: 0.1, gy: 0.9, nod: 0, x: 0 });
k("25:Blase", -0.22, { r: ["schulter", "kralle", -20], l: ["schulter", "kralle", -20], f: "panik", mouth: "oh", gx: 0, gy: 0.4, hy: -6, x: 0 });
// 26 Folg mir: winkt heran, springt und tippt den Knopf, läuft auf dem „Laufenden“, winkt
k("26:Folg", 0.08, { r: ["stopp", "flach", 20], f: "froh", lean: 3, x: 0 }); for (const c of ["rI", "rM", "rR", "rP"] as const) wob(W("26:Folg"), W("26:dann") - 0.1, c, 0.42, 3.4, 1.5);
k("26:dann", 0.12, { r: ["knopf", "eins"], f: "schelm", gx: 0.1, gy: -1, nod: -2, toe: 1, x: -40 }); hops.push({ t: W("26:dann") + 0.03, h: 46, d: 0.38 });
k("26:du", 0.05, { r: ["like", "daumen"], f: "stolz", x: 0 });
k("26:Laufenden", 0.12, { r: ["offen", "faust", 0], l: ["offen", "faust", 0], f: "froh", low: 0.05, lean: 2, x: 0 }); for (const [c, p] of [["ra2", 0], ["la2", Math.PI]] as any) wob(W("26:Laufenden"), W("26:Laufenden") + 0.95, c, 38, 2.6, p);
k(W("26:Laufenden") + 0.95, 0, { r: ["zaehl", "offen"], f: "begeistert", tilt: -4, x: 0 }); wob(W("26:Laufenden") + 1.05, 99, "rh", 20, 2.5);

const hk = W("21:Haken"), hd = W("22:Alle") - 0.12;
export const HOOK = { a: hk - 0.75, grab: hk - 0.06, drop: hd };
export const lift = (t: number) => {
  const kos = W("5:Ein"), ke = W("6:Google") - 0.35;                                          // schwerelos im All
  if (t > kos - 0.35 && t < ke + 0.4) { const q = clamp((t - kos + 0.35) / 0.7) * clamp((ke + 0.4 - t) / 0.4), e = q * q * (3 - 2 * q); return { up: e * (46 + 12 * Math.sin(t * 1.9)), dangle: e * 0.8, sway: e * 7 * Math.sin(t * 1.25) }; }
  if (t < HOOK.grab || t > hd + 0.5) return { up: 0, dangle: 0, sway: 0 };
  if (t < hd) { const e = spring(t - HOOK.grab, 2.2, 0.42); return { up: 78 * e, dangle: clamp((t - HOOK.grab) / 0.12), sway: 6 * Math.sin((t - HOOK.grab) * 8) * Math.exp(-(t - HOOK.grab) * 0.8) }; }
  const u = (t - hd) / 0.2; return { up: 78 * Math.max(0, 1 - u * u), dangle: Math.max(0, 1 - u), sway: 0 };
};
hops.push({ t: hd - 0.02, h: 0.01 });
const looks = ["markt", "sechs", "rechnung", "super", "quanten", "chatgpt", "zukunft", "umsatz", "vier", "juni", "wert", "verkauf", "mio", "boom", "blase"].map((e) => D.E[e] + 0.32);
export const PROGRAM: Program & { looks: number[] } = {
  keys, hops, osc, lift, looks, run: [{ a: W("26:Laufenden") - 0.02, b: W("26:Laufenden") + 0.98 }],
  beats: ["0:große", "2:42", "3:sechs", "4:fünf", "5:länger", "6:heute", "8:spannend", "10:IonQ", "11:Milliarde", "13:Quantinuum", "15:15", "17:D", "18:schon", "20:100", "24:KI", "26:Folg"].map(W),
};

// ------------------------------------------------------------------------------------------------ Requisiten
const inOut = (t: number, a: number, b: number) => (t < a || t > b + 0.18 ? 0 : spring(t - a, 3, 0.6) * (1 - clamp((t - b) / 0.18)));
const Paper: React.FC<{ s: number; children: React.ReactNode; gold?: boolean; r?: number }> = ({ s, children, gold, r = 0 }) => (
  <g transform={`translate(0,-104) rotate(${r}) scale(${s})`}><path d="M-84,-92 H60 L86,-66 V92 H-84 Z" fill="#FFFDF6" stroke={INK} strokeWidth={7} strokeLinejoin="round" /><path d="M60,-92 V-66 H86" fill="#E8E2D2" stroke={INK} strokeWidth={5} strokeLinejoin="round" />{gold && <rect x={-68} y={-76} width={122} height={152} fill="none" stroke="#F2A516" strokeWidth={5} />}{children}</g>
);
const T: React.FC<{ y: number; s: number; children: string; c?: string }> = ({ y, s, children, c = "#111318" }) => <text y={y} textAnchor="middle" fontFamily="Anton" fontSize={s} fill={c}>{children}</text>;
export const props = (t: number, a: any) => {
  const P: { rProp?: React.ReactNode; lProp?: React.ReactNode; rTop?: React.ReactNode; lTop?: React.ReactNode; beard: number; helmet: number } = { beard: 0, helmet: -1 };
  const chip = inOut(t, W("4:Chip") - 0.1, W("4:geschafft") - 0.1);
  if (chip) P.rProp = <g transform={`translate(-26,-132) scale(${chip * 0.95}) rotate(${-8 + 5 * Math.sin(t * 3)})`}>{[-26, 0, 26].map((q) => <path key={q} d={`M${q},-46 v-18 M${q},46 v18 M-46,${q} h-18 M46,${q} h18`} stroke={INK} strokeWidth={9} strokeLinecap="round" />)}<rect x={-46} y={-46} width={92} height={92} rx={12} fill="#12A66E" stroke={INK} strokeWidth={7} /><rect x={-22} y={-22} width={44} height={44} rx={7} fill="#F2A516" stroke={INK} strokeWidth={5} /></g>;
  // Uhr am linken Handgelenk + Bart
  const u = inOut(t, W("5:Super") - 0.2, W("6:Google") - 0.4);
  if (u) { const w = t * 9; P.lTop = <g transform={`translate(0,20) scale(${u})`}><rect x={-36} y={-13} width={72} height={26} rx={6} fill="#C98B14" stroke={INK} strokeWidth={5} /><circle r={29} fill="#fff" stroke={INK} strokeWidth={6.5} /><path d={`M0,0 L${Math.sin(w) * 18},${-Math.cos(w) * 18}`} stroke={INK} strokeWidth={5} strokeLinecap="round" /><path d={`M0,0 L${Math.sin(w / 5) * 12},${-Math.cos(w / 5) * 12}`} stroke="#DB2B45" strokeWidth={5} strokeLinecap="round" /></g>; }
  const b0 = W("5:länger") - 0.15; P.beard = t > b0 ? (0.3 * spring(t - b0, 2.4, 0.6) + 0.7 * clamp((t - b0) / 1.35)) * (1 - clamp((t - W("6:Google") + 0.42) / 0.14)) : 0;
  // Pichai-Blatt (im unteren Arm: Rückdrehung, damit es gerade steht)
  const pa = inOut(t, W("6:Google") + 0.22, W("6:war") + 0.02), up = -(a.ra2 + a.rh + 90);
  if (pa) P.rProp = <g transform={`translate(0,-60) rotate(${up}) translate(-14,66)`}><Paper s={pa * 0.98} r={-3}><T y={-26} s={45}>PICHAI</T>{[-6, 14, 34, 54].map((y, i) => <rect key={y} x={-62} y={y} width={i === 3 ? 66 : 122} height={7} rx={3.5} fill="#C9C3B4" />)}</Paper></g>;
  const h0 = W("12:Chipfabrik") - 0.34, h1 = W("13:Nummer") - 0.5;
  if (t > h0 && t < h1 + 0.3) { const q = (t - h0) / 0.34; P.helmet = q < 1 ? 620 * (1 - q * q) : t > h1 ? 900 * ((t - h1) / 0.3) ** 2 : 26 * Math.abs(Math.sin((q - 1) * 5)) * Math.exp(-(q - 1) * 3.4); }
  const be = inOut(t, W("14:Seit") + 0.28, W("15:Zum") + 0.15);
  if (be) P.rProp = <g transform={`translate(0,-72) scale(${be})`}><g transform={`rotate(${Math.sin(t * 22) * 5})`}><rect x={-11} y={-96} width={22} height={74} rx={10} fill="#8A4B1F" stroke={INK} strokeWidth={6} /><g transform="translate(0,-96) rotate(180)"><circle cy={86} cx={Math.sin(t * 23) * 16} r={15} fill="#B97707" stroke={INK} strokeWidth={6} /><path d="M-18,0 H18 C24,40 42,56 60,78 H-60 C-42,56 -24,40 -18,0 Z" fill="#FFC72B" stroke={INK} strokeWidth={7} strokeLinejoin="round" /><path d="M-14,14 C-18,42 -30,54 -40,68" fill="none" stroke="#fff" strokeWidth={7} strokeLinecap="round" opacity={0.75} /></g></g></g>;
  const fl = inOut(t, W("19:Jülich") - 0.18, W("19:Deutschland") - 0.28);
  if (fl) { const w = Math.sin(t * 9) * 9; P.rProp = <g transform={`translate(0,-50) scale(${fl})`}><path d="M0,40 V-196" stroke="#8A4B1F" strokeWidth={13} strokeLinecap="round" /><path d="M0,40 V-196" stroke={INK} strokeWidth={3} opacity={0.4} />{["#1A1A1A", "#D8202F", "#FFCB1F"].map((c, i) => <path key={c} d={`M4,${-196 + i * 32} q42,${-12 + w} 74,0 t74,${-w * 0.4} v32 q-32,${12 - w} -74,0 t-74,${w * 0.4} Z`} fill={c} stroke={INK} strokeWidth={5} strokeLinejoin="round" />)}</g>; }
  const ak = inOut(t, W("20:bekommen") + 0.02, W("21:Aber") - 0.45);
  if (ak) P.rProp = <g transform={`translate(0,-70) rotate(${up * 0.8})`}><Paper s={ak * 1.05} r={4} gold><T y={-14} s={48}>AKTIE</T>{[12, 32].map((y) => <rect key={y} x={-48} y={y} width={82} height={7} rx={3.5} fill="#C9C3B4" />)}<circle cx={28} cy={62} r={17} fill="#F2A516" stroke={INK} strokeWidth={5} /></Paper></g>;
  return P;
};

// Comic-Zeichen am Kopf (kurz, gezeichnet, nie über den Untertiteln)
const O = (c: string, w = 14) => ({ fill: c, stroke: INK, strokeWidth: w, paintOrder: "stroke" as const, strokeLinejoin: "round" as const });
export const Signs: React.FC<{ t: number }> = ({ t }) => {
  const S: React.FC<{ a: number; b: number; x: number; y: number; r?: number; children: React.ReactNode }> = ({ a, b, x, y, r = 0, children }) => { const q = inOut(t, a, b); return q ? <g transform={`translate(${x},${y + 5 * Math.sin(t * 5)}) rotate(${r + 5 * Math.sin(t * 4)}) scale(${q})`}>{children}</g> : null; };
  const q = W("1:Quant"), pan = W("22:mehr"), pop = W("25:Blase") + 0.26;
  const rays = (x: number, y: number, r0: number, r1: number, a0: number, a1: number, n: number, c: string) => <g transform={`translate(${x},${y})`}>{Array.from({ length: n }).map((_, i) => { const w = ((a0 + ((a1 - a0) * i) / (n - 1)) * Math.PI) / 180; return <path key={i} d={`M${Math.cos(w) * r0},${Math.sin(w) * r0} L${Math.cos(w) * r1},${Math.sin(w) * r1}`} stroke={c} strokeWidth={13} strokeLinecap="round" />; })}</g>;
  const drop = (x: number, y: number, a: number, b: number, d: number) => { if (t < a || t > b) return null; const u = ((t - a) * 1.5 + d) % 1; return <path key={d + x} transform={`translate(${x + (x > 0 ? 1 : -1) * u * 34},${y - Math.sin(u * 3) * 30 + u * u * 70}) scale(${0.9 * Math.min(1, u * 5) * (1 - u * u * u)})`} d="M0,-28 C15,-6 20,4 20,13 A20,20 0 0 1 -20,13 C-20,4 -15,-6 0,-28 Z" fill="#7CCBF5" stroke={INK} strokeWidth={6} strokeLinejoin="round" />; };
  return (<g>
    <S a={0.25} b={q - 0.4} x={-292} y={-610} r={-12}><text textAnchor="middle" fontFamily="Bangers" fontSize={150} y={52} {...O("#F2A516", 18)}>?</text></S>
    <S a={q - 0.02} b={q + 0.85} x={-286} y={-640} r={-10}><g><path d="M-22,34 C-22,14 -50,2 -50,-32 A50,50 0 1 1 50,-32 C50,2 22,14 22,34 Z" fill="#FFE14D" stroke={INK} strokeWidth={8} strokeLinejoin="round" /><path d="M-20,42 H20 M-15,58 H15" stroke={INK} strokeWidth={11} strokeLinecap="round" /><path d="M-14,30 L-18,-18 L0,-4 L18,-18 L14,30" fill="none" stroke="#B97707" strokeWidth={6} strokeLinejoin="round" />{rays(0, -32, 68, 92, -190, 10, 7, "#F2A516")}</g></S>
    <S a={W("7:kein") - 0.05} b={W("7:ChatGPT") + 0.55} x={-290} y={-620}><path d="M-40,-40 L40,40 M40,-40 L-40,40" stroke={INK} strokeWidth={36} strokeLinecap="round" /><path d="M-40,-40 L40,40 M40,-40 L-40,40" stroke="#DB2B45" strokeWidth={20} strokeLinecap="round" /></S>
    <S a={W("21:Aber") - 0.05} b={W("21:der")} x={-290} y={-620} r={-8}><text textAnchor="middle" fontFamily="Bangers" fontSize={160} y={56} {...O("#DB2B45", 18)}>!</text></S>
    {[[-250, -640, 0], [246, -680, 0.4], [-262, -560, 0.6]].map(([x, y, d]) => drop(x, y, pan, W("23:Und") - 0.35, d))}{[[-250, -640, 0], [246, -680, 0.4], [-262, -560, 0.6]].map(([x, y, d]) => drop(x, y, W("23:Quantenaktien"), W("23:unten") + 0.3, d))}
    {[[pan, 1], [W("22:aus") - 0.02, -1]].map(([a, s], j) => t > a && t < a + 1.15 && Array.from({ length: 12 }).map((_, i) => { const u = (t - a - (i % 3) * 0.05) / 1.05; if (u < 0) return null; const sd = i % 2 ? 1 : -1, vx = 200 + ((i * 71) % 200), vy = 330 + ((i * 47) % 190); return <g key={`${j}${i}`} transform={`translate(${sd * (110 + vx * u)},${-400 - vy * u + 620 * u * u}) rotate(${sd * (u * 300 + i * 30) * s}) scale(${0.9 * clamp(u * 8)},${0.9 * clamp(u * 8) * (0.55 + 0.45 * Math.cos(t * 9 + i))})`} opacity={clamp((1 - u) * 5)}><rect x={-44} y={-25} width={88} height={50} rx={5} fill="#5FD0A4" stroke={INK} strokeWidth={6} /><circle r={14} fill="#fff" stroke={INK} strokeWidth={4} /><text textAnchor="middle" y={8} fontSize={23} fontFamily="Anton">$</text></g>; }))}
    {t > pop && t < pop + 0.4 && <g opacity={1 - clamp((t - pop - 0.2) / 0.2)}>{rays(48, -520, 80 + 150 * (t - pop), 130 + 260 * (t - pop), 0, 324, 10, "#F27BB1")}</g>}
  </g>);
};
// Konfetti beim Rekord-Sprung (hinter dem Panda, Augen bleiben frei)
export const Confetti: React.FC<{ t: number }> = ({ t }) => {
  const re = W("15:Rekord");
  return <g>{t > re - 0.05 && t < re + 1.1 && Array.from({ length: 22 }).map((_, i) => { const u = (t - re + 0.05) / 1.15, a = (i * 137.5 * Math.PI) / 180, v = 210 + ((i * 53) % 130); return <rect key={i} x={-9} y={-6} width={18} height={12} rx={2} transform={`translate(${Math.cos(a) * v * (1 - (1 - u) ** 3) * 1.25},${-560 + Math.sin(a) * v * (1 - (1 - u) ** 3) + 260 * u * u}) rotate(${i * 40 + t * 420})`} fill={["#12A66E", "#F2A516", "#DB2B45", "#3C8DDE", "#F27BB1"][i % 5]} stroke={INK} strokeWidth={3} opacity={clamp((1 - u) * 4)} />; })}</g>;
};
// Kaugummi-Blase am Mund (Kopf-Koordinaten)
export const Gum: React.FC<{ t: number }> = ({ t }) => {
  const a = W("25:nächste") - 0.02, b = W("25:Blase") + 0.26;
  if (t < a || t > b) return null;
  const u = clamp((t - a) / (b - a - 0.04)), r = 14 + 98 * u * u * (3 - 2 * u) + 3 * Math.sin(t * 24) * u;
  return <g transform={`translate(${296},${318 + r * 0.55})`}><circle r={r} fill="#FF9CC8" fillOpacity={0.93} stroke={INK} strokeWidth={7} /><path d={`M${-r * 0.6},${-r * 0.3} Q${-r * 0.45},${-r * 0.68} ${-r * 0.08},${-r * 0.72}`} fill="none" stroke="#fff" strokeWidth={r * 0.13} strokeLinecap="round" /></g>;
};
// Kranhaken (Panda-Koordinaten): pendelt rechts herunter, greift hinter dem Kopf in den Kragen
export const CraneHook: React.FC<{ t: number }> = ({ t }) => {
  const { a, grab, drop } = HOOK;
  if (t < a || t > drop + 0.6) return null;
  const u = clamp((t - a) / (grab - a - 0.12)), e = 1 - (1 - u) ** 3, v = clamp((t - grab + 0.12) / 0.12), L = lift(t), z = t > drop ? (t - drop) * 1900 : 0;
  const x = (292 + 26 * Math.sin((t - a) * 9) * (1 - u * 0.5)) * (1 - v) + 10 * v, y = (-1500 + 940 * e) * (1 - v) + -492 * v - L.up - z;
  return <g transform={`translate(${x},${y})`}><path d="M0,-2200 V-86" stroke={INK} strokeWidth={13} /><path d="M0,-2200 V-86" stroke="#8d93a3" strokeWidth={5} strokeDasharray="14 9" /><rect x={-34} y={-112} width={68} height={54} rx={10} fill="#FFC72B" stroke={INK} strokeWidth={8} /><path d="M0,-58 V-26 C44,-22 52,42 4,46 C-30,48 -42,20 -34,2" fill="none" stroke={INK} strokeWidth={33} strokeLinecap="round" /><path d="M0,-58 V-26 C44,-22 52,42 4,46 C-30,48 -42,20 -34,2" fill="none" stroke="#C3C8D4" strokeWidth={17} strokeLinecap="round" /></g>;
};
// Achterbahn-Wagen + Schiene; angle = Neigung der ganzen Fahrt
export const RIDE = { a: W("23:Und") - 0.12, tip: W("23:steil") - 0.12, b: W("24:Für") - 0.42 };
export const ride = (t: number) => {
  const { a, tip, b } = RIDE;
  if (t < a - 0.3 || t > b + 0.45) return null;
  const inn = clamp((t - a + 0.3) / 0.42), out = clamp((t - b) / 0.45), up = spring(t - a, 1.4, 0.8), dn = spring(t - tip, 1.5, 0.6);
  return { ang: (-9 * up + 25 * dn) * (1 - out), dx: -1100 * (1 - inn) ** 3 + 1200 * out * out, s: t < tip ? (t - a) * 170 : (tip - a) * 170 + 420 * (t - tip) + 900 * (t - tip) ** 2, sh: t < tip ? 2.2 * Math.sin(t * 40) : 4 * Math.sin(t * 57), on: inn * (1 - clamp(out * 3)) };
};
export const Rails: React.FC<{ r: NonNullable<ReturnType<typeof ride>> }> = ({ r }) => (
  <g opacity={r.on}>{Array.from({ length: 22 }).map((_, i) => { const x = ((i * 120 - r.s) % 2640 + 2640) % 2640 - 1320; return <path key={i} d={`M${x},14 l-22,58`} stroke={INK} strokeWidth={17} strokeLinecap="round" />; })}
    {[10, 60].map((y) => <g key={y}><path d={`M-1500,${y} H1500`} stroke={INK} strokeWidth={24} /><path d={`M-1500,${y} H1500`} stroke="#F05A6E" strokeWidth={12} /></g>)}</g>
);
export const Car: React.FC<{ r: NonNullable<ReturnType<typeof ride>> }> = ({ r }) => (
  <g transform={`translate(${r.dx},${r.sh * 0.6})`}>
    {[-136, 136].map((x) => <g key={x} transform={`translate(${x},-10)`}><circle r={34} fill="#3a3d49" stroke={INK} strokeWidth={9} /><g transform={`rotate(${r.s * 1.6})`}><path d="M-18,0 H18 M0,-18 V18" stroke="#C3C8D4" strokeWidth={7} strokeLinecap="round" /></g></g>)}
    <path d="M-232,-196 C-190,-186 -150,-178 -100,-176 H120 C178,-176 236,-150 252,-92 C258,-58 240,-28 206,-26 H-190 C-224,-28 -238,-60 -240,-100 Z" fill="#F05A6E" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
    <path d="M-226,-92 C-120,-74 120,-74 250,-96" fill="none" stroke="#FFE14D" strokeWidth={20} /><path d="M-226,-92 C-120,-74 120,-74 250,-96" fill="none" stroke={INK} strokeWidth={4} transform="translate(0,13)" /><path d="M-206,-172 C-170,-162 -140,-158 -100,-157" fill="none" stroke="#fff" strokeWidth={9} strokeLinecap="round" opacity={0.8} />
    <circle cx={196} cy={-122} r={20} fill="#FFF6C9" stroke={INK} strokeWidth={7} />
  </g>
);
