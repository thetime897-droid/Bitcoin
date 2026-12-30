// Storyboard „0 € Gewinn, 527 € Steuer“ (Aktienverluste, Karlsruhe): Standbilder aus real_steuer.py + Panda + Schrift.
import React from "react";
import { B, W, brett } from "./TankBoard";
import { Kurs } from "./BurgerBoard";

const Posten: React.FC<{ x: number; t: string; u: string[]; c: string }> = ({ x, t, u, c }) => <g transform={`translate(${x},1440)`} fontFamily="Inter" fontWeight={800} textAnchor="middle"><text y={0} fontSize={42} fill={c}>{t}</text>{u.map((z, i) => <text key={i} y={42 + i * 34} fontSize={29} fill="#3C424E">{z}</text>)}</g>;

const BLUE = "#1F5FD0", GR = "#15713A", H: any = ["huefte", "faust"], P = (o: any) => ({ x: 0, l: H, ...o }) as any;
export const BOARDS: B[] = [
  { bild: "hook0", titel: null, cap: ["Du machst", "0", "Euro Gewinn"], vorn: true, p: [370, 1625, 1.5], pose: P({ r: ["jubel", "faust"], l: ["jubel", "faust"], f: "begeistert", gx: 0.1, gy: 0.5 }) },
  { bild: "hook1", titel: null, cap: ["Du machst", "0", "Euro Gewinn"], vorn: true, p: [370, 1610, 1.5], pose: P({ r: ["wange", "offen"], l: ["wange", "offen"], f: "staun", gx: 0.3, gy: 0.9, tilt: -5 }) },
  { bild: "hook", titel: null, cap: ["Du machst", "0", "Euro Gewinn"], vorn: true, p: [370, 1580, 1.42], pose: P({ r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", gx: 0.2, gy: 0.9, tilt: -3 }) },
  { bild: "gesetz", titel: <>3 <W>Dinge</W></>, s: 128, cap: ["Diese", "3", "Dinge"], vorn: true, p: [235, 1500, 0.95], pose: P({ r: ["zaehl", "drei"], f: "ernst", lean: 2, gx: 0 }) },
  { bild: "verlust", titel: <>Aktien: <W>−3.000 €</W></>, s: 104, quelle: "Beispielkurs", cap: ["du verlierst", "3.000", "Euro"], p: [245, 1770, 0.78], pose: P({ r: ["kopf", "offen"], l: ["kopf", "offen"], f: "sorge", gx: 0.8, gy: -0.5 }), extra: <Kurs x={860} y={1325} t="−3.000 €" c="#C4161C" /> },
  { bild: "waage", titel: <>Gewinn: <W>0 €</W></>, s: 124, cap: ["also", "nichts", "verdient"] },
  { bild: "sperre", titel: <>Verrechnen <W>gesperrt</W></>, s: 94, quelle: "Aktienverluste nur gegen Aktiengewinne", cap: ["nur gegen", "Aktiengewinne"], vorn: true, p: [540, 1430, 1.0], pose: P({ r: ["stopp", "offen"], l: ["stopp", "offen"], f: "skeptisch", gx: 0 }) },
  { bild: "bon", titel: <>Trotzdem <W>527 €</W></>, s: 108, quelle: "Beispiel: ledig, ohne Kirchensteuer. Der Aktienverlust zählt nicht", cap: ["rund", "527", "Euro"], vorn: true, p: [766, 1284, 0.6], pose: P({ r: ["kopf", "offen"], l: ["kopf", "offen"], f: "sorge", gx: 0, gy: 0.9 }), extra: <><Posten x={167} t="3.000 €" u={["Zinsen,", "Dividenden"]} c="#0C8A4C" /><Posten x={366} t="−1.000 €" u={["Freibetrag"]} c="#5B6472" /><Posten x={566} t="2.000 €" u={["zu", "versteuern"]} c="#1F5FD0" /><Posten x={766} t="527,50 €" u={["Steuer"]} c="#C4161C" /></> },
  { bild: "gericht", titel: <W>Verfassungswidrig</W>, s: 96, quelle: "Bundesverfassungsgericht, 17. November 2026", cap: ["ist", "verfassungswidrig"], p: [215, 1790, 0.6], pose: P({ r: ["zeig", "eins", -40], f: "staun", turn: 3, gx: 0.6, gy: -0.9 }) },
  { bild: "spur_mix", titel: <>Fonds: <W c={GR}>frei</W></>, s: 124, cap: ["diese", "Sperre", "nicht"], p: [540, 1775, 0.66], pose: P({ r: ["praes", "offen"], l: ["praes", "offen"], f: "skeptisch", gx: 0 }) },
  { bild: "kalender", titel: <>Gilt <W>weiter</W></>, s: 124, quelle: "längstens bis 31. Dezember 2027", cap: ["bis Ende", "2027"], p: [225, 1770, 0.84], pose: P({ r: ["zeig", "eins", -26], f: "ernst", turn: 3, gx: 0.8, gy: -0.6 }) },
  { bild: "spur_auf", titel: <>Bester Fall: <W c={GR}>frei</W></>, s: 100, cap: ["fällt die", "Sperre", "weg"], p: [540, 1775, 0.66], pose: P({ r: ["jubel", "offen"], l: ["jubel", "offen"], f: "begeistert", gx: 0, gy: -0.3 }) },
  { bild: "spur_zu", titel: <>Oder <W>auch ETFs</W></>, s: 110, quelle: "schlechtester Fall, noch nicht entschieden", cap: ["bald auch die", "ETFs"], p: [540, 1775, 0.66], pose: P({ r: ["kopf", "offen"], l: ["kopf", "offen"], f: "sorge", gx: 0 }) },
  { bild: "vortrag", titel: <>Verlust <W c={BLUE}>bleibt</W></>, s: 118, quelle: "bis du ihn mit Aktiengewinnen verrechnest", cap: ["werden weiter", "vorgetragen"], extra: <g fill="none" stroke="#1F5FD0" strokeWidth={13} strokeLinecap="round" strokeLinejoin="round" opacity={0.94}><path d="M 430 690 C 560 570, 688 640, 690 790" strokeDasharray="30 22" /><path d="M 664 766 L 690 800 L 716 766" /><path d="M 690 1130 C 695 1220, 660 1275, 606 1312" strokeDasharray="30 22" /><path d="M 640 1322 L 596 1318 L 612 1277" /></g> },
  { bild: "meinung", titel: <>Deine <W>Meinung?</W></>, s: 116, cap: ["Gerecht oder", "Abzocke"], vorn: true, p: [540, 1430, 0.98], pose: P({ r: ["praesHoch", "offen"], l: ["praesHoch", "offen"], f: "schelm", gx: 0, tilt: 3 }) },
];
export const N = BOARDS.length * 60;
export const SteuerBoard = brett(BOARDS, "steuer", "30. Dezember 2026", true);
