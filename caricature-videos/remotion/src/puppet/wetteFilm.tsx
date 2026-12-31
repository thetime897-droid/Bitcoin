// „Die Millionen-Wette“: Regiebuch des Pandas + Schrift (Bilder aus film_wette.py)
import React from "react";
import data from "../generated/wette.json";
import { film, buch } from "./FilmShort";
import { An, BLAU, GOLD, GRUEN, Kurs, Quelle, ROT, Schild, Titel, W, Zahl, zaehl } from "./filmText";

const B = buch(data), { E, ST, neu, g, roh, wob, hop, H, L } = B;
// 1 Wettschein: träumt vom Geld, der Schein knallt hin, Schreck, dann redet er mit dir
neu(0, { r: ["kinn", "faust"], l: H, f: "froh", gx: 0.2, gy: 0.8, tilt: 4, y: -100 });
roh(0.17, { r: ["wange", "offen"], l: ["wange", "offen"], f: "panik", gx: 0.1, gy: 0.7, tilt: -6, y: 34, nod: -2 }); hop(0.20, 60, 0.30);
roh(0.62, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "staun", gx: -0.4, gy: -0.3, tilt: -3 });
neu(E.kennen - 0.05, { r: ["stopp", "eins"], l: H, f: "ernst", lean: 3, tilt: 3 }); wob(E.kennen, E.kennen + 0.55, "ra2", 9, 3);
g(E.irgendjemandem - 0.02, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "skeptisch", tilt: -4 });
g(E.dein - 0.04, { r: ["vorn", "eins"], l: H, f: "ernst", lean: 4, tilt: 3 });
// 2 Wall Street: schaut dem Block nach, dann wachsen die Türme über ihn hinaus
neu(ST.wall.t0, { r: L, l: H, f: "neutral", gx: 0.8, gy: -0.9, turn: 3 });
g(E.buffett + 0.10, { r: ["zeig", "eins", 8], l: H, f: "froh", turn: 3, gx: 0.8, gy: 0.2 });
g(E.n2007, { r: ["zeig", "eins", -20], l: H, f: "staun", turn: 3, gx: 0.6, gy: -0.6 });
g(E.die - 0.10, { r: ["wange", "offen"], l: H, f: "staun", lean: -4, gx: -0.3, gy: -1, nod: -3 });
g(E.gesamte + 0.05, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", lean: -7, gx: 0.5, gy: -1, nod: -4 }); hop(E.gesamte, 46, 0.28);
g(E.street + 0.02, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", lean: -3, y: 34, gx: 0, gy: -1, nod: -4 });
g(E.heraus - 0.02, { r: ["huefte", "faust"], l: H, f: "ernst", lean: 2, y: -10, tilt: 3 });
// 3 einfach gegen teuer
neu(ST.einfach.t0, { r: ["zaehl", "eins"], l: H, f: "froh", lean: 2 });
g(E.ein - 0.02, { r: L, l: ["zeig", "flach", -20], f: "neutral", turn: -3, gx: -0.8, gy: -0.7 });
g(E.indexfonds, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "schelm", tilt: 4 });
g(E.schlägt - 0.02, { r: H, l: ["hoch", "daumen"], f: "stolz", tilt: -4, gx: 0 });
g(E.euren + 0.10, { r: ["zeig", "flach", -20], l: H, f: "staun", turn: 3, gx: 0.8, gy: -0.7 }); hop(E.teuren + 0.16, 26, 0.24);
g(E.n10 - 0.04, { r: ["zaehl", "offen"], l: ["zaehl", "offen"], f: "ernst", lean: 3 }); wob(E.n10, E.lang + 0.3, "ra2", 5, 2.4); wob(E.n10, E.lang + 0.3, "la2", 5, 2.4);
g(E.nach + 0.10, { r: ["kopf", "offen"], l: H, f: "sorge", turn: 3, gx: 0.7, gy: -0.9 });
// 4 die Unterschrift: gespannt, dann Handschlag-Freude
neu(ST.gilt.t0, { r: ["kinn", "faust"], l: H, f: "denk", gx: 0.4, gy: -0.9, tilt: 3 });
g(E.ein2 - 0.05, { r: ["wange", "offen"], l: H, f: "staun", gx: 0.5, gy: -0.9, tilt: -4 });
g(E.nimmt, { r: ["jubel", "faust"], l: H, f: "begeistert", gx: 0.2, gy: -0.5 }); hop(E.nimmt + 0.05, 46, 0.32);
// 5 fünf Fonds
neu(ST.fuenf.t0, { r: ["zaehl", "eins"], l: H, f: "neutral", gx: 0.2, gy: -0.8 });
g(E.n5 - 0.05, { r: ["zaehl", "offen"], l: H, f: "froh", tilt: 3 });
g(E.dahinter, { r: ["zeig", "flach", -40], l: H, f: "denk", turn: 2, gx: 0.6, gy: -0.9, nod: -2 });
g(E.n200 - 0.06, { r: ["kratz", "offen"], l: H, f: "staun", tilt: -5, gx: 0.3, gy: -1, nod: -2 }); wob(E.n200, E.hedgefonds2 + 0.4, "gx", 0.7, 1.7); wob(E.n200, E.hedgefonds2 + 0.5, "ra2", 5, 3.2);
// 6 Crash: freut sich über die grünen Balken, dann schlägt die rote Kerze ein
neu(ST.crash.t0, { r: ["zeig", "eins", -14], l: H, f: "froh", turn: 3, gx: 0.8, gy: -0.3 });
g(E.n2008, { r: ["jubel", "faust"], l: H, f: "begeistert", turn: 3, gx: 0.7, gy: -0.7 });
g(E.börse - 0.02, { r: ["zeig", "eins", -40], l: H, f: "staun", turn: 3, gx: 0.6, gy: -1, nod: -3 });
roh(E.kracht + 0.03, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", lean: -7, gx: 0.6, gy: 0, tilt: -6, y: 16 }); hop(E.kracht + 0.05, 95, 0.36);
neu(E.kracht + 0.52, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", lean: -4, y: 40, tilt: -5, lidL: 0.35, lidR: 0.35, gx: 0.5 });
g(E.buffett2 - 0.05, { r: ["mund", "offen"], l: H, f: "sorge", turn: 3, gx: 0.8, gy: 0.2, lean: 2 });
g(E.hinten - 0.05, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "sorge", tilt: 5 });
// 7 Runde 1
neu(ST.runde1.t0, { r: L, l: ["zeig", "eins", -40], f: "sorge", turn: -3, gx: -0.7, gy: -0.9 });
g(E.n52 + 0.05, { r: ["zeig", "flach", -40], l: H, f: "neutral", turn: 2, gx: 0.6, gy: -1, nod: -2 });
g(E.besser - 0.05, { r: ["schulter", "offen", -14], l: H, f: "skeptisch", tilt: 4 });
g(E.aber - 0.04, { r: ["stopp", "offen"], l: H, f: "schelm", lean: 4, tilt: 3 }); B.nah(E.aber - 0.02, E.aber + 0.53, 2);
// 8 zehn Jahre
neu(ST.kurse.t0, { r: ["zeig", "eins", -30], l: H, f: "neutral", turn: 3, gx: 0.2, gy: -0.9 }); wob(E.n102, E.rund, "gx", 0.4, 0.25, -1.5);
g(E.die4, { r: ["zeig", "eins", -34], l: H, f: "neutral", turn: 3, gx: 0.8, gy: -0.8 });
g(E.n36 + 0.1, { r: ["hoch", "daumen"], l: H, f: "froh", tilt: 3 });
g(E.buffetts, { r: ["mund", "offen"], l: H, f: "muede", tilt: 6, gx: 0 });
g(E.indexfonds2 - 0.06, { r: ["zeig", "eins", -40], l: H, f: "staun", turn: 3, gx: 0.5, gy: -1, nod: -2 });
g(E.n126 + 0.12, { r: ["jubel", "offen"], l: ["jubel", "offen"], f: "begeistert", gx: 0.5, gy: -0.7 }); hop(E.n126 + 0.2, 90, 0.44); hop(E.n126 + 0.85, 60, 0.36);
// 9 echtes Geld
neu(ST.geld.t0, { r: ["vorn", "eins"], l: H, f: "froh", lean: 3 });
g(E.aus + 0.02, { r: H, l: ["zeig", "eins", -10], f: "neutral", turn: -3, gx: -0.8, gy: -0.5 });
g(E.wurden, { r: H, l: ["zeig", "flach", -30], f: "froh", turn: -3, gx: -0.7, gy: -1, nod: -2 });
g(E.n13600 + 0.6, { r: ["schulter", "offen", -14], l: H, f: "neutral", tilt: 4 });
g(E.beim - 0.02, { r: ["zeig", "eins", -14], l: H, f: "neutral", turn: 3, gx: 0.8, gy: -0.4 });
g(E.rund2 - 0.04, { r: ["wange", "offen"], l: H, f: "staun", turn: 2, gx: 0.7, gy: -1, nod: -3 });
g(E.n22600 + 0.55, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "begeistert", gx: 0.4, gy: -1 }); hop(E.n22600 + 0.6, 70, 0.4);
// 10 Gebühren
neu(ST.gebuehr.t0, { r: ["zaehl", "eins"], l: H, f: "ernst", lean: 3 });
g(E.die5, { r: ["zeig", "eins", -30], l: H, f: "ernst", turn: 3, gx: 0.8, gy: -0.5 });
g(E.zahlst - 0.04, { r: ["vorn", "eins"], l: H, f: "ernst", lean: 3 });
g(E.jedes + 0.05, { r: ["zeig", "eins", -58], l: H, f: "sorge", gx: -0.4, gy: -1, nod: -2 }); wob(E.jedes, E.mies, "gx", 0.7, 0.9);
g(E.wenn, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "sorge", tilt: 5 });
// 11 Vorsicht
neu(ST.vorsicht.t0, { r: ["stopp", "offen"], l: H, f: "ernst", lean: 3 });
g(E.auch2, { r: H, l: ["zeig", "eins", -24], f: "neutral", turn: -3, gx: -0.8, gy: -0.8 });
roh(E.abstürzen + 0.04, { r: ["wange", "offen"], l: ["wange", "offen"], f: "panik", lean: 6, turn: -2, gx: -0.7, gy: -0.1, tilt: 5 }); hop(E.abstürzen + 0.06, 60, 0.3);
neu(E.hat - 0.02, { r: H, l: ["zeig", "eins", -16], f: "ernst", turn: -3, gx: -0.8, gy: -0.5 });
g(E.gezeigt, { r: ["stopp", "eins"], l: H, f: "ernst", lean: 3, tilt: 3 });
// 12 kein Versprechen
neu(ST.zukunft.t0, { r: ["zeig", "eins", -30], l: H, f: "neutral", turn: 3, gx: 0.3, gy: -0.9 });
g(E.kein - 0.05, { r: ["stopp", "eins"], l: H, f: "skeptisch", lean: 3, tilt: 5 }); wob(E.kein, E.versprechen + 0.45, "ra2", 11, 2.7);
g(E.für2, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "skeptisch", tilt: -4, y: -8 });
// 13 wem vertraust du
neu(ST.wem.t0, { r: ["vorn", "eins"], l: H, f: "neutral", lean: 3 });
g(E.dein2, { r: ["praes", "offen"], l: ["praes", "offen"], f: "neutral", gx: 0, gy: 0.6 });
g(E.profis2 - 0.05, { r: H, l: ["praesHoch", "offen"], f: "skeptisch", turn: -3, gx: -0.7, gy: 0.3, tilt: -4 });
g(E.lieber - 0.02, { r: ["praesHoch", "offen"], l: H, f: "froh", turn: 3, gx: 0.7, gy: 0.3, tilt: 4 });
g(E.etf - 0.05, { r: ["praesHoch", "offen"], l: ["praesHoch", "offen"], f: "schelm", tilt: 4 });

