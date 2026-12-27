// Info-Grafiken „Tauben-Drohne“: eine Aussage je Moment. Firmenangaben und Zweifel sind als solche beschriftet.
import React from "react";
import { C, Pill, Pop, Src, Tx, cl, eo } from "./graphics";
import { ST } from "./taubeActs";

const RED = "#E2434F", BLUE = "#2F6FDB", GRUEN = "#12A66E", GK = 0.98;
const Big: React.FC<{ s: number; c?: string; children: React.ReactNode; y?: number }> = ({ s, c = C.ink, children, y = 0 }) => <Tx y={y} s={s} c={c} halo={s * 0.16} ls={1}>{children}</Tx>;
const Q: React.FC<{ t: number; a: number; b: number; y: number; children: string }> = ({ t, a, b, y, children }) => <g transform={`translate(-40,${y - 856})`}><Src t={t} a={a} b={b}>{children}</Src></g>;
type G = { t: number; E: Record<string, number>; K: any };
const Start: React.FC<G> = ({ t, E }) => { const b = ST.start.t1 - 0.18, r = t > E.kamera ? Math.exp(-7 * (t - E.kamera)) : 0; return <Pop t={t} a={E.gehirn + 0.05} b={b} x={500} y={378}><g transform={`rotate(${-2 + 1.4 * r * Math.sin(40 * (t - E.kamera))})`}><rect x={-411} y={-97} width={840} height={212} rx={26} fill="rgba(17,19,24,0.2)" /><rect x={-420} y={-106} width={840} height={212} rx={26} fill="#fff" stroke={C.ink} strokeWidth={8} /><Tx y={2} s={132} ls={2}>BIO<tspan fill={RED}>DROHNE?</tspan></Tx></g></Pop>; };
const Labor: React.FC<G> = ({ t, E }) => { const b = ST.labor.t1 - 0.18, m = E.elektroden - 0.28; return (<g>
  <Pop t={t} a={E.russ - 0.05} b={m} x={500} y={346}><Big s={116}>FIRMA <tspan fill={BLUE}>NEIRY</tspan></Big></Pop><Q t={t} a={E.neiry} b={m} y={446}>Hirntechnik-Firma aus Moskau</Q>
  <Pop t={t} a={E.elektroden - 0.04} b={b} x={500} y={346}><Big s={110}>DRÄHTE IM <tspan fill={RED}>GEHIRN</tspan></Big></Pop></g>); };
const Steuer: React.FC<G> = ({ t, E }) => { const b = ST.steuer.t1 - 0.18, m = E.sendet - 0.2; return (<g>
  <Pop t={t} a={E.rucksack - 0.05} b={m} x={500} y={346}><Big s={116}>RUCKSACK MIT <tspan fill={BLUE}>GPS</tspan></Big></Pop>
  <Pop t={t} a={E.sendet} b={b} x={500} y={346}><Big s={116}>REIZE <tspan fill={RED}>LENKEN</tspan></Big></Pop><Q t={t} a={E.reize} b={b} y={446}>so beschreibt es die Firma</Q></g>); };
const Strecke: React.FC<G> = ({ t, E }) => { const b = ST.strecke.t1 - 0.18, m = E.schafft - 0.25, a = E.akku - 0.24, n = Math.round(400 * eo(cl((t - E.schafft) / (E.vierh + 0.25 - E.schafft)))); return (<g>
  <Pop t={t} a={E.bio - 0.05} b={m} x={500} y={346}><Big s={128}>„BIODROHNE“</Big></Pop>
  <Pop t={t} a={E.schafft - 0.04} b={a} x={500} y={340}><Big s={146}><tspan fill={RED}>{n} KM</tspan> AM TAG?</Big></Pop><Pop t={t} a={E.laut} b={b} x={500} y={458}><Pill w={560} c={BLUE} s={42} h={78}>Angabe der Firma</Pill></Pop>
  <Pop t={t} a={E.akku - 0.04} b={b} x={500} y={340}><Big s={118}>OHNE <tspan fill={GRUEN}>AKKUWECHSEL</tspan></Big></Pop></g>); };
const Verbot: React.FC<G> = ({ t, E }) => { const b = ST.verbot.t1 - 0.18, m = E.seit - 0.1; return (<g>
  <Pop t={t} a={E.dort - 0.05} b={m} x={500} y={346}><Big s={122}>DROHNEN-<tspan fill={RED}>VERBOT?</tspan></Big></Pop><Q t={t} a={E.verboten} b={m} y={444}>behauptet die Firma, rechtlich nicht geklärt</Q>
  <Pop t={t} a={E.seit + 0.05} b={E.luft - 0.27} x={500} y={346}><Big s={124}>SEIT <tspan fill={RED}>NOVEMBER</tspan></Big></Pop>
  <Pop t={t} a={E.luft - 0.05} b={b} x={500} y={346}><Big s={100}>LUFTBILDER <tspan fill={BLUE}>BESTELLBAR</tspan></Big></Pop><Q t={t} a={E.luft + 0.3} b={b} y={446}>in Russland, laut Berichten noch Testbetrieb</Q></g>); };
