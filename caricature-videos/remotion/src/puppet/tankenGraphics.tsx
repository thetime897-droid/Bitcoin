// Schrift „Tanken“: eine kurze Schlagzeile je Aussage, darunter bei Bedarf Quelle oder Hinweis
import React from "react";
import { ST } from "./tankenActs";
import { Hand } from "./PandaActor";
import { cl, eo } from "./graphics";
import { BLUE, Q, RED, T, W } from "./textNews";

const sm = (u: number) => { const q = cl(u); return q * q * (3 - 2 * q); }, mix = (a: number, b: number, u: number) => a + (b - a) * u;
/** Pandahand ganz nah: greift den Tankdeckel (Punkt aus tank_kappe.py je Bild), schraubt ihn zu und wieder auf */
const Griff: React.FC<{ t: number; E: Record<string, number>; K: any }> = ({ t, E, K }) => {
  const a = E.zuab - 0.62, b = E.aufbis + 0.5; if (!K.kappe || t < a || t > b) return null;
  const da = sm((t - a) / 0.5) * (1 - sm((t - E.aufbis - 0.06) / 0.4)), zu = sm((t - E.zuab + 0.16) / 0.14) * (1 - sm((t - E.aufbis + 0.02) / 0.12)), S = 1.9;
  const r = (p: number, q: number) => cl((t - p) / (q - p)), u = r(E.zuab, E.zubis) - r(E.aufab, E.aufbis), dreh = Math.sin(cl((u - 0.36) / 0.64) * Math.PI * 3) * 24, w = -38 + dreh;      // Handgelenk dreht hin und her, wie beim echten Zuschrauben
  const rad = (w * Math.PI) / 180, X = K.kappe[0] + (1 - da) * 520, Y = K.kappe[1] + (1 - da) * 760, wx = X - Math.sin(rad) * 140 * S, wy = Y + Math.cos(rad) * 140 * S, ex = 1240, ey = 2060, d = `M${wx},${wy} Q${mix(wx, ex, 0.42) + 30},${mix(wy, ey, 0.6)} ${ex},${ey}`;
  return <g style={{ filter: "drop-shadow(-10px 26px 20px rgba(4,6,10,.5))" }}><path d={d} fill="none" stroke="#0c0c0e" strokeWidth={96 * S} /><path d={d} fill="none" stroke="#232327" strokeWidth={84 * S} /><path d={d} fill="none" stroke="#3a3a41" strokeWidth={5} transform={`translate(${-30 * S},${-8 * S})`} />
    <g transform={`translate(${wx},${wy}) rotate(${w}) scale(${S})`}><Hand h={{ T: mix(1, 0.85, zu), I: mix(1, 0.62, zu), M: mix(1, 0.6, zu), R: mix(1, 0.56, zu), P: mix(1, 0.5, zu), A: mix(-52, -34, zu), S: mix(0.75, 0.55, zu) }} /></g></g>; };
/** fünf Werktage, der aktuelle leuchtet */
const Tage: React.FC<{ t: number; a: number[]; b: number }> = ({ t, a, b }) => { const o = cl((t - a[0] + 0.3) / 0.15) * (1 - cl((t - b) / 0.2)); if (o <= 0) return null; const n = a.filter((x) => t >= x).length - 1;
  return <foreignObject x={0} y={418} width={1000} height={84}><div style={{ height: 84, display: "flex", gap: 10, justifyContent: "center", alignItems: "center", opacity: o }}>{["Mo", "Di", "Mi", "Do", "Fr"].map((x, i) => <span key={x} style={{ fontFamily: "Inter", fontWeight: 800, fontSize: 33, width: 86, textAlign: "center", padding: "10px 0 12px", borderRadius: 10, color: i === n ? "#fff" : "#12151B", background: i === n ? RED : "rgba(255,255,255,.93)", transform: `scale(${i === n ? 1 + 0.12 * Math.exp(-6 * (t - a[i])) : 1})` }}>{x}</span>)}</div></foreignObject>; };

export const TankenGraphics: React.FC<{ t: number; E: Record<string, number>; K: any }> = ({ t, E, K }) => {
  const e = (r: string) => ST[r].t1 - 0.2, S = (a: number, b: number, s: number, vor: string, wort: string, c = RED) => <T t={t} a={a} b={b} s={s}>{vor && <span>{vor}</span>}<W t={t} a={a} c={c}>{wort}</W></T>, Z = (a: number, b: number, x: string) => <Q t={t} a={a} b={b} y={460}>{x}</Q>;
  return <><Griff t={t} E={E} K={K} /><g transform="translate(40,0)">
    {S(-0.5, 1.2, 128, "", "Zu spät?")}
    {S(1.42, e("nacht"), 104, "3", "Tank-Tipps")}
    {S(E.erstens + 0.25, E.dez + 0.45, 112, "Rabatt", "endet")}
    {S(E.litern - 0.02, e("anzeige"), 108, "Du sparst", "8 Euro", BLUE)}
    {S(E.raet - 0.05, e("kalender"), 86, "Spätestens", "Mittwoch")}{Z(E.raet + 0.1, e("kalender"), "Rat vom ADAC")}
    {S(E.ist4 + 0.3, E.laut5 - 0.15, 104, "Noch", "halb voll?", BLUE)}{Z(E.lohnt - 0.05, E.laut5 - 0.15, "Dann keine Extrafahrt")}
    {S(E.laut5 + 0.7, e("tacho"), 92, "Schon vorher", "teurer?")}{Z(E.preise5 + 0.05, e("tacho"), "Laut ADAC möglich, Beispielpreis")}
    {S(E.januar - 0.05, E.jederzeit - 0.3, 92, "12-Uhr-Regel", "weg")}{Z(E.januar + 0.1, E.jederzeit - 0.3, "ab 1. Januar, Beispielpreise")}
    {S(E.jederzeit - 0.05, E.drittens - 0.2, 98, "Teurer:", "jederzeit")}{Z(E.jederzeit + 0.1, E.drittens - 0.2, "ab 1. Januar, Beispielpreise")}
    {S(E.drittens + 0.06, e("mast"), 104, "Punkt 3:", "Deckel", BLUE)}
    {S(E.neue + 0.12, E.gilt - 0.02, 104, "Kommt", "später")}{Z(E.neue + 0.3, E.gilt - 0.02, "Spritpreisdeckel")}
    {S(E.gilt + 0.24, E.dazwischen - 0.02, 92, "Deckel ab", "6. Januar", BLUE)}{Z(E.zwoelf - 0.05, E.dazwischen - 0.02, "um 12 Uhr")}
    {S(E.dazwischen + 0.24, e("deckel"), 98, "Dazwischen:", "nichts")}{Z(E.weder - 0.05, e("deckel"), "kein Rabatt, kein Deckel")}
    {S(E.danach - 0.05, e("tanklager"), 98, "Kein", "fester Preis")}<Tage t={t} a={[E.obergrenze - 0.1, E.werktagen - 0.05, E.neu, E.berechnet + 0.15, E.richtet + 0.05]} b={e("tanklager")} />
    {S(E.autobahn - 0.05, e("autobahn"), 98, "Autobahn:", "höher")}{Z(E.hoeher - 0.05, e("autobahn"), "Obergrenze plus 35 Cent, Beispielpreise")}
    {S(E.riskieren + 0.1, 1e9, 112, "", "Bis 100.000 €")}{Z(E.riskieren + 0.25, 1e9, "Bußgeld bei Verstoß")}
  </g></>;
};
