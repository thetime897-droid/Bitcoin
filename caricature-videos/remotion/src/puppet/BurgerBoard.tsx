// Storyboard „Cheeseburger, Inflation, MSCI World“: Standbilder aus real_burger.py + Panda + Schrift. Je Motiv 2 s, Prüfbild bei 1,5 s.
import React from "react";
import { B, W, brett } from "./TankBoard";

const BLUE = "#1F5FD0", H: any = ["huefte", "faust"], P = (o: any) => ({ x: 0, l: H, ...o }) as any;
export const Schild: React.FC<{ x: number; y: number; t: string; u?: string; s?: number }> = ({ x, y, t, u, s = 1 }) => <g transform={`translate(${x},${y}) scale(${s})`} fontFamily="Inter" fontWeight={800} textAnchor="middle"><rect x={-Math.max(t.length * 11, (u ?? "").length * 7.6) - 26} y={-38} width={Math.max(t.length * 22, (u ?? "").length * 15.2) + 52} height={u ? 104 : 62} rx={12} fill="rgba(255,255,255,.95)" /><text y={7} fontSize={38} fill="#12151B">{t}</text>{u && <text y={48} fontSize={27} fill="#3C424E">{u}</text>}</g>;
// Kursmarke wie in der Börsen-App: Pfeil zeigt nach links auf den letzten Balken, Mitte bei (x, y)
export const Kurs: React.FC<{ x: number; y: number; t: string; c?: string; s?: number }> = ({ x, y, t, c = "#0C8A4C", s = 1 }) => { const b = t.length * 25 + 34; return <g transform={`translate(${x},${y}) scale(${s})`} fontFamily="Inter" fontWeight={800} textAnchor="middle"><rect x={-b / 2} y={-34} width={b} height={68} rx={12} fill={c} /><text y={15} fontSize={43} fill="#fff">{t}</text></g>; };
export const BOARDS: B[] = [
  { bild: "hook0", titel: null, cap: ["Dieser", "Cheeseburger"], vorn: true, p: [300, 1860, 1.62], pose: P({ r: ["kinn", "faust"], f: "froh", gx: 0.75, gy: 0.1, tilt: 4 }) },
  { bild: "hook1", titel: null, cap: ["Dieser", "Cheeseburger"], vorn: true, p: [290, 1800, 1.62], pose: P({ r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", gx: 0.8, gy: -0.1, tilt: -7 }) },
  { bild: "hook", titel: null, cap: ["Dieser", "Cheeseburger"], vorn: true, p: [300, 1815, 1.52], pose: P({ r: ["wange", "offen"], l: ["wange", "offen"], f: "staun", gx: 0.75, gy: -0.1, tilt: -4 }) },
  { bild: "biss", titel: <>Wo ist mein <W>Geld?</W></>, s: 100, cap: ["mit deinem", "Geld", "passiert"], vorn: true, p: [430, 1690, 1.12], pose: P({ r: ["kopf", "offen"], l: ["kopf", "offen"], f: "sorge", gx: -0.1, gy: 0.9, tilt: 3 }) },
  { bild: "theke", titel: <>100 € im Jahr <W>2006</W></>, s: 94, cap: ["Du gehst mit", "100", "Euro"], p: [215, 1775, 0.78], pose: P({ r: ["zeig", "eins", -40], f: "froh", turn: 3, gx: 0.7, gy: -0.8 }) },
  { bild: "hundert", titel: <><W c={BLUE}>100</W> Cheeseburger</>, s: 94, cap: ["bekommst du", "100"], p: [225, 1795, 0.58], pose: P({ r: ["jubel", "offen"], l: ["jubel", "offen"], f: "begeistert", gx: 0.3, gy: -0.8 }) },
  { bild: "teuer", titel: null, cap: ["ungefähr", "2,50", "Euro"] },
  { bild: "vierzig", titel: <>Nur noch <W>40</W></>, s: 116, cap: ["60", "Burger", "weg"], p: [225, 1795, 0.58], pose: P({ r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", gx: 0.4, gy: -0.8 }) },
  { bild: "kissen_zu", titel: <>Hier ist es <W c={BLUE}>sicher</W></>, s: 98, cap: ["unterm", "Kopfkissen"], vorn: true, p: [600, 1285, 0.84], pose: P({ r: ["wange", "flach"], l: ["brust", "flach"], f: "stolz", tilt: 7, gx: 0, lidL: 0.55, lidR: 0.55 }) },
  { bild: "kissen_auf", titel: <W>Von wegen!</W>, s: 118, cap: ["dachtest", "du"], p: [205, 1800, 0.62], pose: P({ r: ["zeig", "eins", 10], l: ["kopf", "offen"], f: "staun", turn: 3, gx: 0.8, gy: -0.3 }) },
  { bild: "korb", titel: <>Das ist <W>Inflation</W></>, s: 106, quelle: "Alle Preise zusammen: rund 50 % höher als 2006", cap: ["das Prinzip heißt", "Inflation"] },
  { bild: "globus", titel: <>Im <W c={BLUE}>MSCI World</W></>, s: 108, quelle: "1.249 Firmen, Stand November 2026", cap: ["über", "1.000", "Firmen"], p: [265, 1765, 0.86], pose: P({ r: ["zeig", "eins", -28], f: "schelm", turn: 3, gx: 0.8, gy: -0.7 }) },
  { bild: "muenzen", titel: <>Daraus: <W c={BLUE}>567 €</W></>, s: 112, quelle: "MSCI World in Euro, je Balken ein Jahr, vor Kosten und Steuern", cap: ["wären", "567", "Euro geworden"], p: [600, 1800, 0.6], pose: P({ r: ["zeig", "eins", -48], f: "begeistert", turn: 3, gx: 0.6, gy: -1 }), extra: <><Kurs x={805} y={618} t="567 €" /><Schild x={125} y={1310} t="2006" /><Schild x={861} y={1310} t="2026" /></> },
  { bild: "turm", titel: <><W c={BLUE}>226</W> Cheeseburger</>, s: 94, cap: ["sind", "226", "Cheeseburger"], p: [225, 1760, 0.62], pose: P({ r: ["kratz", "offen"], f: "staun", tilt: -5, gx: 0.7, gy: -1 }) },
  { bild: "vergleich", titel: <>40 oder <W c={BLUE}>226?</W></>, s: 118, cap: ["gleiche", "20 Jahre"], p: [262, 1241, 0.56], pose: P({ r: ["praes", "offen"], l: ["praes", "offen"], f: "skeptisch", gx: 0.9, gy: -0.6 }), extra: <><Schild x={262} y={1462} t="40" u="unterm Kopfkissen" /><Schild x={812} y={1462} t="226" u="im MSCI World" /></> },
  { bild: "absturz", titel: <>2008: <W>−38 %</W></>, s: 124, quelle: "MSCI World in Euro, je Balken ein Jahr", cap: ["fast", "38", "Prozent runter"], p: [205, 1790, 0.7], pose: P({ r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", gx: 0.8, gy: -0.5 }), extra: <><Schild x={480} y={1450} t="2008" /><Schild x={696} y={1450} t="2009" /><Schild x={913} y={1450} t="2010" /></> },
  { bild: "nebel", titel: <>Keine <W>Garantie</W></>, s: 118, cap: ["niemand", "garantiert", "dir"], p: [835, 1780, 0.6], pose: P({ r: ["brust", "flach"], f: "neutral", lidL: 0.3, lidR: 0.3, gx: -0.5, gy: -0.7 }) },
  { bild: "frage", titel: <>Was war bei dir <W>1 €?</W></>, s: 88, cap: ["Jetzt", "du"], vorn: true, p: [540, 1610, 1.12], pose: P({ r: ["vorn", "eins"], f: "froh", lean: 3, gx: 0 }) },
];
export const N = BOARDS.length * 60;
export const BurgerBoard = brett(BOARDS, "burger", "30. Dezember 2026", true);