const Grafik: React.FC<{ t: number; K: any }> = ({ t, K }) => {
  const z = (n: string) => ({ a: ST[n].t0 + 0.12, b: ST[n].t1 - 0.22 }), w = z("wall"), e = z("einfach"), gi = z("gilt"), f = z("fuenf"), r1 = z("runde1"), q = z("kurse"), ge = z("geld"), gb = z("gebuehr"), v = z("vorsicht"), k = z("zukunft"), tk = E.kracht + 0.06;
  return <>
    <Titel t={t} a={E.du} b={ST.hook.t1 - 0.24} s={104}>Die <W t={t} a={E.du + 0.06}>Millionen-Wette</W></Titel>
    <Titel t={t} {...w} s={84} platte>Einer gegen <W t={t} a={E.wall - 0.1}>Wall Street</W></Titel>
    <Titel t={t} {...e} s={96} platte>Einfach gegen <W t={t} a={E.teuren - 0.05}>teuer</W></Titel><Quelle t={t} a={E.n10} b={e.b} y={492}>10 Jahre lang, nach allen Kosten</Quelle>
    <An t={t} a={E.stinknormaler} b={e.b} k={K.sockelL} dx={-14} dy={-84} s={0.8}><Zahl t="Indexfonds" u="500 Firmen" c={BLAU} s={42} /></An><An t={t} a={E.teuren} b={e.b} k={K.sockelR} dx={14} dy={-84} s={0.8}><Zahl t="Hedgefonds" u="teure Profis" c={GOLD} s={42} /></An>
    <Titel t={t} {...gi} s={98} platte>Wette <W t={t} a={E.nimmt} c={GRUEN}>angenommen</W></Titel>
    <Titel t={t} {...f} s={96}>Über 200 <W t={t} a={E.stecken}>Hedgefonds</W></Titel><Quelle t={t} a={E.wählte} b={f.b}>in 5 Profi-Fonds, die gegen ihn antreten</Quelle>
    <Titel t={t} a={ST.crash.t0 + 0.1} b={tk - 0.22} s={112}>Runde 1: <W t={t} a={E.n2008} c={BLAU}>2008</W></Titel><Quelle t={t} a={ST.crash.t0 + 0.3} b={tk - 0.22}>Beispielkurs</Quelle>
    <Titel t={t} a={tk} b={ST.crash.t1 - 0.22} s={124}>2008: <W t={t} a={tk}>−37 %</W></Titel><Quelle t={t} a={tk + 0.25} b={ST.crash.t1 - 0.22}>Indexfonds auf den S&P 500</Quelle>
    <Titel t={t} {...r1} s={112}>Runde 1: <W t={t} a={r1.a + 0.1}>hinten</W></Titel><Quelle t={t} a={r1.a + 0.2} b={r1.b}>Jahr 2008, nach allen Kosten</Quelle>
    <An t={t} a={r1.a + 0.25} b={r1.b} k={K.unten1} dy={-46}><Zahl t="−37 %" c="#fff" s={42} /></An><An t={t} a={r1.a + 0.25} b={r1.b} k={K.oben1} dx={-6} dy={-26}><Zahl t="Indexfonds" c={BLAU} s={32} /></An><An t={t} a={E.sind + 0.2} b={r1.b} k={K.oben5} dx={24} dy={-26}><Zahl t="5 Profi-Fonds im Schnitt" c={GOLD} s={32} /></An><An t={t} a={E.sind + 0.2} b={r1.b} k={K.unten5} dy={58}><Zahl t="−24 %" c={GOLD} s={52} /></An>
    <Titel t={t} a={q.a} b={E.buffetts - 0.1} s={118}>Profis: <W t={t} a={E.n36 - 0.05} c={GOLD}>+36 %</W></Titel><Quelle t={t} a={q.a + 0.2} b={E.buffetts - 0.1}>Schnitt der 5 Fonds nach 10 Jahren</Quelle>
    <Titel t={t} a={E.buffetts + 0.1} b={q.b} s={94}>Indexfonds: <W t={t} a={E.n126 - 0.05} c={BLAU}>+126 %</W></Titel><Quelle t={t} a={E.buffetts + 0.3} b={q.b}>S&P 500 in Dollar, je Balken ein Jahr</Quelle>
    <An t={t} a={q.a + 0.6} b={q.b} k={K.j08} dx={-84} dy={50} s={0.9}><Schild t="2008" /></An><An t={t} a={q.a + 0.65} b={q.b} k={K.j17} dx={40} dy={50} s={0.9}><Schild t="2017" /></An>
    <An t={t} a={E.n36 - 0.02} b={q.b} k={K.gold} dx={-20} dy={48} s={0.7}><Kurs t="+36 %" c={GOLD} /></An><An t={t} a={E.n126 + 0.3} b={q.b} k={K.blau} dx={-120} dy={-6} s={0.85}><Kurs t="+126 %" c={BLAU} /></An>
    <Titel t={t} a={ge.a} b={E.wurden + 0.1} s={108}>Aus <W t={t} a={E.n10000 - 0.05} c={BLAU}>10.000 $</W></Titel><Titel t={t} a={E.wurden + 0.32} b={E.beim - 0.12} s={108}>Profis: <W t={t} a={E.n13600 - 0.05} c={GOLD}>13.600 $</W></Titel><Titel t={t} a={E.beim + 0.1} b={ge.b} s={88}>Indexfonds: <W t={t} a={E.n22600 - 0.05} c={BLAU}>22.600 $</W></Titel>
    <Quelle t={t} a={E.wurden + 0.4} b={ge.b}>nach 10 Jahren, gerundet</Quelle>
    <An t={t} a={E.n13600} b={ge.b} k={K.stL} dy={-30} s={0.85}><Zahl t={`${zaehl(t, E.n13600, 0.7, 10000, 13600)} $`} c={GOLD} s={56} /></An><An t={t} a={E.n22600} b={ge.b} k={K.stR} dy={-30} s={0.85}><Zahl t={`${zaehl(t, E.n22600, 1.0, 10000, 22600)} $`} c={BLAU} s={56} /></An>
    <Titel t={t} {...gb} s={94}>Gebühren: <W t={t} a={E.jedes - 0.05}>jedes Jahr</W></Titel><Quelle t={t} a={E.wenn - 0.1} b={gb.b}>auch in schlechten Jahren</Quelle>
    <Titel t={t} {...v} s={92}>Auch <W t={t} a={E.indexfonds4 - 0.05}>Indexfonds</W> fallen</Titel><Quelle t={t} a={v.a + 0.3} b={v.b}>S&P 500, je Balken ein Jahr</Quelle>
    <An t={t} a={E.abstürzen + 0.12} b={v.b} k={K.v37}><Zahl t="−37 %" c="#fff" s={34} /></An><An t={t} a={E.hat} b={v.b - 0.4} k={K.v08} dy={18} s={0.75}><Schild t="2008" /></An>
    <Titel t={t} {...k} s={106}>Kein <W t={t} a={E.versprechen - 0.05}>Versprechen</W></Titel><Quelle t={t} a={E.sind2} b={k.b}>durchsichtig: niemand weiß, wie es weitergeht</Quelle>
    <An t={t} a={k.a + 0.6} b={k.b} k={K.z08} dy={-52} s={0.8}><Schild t="2008" /></An><An t={t} a={k.a + 0.65} b={k.b} k={K.z17} dy={-52} s={0.8}><Schild t="2017" /></An><An t={t} a={E.versprechen} b={k.b} k={K.frage} dy={50}><text textAnchor="middle" fontFamily="Inter" fontWeight={800} fontSize={140} fill="#12151B">?</text></An>
    <Titel t={t} a={ST.wem.t0 + 0.12} s={104}>Wem <W t={t} a={E.vertraust - 0.05}>vertraust</W> du?</Titel>
  </>;
};
export const Wette = film("wette", data, B, Grafik);
