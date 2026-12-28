// Info-Grafiken „Kuba-Angriff“: eine Aussage je Moment. Regierungsangaben sind als solche beschriftet.
import React from "react";
import { C, Pill, Pop, Src, Tx, cl, eo } from "./graphics";
import { ST } from "./kubaActs";

const RED = "#E2434F", BLUE = "#2F6FDB", GRUEN = "#12A66E", GK = 0.98;
const Big: React.FC<{ s: number; c?: string; children: React.ReactNode }> = ({ s, c = C.ink, children }) => <Tx y={0} s={s} c={c} halo={s * 0.16} ls={1}>{children}</Tx>;
type G = { t: number; E: Record<string, number>; K: any };
const T: React.FC<{ t: number; a: number; b?: number; s: number; children: React.ReactNode }> = ({ t, a, b, s, children }) => <Pop t={t} a={a} b={b} x={500} y={346}><Big s={s}>{children}</Big></Pop>;
const Q: React.FC<{ t: number; a: number; b: number; y?: number; children: string }> = ({ t, a, b, y = 446, children }) => <g transform={`translate(-40,${y - 856})`}><Src t={t} a={a} b={b}>{children}</Src></g>;
const R: React.FC<{ children: React.ReactNode; c?: string }> = ({ children, c = RED }) => <tspan fill={c}>{children}</tspan>;
const e = (r: string) => ST[r].t1 - 0.18;
export const KubaGraphics: React.FC<G> = ({ t, E }) => { const n = Math.round(40 * eo(cl((t - E.nurK) / (E.vierz + 0.35 - E.nurK)))); return <g transform={`translate(540,-36) scale(${GK}) translate(-500,0)`}>
  <Pop t={t} a={E.kuba0 - 0.02} b={e("karte")} x={500} y={378}><rect x={-411} y={-97} width={840} height={212} rx={26} fill="rgba(17,19,24,0.2)" /><rect x={-420} y={-106} width={840} height={212} rx={26} fill="#fff" stroke={C.ink} strokeWidth={8} /><Tx y={2} s={116} ls={2}>KUBA-<R>ANGRIFF</R></Tx></Pop>
  <T t={t} a={E.boerse - 0.05} b={E.dax - 0.2} s={118}>BÖRSE ZUCKT <R c={BLUE}>KAUM</R></T>
  <T t={t} a={E.dax} b={e("boerse")} s={122}>DAX LEICHT IM <R c={GRUEN}>PLUS</R></T><Q t={t} a={E.dax + 0.2} b={e("boerse")}>Stand 28. Dezember, vormittags</Q>
  <T t={t} a={E.werft - 0.05} b={e("hafen")} s={118}>HAFEN VON <R>HAVANNA</R></T>
  <T t={t} a={E.dort + 0.05} b={E.unabh - 0.15} s={124}>DROHNEN-<R>WERFT?</R></T><Pop t={t} a={E.dort} b={E.unabh - 0.15} x={500} y={458}><Pill w={520} c={BLUE} s={42} h={78}>Angabe der USA</Pill></Pop>
  <T t={t} a={E.bestaetigt - 0.05} b={e("beweis")} s={112}>NICHT <R>BESTÄTIGT</R></T>
  <T t={t} a={E.bruch - 0.05} b={E.opfer - 0.2} s={88}>„BRUCH DES <R c={BLUE}>VÖLKERRECHTS“</R></T><Q t={t} a={E.bruch} b={E.opfer - 0.2}>sagt die Regierung Kubas</Q>
  <T t={t} a={E.opfer - 0.02} b={e("antwort")} s={128}>OPFER <R>UNKLAR</R></T>
  <T t={t} a={E.blockieren - 0.05} b={E.im - 0.12} s={128}>ÖL <R>BLOCKIERT</R></T>
  <T t={t} a={E.mai - 0.02} b={e("blockade")} s={128}>MAI: <R>TANK LEER</R></T><Q t={t} a={E.waren} b={e("blockade")}>laut Kubas Energieministerium</Q>
  <T t={t} a={E.bis - 0.05} b={e("strom")} s={104}>BIS ZU <R>20 STUNDEN</R> AUS</T><Q t={t} a={E.stunden} b={e("strom")}>laut Auswärtigem Amt</Q>
  <T t={t} a={E.warum - 0.05} b={E.nurK - 0.25} s={128}>WARUM SO <R c={BLUE}>RUHIG?</R></T>
  <T t={t} a={E.nurK} b={E.welt - 0.1} s={112}>KUBA: <R>{n}.000</R> FÄSSER</T><Q t={t} a={E.vierz} b={E.welt - 0.1}>Förderung pro Tag, gerundet</Q>
  <T t={t} a={E.hundert - 0.05} b={E.fass - 0.25} s={110}>WELT: <R c={BLUE}>100 MILLIONEN</R></T>
  <T t={t} a={E.fass - 0.05} b={e("fass")} s={140}><R>1</R> VON 2.500</T>
  <T t={t} a={E.weitere - 0.05} b={E.schlaegt - 0.2} s={96}>KEINE WEITEREN <R c={BLUE}>GEPLANT</R></T><Pop t={t} a={E.weitere + 0.1} b={E.schlaegt - 0.2} x={500} y={458}><Pill w={420} c={BLUE} s={42} h={78}>sagt Trump</Pill></Pop>
  <T t={t} a={E.schlaegt - 0.05} b={E.was - 0.15} s={120}>BEI <R>GEGENSCHLAG?</R></T>
  <T t={t} a={E.was + 0.05} s={106}><R c={BLUE}>REDEN</R> ODER <R>ANGRIFF?</R></T>
</g>; };
