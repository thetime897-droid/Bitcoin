// Info-Grafiken „Super-KI“: eine Aussage je Moment, Quelle klein darunter. Vorschlag und Prognose sind als solche beschriftet.
import React from "react";
import { C, Pill, Pop, Tx } from "./graphics";
import { Big, Q } from "./bargeldGraphics";
import { ST } from "./superActs";

const GK = 0.98;
type G = { t: number; E: Record<string, number>; K: any };
const RED = "#E2434F", BLUE = "#2F6FDB";
const Karte: React.FC<{ kopf: string; s: number; children: string }> = ({ kopf, s, children }) => <g><rect x={-431} y={-111} width={880} height={254} rx={26} fill="rgba(17,19,24,0.2)" /><rect x={-440} y={-120} width={880} height={254} rx={26} fill="#fff" stroke={C.ink} strokeWidth={7} /><path d="M-440,-52 V-94 Q-440,-120 -414,-120 H414 Q440,-120 440,-94 V-52 Z" fill={RED} stroke={C.ink} strokeWidth={7} /><Tx y={-86} s={43} c="#fff" ls={3}>{kopf}</Tx><Tx y={42} s={s} ls={2}>{children}</Tx></g>;
const Zitat: React.FC<{ t: number; z: string[]; s: number }> = ({ t, z, s }) => <g transform={`rotate(${-1 + 0.5 * Math.sin(t * 5)})`}><path d="M-410,-112 H410 Q440,-112 440,-82 V82 Q440,112 410,112 H-410 Q-440,112 -440,82 V-82 Q-440,-112 -410,-112 Z" fill="#fff" stroke={C.ink} strokeWidth={8} />{z.map((q, i) => <Tx key={i} y={(i - (z.length - 1) / 2) * s * 1.22} s={s} c={i === z.length - 1 ? RED : C.ink} ls={1}>{q}</Tx>)}</g>;

const Start: React.FC<G> = ({ t, E }) => { const b = ST.start.t1 - 0.18, v = t - E.super, r = v > 0 ? Math.exp(-7 * v) : 0; return (<g>
  <Pop t={t} a={-2} b={b} x={500} y={392}><g transform={`rotate(${-2 + 1.6 * r * Math.sin(40 * v)}) scale(${1 + 0.07 * r})`}><Karte kopf="EILMELDUNG" s={158}>SUPER-KI?</Karte></g></Pop></g>); };
const Schach: React.FC<G> = ({ t, E }) => { const b = ST.schach.t1 - 0.18, m = E.zumind - 0.08; return (<g>
  <Pop t={t} a={E.ki} b={m} x={500} y={352}><Big s={128}>KLÜGER <tspan fill={RED}>ALS WIR?</tspan></Big></Pop>
  <Pop t={t} a={E.zumind + 0.02} b={b} x={500} y={352}><Big s={116}>IN EINIGEN <tspan fill={BLUE}>PUNKTEN</tspan></Big></Pop><Q t={t} a={E.zumind + 0.2} b={b} y={450}>so schreibt es OpenAI-Chef Sam Altman auf X</Q></g>); };
const Post: React.FC<G> = ({ t, E }) => { const b = ST.post.t1 - 0.18, m = E.dringend - 0.14; return (<g>
  <Pop t={t} a={E.tag - 0.04} b={m} x={500} y={344}><Big s={104}>1 TAG VOR <tspan fill={RED}>HEILIGABEND</tspan></Big></Pop>
  <Pop t={t} a={E.dringend - 0.02} b={b} x={500} y={344}><Big s={112} c={RED}>DRINGENDER MOMENT</Big></Pop></g>); };
const Bremse: React.FC<G> = ({ t, E }) => { const b = ST.bremse.t1 - 0.18; return (<g>
  <Pop t={t} a={E.fortschr - 0.05} b={b} x={500} y={340}><Big s={112}>KI-FORTSCHRITT</Big></Pop><Pop t={t} a={E.gebremst - 0.05} b={b} x={500} y={462}><Big s={128} c={RED}>GEBREMST</Big></Pop><Q t={t} a={E.gebremst + 0.25} b={b} y={566}>laut Altman aus eigenem Antrieb, ohne genaue Zahlen</Q></g>); };
const Behoerde: React.FC<G> = ({ t, E }) => { const b = ST.behoerde.t1 - 0.18, m = E.zitat - 0.05; return (<g>
  <Pop t={t} a={E.neue - 0.05} b={m} x={500} y={340}><Big s={122}>NEUE US-BEHÖRDE?</Big></Pop><Pop t={t} a={E.behoerde + 0.1} b={m} x={500} y={452}><Pill w={640} c={BLUE} s={42} h={78}>Vorschlag, kein Gesetz</Pill></Pop>
  <Pop t={t} a={E.menschen - 0.06} b={b} x={500} y={366}><Zitat t={t} s={74} z={["„Menschen die Kontrolle", "über die Zukunft“"]} /></Pop></g>); };
const Treppe: React.FC<G> = ({ t, E }) => { const b = ST.treppe.t1 - 0.18, m = E.dann - 0.12; return (<g>
  <Pop t={t} a={E.forscher - 0.05} b={m} x={500} y={344}><Big s={106}>WAS PASSIERT <tspan fill={RED}>2027?</tspan></Big></Pop>
  <Pop t={t} a={E.dann - 0.02} b={b} x={500} y={344}><Big s={104}>KI SCHLÄGT <tspan fill={RED}>FORSCHER?</tspan></Big></Pop><Q t={t} a={E.wahrsch} b={b} y={448}>Prognose des AI Futures Project, Stand November 2026</Q></g>); };
const Frage: React.FC<G> = ({ t, E }) => { const n = E.macht - 0.12; return (<g>
  <Pop t={t} a={E.andere} b={n} x={500} y={350}><Big s={124}>ANDERE ZWEIFELN</Big></Pop>
  <Pop t={t} a={E.macht - 0.02} x={500} y={350}><Big s={101}>MACHT DIR DAS <tspan fill={RED}>SORGEN?</tspan></Big></Pop><Pop t={t} a={E.frage} x={500} y={474}><Pill w={700} c={RED} s={44} h={84}>Schreib’s in die Kommentare</Pill></Pop></g>); };

export const SuperGraphics: React.FC<G> = (p) => <g transform={`translate(540,-36) scale(${GK}) translate(-500,0)`}><Start {...p} /><Schach {...p} /><Post {...p} /><Bremse {...p} /><Behoerde {...p} /><Treppe {...p} /><Frage {...p} /></g>;
