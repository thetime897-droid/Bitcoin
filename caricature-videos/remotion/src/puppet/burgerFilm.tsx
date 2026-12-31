// „Der 1-Euro-Burger“: Regiebuch des Pandas + Schrift (Bilder aus film_burger.py)
import React from "react";
import data from "../generated/burger.json";
import { film, buch } from "./FilmShort";
import { An, BLAU, Kurs, Quelle, Schild, Titel, W, Zahl, zaehl } from "./filmText";
import { cl } from "./graphics";

const B = buch(data), { E, ST, neu, g, roh, wob, hop, H, L } = B;
// 1 Preisschild: träumt vom Burger, das Schild schlägt ein, Schreck, zeigt auf den Preis
neu(0, { r: ["kinn", "faust"], l: H, f: "froh", gx: 0.2, gy: 0.3, tilt: 4 });
roh(0.12, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", gx: 0.2, gy: 0.7, tilt: -7, y: 20 }); hop(0.14, 60, 0.3);
roh(0.62, { r: ["wange", "offen"], l: ["wange", "offen"], f: "staun", gx: 0.35, gy: 0.8, tilt: -3, nod: 2 });
neu(E.einen, { r: ["wange", "offen"], l: H, f: "schelm", tilt: 4, gx: 0.4, gy: 0.7 });
g(E.gekostet, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "froh", tilt: -3 });
// 2 der Burger frisst den Schein: jeder Biss ein Zucken
neu(ST.biss.t0, { r: ["zaehl", "eins"], l: H, f: "ernst", lean: 2, gy: 0.5 });
const BI = [E.zeigt + 0.14, E.deinem + 0.12, E.geld + 0.18, E.passiert + 0.24];
g(BI[0], { r: ["wange", "offen"], l: ["wange", "offen"], f: "staun", gx: 0.4, gy: 0.9, tilt: 3 }); BI.forEach((t, i) => hop(t, 22 + 8 * i, 0.24));
g(BI[1] + 0.02, { r: ["kopf", "offen"], l: ["wange", "offen"], f: "sorge", gx: 0.2, gy: 0.95, tilt: -4 });
g(BI[2] + 0.02, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", gx: 0.1, gy: 0.95, tilt: 5 });
// 3 Theke 2006: wirft den Hunderter hinüber
neu(ST.theke.t0, { r: ["zeig", "eins", -40], l: H, f: "froh", turn: 3, gx: 0.7, gy: -0.8 });
g(E.du - 0.02, { r: ["vorn", "eins"], l: H, f: "schelm", lean: 2 });
g(E.n100 - 0.18, { r: ["hoch", "offen"], l: H, f: "froh", turn: 3, gx: 0.7, gy: -0.6 });
g(E.zu, { r: ["jubel", "faust"], l: H, f: "begeistert", turn: 2, gx: 0.6, gy: -0.4 }); hop(E.zu + 0.05, 36, 0.3);
// 4 hundert Stück
neu(ST.hundert.t0, { r: ["zeig", "eins", -20], l: H, f: "froh", turn: 3, gx: 0.7, gy: -0.2 });
g(E.n1002 - 0.05, { r: ["jubel", "offen"], l: ["jubel", "offen"], f: "begeistert", gx: 0.3, gy: -0.8 }); hop(E.n1002, 70, 0.4); hop(E.cheeseburger2 + 0.1, 54, 0.36);
// 5 heute 2,50 €: das Schild dreht sich über ihm
neu(ST.teuer.t0, { r: ["kinn", "faust"], l: H, f: "neutral", gx: 0.2, gy: -0.9, tilt: 3 });
roh(E.n250 + 0.12, { r: ["wange", "offen"], l: ["wange", "offen"], f: "panik", gx: 0.2, gy: -0.9, tilt: -5, y: 24 }); hop(E.n250 + 0.14, 50, 0.32);
g(E.euro3 + 0.1, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "sorge", tilt: 4 });
// 6 sechzig sind weg
neu(ST.vierzig.t0, { r: ["zeig", "eins", -10], l: H, f: "neutral", turn: 3, gx: 0.6, gy: -0.6 });
g(E.nur + 0.08, { r: ["wange", "offen"], l: H, f: "staun", turn: 2, gx: 0.5, gy: -1, nod: -2 });
g(E.n40, { r: ["hoch", "offen"], l: ["hoch", "offen"], f: "sorge", gx: 0.4, gy: -1, nod: -2 }); hop(E.n40 + 0.1, 60, 0.34); hop(E.burger + 0.1, 60, 0.34);
g(E.n60, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", gx: 0.4, gy: -0.8 }); wob(E.n60, E.weg + 0.4, "gx", 0.6, 1.4);
// 7 unterm Kopfkissen: stolz, dann müde
neu(ST.kissen_zu.t0, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "neutral" });
g(E.beklaut, { r: ["stopp", "eins"], l: H, f: "schelm", tilt: 4 }); wob(E.beklaut, E.beklaut + 0.5, "ra2", 9, 3);
g(E.lag, { r: ["wange", "flach"], l: ["brust", "flach"], f: "stolz", tilt: 7, lidL: 0.35, lidR: 0.35 });
g(E.sicher, { r: ["wange", "flach"], l: ["wange", "flach"], f: "froh", tilt: 9, lidL: 0.75, lidR: 0.75 }); wob(E.sicher, E.zumindest, "tilt", 2, 0.7);
// 8 das Kissen geht hoch
neu(ST.kissen_auf.t0, { r: ["zeig", "flach", -10], l: H, f: "neutral", turn: 3, gx: 0.8, gy: -0.2 });
roh(E.dachtest, { r: ["zeig", "eins", 10], l: ["kopf", "offen"], f: "staun", turn: 3, gx: 0.8, gy: -0.1 }); hop(E.dachtest, 46, 0.3);
g(E.das + 0.02, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", turn: 2, gx: 0.8, gy: 0 });
// 9 Inflation: erst der Korb, dann direkt zu dir
neu(ST.korb.t0, { r: ["zeig", "eins", -40], l: H, f: "neutral", gx: 0.5, gy: -0.9 });
g(E.teurer - 0.05, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "sorge", tilt: -4 });
g(E.prinzip - 0.05, { r: ["zaehl", "eins"], l: H, f: "ernst", lean: 3, tilt: 3 });
g(E.inflation, { r: ["praes", "offen"], l: ["praes", "offen"], f: "ernst" });
// 10 Weltkugel
neu(ST.globus.t0, { r: ["stopp", "eins"], l: H, f: "schelm", lean: 3 });
g(E.wenn, { r: ["zeig", "eins", -40], l: H, f: "froh", turn: 3, gx: 0.8, gy: -0.9 });
g(E.n20062, { r: ["zeig", "eins", -28], l: H, f: "schelm", turn: 3, gx: 0.8, gy: -0.7 });
g(E.gelandet + 0.2, { r: ["hoch", "daumen"], l: H, f: "froh", tilt: 3, gx: 0.6, gy: -0.5 });
g(E.über, { r: ["zeig", "flach", -24], l: H, f: "staun", turn: 3, gx: 0.8, gy: -0.6 }); wob(E.über, E.weltweit + 0.4, "gx", 0.3, 1.2);
// 11 Chart: Blick und Finger folgen dem Kurs
neu(ST.aufstieg.t0, { r: ["zeig", "eins", -44], l: H, f: "neutral", turn: 2, gx: -0.6, gy: -1, nod: -2 });
g(E.n567, { r: ["zeig", "eins", -48], l: H, f: "staun", turn: 3, gx: 0.2, gy: -1, nod: -3 });
g(E.euro6 - 0.08, { r: ["jubel", "offen"], l: ["jubel", "offen"], f: "begeistert", gx: 0.6, gy: -0.9 }); hop(E.euro6, 84, 0.44); hop(E.euro6 + 0.6, 56, 0.36);
g(E.vorkosten, { r: ["stopp", "eins"], l: H, f: "schelm", tilt: 3 });
// 12 das Hochhaus schießt hoch
neu(ST.turm.t0, { r: ["zeig", "flach", 0], l: H, f: "neutral", turn: 3, gx: 0.8, gy: 0.2 });
roh(E.jetzt2 + 0.16, { r: ["wange", "offen"], l: ["wange", "offen"], f: "panik", lean: -6, gx: 0.7, gy: -0.8 }); hop(E.jetzt2 + 0.12, 74, 0.38);
neu(E.das3 + 0.1, { r: ["kratz", "offen"], l: H, f: "staun", tilt: -5, gx: 0.7, gy: -1, nod: -3 }); wob(E.das3, E.sind, "ra2", 5, 3);
g(E.n226 - 0.04, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "begeistert", gx: 0.6, gy: -1, nod: -3 }); hop(E.n226 + 0.05, 60, 0.4);
// 13 Vergleich: steht auf dem kleinen Regal, dann direkt zu dir
neu(ST.vergleich.t0, { r: ["zeig", "eins", 40], l: H, f: "neutral", gx: 0.1, gy: 0.9 });
roh(E.oder + 0.12, { r: ["zeig", "flach", -10], l: H, f: "staun", turn: 3, gx: 0.9, gy: -0.5 }); hop(E.oder + 0.08, 44, 0.3);
g(E.n200, { r: ["zeig", "eins", -34], l: H, f: "staun", turn: 3, gx: 0.9, gy: -0.8 });
g(E.gleiches, { r: ["praes", "offen"], l: ["praes", "offen"], f: "skeptisch", gx: 0 });
g(E.keine - 0.05, { r: ["stopp", "eins"], l: H, f: "ernst", lean: 2, tilt: 3 }); wob(E.keine, E.anlageberatung + 0.5, "ra2", 9, 2.6);
// 14 das schlimmste Jahr
neu(ST.absturz.t0, { r: ["brust", "flach"], l: H, f: "ernst", lean: 2 });
g(E.schlimmsten, { r: ["zeig", "eins", -30], l: H, f: "sorge", turn: 3, gx: 0.6, gy: -0.8 });
roh(E.n38 + 0.02, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", lean: -9, y: 40, gx: 0.8, gy: 0 }); hop(E.n38 + 0.04, 60, 0.34);
neu(E.n38 + 0.5, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", gx: 0.8, gy: -0.3 });
// 15 ruhig bleiben, keine Garantie
neu(ST.nebel.t0, { r: ["brust", "flach"], l: H, f: "neutral", lidL: 0.2, lidR: 0.2 });
g(E.ruhig, { r: ["brust", "flach"], l: ["brust", "flach"], f: "froh", lidL: 0.9, lidR: 0.9, y: -8 });
g(E.niemand2, { r: H, l: ["zeig", "eins", -34], f: "skeptisch", turn: -3, gx: -0.7, gy: -0.7 });
g(E.garantiert, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "skeptisch", tilt: -4 });
// 16 jetzt du
neu(ST.frage.t0, { r: ["vorn", "eins"], l: H, f: "froh", lean: 3 });
g(E.früher, { r: H, l: ["zeig", "flach", -4], f: "schelm", turn: -2, gx: -0.7, gy: 0.6 });
g(E.einen3, { r: ["zeig", "flach", -4], l: H, f: "froh", turn: 2, gx: 0.7, gy: 0.6 });
g(E.heute2, { r: ["wange", "offen"], l: ["wange", "offen"], f: "staun", gx: 0.1, gy: 0.9 });
g(E.unbezahlbar, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "skeptisch", tilt: 5 });