const Ratte: React.FC<G> = ({ t, E }) => { const b = ST.ratte.t1 - 0.18, m = E.ratteR - 0.25, d = E.gab - 0.25; return (<g>
  <Pop t={t} a={E.kiF - 0.06} b={m} x={500} y={346}><Big s={124}>UND DIE <tspan fill={BLUE}>KI?</tspan></Big></Pop>
  <Pop t={t} a={E.ratteR - 0.05} b={d} x={500} y={346}><Big s={122}>RATTE <tspan fill={BLUE}>+ KI</tspan></Big></Pop><Q t={t} a={E.ratteR + 0.2} b={d} y={446}>Versuch von 2024, Angaben der Forscher selbst</Q>
  <Pop t={t} a={E.reiz - 0.06} b={b} x={500} y={346}><Big s={112}>KI GIBT ANTWORT <tspan fill={RED}>VOR</tspan></Big></Pop></g>); };
const Zweifel: React.FC<G> = ({ t, E }) => { const b = ST.zweifel.t1 - 0.18, m = E.hirnf - 0.05; return (<g>
  <Pop t={t} a={E.aber} b={E.unabh - 0.1} x={500} y={346}><Big s={148} c={RED}>VORSICHT!</Big></Pop>
  <Pop t={t} a={E.unabh + 0.1} b={m} x={500} y={346}><Big s={112}>NICHT <tspan fill={RED}>BEWIESEN</tspan></Big></Pop>
  <Pop t={t} a={E.zweifeln - 0.05} b={b} x={500} y={346}><Big s={108}>FORSCHER <tspan fill={RED}>ZWEIFELN</tspan></Big></Pop></g>); };
const Kopf: React.FC<G> = ({ t, E }) => { const m = E.computern - 0.28; return (<g>
  <Pop t={t} a={E.weiter - 0.05} b={m} x={500} y={346}><Big s={94}>„VERBESSERTE <tspan fill={BLUE}>MENSCHEN“</tspan></Big></Pop>
  <Pop t={t} a={E.computern - 0.04} x={500} y={346}><Big s={112}>COMPUTER IM <tspan fill={RED}>KOPF?</tspan></Big></Pop></g>); };
// Schwebende Federn, leicht unscharf: Tiefe vor der Kamera. [von, bis, Start x/y, Weg x/y, Größe, Drehtempo, Phase]
const FEDERN: [number, number, number, number, number, number, number, number, number][] = [[0.55, 4.4, 990, 560, -300, 620, 1.15, 26, 0]];
const Federn: React.FC<{ t: number }> = ({ t }) => <g><defs><linearGradient id="fed" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#F7F9FD" /><stop offset="0.5" stopColor="#C3CCDB" /><stop offset="1" stopColor="#7F8BA3" /></linearGradient><filter id="fw" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.6" /></filter></defs>
  {FEDERN.map(([a, b, x, y, dx, dy, k, w, p], i) => { if (t < a || t > b) return null; const u = (t - a) / Math.min(5, b - a), s = Math.sin(t * 1.5 + p); return <g key={i} filter="url(#fw)" opacity={0.85 * cl((t - a) / 0.4) * cl((b - t) / 0.4)} transform={`translate(${x + dx * u + 70 * s},${y + dy * u + 18 * Math.cos(t * 3 + p)}) rotate(${p * 60 + w * s + 20 * u}) scale(${k},${k * (0.85 + 0.15 * Math.cos(t * 1.5 + p))})`}><path d="M-96,6 C-88,-26 -52,-40 -8,-38 C40,-36 82,-20 104,2 C78,20 36,30 -10,30 C-52,30 -86,24 -96,6 Z" fill="url(#fed)" />{[-60, -38, -16, 6, 28, 50, 70].map((u) => <path key={u} d={`M${u},0 q16,-18 34,-25 M${u},1 q16,14 34,19`} fill="none" stroke="#7F8BA3" strokeOpacity={0.35} strokeWidth={2.4} />)}{[-92, -84, -100].map((u, j) => <path key={u} d={`M${u + 8},4 q-16,${-18 + 18 * j} -30,${-16 + 17 * j}`} fill="none" stroke="#F7F9FD" strokeWidth={6} strokeLinecap="round" />)}<path d="M-138,14 C-90,4 10,-4 98,2" fill="none" stroke="#FFFFFF" strokeWidth={4} strokeLinecap="round" /></g>; })}</g>;
export const TaubeGraphics: React.FC<G> = (p) => <><Federn t={p.t} /><g transform={`translate(540,-36) scale(${GK}) translate(-500,0)`}><Start {...p} /><Labor {...p} /><Steuer {...p} /><Strecke {...p} /><Verbot {...p} /><Ratte {...p} /><Zweifel {...p} /><Kopf {...p} /></g></>;
