// Info-Grafiken „Super-KI“: eine Aussage je Moment, Quelle klein darunter. Vorschlag und Prognose sind als solche beschriftet.
import React from "react";
import { C, Pill, Pop, Tx } from "./graphics";
import { Big, Bote, Q } from "./bargeldGraphics";
import { ST } from "./superActs";

const GK = 0.98;
type G = { t: number; E: Record<string, number>; K: any };
const RED = "#E2434F", BLUE = "#2F6FDB";
const Karte: React.FC<{ kopf: string; s: number; children: string }> = ({ kopf, s, children }) => <g><rect x={-431} y={-111} width={880} height={254} rx={26} fill="rgba(17,19,24,0.2)" /><rect x={-440} y={-120} width={880} height={254} rx={26} fill="#fff" stroke={C.ink} strokeWidth={7} /><path d="M-440,-52 V-94 Q-440,-120 -414,-120 H414 Q440,-120 440,-94 V-52 Z" fill={RED} stroke={C.ink} strokeWidth={7} /><Tx y={-86} s={43} c="#fff" ls={3}>{kopf}</Tx><Tx y={42} s={s} ls={2}>{children}</Tx></g>;
const Zitat: React.FC<{ t: number; z: string[]; s: number }> = ({ t, z, s }) => <g transform={`rotate(${-1 + 0.5 * Math.sin(t * 5)})`}><path d="M-410,-112 H410 Q440,-112 440,-82 V82 Q440,112 410,112 H-410 Q-440,112 -440,82 V-82 Q-440,-112 -410,-112 Z" fill="#fff" stroke={C.ink} strokeWidth={8} />{z.map((q, i) => <Tx key={i} y={(i - (z.length - 1) / 2) * s * 1.22} s={s} c={i === z.length - 1 ? RED : C.ink} ls={1}>{q}</Tx>)}</g>;

const Start: React.FC<G> = ({ t, E }) => { const b = ST.start.t1 - 0.18, v = t - E.super, r = v > 0 ? Math.exp(-7 * v) : 0; return (<g>
  <Pop t={t} a={-2} b={b} x={500} y={392}><g transform={`rotate(${-2 + 1.6 * r * Math.sin(40 * v)}) scale(${1 + 0.07 * r})`}><Karte kopf="EILMELDUNG" s={158}>SUPER-KI?</Karte></g></Pop></g>); };
const Schach: React.FC<G> = ({ t, E }) => { const b = ST.schach.t1 - 0.18, m = E.zumind - 0.24; return (<g>
  <Pop t={t} a={E.ki} b={m} x={500} y={352}><Big s={128}>KLÜGER <tspan fill={RED}>ALS WIR?</tspan></Big></Pop>
  <Pop t={t} a={E.zumind + 0.02} b={b} x={500} y={352}><Big s={116}>IN EINIGEN <tspan fill={BLUE}>PUNKTEN</tspan></Big></Pop><Q t={t} a={E.zumind + 0.2} b={b} y={450}>so schreibt es OpenAI-Chef Sam Altman auf X</Q></g>); };
const Post: React.FC<G> = ({ t, E }) => { const b = ST.post.t1 - 0.18, m = E.dringend - 0.26; return (<g>
  <Pop t={t} a={E.tag - 0.04} b={m} x={500} y={344}><Big s={104}>1 TAG VOR <tspan fill={RED}>HEILIGABEND</tspan></Big></Pop>
  <Pop t={t} a={E.dringend - 0.02} b={b} x={500} y={344}><Big s={112} c={RED}>DRINGENDER MOMENT</Big></Pop></g>); };
const Bremse: React.FC<G> = ({ t, E }) => { const b = ST.bremse.t1 - 0.18; return (<g>
  <Pop t={t} a={E.fortschr - 0.05} b={b} x={500} y={340}><Big s={112}>KI-FORTSCHRITT</Big></Pop><Pop t={t} a={E.gebremst - 0.05} b={b} x={500} y={462}><Big s={128} c={RED}>GEBREMST</Big></Pop><Q t={t} a={E.gebremst + 0.25} b={b} y={566}>laut Altman aus eigenem Antrieb, ohne genaue Zahlen</Q></g>); };
const Behoerde: React.FC<G> = ({ t, E }) => { const b = ST.behoerde.t1 - 0.18, m = E.zitat - 0.05; return (<g>
  <Pop t={t} a={E.neue - 0.05} b={m} x={500} y={340}><Big s={122}>NEUE US-BEHÖRDE?</Big></Pop><Pop t={t} a={E.behoerde + 0.1} b={m} x={500} y={452}><Pill w={640} c={BLUE} s={42} h={78}>Vorschlag, kein Gesetz</Pill></Pop>
  <Pop t={t} a={E.menschen - 0.06} b={b} x={500} y={366}><Zitat t={t} s={74} z={["„Menschen die Kontrolle", "über die Zukunft“"]} /></Pop></g>); };
