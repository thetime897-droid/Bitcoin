// Schrift „Tanken“: eine kurze Schlagzeile je Aussage, darunter bei Bedarf Quelle oder Hinweis
import React from "react";
import { ST } from "./tankenActs";
import { BLUE, Q, RED, T, W } from "./textNews";

export const TankenGraphics: React.FC<{ t: number; E: Record<string, number>; K: any }> = ({ t, E }) => {
  const e = (r: string) => ST[r].t1 - 0.2, S = (a: number, b: number, s: number, vor: string, wort: string, c = RED) => <T t={t} a={a} b={b} s={s}>{vor && <span>{vor}</span>}<W t={t} a={a} c={c}>{wort}</W></T>, Z = (a: number, b: number, x: string) => <Q t={t} a={a} b={b} y={460}>{x}</Q>;
  return <g transform="translate(40,0)">
    {S(-0.5, 1.2, 128, "", "Zu spät?")}
    {S(1.42, e("nacht"), 104, "3", "Tank-Tipps")}
    {S(E.erstens + 0.25, E.dez + 0.45, 112, "Rabatt", "endet")}
    {S(E.litern - 0.02, e("anzeige"), 108, "Du sparst", "8 Euro", BLUE)}
    {S(E.raet - 0.05, e("kalender"), 86, "Spätestens", "Mittwoch")}{Z(E.raet + 0.1, e("kalender"), "Rat vom ADAC")}
    {S(E.ist4 + 0.3, E.laut5 - 0.15, 104, "Noch", "halb voll?", BLUE)}{Z(E.lohnt - 0.05, E.laut5 - 0.15, "Dann keine Extrafahrt")}
    {S(E.laut5 + 0.7, e("tacho"), 92, "Schon vorher", "teurer?")}{Z(E.preise5 + 0.05, e("tacho"), "Laut ADAC möglich, Beispielpreis")}
    {S(E.januar - 0.05, E.jederzeit - 0.3, 92, "12-Uhr-Regel", "weg")}{Z(E.januar + 0.1, E.jederzeit - 0.3, "ab 1. Januar, Beispielpreise")}
    {S(E.jederzeit - 0.05, 1e9, 98, "Teurer:", "jederzeit")}{Z(E.jederzeit + 0.1, 1e9, "ab 1. Januar, Beispielpreise")}
  </g>;
};
