// Storyboard „Schnee in NRW“: Standbilder aus real_schnee.py + Panda + Schrift. Je Motiv 2 s, Prüfbild bei 1,5 s.
import React from "react";
import { B, W, brett } from "./TankBoard";

const BLUE = "#1F5FD0", H: any = ["huefte", "faust"];
const Schild: React.FC<{ x: number; y: number; t: string; u?: string }> = ({ x, y, t, u }) => <g transform={`translate(${x},${y})`} fontFamily="Inter" fontWeight={800} textAnchor="middle"><rect x={-Math.max(t.length * 11, (u ?? "").length * 7.6) - 26} y={-38} width={Math.max(t.length * 22, (u ?? "").length * 15.2) + 52} height={u ? 104 : 62} rx={12} fill="rgba(255,255,255,.94)" /><text y={7} fontSize={38} fill="#12151B">{t}</text>{u && <text y={48} fontSize={27} fill="#3C424E">{u}</text>}</g>;
export const BOARDS: B[] = [
  { bild: "pegel_nah", titel: null, cap: ["zum", "Jahreswechsel"] },
  { bild: "pegel_weit", titel: <>Schnee in <W>NRW</W></>, s: 112, cap: ["wenn du in", "NRW", "lebst"], p: [350, 1745, 0.86], pose: { r: ["zaehl", "drei"], l: H, f: "froh", lean: 2, gx: 0, x: 0 } as any },
  { bild: "zeitung", titel: <>Was <W>stimmt?</W></>, s: 120, cap: ["Was", "wirklich"] },
  { bild: "thermometer", titel: <>Es wird <W c={BLUE}>kälter</W></>, s: 112, quelle: "an Silvester", cap: ["wird es", "kälter"] },
  { bild: "berge", titel: <>Oben <W c={BLUE}>Schnee</W></>, s: 112, quelle: "Laut Deutschem Wetterdienst, Nacht zu Neujahr", cap: ["bis", "400", "Metern"], extra: <><line x1={70} x2={1010} y1={1000} y2={1000} stroke="#fff" strokeWidth={7} strokeDasharray="26 18" /><Schild x={330} y={930} t="300 bis 400 m" /><Schild x={330} y={1130} t="unten eher Regen" /></> },
  { bild: "windsack", titel: <>Es kann <W>stürmen</W></>, s: 104, quelle: "vor allem in höheren Lagen", cap: ["kann", "stürmisch", "werden"], p: [690, 1755, 0.82], pose: { r: ["kopf", "offen"], l: ["vorn", "offen"], f: "panik", lean: 14, tilt: -5, gx: -0.6, x: 0 } as any },
  { bild: "rakete", titel: <>Feuerwerk: <W>aufpassen</W></>, s: 88, cap: ["beim", "Feuerwerk", "auf"], p: [265, 1755, 0.86], pose: { r: ["stopp", "offen"], l: H, f: "ernst", lean: -3, turn: 3, gx: 0.7, gy: 0.2, x: 0 } as any },
  { bild: "strasse", titel: <>Achtung, <W>Glätte</W></>, s: 108, quelle: "zum Beispiel in der Eifel oder im Sauerland", cap: ["Dort droht", "Glätte"] },
  { bild: "pegel_15", titel: <>30 cm: <W>nicht sicher</W></>, s: 94, cap: ["keine", "sichere", "Vorhersage"], p: [290, 1750, 0.86], pose: { r: ["stopp", "eins"], l: H, f: "skeptisch", tilt: 6, gx: 0, x: 0 } as any },
  { bild: "modelle", titel: <>Modelle <W>uneinig</W></>, s: 108, quelle: "Sauerland, von Donnerstagabend bis Samstag", cap: ["einzelne", "Wettermodelle"], p: [540, 1395, 0.6], kante: 1172, pose: { r: ["kinn", "faust"], l: H, f: "denk", tilt: 4, gx: 0.7, gy: 0.2, x: 0 } as any, extra: <><Schild x={262} y={1390} t="bis 30 cm" u="europäisches Modell" /><Schild x={800} y={1390} t="bis 15 cm" u="deutsches Modell" /></> },
];
export const N = BOARDS.length * 60;
export const SchneeBoard = brett(BOARDS, "schnee");
