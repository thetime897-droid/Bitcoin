// „Börsenbeben“: Regiebuch des Pandas + Schrift (eine große Welt aus film_boerse.py)
import React from "react";
import data from "../generated/boerse.json";
import { film, buch } from "./FilmShort";
import { An, BLAU, GRUEN, Quelle, Titel, W, zaehl } from "./filmText";

const B = buch(data), { E, ST, neu, g, roh, wob, hop, H } = B;
// Einstieg: die Börse bricht unter seinen Füßen weg, dann schießt ihn das Ölfass hoch
neu(0, { r: ["jubel", "offen"], l: ["jubel", "offen"], f: "froh", gx: 0, gy: 0 });
roh(0.03, { r: ["breit", "offen"], l: ["breit", "offen"], f: "panik", mouth: "oh", gx: 0, gy: 0.5, tilt: -9 }); hop(0.06, 34, 0.26); wob(0.1, 0.84, "ra2", 16, 5); wob(0.1, 0.84, "la2", 16, 5, 1.6);
roh(0.34, { r: ["breit", "offen", -18], l: ["breit", "offen", 14], f: "panik", mouth: "oh", gx: -0.4, gy: 0.6, tilt: 8, y: 30 });
roh(E.börsenbeben + 0.06, { r: ["ganzOben", "offen"], l: ["ganzOben", "offen"], f: "panik", mouth: "oh", gx: 0, gy: 0.4, tilt: -6 }); hop(E.börsenbeben + 0.03, 40, 0.26);
roh(E.börsenbeben + 0.36, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "sorge", mouth: "leid", gx: 0.6, gy: 0.3, tilt: 5, y: 34 });
roh(E.öl, { r: ["breit", "offen"], l: ["breit", "offen"], f: "staun", mouth: "oh", gx: 0, gy: 0.9, y: 40 });
roh(E.schießt + 0.08, { r: ["ganzOben", "offen"], l: ["ganzOben", "offen"], f: "panik", mouth: "oh", gx: 0, gy: -0.7, tilt: 5, y: 22 }); wob(E.schießt, E.n10, "ra2", 12, 4); wob(E.schießt, E.n10, "la2", 12, 4, 1.6);
g(E.n10 - 0.05, { r: ["breit", "offen", 10], l: ["breit", "offen", 10], f: "staun", mouth: "oh", gx: 0.2, gy: 0.9, tilt: 4 });
g(E.hoch - 0.24, { r: ["breit", "offen", -10], l: ["breit", "offen", -10], f: "sorge", mouth: "leid", gx: 0, gy: 0.5, y: 14 });
// Karte
neu(ST.karte.t0 + 0.15, { r: ["zeig", "eins", -40], l: H, f: "ernst", mouth: "leid", turn: 2, gx: 0.3, gy: -0.9 });
g(E.iran, { r: ["zeig", "flach", -44], l: H, f: "sorge", mouth: "leid", turn: 3, gx: 0.4, gy: -0.9 });
g(E.schwerste, { r: ["schulter", "offen", -14], l: H, f: "sorge", mouth: "leid", gx: 0.1, gy: -0.9 });
g(E.es, { r: H, l: H, f: "sorge", mouth: "leid", gx: 0, gy: 0.5, tilt: 3 });
// Hormus
neu(ST.hormus.t0 + 0.15, { r: H, l: ["zeig", "eins", -36], f: "ernst", turn: -3, gx: -0.6, gy: -0.9 });
g(E.fünftel, { r: ["zeig", "eins", -34], l: H, f: "staun", mouth: "leid", turn: 3, gx: 0.7, gy: -0.9 });
// Kurse
neu(ST.markt.t0 + 0.15, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "sorge", mouth: "leid", gx: -0.3, gy: -0.9 });
g(E.nasdaq, { r: H, l: ["zeig", "eins", -36], f: "sorge", mouth: "leid", turn: -3, gx: -0.7, gy: -0.9 });
g(E.nvidia, { r: ["stopp", "offen"], l: ["stopp", "offen"], f: "panik", mouth: "leid", gx: 0, gy: -0.9 });
roh(E.bitcoin, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", mouth: "leid", gx: 0.6, gy: -0.9, y: 18 }); hop(E.n5, 26, 0.36);
// Stopp
neu(ST.stopp.t0 + 0.15, { r: ["zeig", "eins", -40], l: H, f: "panik", mouth: "leid", turn: 2, gx: 0.2, gy: -0.9 });
roh(E.stopp - 0.06, { r: ["stopp", "offen"], l: H, f: "ernst", mouth: "leid", lean: 4 });
g(E.schau, { r: ["vorn", "eins"], l: H, f: "schelm", lean: 3, tilt: 3 });
// DAX 2026
neu(ST.dax.t0 + 0.15, { r: H, l: ["zeig", "eins", -36], f: "neutral", turn: -3, gx: -0.6, gy: -0.9 });
g(E.gleicher2, { r: ["schulter", "offen", -14], l: ["schulter", "offen", -14], f: "sorge", mouth: "leid", tilt: 4 });
g(E.verliert, { r: ["kopf", "flach"], l: H, f: "sorge", mouth: "leid", gx: -0.5, gy: -0.9 });
g(E.und3, { r: ["zeig", "eins", -34], l: H, f: "neutral", turn: 3, gx: 0.5, gy: -0.9 });
g(E.alles2, { r: ["jubel", "faust"], l: ["jubel", "faust"], f: "begeistert", gx: 0.5, gy: -0.8 }); hop(E.alles2 + 0.1, 32, 0.36);
// Juni 2025
neu(ST.juni.t0 + 0.15, { r: H, l: ["zeig", "eins", -34], f: "neutral", turn: -3, gx: -0.6, gy: -0.9 });
g(E.n22 - 0.1, { r: ["zaehl", "zwei"], l: H, f: "froh", lean: 2 });
// Ölpreis
neu(ST.preis.t0 + 0.15, { r: ["hoch", "eins"], l: H, f: "ernst", lean: 3 });
g(E.diesmal, { r: ["zeig", "eins", -36], l: H, f: "sorge", mouth: "leid", turn: 3, gx: 0.5, gy: -0.9 });
g(E.statt, { r: H, l: ["zeig", "eins", -36], f: "sorge", mouth: "leid", turn: -3, gx: -0.6, gy: -0.9 });
g(E.experten, { r: ["zeig", "eins", -36], l: H, f: "denk", gx: 0.5, gy: -0.9 });
roh(E.n100, { r: ["kopf", "offen"], l: ["kopf", "offen"], f: "panik", mouth: "leid", gx: 0.5, gy: -0.9, y: 14 });
// Schluss
neu(ST.ende.t0 + 0.2, { r: H, l: H, f: "sorge", mouth: "leid", turn: -2, gx: -0.7, gy: 0.3 });
g(E.richtig, { r: H, l: ["kopf", "offen"], f: "sorge", mouth: "leid", tilt: 4, gx: 0, gy: 0 }); wob(E.bitter, E.bitter + 2, "la2", 5, 2);

const RO = "#C4161C";
const Wort: React.FC<{ t: string; c?: string; s?: number; u?: string; uc?: string }> = ({ t, c = "#fff", s = 44, u, uc }) => <g fontFamily="Inter" fontWeight={800} textAnchor="middle"><text fontSize={s} fill={c}>{t}</text>{u && <text y={36} fontSize={28} fill={uc ?? c}>{u}</text>}</g>;
const Schild: React.FC<{ t: string }> = ({ t }) => <g><rect x={-t.length * 12 - 16} y={-25} width={t.length * 24 + 32} height={50} rx={10} fill={BLAU} /><text y={12} textAnchor="middle" fontFamily="Inter" fontWeight={800} fontSize={34} fill="#fff">{t}</text></g>;
const ruck = (t: number, a: number, h: number) => (t > a ? h * Math.exp(-6 * (t - a)) * Math.sin(40 * (t - a)) : 0);
const Grafik: React.FC<{ t: number; K: any }> = ({ t, K }) => {
  const b = (n: string) => ST[n].t1 - 0.3;
  return <>
    <g transform={`translate(${ruck(t, 0.03, 7) + ruck(t, E.börsenbeben + 0.02, 10)},${ruck(t, 0.05, 5) + ruck(t, E.börsenbeben + 0.04, 7)})`}><Titel t={t} a={-0.4} b={E.hoch - 0.2} s={124}><W t={t} a={E.börsenbeben - 0.1}>Börsenbeben?</W></Titel></g>{t < E.hoch - 0.2 && <text x={540} y={246} textAnchor="middle" fontFamily="Inter" fontWeight={800} fontSize={32} fill="#12151B">Nach dem Angriff auf den Iran · Kurse vom Wochenende</text>}
    <An t={t} a={E.n10 - 0.1} b={E.hoch - 0.2} k={K.oel} dy={18}><Wort t="+10 %" s={58} u="Wochenende" /></An>
    <Titel t={t} a={E.usa} b={E.es - 0.2} s={104}>Angriff auf <W t={t} a={E.iran}>Iran</W></Titel><Quelle t={t} a={E.usa + 0.2} b={b("karte")}>Nacht zum Samstag, Karte schematisch</Quelle><An t={t} a={E.israel - 0.1} b={E.es - 0.1} k={K.isr}><Schild t="Israel" /></An><An t={t} a={E.usa} b={E.es - 0.1} k={K.usa}><Schild t="USA" /></An><Titel t={t} a={E.es} b={b("karte")} s={104}>Es gibt Tote</Titel>
    <Titel t={t} a={E.genau} b={E.ein - 0.2} s={92}>Straße von Hormus</Titel><Titel t={t} a={E.ein} b={b("hormus")} s={100}><W t={t} a={E.fünftel}>1/5</W> des Öls der Welt</Titel><Quelle t={t} a={E.floss} b={b("hormus")}>Transport vor dem Krieg</Quelle>
    <Titel t={t} a={E.börse} b={b("markt")} s={104}>Die Börse <W t={t} a={E.zittert}>zittert</W></Titel><Quelle t={t} a={E.nasdaq} b={b("markt")}>Kurse im Wochenendhandel, 2. Januar</Quelle>
    {(["Nasdaq", "Nvidia", "Bitcoin"] as const).map((n, i) => <React.Fragment key={n}><An t={t} a={[E.nasdaq, E.nvidia, E.bitcoin][i] + 0.1} b={b("markt") + 0.1} k={K[`n${i}`]} dy={-16}><Wort t={n} c="#12151B" s={36} /></An><An t={t} a={[E.n2, E.n3, E.n5][i] - 0.05} b={b("markt") + 0.1} k={K[`m${i}`]} dy={46}><Wort t={["−2 %", "−3 %", "−5 %"][i]} c={RO} s={48} /></An></React.Fragment>)}
    <Titel t={t} a={E.also} b={E.stopp - 0.16} s={100}>Alles verkaufen?</Titel><Titel t={t} a={E.stopp} b={b("stopp")} s={130}><W t={t} a={E.stopp + 0.02}>Stopp</W></Titel>
    <Titel t={t} a={E.ende} b={E.verliert - 0.2} s={108}>Februar <W t={t} a={E.n2026} c={BLAU}>2026</W></Titel><Titel t={t} a={E.verliert} b={E.und3} s={108}>DAX: <W t={t} a={E.fast}>−11,8 %</W></Titel><Titel t={t} a={E.und3 + 0.2} b={b("dax")} s={100}>Alles <W t={t} a={E.alles2} c={GRUEN}>wieder drin</W></Titel><Quelle t={t} a={E.verliert} b={b("dax")}>Stand je Woche, Februar bis Mai 2026</Quelle>
    <An t={t} a={E.ende + 0.1} b={E.verliert - 0.1} k={K.d0} dx={367} dy={128}><Wort t={zaehl(t, E.februar, 0.9, 24000, 25284)} c="#0C8A4C" s={92} /><g transform="translate(0,58)"><Wort t="DAX vor dem Angriff" c="#12151B" s={36} /></g></An><An t={t} a={E.n12 - 0.1} b={b("dax")} k={K.tief} dx={0} dy={48}><Wort t="−11,8 %" c={RO} s={42} /></An>
    <Titel t={t} a={E.juni} b={E.spuk - 0.2} s={112}>Juni <W t={t} a={E.n2025} c={BLAU}>2025</W></Titel><Titel t={t} a={E.spuk} b={b("juni")} s={100}>Nach <W t={t} a={E.n22} c={GRUEN}>2 Tagen</W> vorbei</Titel><Quelle t={t} a={E.juni + 0.2} b={b("juni")}>Ölpreis Brent vor und nach dem US-Angriff</Quelle>
    {(["77 $", "71 $", "67 $"] as const).map((n, i) => <An key={n} t={t} a={[E.juni, E.spuk, E.n22][i] + 0.2} b={b("juni") + 0.1} k={K[`k${i}`]} dy={-96}><Wort t={n} s={44} u={["Fr", "Mo", "Di"][i]} /></An>)}
    <Titel t={t} a={E.aber} b={E.diesmal - 0.2} s={100}>Wichtiges <W t={t} a={E.detail}>Detail</W></Titel><Titel t={t} a={E.diesmal} b={E.experten - 0.2} s={100}>Öl war <W t={t} a={E.teuer}>schon teuer</W></Titel><Titel t={t} a={E.experten} b={b("preis")} s={112}><W t={t} a={E.n100}>100 $</W> möglich</Titel><Quelle t={t} a={E.diesmal + 0.2} b={E.experten - 0.1}>Brent je Fass, letzter Kurs vor dem Angriff</Quelle><Quelle t={t} a={E.experten + 0.1} b={b("preis")}>Prognose, kein aktueller Kurs</Quelle>
    <An t={t} a={E.aber + 0.45} b={b("preis")} k={K.p90}><Wort t={t > E.n100 + 0.2 ? "100 $" : `${zaehl(t, E.aber + 0.15, 0.6, 0, 90)} $`} s={50} u={t > E.n100 + 0.2 ? "möglich" : "31. Dez."} /></An><An t={t} a={E.n73 - 0.1} b={b("preis")} k={K.p73}><Wort t="73 $" s={50} u="Feb. 2026" /></An>
    <Titel t={t} a={E.dann2} s={104}>Tanken wird <W t={t} a={E.bitter - 0.3}>teuer</W></Titel><An t={t} a={E.tanke} k={K.oel100} dy={6}><Wort t="100 $" s={50} u="möglich" /></An>
  </>;
};
const weg = (a: number, b: number) => ({ a, b, from: 0, to: 800, c: 360, band: true });
export const Boerse = film("boerse", data, B, Grafik, { walks: [weg(E.hoch + 0.16, E.usa + 0.3), weg(E.tote + 0.26, E.genau + 0.26), weg(E.welt + 0.24, E.börse + 0.34), weg(E.n5 + 0.85, E.jetzt2 + 0.2), weg(E.an2 + 0.12, E.ende + 0.53), weg(E.drin + 0.16, E.juni + 0.22), weg(E.vorbei + 0.24, E.jetzt3 + 0.18), weg(E.möglich + 0.3, E.an3 + 0.16)] });
