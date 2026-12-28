// Info-Grafiken „Kuba-Angriff, reine News“: eine Aussage je Moment, Angaben von Regierungen sind als solche beschriftet.
import React from "react";
import { C, Pill, Pop, Src, Tx, cl, eo } from "./graphics";
import { ST } from "./kubanewsActs";

const RED = "#E2434F", BLUE = "#2F6FDB", GK = 0.98;
type G = { t: number; E: Record<string, number>; K: any };
const T: React.FC<{ t: number; a: number; b?: number; s: number; children: React.ReactNode }> = ({ t, a, b, s, children }) => <Pop t={t} a={a} b={b} x={500} y={346}><Tx y={0} s={s} c={C.ink} halo={s * 0.16} ls={1}>{children}</Tx></Pop>;
const Q: React.FC<{ t: number; a: number; b: number; children: string }> = ({ t, a, b, children }) => <g transform="translate(-40,-410)"><Src t={t} a={a} b={b}>{children}</Src></g>;
const P: React.FC<{ t: number; a: number; b?: number; w: number; children: string }> = ({ t, a, b, w, children }) => <Pop t={t} a={a} b={b} x={500} y={458}><Pill w={w} c={BLUE} s={42} h={78}>{children}</Pill></Pop>;
const R: React.FC<{ children: React.ReactNode; c?: string }> = ({ children, c = RED }) => <tspan fill={c}>{children}</tspan>;
const e = (r: string) => ST[r].t1 - 0.18;
export const KubanewsGraphics: React.FC<G> = ({ t, E }) => { const n = Math.round(140 * eo(cl((t - E.florida - 0.1) / (E.hundert + 0.2 - E.florida)))); return <g transform={`translate(540,-36) scale(${GK}) translate(-500,0)`}>
  <Pop t={t} a={E.kuba0 - 0.02} b={E.ersten - 0.12} x={500} y={378}><rect x={-411} y={-97} width={840} height={212} rx={26} fill="rgba(17,19,24,0.2)" /><rect x={-420} y={-106} width={840} height={212} rx={26} fill="#fff" stroke={C.ink} strokeWidth={8} /><Tx y={2} s={116} ls={2}>KUBA-<R>ANGRIFF</R></Tx></Pop>
  <T t={t} a={E.ersten + 0.12} b={e("karte")} s={104}>ZUM 1. MAL SEIT <R>1961</R></T>
  <T t={t} a={E.verk} b={E.praez - 0.25} s={112}>TRUMP <R>POSTET</R> ES</T>
  <T t={t} a={E.praez - 0.02} b={e("post")} s={122}>PRÄZISIONS<R>SCHLAG</R></T><Q t={t} a={E.gegen} b={e("post")}>Aussage von Trump, sinngemäß übersetzt</Q>
  <T t={t} a={E.getroffen - 0.05} b={e("hafen")} s={118}>HAFEN VON <R>HAVANNA</R></T>
  <T t={t} a={E.dort + 0.1} b={E.unabh - 0.15} s={124}>DROHNEN-<R>WERFT?</R></T><P t={t} a={E.laut} b={E.unabh - 0.15} w={400}>laut Trump</P>
  <T t={t} a={E.bestaetigt - 0.05} b={e("beweis")} s={112}>NICHT <R>BESTÄTIGT</R></T>
  <T t={t} a={E.washington - 0.05} b={E.florida - 0.15} s={122}>WARUM SO <R>NERVÖS?</R></T>
  <T t={t} a={E.florida + 0.02} b={e("naehe")} s={132}>NUR RUND <R>{n} KM</R></T>
  <T t={t} a={E.monaten - 0.05} b={E.blockade - 0.2} s={118}>DRUCK SEIT <R>MONATEN</R></T>
  <T t={t} a={E.blockade - 0.02} b={E.schiff - 0.25} s={128}>1. <R>ÖLBLOCKADE</R></T>
  <T t={t} a={E.schiff - 0.02} b={E.jetzt - 0.15} s={128}>2. <R>KRIEGSSCHIFF</R></T>
  <T t={t} a={E.jetzt + 0.05} b={e("schiffe")} s={140}>3. <R>ANGRIFF</R></T>
  <T t={t} a={E.bruch - 0.05} b={E.kontert - 0.18} s={88}>„BRUCH DES <R c={BLUE}>VÖLKERRECHTS“</R></T><Q t={t} a={E.bruch} b={E.kontert - 0.18}>sagt die Regierung Kubas</Q>
  <T t={t} a={E.kontert} b={e("kontert")} s={128}>KUBA <R>KONTERT</R></T><Q t={t} a={E.vaterland} b={e("kontert")}>Vize-Außenminister Fernández de Cossío</Q>
  <T t={t} a={E.kreml - 0.05} b={e("kreml")} s={118}>KREML <R>VERURTEILT</R></T>
  <T t={t} a={E.droht - 0.05} b={E.viel - 0.2} s={132}>TRUMP <R>DROHT</R></T>
  <T t={t} a={E.viel} b={E.weitere - 0.12} s={112}><R>VIEL STÄRKERER</R> SCHLAG</T>
  <T t={t} a={E.erwartet - 0.05} b={e("drohung")} s={104}>AKTUELL <R c={BLUE}>NICHTS GEPLANT</R></T><P t={t} a={E.erwartet + 0.1} b={e("drohung")} w={420}>sagt Trump</P>
  <T t={t} a={E.zwei - 0.05} b={E.schlaegt2 - 0.12} s={132}><R>2</R> OFFENE FRAGEN</T>
  <T t={t} a={E.schlaegt2 + 0.04} b={E.verhandelt - 0.25} s={128}><R>GEGENSCHLAG?</R></T>
  <T t={t} a={E.verhandelt - 0.05} b={e("waage")} s={132}>ODER <R c={BLUE}>REDEN?</R></T><P t={t} a={E.laut12} b={e("waage")} w={760}>Trump: Havanna will reden</P>
  <T t={t} a={E.verrueckt - 0.05} b={E.dass - 0.2} s={128}>EINFACH <R>VERRÜCKT</R></T>
  <T t={t} a={E.dass} s={112}>ER POSTET ES <R>SELBST</R></T><P t={t} a={E.dass + 0.15} w={500}>Was denkst du?</P>
</g>; };