const Grafik: React.FC<{ t: number; K: any }> = ({ t, K }) => {
  const z = (n: string) => ({ a: ST[n].t0 + 0.12, b: ST[n].t1 - 0.22 }), th = z("theke"), h = z("hundert"), v = z("vierzig"), kz = z("kissen_zu"), ka = z("kissen_auf"), ko = z("korb"), gl = z("globus"), au = z("aufstieg"), tu = z("turm"), ve = z("vergleich"), ab = z("absturz"), ne = z("nebel"), rest = 100 - Math.round(60 * cl((t - E.nur) / (E.weg - E.nur)));
  return <>
    <Titel t={t} a={E.einen - 0.02} b={ST.hook.t1 - 0.24} s={96}>Cheeseburger: <W t={t} a={E.euro - 0.05}>1 €</W></Titel>
    <Titel t={t} a={ST.biss.t0 + 0.12} b={ST.biss.t1 - 0.22} s={100}>Wo ist mein <W t={t} a={E.geld - 0.05}>Geld?</W></Titel>
    <Titel t={t} {...th} s={94}>100 € im Jahr <W t={t} a={th.a + 0.1}>2006</W></Titel>
    <Titel t={t} {...h} s={94}><W t={t} a={h.a} c={BLAU}>{zaehl(t, E.bekommst, E.cheeseburger2 - E.bekommst, 0, 100)}</W> Cheeseburger</Titel>
    <Titel t={t} a={E.n250 - 0.02} b={ST.teuer.t1 - 0.22} s={118}>Heute: <W t={t} a={E.n250}>2,50 €</W></Titel><Quelle t={t} a={E.n250 + 0.2} b={ST.teuer.t1 - 0.22}>ungefähr, je nach Filiale</Quelle>
    <Titel t={t} {...v} s={116}>{t < E.nur ? "" : "Nur noch "}<W t={t} a={v.a + 0.05}>{rest}</W></Titel>
    <Titel t={t} {...kz} s={98}>Hier ist es <W t={t} a={E.sicher - 0.05} c={BLAU}>sicher</W></Titel><Titel t={t} a={E.dachtest - 0.02} b={ka.b} s={118}><W t={t} a={E.dachtest - 0.05}>Von wegen!</W></Titel>
    <Titel t={t} {...ko} s={106}>Das ist <W t={t} a={E.inflation - 0.05}>Inflation</W></Titel><Quelle t={t} a={E.teurer} b={ko.b}>Alle Preise zusammen: rund 50 % höher als 2006</Quelle>
    <Titel t={t} a={E.im - 0.05} b={gl.b} s={108}>Im <W t={t} a={E.msci}  c={BLAU}>MSCI World</W></Titel><Quelle t={t} a={E.über} b={gl.b}>1.249 Firmen, Stand November 2026</Quelle>
    <Titel t={t} {...au} s={112}>Daraus: <W t={t} a={E.wären2} c={BLAU}>{zaehl(t, E.wären2, E.euro6 - E.wären2, 100, 567)} €</W></Titel><Quelle t={t} a={au.a + 0.3} b={au.b}>MSCI World in Euro, je Balken ein Jahr, vor Kosten und Steuern</Quelle>
    <An t={t} a={au.a + 0.05} b={au.b - 0.45} k={K.j06}><Schild t="2006" /></An><An t={t} a={E.euro6 - 0.3} b={au.b - 0.45} k={K.j26}><Schild t="2026" /></An><An t={t} a={E.euro6 - 0.02} b={au.b} k={K.kurs567} dx={0} dy={-10}><Kurs t="567 €" /></An>
    <Titel t={t} {...tu} s={94}><W t={t} a={E.burger3} c={BLAU}>{t < E.n226 ? "567 € in" : zaehl(t, E.n226, 0.8, 40, 226)}</W> Cheeseburger</Titel><Quelle t={t} a={E.n226 + 0.3} b={tu.b}>567 € geteilt durch 2,50 €</Quelle>
    <Titel t={t} a={ve.a} b={E.keine - 0.2} s={118}>40 oder <W t={t} a={E.n200 - 0.05} c={BLAU}>226?</W></Titel><Titel t={t} a={E.keine} b={ve.b} s={96} platte>Keine <W t={t} a={E.anlageberatung - 0.05}>Anlageberatung</W></Titel>
    <An t={t} a={ve.a + 0.1} b={E.keine - 0.2} k={K.r40} dy={-182} s={0.88}><Schild t="40" u="unterm Kopfkissen" /></An><An t={t} a={E.n200} b={E.keine - 0.2} k={K.r226} dy={-506} s={0.88}><Schild t="226" u="im MSCI World" /></An>
    <Titel t={t} a={ab.a} b={E.n38 - 0.2} s={104}>Das <W t={t} a={E.schlimmsten - 0.05}>schlimmste</W> Jahr</Titel><Titel t={t} a={E.n38} b={ab.b} s={124}>2008: <W t={t} a={E.n38}>−38 %</W></Titel><Quelle t={t} a={ab.a + 0.3} b={ab.b}>MSCI World in Euro, je Balken ein Jahr</Quelle>
    {([["a08", "2008", E.ging], ["a09", "2009", E.n38 + 0.6], ["a10", "2010", E.n38 + 0.82]] as const).map(([k, j, a]) => <An key={k} t={t} a={a} b={ab.b} k={K[k]} dy={22} s={0.8}><Schild t={j} /></An>)}
    <Titel t={t} a={ne.a} b={E.niemand2 - 0.2} s={118}>Ruhig <W t={t} a={E.ruhig - 0.05} c={BLAU}>bleiben</W></Titel><Titel t={t} a={E.niemand2} b={ne.b} s={118}>Keine <W t={t} a={E.garantiert - 0.05}>Garantie</W></Titel>
    <Titel t={t} a={ST.frage.t0 + 0.12} s={88}>Was war bei dir <W t={t} a={E.einen3 - 0.05}>1 €?</W></Titel>
  </>;
};
export const Burger = film("burger", data, B, Grafik);
