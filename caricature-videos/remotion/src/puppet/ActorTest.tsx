// Prüfbild: alle Haltungen, Handzeichen und Gesichter des Panda-Schauspielers
import React from "react";
import { ActorState, Hand, PandaActor } from "./PandaActor";
import { NEUTRAL, SIGN, Spec, pose } from "./acting";

export const still = (p: Spec, mouth = "mittel"): ActorState => { const q: any = { ...NEUTRAL, ...pose(p) }; return { ...q, mouth: p.mouth ?? mouth, air: 0, flx: -q.fs, fly: 0, flr: 0, frx: q.fs, fry: 0, frr: 0, earL: 0, earR: 0, breath: 0, dangle: 0, sway: 0, mouthK: 1 }; };
const P: [string, Spec, any?][] = [
  ["neutral", {}], ["denken", { r: ["kinn", "pinz", 0], f: "denk", tilt: 4, wx: 14, mouth: "zu" }], ["idee", { r: ["ganzOben", "eins"], f: "begeistert", toe: 1, mouth: "gross" }], ["praes", { r: ["praes", "flach"], f: "froh", turn: 2, lean: 2 }],
  ["zwei", { r: ["zaehl", "zwei"], f: "froh" }], ["drei", { r: ["zaehl", "drei"], f: "schelm" }], ["ok", { r: ["oben", "offen"], rOk: true, f: "stolz", tilt: -4 }], ["daumen", { r: ["like", "daumen"], f: "froh" }],
  ["kopf", { r: ["wange", "offen"], l: ["wange", "offen"], f: "panik", mouth: "oh", y: 18 }], ["fluester", { r: ["mund", "flach"], f: "schelm", lean: 5, tilt: 6 }], ["uhr", { l: ["uhr", "faust"], f: "muede", gx: -0.4, gy: 1, nod: 2, mouth: "zu" }, { beard: 1 }], ["salut", { r: ["salut", "flach", 0], f: "ernst", mouth: "ernst" }],
  ["wut", { l: ["huefte", "faust"], r: ["zaehl", "eins"], f: "wut", mouth: "mittel" }], ["trauer", { r: ["runter", "locker"], l: ["runter", "locker"], f: "sorge", mouth: "traurig", nod: 2, y: 16 }], ["breit", { r: ["breit", "offen"], l: ["breit", "offen"], f: "staun", mouth: "gross" }], ["helm", { r: ["like", "daumen"], f: "froh" }, { helmet: 0 }],
  ["schulter", { r: ["schulter", "flach"], l: ["schulter", "flach"], f: "sorge", hy: 12 }], ["reiben", { r: ["reib", "flach"], l: ["reib", "flach"], f: "schelm" }], ["skeptisch", { r: ["huefte", "faust"], f: "skeptisch", mouth: "ernst", turn: -4 }], ["geld", { r: ["zaehl", "pinz"], f: "schelm", fs: 100, y: 30 }],
];
export const ActorTest: React.FC = () => (
  <svg width={2500} height={2900} style={{ background: "#DCEBFA" }}>
    {P.map(([n, p, o], i) => <g key={n} transform={`translate(${250 + (i % 5) * 500},${620 + Math.floor(i / 5) * 620}) scale(0.68)`}><ellipse rx={190} ry={18} fill="rgba(40,40,70,0.14)" /><PandaActor id={n} s={still(p)} {...o} /><text x={-300} y={-790} fontSize={40} fontFamily="sans-serif">{n}</text></g>)}
    {Object.entries(SIGN).map(([n, g], i) => <g key={n} transform={`translate(${110 + i * 190},2780) scale(1.05)`}><Hand h={{ T: g[0], I: g[1], M: g[2], R: g[3], P: g[4], A: g[5], S: g[6] }} /><text x={-50} y={60} fontSize={26} fontFamily="sans-serif">{n}</text></g>)}
  </svg>
);
