// „5 Geldtipps für 2027“: Regiebuch des Pandas + Schrift (eine große Welt aus film_tipps.py)
import React from "react";
import data from "../generated/tipps.json";
import { film, buch } from "./FilmShort";
import { An, BLAU, GRUEN, KURSGRUEN, Quelle, ROT, Titel, W, Zahl, zaehl } from "./filmText";

const B = buch(data), { E, ST, neu, g, roh, wob, hop, H } = B;
// Einstieg: Turm kippt
neu(0, { r: ["praesHoch", "offen"], l: H, f: "begeistert", gx: 0.7, gy: 0.6 });
roh(0.13, { r: ["wange", "offen"], l: ["wange", "offen"], f: "panik", gx: 0.5, gy: 0.9, tilt: -6, y: 30 }); hop(0.16, 60, 0.3);
roh(0.6, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "staun", gx: -0.2, gy: 0.9, tilt: -3 });
g(E.brauchst, { r: ["zaehl", "offen"], l: H, f: "ernst", lean: 3 });
g(E.letzte, { r: ["zeig", "eins", -30], l: H, f: "froh", turn: 3, gx: 0.8, gy: -0.6 });
g(E.n264, { r: ["jubel", "faust"], l: H, f: "begeistert", gx: 0.1, gy: -0.3 }); hop(E.n264 + 0.1, 44, 0.34);
// 5 Kosten
neu(ST.t5.t0 + 0.1, { r: ["zaehl", "offen"], l: H, f: "ernst", lean: 2 });
g(E.teure, { r: H, l: ["zeig", "eins", -34], f: "skeptisch", turn: -3, gx: -0.6, gy: -0.9 });
g(E.n02, { r: ["zeig", "eins", -34], l: H, f: "froh", turn: 3, gx: 0.6, gy: -0.9 });
g(E.nach, { r: ["kinn", "faust"], l: H, f: "denk", gx: 0.4, gy: -0.9 });
roh(E.n48000, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", gx: 0.5, gy: -0.9, y: 20 }); hop(E.n48000, 30, 0.36);
// 4 Zinsen
neu(ST.t4.t0 + 0.1, { r: ["stopp", "eins"], l: H, f: "ernst", lean: 3 });
g(E.zinsen, { r: H, l: ["zeig", "eins", -34], f: "neutral", turn: -3, gx: -0.7, gy: -0.9 });
g(E.einschalten, { r: H, l: ["zeig", "eins", -50], f: "froh", turn: -3, gx: -0.7, gy: -0.9, y: 10 });
g(E.sonst, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "sorge", tilt: 4 });
g(E.n250, { r: ["jubel", "faust"], l: ["jubel", "faust"], f: "begeistert", gx: 0.3, gy: -0.7 }); hop(E.n250 + 0.1, 30, 0.36);
// 3 Sparplan
neu(ST.t3.t0 + 0.1, { r: ["zaehl", "drei"], l: H, f: "neutral" });
g(E.keine, { r: ["stopp", "offen"], l: H, f: "ernst", lean: 2 });
g(E.kopf, { r: ["kopf", "flach"], l: H, f: "schelm", tilt: 5 });
g(E.fällt, { r: ["zeig", "eins", -34], l: H, f: "sorge", turn: 3, gx: 0.6, gy: -0.9 });
g(E.automatisch, { r: ["hoch", "daumen"], l: H, f: "froh", gx: 0.4, gy: -0.9 }); hop(E.anteile, 40, 0.34);
// 2 Altersvorsorgedepot
neu(ST.t2.t0 + 0.1, { r: ["zaehl", "zwei"], l: H, f: "neutral" });
g(E.n150, { r: ["zeig", "eins", -40], l: H, f: "neutral", turn: 3, gx: 0.4, gy: -0.9 });
g(E.n540, { r: ["jubel", "offen"], l: ["jubel", "offen"], f: "begeistert", gx: 0.1, gy: -0.8 }); hop(E.n540 + 0.1, 22, 0.36);
g(E.haken, { r: ["vorn", "eins"], l: H, f: "ernst", lean: 3, tilt: 3 });
g(E.bedingungen, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "skeptisch", tilt: 5 });
// 1 Freistellungsauftrag
neu(ST.t1.t0 + 0.1, { r: ["vorn", "eins"], l: H, f: "ernst", lean: 3 });
g(E.freistellungsauftrag, { r: ["zeig", "eins", -40], l: H, f: "froh", turn: 2, gx: 0.3, gy: -0.9 });
g(E.ohne2, { r: H, l: ["zeig", "eins", -34], f: "sorge", turn: -3, gx: -0.7, gy: -0.9 });
roh(E.weg, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", gx: -0.6, gy: -0.9, y: 14 }); g(E.ihm, { r: ["zeig", "eins", -34], l: H, f: "froh", turn: 3, gx: 0.7, gy: -0.9 });
g(E.n2000, { r: ["jubel", "faust"], l: ["jubel", "faust"], f: "begeistert", gx: 0.5, gy: -0.8 }); hop(E.n2000 + 0.1, 30, 0.36);
// Schritte
neu(ST.app.t0 + 0.1, { r: ["zaehl", "eins"], l: H, f: "froh" });
g(E.app, { r: ["zeig", "eins", -40], l: H, f: "neutral", turn: 2, gx: 0.3, gy: -0.9 });
g(E.fertig, { r: ["hoch", "daumen"], l: ["hoch", "daumen"], f: "begeistert" }); hop(E.fertig, 46, 0.34);
// Schluss
neu(ST.ende.t0 + 0.2, { r: ["vorn", "eins"], l: H, f: "ernst", lean: 3 });
g(E.n42, { r: H, l: ["haeng", "locker"], f: "ernst", turn: -3, gx: -0.8, gy: 0.7 });
g(E.viele, { r: ["vorn", "eins"], l: H, f: "schelm", lean: 3, tilt: 3 }); wob(E.etfs2, E.etfs2 + 2, "ra2", 6, 2);

const Wert: React.FC<{ t: string; u?: string; c?: string }> = ({ t, u, c = "#12151B" }) => <g fontFamily="Inter" fontWeight={800} textAnchor="middle"><text fontSize={44} fill={c}>{t}</text>{u && <text y={38} fontSize={30} fill="#3C424E">{u}</text>}</g>;
const Klein: React.FC<{ t: string; c: string; s?: number }> = ({ t, c, s = 36 }) => <text fontFamily="Inter" fontWeight={800} textAnchor="middle" fontSize={s} fill={c}>{t}</text>;
const Im: React.FC<{ t: string; u: string }> = ({ t, u }) => <><g transform="translate(0,-22)"><Klein t={u} c="#fff" s={27} /></g><g transform="translate(0,16)"><Klein t={t} c="#fff" s={t.length > 7 ? 30 : 34} /></g></>;      // Beschriftung im Balken, damit sie nie am Untertitel klebt
const RO = "#C4161C";
const Grafik: React.FC<{ t: number; K: any }> = ({ t, K }) => {
  const b = (n: string) => ST[n].t1 - 0.36, mon = (i: number, a: number, c: number, e: number) => <React.Fragment key={i}><An t={t} a={a + 0.2} b={e} k={K[`p${i}`]} dx={-5} dy={-14}><Klein t={["100 €", "67 €", "50 €", "40 €"][i]} c={RO} s={i ? 29 : 34} /></An><An t={t} a={c + 0.3} b={e} k={K[`a${i}`]} dy={-14}><Klein t={["2", "3", "4", "5"][i]} c={KURSGRUEN} s={54} /></An></React.Fragment>;
  return <>
    <Titel t={t} a={E.n5 - 0.1} b={E.n2027 + 0.48} s={118}>5 <W t={t} a={E.geldtipps} c={BLAU}>Geldtipps</W></Titel>
    <Titel t={t} a={E.kosten} b={E.nach - 0.2} s={112}>Kosten <W t={t} a={E.killen}>killen</W></Titel><Quelle t={t} a={E.kosten + 0.3} b={E.nach - 0.15}>zwei Beispiel-ETFs, gleicher Kurs</Quelle>
    <Titel t={t} a={E.nach} b={b("t5")} s={108}>{t < E.n48000 - 0.1 ? `${zaehl(t, E.nach, 0.95, 0, 30)} Jahre` : <W t={t} a={E.n48000 - 0.1}>{`−${zaehl(t, E.n48000 - 0.2, 0.75, 0, 48000)} €`}</W>}</Titel><Quelle t={t} a={E.nach + 0.1} b={b("t5")}>Beispiel: 200 € im Monat, 7 % vor Kosten</Quelle>
    <An t={t} a={E.fast} b={b("t5")} k={K.b15} dy={12}><Klein t="179.000 €" c="#fff" s={36} /></An><An t={t} a={E.fast} b={b("t5")} k={K.b02} dy={12}><Klein t="227.000 €" c="#fff" s={36} /></An><An t={t} a={E.n48000 + 0.25} b={b("t5")} k={K.rot} dy={13}><Klein t="−48.000 €" c="#fff" s={36} /></An>
    <Titel t={t} a={E.zinsen} b={E.n10000 - 0.2} s={104}>Zinsen <W t={t} a={E.einschalten} c={GRUEN}>einschalten</W></Titel><Titel t={t} a={E.n10000} b={E.n250 - 0.25} s={104}>10.000 € zu <W t={t} a={E.n25} c={BLAU}>2,5 %</W></Titel><Titel t={t} a={E.n250 - 0.05} b={b("t4")} s={112}><W t={t} a={E.n250} c={GRUEN}>{`+${zaehl(t, E.n250, 0.6, 0, 250)} €`}</W> im Jahr</Titel><Quelle t={t} a={E.n10000} b={b("t4")}>Beispielzins, vor Steuern</Quelle>
    <Titel t={t} a={E.das2} b={E.sparplan - 0.2} s={92}>Keine <W t={t} a={E.anlageberatung}>Anlageberatung</W></Titel><Titel t={t} a={E.sparplan} b={E.fällt - 0.2} s={96}>Sparplan an, <W t={t} a={E.kopf} c={BLAU}>Kopf aus</W></Titel><Titel t={t} a={E.fällt} b={b("t3")} s={96}>Kurs fällt, <W t={t} a={E.mehr} c={GRUEN}>mehr Anteile</W></Titel><Quelle t={t} a={E.sparplan} b={b("t3")}>Beispielkurs, 200 € im Monat</Quelle>
    {mon(0, E.keine, E.sparplan, b("t3") + 0.1)}{mon(1, E.fällt, E.kaufst, b("t3") + 0.1)}{mon(2, E.der3 + 0.1, E.automatisch, b("t3") + 0.1)}{mon(3, E.kurs + 0.1, E.automatisch + 0.38, b("t3") + 0.1)}
    <Titel t={t} a={E.altersvorsorge - 0.1} b={E.n150 - 0.2} s={84}><W t={t} a={E.altersvorsorge} c={BLAU}>Altersvorsorgedepot</W></Titel><Titel t={t} a={E.n150} b={E.der4 - 0.2} s={108}>150 € <W t={t} a={E.maximale} c={GRUEN}>im Monat</W></Titel><Quelle t={t} a={E.maximale} b={E.haken - 0.15}>so viel wird höchstens gefördert</Quelle>
    <Titel t={t} a={E.der4} b={E.haken - 0.15} s={108}>Staat: <W t={t} a={E.n540 - 0.05} c={BLAU}>+540 €</W></Titel><Titel t={t} a={E.haken} b={b("t2")} s={108}>Gebunden <W t={t} a={E.n65 - 0.1}>bis 65</W></Titel>
    <An t={t} a={E.n150 + 0.9} b={E.haken - 0.1} k={K.e2} dx={238}><Wert t="1.800 €" u="du" c={KURSGRUEN} /></An><An t={t} a={E.n540} b={E.haken - 0.1} k={K.z2} dx={232} dy={10}><Wert t="540 €" u="Staat" c={BLAU} /></An>
    <Titel t={t} a={E.wichtigste} b={E.dein - 0.1} s={112}>Der <W t={t} a={E.wichtigste + 0.1}>wichtigste</W></Titel><Titel t={t} a={E.freistellungsauftrag - 0.1} b={E.ohne2 - 0.1} s={84}><W t={t} a={E.freistellungsauftrag} c={GRUEN}>Freistellungsauftrag</W></Titel>
    <Titel t={t} a={E.ohne2} b={E.mit2 - 0.2} s={112}>Ohne: <W t={t} a={E.n2642}>−264 €</W></Titel><Titel t={t} a={E.mit2} b={E.bei3 - 0.2} s={112}>Mit: <W t={t} a={E.bleiben} c={GRUEN}>0 € Steuer</W></Titel><Titel t={t} a={E.bei3} b={b("t1")} s={112}>Paare: <W t={t} a={E.n2000} c={GRUEN}>2.000 €</W></Titel><Quelle t={t} a={E.ohne2} b={b("t1")}>1.000 € Gewinn, ohne Kirchensteuer</Quelle>
    <An t={t} a={E.von + 0.2} b={E.euro10 - 0.05} k={K.u1} dy={-62}><Im u="ohne" t={t > E.n2642 ? "736 €" : "1.000 €"} /></An><An t={t} a={E.ihm + 0.2} b={E.euro10 - 0.05} k={K.w1} dy={-72}><Im u="mit" t="1.000 €" /></An><An t={t} a={E.insgesamt + 0.4} b={E.euro10 - 0.05} k={K.w2} dy={-72}><Im u="Partner" t="+1.000 €" /></An>
    {([["app", "App öffnen"], ["steuern3", "Steuern"], ["freistellungsauftrag2", "Freistellungsauftrag"], ["betrag", "Betrag rein"], ["fertig", "Fertig"]] as const).map(([k, s], i, L) => <Titel key={k} t={t} a={E[k] - 0.05} b={i < 4 ? E[L[i + 1][0]] - 0.22 : b("app")} s={i === 2 ? 84 : 116}><W t={t} a={E[k]} c={i === 4 ? GRUEN : BLAU}>{s}</W></Titel>)}
    <Titel t={t} a={E.machs} s={112}>Bis <W t={t} a={E.n42 - 0.1}>4. Januar</W></Titel><Quelle t={t} a={E.steuern4} y={448}>dann wird die Vorabpauschale abgebucht</Quelle>
  </>;
};
export const Tipps = film("tipps", data, B, Grafik, { walks: ([[E.n2027 + 0.95, E.letzte - 0.1], [E.steuern + 0.56, E.kosten + 0.3], [E.euro2 + 0.08, E.n4 + 0.3], [E.nichtstun + 0.3, E.n3 + 0.3], [E.anteile + 0.06, E.n2 + 0.33], [E.n65 + 0.5, E.wichtigste + 0.05], [E.euro10 + 0.05, E.app + 0.1], [E.fertig + 0.26, E.direkt]] as const).map(([a, b]) => ({ a, b, from: 0, to: 800, c: 360, band: true })) });