const Treppe: React.FC<G> = ({ t, E }) => { const b = ST.treppe.t1 - 0.18, m = E.dann - 0.26; return (<g>
  <Pop t={t} a={E.jahr27 + 0.8} b={m} x={500} y={344}><Big s={106}>WAS PASSIERT <tspan fill={RED}>2027?</tspan></Big></Pop>
  <Pop t={t} a={E.dann - 0.02} b={b} x={500} y={344}><Big s={104}>KI SCHLÄGT <tspan fill={RED}>FORSCHER?</tspan></Big></Pop><Q t={t} a={E.wahrsch} b={b} y={448}>Prognose des AI Futures Project, Stand November 2026</Q></g>); };
const Frage: React.FC<G> = ({ t, E }) => { const n = E.macht - 0.26; return (<g>
  <Pop t={t} a={E.andere} b={n} x={500} y={350}><Big s={124}>ANDERE ZWEIFELN</Big></Pop>
  <Pop t={t} a={E.macht - 0.02} x={500} y={350}><Big s={101}>MACHT DIR DAS <tspan fill={RED}>SORGEN?</tspan></Big></Pop><Pop t={t} a={E.frage} x={500} y={474}><Pill w={700} c={RED} s={44} h={84}>Schreib’s in die Kommentare</Pill></Pop></g>); };

// Boten: ein Gegenstand der alten Szene fliegt mit in die neue
const Verlauf = () => <defs><linearGradient id="fig" x1="0" x2="1"><stop offset="0" stopColor="#FFFFFF" /><stop offset="0.45" stopColor="#F4ECDC" /><stop offset="1" stopColor="#BDB29C" /></linearGradient><linearGradient id="blatt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#FFFFFF" /><stop offset="1" stopColor="#DCE3EF" /></linearGradient><linearGradient id="chip" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#4A5E94" /><stop offset="1" stopColor="#1B2233" /></linearGradient></defs>;
const Koenig = () => <g strokeLinejoin="round" stroke={C.ink} strokeWidth={6} fill="url(#fig)"><path d="M-10,-168 V-146 H-32 V-126 H-10 V-104 H10 V-126 H32 V-146 H10 V-168 Z" /><path d="M-46,-96 Q0,-122 46,-96 L30,-34 H-30 Z" /><path d="M-26,-30 H26 Q28,50 56,92 H-56 Q-28,50 -26,-30 Z" /><rect x={-40} y={-42} width={80} height={18} rx={9} /><path d="M-72,92 H72 Q84,112 78,134 H-78 Q-84,112 -72,92 Z" /></g>;
const Gesetz = () => <g><path d="M-92,-128 H56 L92,-92 V128 H-92 Z" fill="url(#blatt)" stroke={C.ink} strokeWidth={7} strokeLinejoin="round" /><path d="M56,-128 V-92 H92" fill="#C8D2E4" stroke={C.ink} strokeWidth={6} strokeLinejoin="round" />{[24, 52, 80].map((y, i) => <path key={y} d={`M-60,${y} H${[60, 40, 4][i]}`} stroke="#9AA5BC" strokeWidth={8} strokeLinecap="round" />)}<Tx x={-6} y={-52} s={104} c={BLUE}>§</Tx><circle cx={52} cy={84} r={24} fill={RED} stroke={C.ink} strokeWidth={5} /></g>;
const Chip = () => <g>{[-54, -18, 18, 54].map((q) => <path key={q} d={`M${q},-112 V112 M-112,${q} H112`} stroke="#AEB8CB" strokeWidth={13} strokeLinecap="round" />)}<rect x={-86} y={-86} width={172} height={172} rx={22} fill="url(#chip)" stroke={C.ink} strokeWidth={7} /><rect x={-50} y={-50} width={100} height={100} rx={14} fill="#58D3FF" stroke={C.ink} strokeWidth={5} /><Tx s={66}>KI</Tx></g>;
const Boten: React.FC<{ t: number }> = ({ t }) => <g><Verlauf />
  <Bote t={t} at={ST.post.t0} p={[[1280, 1500, 1.2], [860, 760, 2.0], [-240, 1150, 1.3]]} dreh={-70}><Koenig /></Bote>
  <Bote t={t} at={ST.behoerde.t0} p={[[1290, 640, 1.2], [560, 780, 1.9], [420, 2140, 1.3]]} dreh={-40}><Gesetz /></Bote>
  <Bote t={t} at={ST.treppe.t0} p={[[-220, 1120, 1.2], [520, 640, 2.0], [1300, 900, 1.3]]} dreh={120}><Chip /></Bote></g>;

export const SuperGraphics: React.FC<G> = (p) => <><g transform={`translate(540,-36) scale(${GK}) translate(-500,0)`}><Start {...p} /><Schach {...p} /><Post {...p} /><Bremse {...p} /><Behoerde {...p} /><Treppe {...p} /><Frage {...p} /></g><Boten t={p.t} /></>;
