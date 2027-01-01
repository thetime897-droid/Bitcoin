// „0 € Gewinn, 527 € Steuer“: Regiebuch des Pandas + Schrift (Bilder aus film_steuer.py)
import React from "react";
import data from "../generated/steuer.json";
import { film, buch } from "./FilmShort";
import { An, BLAU, GRUEN, Kurs, KURSGRUEN, Quelle, ROT, Titel, W, Zahl, zaehl } from "./filmText";

const B = buch(data), { E, ST, neu, g, roh, wob, hop, H, L } = B;
// 1 Stempel: freut sich noch, dann knallt es
neu(0, { r: ["jubel", "faust"], l: ["jubel", "faust"], f: "begeistert", gx: 0.1, gy: 0.5 });
roh(0.17, { r: ["wange", "offen"], l: ["wange", "offen"], f: "panik", gx: 0.2, gy: 0.9, tilt: -6, y: 32 }); hop(0.2, 62, 0.3);
roh(0.64, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "staun", gx: 0.2, gy: 0.9, tilt: -3 });
neu(E.gewinn - 0.04, { r: ["wange", "offen"], l: H, f: "sorge", gx: 0.1, gy: 0.8, tilt: 4 });
g(E.zahlst, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", gx: 0.8, gy: 0.6, tilt: -4 });
g(E.n500 + 0.1, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "sorge", tilt: 5 });
// 2 drei Dinge
neu(ST.gesetz.t0, { r: ["schulter", "offen", -14], l: H, f: "skeptisch", tilt: -4 });
g(E.geltendes, { r: ["zeig", "flach", -10], l: H, f: "neutral", turn: 3, gx: 0.8, gy: 0.2 });
g(E.n3 - 0.12, { r: ["zaehl", "drei"], l: H, f: "ernst", lean: 3 }); wob(E.n3, E.dinge + 0.4, "ra2", 5, 2.6);
g(E.musst + 0.05, { r: ["vorn", "eins"], l: H, f: "ernst", lean: 3, tilt: 3 });
// 3 der Kurs fällt
neu(ST.verlust.t0, { r: ["zeig", "eins", -34], l: H, f: "neutral", turn: 3, gx: 0.3, gy: -1, nod: -2 });
g(E.verlierst, { r: ["wange", "offen"], l: H, f: "sorge", turn: 3, gx: 0.7, gy: -0.7 });
roh(E.n3000 + 0.36, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", gx: 0.8, gy: -0.2, y: 26 }); hop(E.n3000 + 0.36, 50, 0.32);
neu(E.euro3 + 0.1, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "sorge", gx: 0.8, gy: -0.3, tilt: 4 });
// 4 die Waage gleicht sich aus
neu(ST.null.t0, { r: ["zeig", "eins", -20], l: H, f: "sorge", turn: 3, gx: 0.8, gy: -0.3 });
g(E.n30002, { r: ["hoch", "daumen"], l: H, f: "froh", gx: 0.1, gy: -1, nod: -2 }); hop(E.n30002 + 0.1, 40, 0.3);
g(E.unterm, { r: ["praes", "offen"], l: ["praes", "offen"], f: "denk", gx: 0.5, gy: -0.8 }); wob(E.unterm, E.nichts, "gx", 0.6, 0.8);
g(E.nichts - 0.04, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "skeptisch", tilt: 5, y: -8 });
// 5 der Verlust zählt nicht: zerbricht
neu(ST.sperre.t0, { r: ["brust", "flach"], l: H, f: "neutral" });
g(E.moment - 0.04, { r: ["stopp", "offen"], l: H, f: "ernst", lean: 3 });
g(E.aktienverluste, { r: ["zeig", "eins", -24], l: H, f: "skeptisch", turn: 3, gx: 0.8, gy: -0.4 });
roh(E.zählen + 0.02, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", lean: -8, gx: 0.8, gy: -0.3, y: 20 }); hop(E.zählen, 76, 0.38);
neu(E.zählen + 0.5, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", gx: 0.7, gy: 0 });
g(E.aktiengewinne, { r: ["wange", "offen"], l: H, f: "sorge", gx: 0.3, gy: -0.9, tilt: -4 });
// 6 die Rechnung: steht auf dem roten Balken
neu(ST.bon.t0, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "sorge" });
g(E.selbst, { r: H, l: ["zeig", "eins", -14], f: "neutral", turn: -3, gx: -0.8, gy: -0.1 });
g(E.freibetrag, { r: H, l: ["zeig", "eins", -20], f: "skeptisch", turn: -3, gx: -0.7, gy: -0.2 });
g(E.n527 - 0.05, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "sorge", gx: 0, gy: 0.9, tilt: 3 }); hop(E.n527 + 0.02, 34, 0.3);
g(E.euro5, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "panik", tilt: -4 });
// 7 Karlsruhe
neu(ST.gericht.t0, { r: ["stopp", "eins"], l: H, f: "ernst", lean: 3 });
roh(E.achtung + 0.02, { r: ["wange", "offen"], l: ["wange", "offen"], f: "panik", lean: -7, gx: 0.7, gy: -0.6, y: 20 }); hop(E.achtung, 80, 0.4);
neu(E.das2, { r: ["zeig", "eins", -40], l: H, f: "staun", turn: 3, gx: 0.6, gy: -0.9, nod: -2 });
g(E.verfassungswidrig, { r: ["jubel", "faust"], l: H, f: "froh", gx: 0.2, gy: -0.3 }); hop(E.verfassungswidrig + 0.1, 40, 0.34);
// 8 gleicher Verlust, andere Steuer
neu(ST.fonds.t0, { r: H, l: ["zeig", "flach", -40], f: "neutral", turn: -2, gx: -0.7, gy: -1, nod: -2 });
g(E.aktienfonds, { r: ["zeig", "flach", -40], l: H, f: "neutral", turn: 2, gx: 0.7, gy: -1, nod: -2 });
g(E.diese3, { r: ["praes", "offen"], l: ["praes", "offen"], f: "skeptisch", gx: 0 }); wob(E.diese3, E.nicht + 0.5, "gx", 0.8, 0.9);
g(E.fehlt, { r: ["stopp", "eins"], l: H, f: "ernst", lean: 2, tilt: 3 }); wob(E.fehlt, E.grund, "ra2", 8, 1.6);
// 9 der Haken: gilt bis Ende 2027
neu(ST.kalender.t0, { r: ["zaehl", "eins"], l: H, f: "ernst", lean: 2 });
g(E.haken, { r: ["zeig", "eins", -20], l: H, f: "skeptisch", turn: 3, gx: 0.8, gy: -0.4 });
g(E.weiter + 0.05, { r: ["zeig", "eins", -36], l: H, f: "staun", turn: 3, gx: 0.8, gy: -0.8, nod: -2 }); wob(E.weiter, E.ende + 0.3, "gy", 0.25, 3.2);
g(E.n2027, { r: ["zeig", "eins", -30], l: H, f: "ernst", turn: 3, gx: 0.8, gy: -0.5 });
g(E.n2027 + 1.0, { r: ["schulter", "offen", -14], l: H, f: "sorge", tilt: 4 });
// 10 bester Fall
neu(ST.frei.t0, { r: ["zaehl", "eins"], l: H, f: "ernst", lean: 2 });
g(E.neues, { r: ["zeig", "flach", 20], l: H, f: "froh", gx: 0.4, gy: 0.9 });
g(E.besten, { r: ["kinn", "faust"], l: H, f: "froh", gx: 0.3, gy: 0.8, tilt: 4 });
g(E.fällt + 0.02, { r: ["jubel", "offen"], l: ["jubel", "offen"], f: "begeistert", gx: 0.1, gy: 0.4 }); hop(E.fällt + 0.04, 70, 0.4); hop(E.komplett + 0.1, 54, 0.36);
// 11 schlechtester Fall
neu(ST.etf.t0, { r: ["wange", "offen"], l: H, f: "sorge" });
g(E.trifft, { r: ["zeig", "flach", -40], l: H, f: "sorge", turn: 2, gx: 0.7, gy: -1, nod: -2 });
roh(E.etfs, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", gx: 0.6, gy: -0.9, y: 18 }); hop(E.etfs, 56, 0.34);
// 12 der Verlust bleibt
neu(ST.vortrag.t0, { r: ["hoch", "daumen"], l: H, f: "froh", tilt: 3 });
g(E.deine, { r: ["zeig", "eins", -60], l: H, f: "neutral", gx: 0.1, gy: -1, nod: -3 });
g(E.nicht2 - 0.05, { r: ["stopp", "eins"], l: H, f: "schelm", lean: 2 }); wob(E.nicht2, E.weg2 + 0.3, "ra2", 10, 2.8);
g(E.sie2, { r: ["zeig", "eins", -44], l: H, f: "froh", turn: 2, gx: 0.6, gy: -0.9, nod: -2 });
g(E.du7, { r: ["zeig", "eins", -30], l: H, f: "froh", turn: 3, gx: 0.8, gy: -0.7 });
g(E.verrechnen, { r: ["jubel", "faust"], l: H, f: "begeistert", turn: 2, gx: 0.8, gy: -0.7 }); hop(E.verrechnen + 0.1, 26, 0.34);
// 13 deine Meinung
neu(ST.meinung.t0, { r: ["brust", "flach"], l: H, f: "ernst" });
g(E.klare, { r: ["vorn", "eins"], l: H, f: "ernst", lean: 3, tilt: 3 });
g(E.gerecht, { r: H, l: ["praesHoch", "offen"], f: "froh", turn: -2, gx: -0.7, gy: -0.3 });
g(E.abzocke - 0.03, { r: ["praesHoch", "offen"], l: ["praesHoch", "offen"], f: "schelm", tilt: 5 });

const Depot: React.FC<{ n: string; t: string; c: string }> = ({ n, t, c }) => <g fontFamily="Inter" fontWeight={800} textAnchor="middle"><rect x={-108} y={-62} width={216} height={124} rx={18} fill={c} /><text y={-18} fontSize={33} fill="#fff">{n}</text><text y={42} fontSize={58} fill="#fff">{t}</text></g>;
const Jahr: React.FC<{ j: string; t: string; c: string }> = ({ j, t, c }) => <g fontFamily="Inter" fontWeight={800} textAnchor="middle"><text fontSize={46} fill="#12151B">{j}</text><text y={44} fontSize={38} fill={c}>{t}</text></g>;
const Posten: React.FC<{ t: string; u: string[]; c: string }> = ({ t, u, c }) => <g fontFamily="Inter" fontWeight={800} textAnchor="middle"><text fontSize={42} fill={c}>{t}</text>{u.map((z, i) => <text key={i} y={42 + i * 34} fontSize={29} fill="#3C424E">{z}</text>)}</g>;
const RO = "#C4161C", GRAU = "#5B6472";
const Grafik: React.FC<{ t: number; K: any }> = ({ t, K }) => {
  const z = (n: string) => ({ a: ST[n].t0 + 0.12, b: ST[n].t1 - 0.22 }), ge = z("gesetz"), v = z("verlust"), nu = z("null"), s = z("sperre"), bo = z("bon"), gr = z("gericht"), f = z("fonds"), k = z("kalender"), fr = z("frei"), et = z("etf"), vo = z("vortrag"), tz = E.zählen + 0.1;
  return <>
    <Titel t={t} a={E.gewinn - 0.02} b={ST.hook.t1 - 0.40} s={90} platte>0 € Gewinn, <W t={t} a={E.n500 - 0.05}>527 € Steuer</W></Titel>
    <Titel t={t} a={ge.a} b={ge.b} s={128}>3 <W t={t} a={E.n3 - 0.05}>Dinge</W></Titel>
    <Titel t={t} {...v} s={104}>Aktien: <W t={t} a={E.verlierst}>{t < E.verlierst + 0.08 ? "0 €" : `−${zaehl(t, E.verlierst, E.n3000 + 0.34 - E.verlierst, 0, 3000)} €`}</W></Titel><Quelle t={t} a={v.a + 0.2} b={v.b}>Beispielkurs</Quelle><An t={t} a={E.n3000 + 0.36} b={v.b} k={K.marke} dx={-20} dy={62}><Kurs t="−3.000 €" c={RO} /></An>
    <Titel t={t} a={nu.a} b={nu.b} s={124}>Gewinn: <W t={t} a={E.nichts - 0.05}>0 €</W></Titel>
    <An t={t} a={E.gleichzeitig + 0.1} b={nu.b} k={K.minus} dy={-74}><Zahl t={`−${zaehl(t, E.gleichzeitig + 0.1, 0.65, 0, 3000)} €`} u="Aktien" c={RO} /></An><An t={t} a={E.n30002 - 0.06} b={nu.b} k={K.plus} dy={80}><Zahl t={`+${zaehl(t, E.n30002 - 0.06, 0.65, 0, 3000)} €`} u="Zinsen, Dividenden" c={KURSGRUEN} /></An>
    <Titel t={t} a={s.a} b={s.b} s={98}>Verlust <W t={t} a={E.zählen}>zählt nicht</W></Titel><Quelle t={t} a={E.nur} b={s.b - 0.4}>Aktienverluste nur gegen Aktiengewinne</Quelle>
    <An t={t} a={s.a + 0.1} b={s.b} k={K.minus} dy={-74}><Zahl t="−3.000 €" u="Aktien" c={t < tz ? RO : "#9A5A60"} weg={(t - tz) / 0.25} /></An><An t={t} a={s.a + 0.1} b={s.b} k={K.plus} dy={80}><Zahl t="+3.000 €" u="Zinsen, Dividenden" c={KURSGRUEN} /></An>
    <Titel t={t} a={bo.a} b={bo.b} s={108}>Trotzdem <W t={t} a={E.n527 - 0.05}>527 €</W></Titel><Quelle t={t} a={bo.a + 0.3} b={bo.b}>Beispiel: ledig, ohne Kirchensteuer. Der Aktienverlust zählt nicht</Quelle>
    <An t={t} a={E.zahlst2 + 0.15} b={bo.b} k={K.b1} dy={54}><Posten t="3.000 €" u={["Erträge"]} c={KURSGRUEN} /></An><An t={t} a={E.freibetrag + 0.2} b={bo.b} k={K.b2} dy={54}><Posten t="−1.000 €" u={["Freibetrag"]} c={GRAU} /></An><An t={t} a={E.rund + 0.02} b={bo.b} k={K.b3} dy={54}><Posten t="2.000 €" u={["bleiben"]} c={BLAU} /></An><An t={t} a={E.n527 + 0.28} b={bo.b} k={K.b4} dy={54}><Posten t="527,50 €" u={["Steuer"]} c={RO} /></An>
    <Titel t={t} a={E.das2 - 0.05} b={gr.b} s={92}>{t < E.verfassungswidrig - 0.05 ? "" : ""}<W t={t} a={E.verfassungswidrig - 0.05}>Verfassungswidrig</W></Titel><Quelle t={t} a={E.das2} b={gr.b}>Bundesverfassungsgericht, 17. November 2026</Quelle>
    <Titel t={t} a={f.a} b={f.b - 0.32} s={96}>Fonds: <W t={t} a={E.diese3 - 0.05} c={GRUEN}>0 € Steuer</W></Titel><Quelle t={t} a={E.diese3} b={f.b - 0.3}>gleicher Verlust, andere Steuer</Quelle>
    <An t={t} a={f.a + 0.5} b={f.b} k={K.h1}><Depot n="Aktien" t="527 €" c={RO} /></An><An t={t} a={E.aktienfonds + 0.4} b={f.b} k={K.h2}><Depot n="Aktienfonds" t="0 €" c={KURSGRUEN} /></An>
    <Titel t={t} a={k.a} b={E.gilt - 0.2} s={116}>Der <W t={t} a={E.haken - 0.05}>Haken</W></Titel><Titel t={t} a={E.gilt} b={k.b - 0.32} s={124} platte>Gilt <W t={t} a={E.weiter - 0.05}>weiter</W></Titel><Quelle t={t} a={E.längstens} b={k.b - 0.4} y={492}>längstens bis 31. Dezember 2027</Quelle>
    <Titel t={t} a={fr.a} b={E.besten - 0.2} s={100}>Neues <W t={t} a={E.gesetz - 0.05} c={BLAU}>Gesetz</W> nötig</Titel><Titel t={t} a={E.besten} b={fr.b} s={104}>Bester Fall: <W t={t} a={E.fällt} c={GRUEN}>0 €</W></Titel>
    <Titel t={t} {...et} s={96}>Schlecht: <W t={t} a={E.auch}>auch ETFs</W></Titel><Quelle t={t} a={et.a + 0.2} b={et.b}>nur eine Möglichkeit, noch nicht entschieden</Quelle>
    <An t={t} a={et.a + 0.1} b={et.b} k={K.h1}><Depot n="Aktien" t="527 €" c={RO} /></An><An t={t} a={et.a + 0.1} b={E.auch} k={K.h2}><Depot n="Aktienfonds" t="0 €" c={KURSGRUEN} /></An><An t={t} a={E.auch + 0.34} b={et.b} k={K.h2}><Depot n="ETF" t="527 €" c={RO} /></An>
    <Titel t={t} {...vo} s={118}>Verlust <W t={t} a={E.weg2 - 0.05} c={BLAU}>bleibt</W></Titel><Quelle t={t} a={E.sie2} b={vo.b}>Beispiel: Aktiengewinne in 2027 und 2028</Quelle>
    <An t={t} a={E.deine + 0.2} b={vo.b} k={K.j26} dy={52}><Jahr j="2026" t="−3.000 €" c={RO} /></An><An t={t} a={E.weiter2} b={vo.b} k={K.j27} dy={52}><Jahr j="2027" t={`−${zaehl(t, E.weiter2 + 0.3, 0.55, 3000, 2000)} €`} c={RO} /></An><An t={t} a={E.aktiengewinnen} b={vo.b} k={K.j28} dy={52}><Jahr j="2028" t={t < E.aktiengewinnen + 0.55 ? `−${zaehl(t, E.aktiengewinnen + 0.08, 0.5, 2000, 0)} €` : "0 €"} c={t < E.aktiengewinnen + 0.55 ? RO : KURSGRUEN} /></An>
    <An t={t} a={E.weiter2 + 0.5} b={vo.b} k={K.g27} dy={-22}><Zahl t="+1.000 €" c={KURSGRUEN} s={46} /></An><An t={t} a={E.aktiengewinnen + 0.3} b={vo.b} k={K.g28} dy={-22}><Zahl t="+2.000 €" c={KURSGRUEN} s={46} /></An>
    <Titel t={t} a={E.eine - 0.1} s={116}>Deine <W t={t} a={E.meinung - 0.05}>Meinung?</W></Titel>
  </>;
};
export const Steuer = film("steuer", data, B, Grafik);
