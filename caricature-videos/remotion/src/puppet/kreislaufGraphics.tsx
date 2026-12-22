// Info-Grafiken „KI-Geldkreislauf“: 1–2 große Aussagen je Ort, Kritik als Kritik, Szenario als Szenario, keine Logos.
import React from "react";
import { C, Pill, Pop, Src, Tx, cl, eo } from "./graphics";
import { JUMP, ST } from "./kreislaufActs";

type G = { t: number; E: Record<string, number>; K: any };
const I = "Inter, sans-serif", RED = "#E2434F", NV = "#5AA61F", OA = "#12957A", OR = "#DB4632", AM = "#E8701A";
const Big: React.FC<{ s: number; c?: string; children: React.ReactNode; y?: number; x?: number }> = ({ s, c = C.ink, children, y = 0, x = 0 }) => <Tx x={x} y={y} s={s} c={c} halo={s * 0.16} ls={1}>{children}</Tx>;
const Stamp: React.FC<{ t: number; a: number; b: number; x: number; y: number; w: number; s: number; r?: number; c?: string; children: string }> = ({ t, a, b, x, y, w, s, r = -4, c = RED, children }) => {
  if (t < a || t > b + 0.2) return null; const u = t - a, k = 1 + 1.1 * Math.exp(-u * 17) + 0.03 * Math.exp(-u * 6) * Math.sin(u * 45), h = s * 1.62;
  return <g transform={`translate(${x},${y}) rotate(${r}) scale(${k})`} opacity={cl(u / 0.06) * (1 - cl((t - b) / 0.2))}><rect x={-w / 2} y={-h / 2} width={w} height={h} rx={14} fill="#fff" stroke={c} strokeWidth={11} /><rect x={-w / 2 + 13} y={-h / 2 + 13} width={w - 26} height={h - 26} rx={7} fill="none" stroke={c} strokeWidth={4} /><Tx s={s} c={c} ls={2}>{children}</Tx></g>;
};
// „A → B“ als farbige Namensschilder mit wanderndem Pfeil
const Weg: React.FC<{ t: number; a: string; b: string; ca: string; cb: string }> = ({ t, a, b, ca, cb }) => (<g>
  {([[-245, a, ca], [245, b, cb]] as [number, string, string][]).map(([x, n, c]) => <g key={n} transform={`translate(${x},0)`}><rect x={-155} y={-44} width={310} height={88} rx={18} fill={c} stroke={C.ink} strokeWidth={7} /><Tx s={58} c="#fff" ls={1}>{n}</Tx></g>)}
  <g transform={`translate(${7 * Math.sin(t * 9)},0)`}><path d="M-56,-13 H14 V-36 L62,0 L14,36 V13 H-56 Z" fill={C.gold} stroke={C.ink} strokeWidth={7} strokeLinejoin="round" /></g></g>);
const Quelle: React.FC<{ t: number; a: number; b: number; y: number; children: string }> = ({ t, a, b, y, children }) => <g transform={`translate(-40,${y - 856})`}><Src t={t} a={a} b={b}>{children}</Src></g>;
const Haken: React.FC<{ y: number; t: number; a: number; children: string }> = ({ y, t, a, children }) => <Pop t={t} a={a} x={0} y={y}><g><rect x={-380} y={-50} width={760} height={100} rx={22} fill="#fff" stroke={C.ink} strokeWidth={7} /><circle cx={-318} r={33} fill={C.green} stroke={C.ink} strokeWidth={6} /><path d="M-333,1 l11,13 l20,-26" fill="none" stroke="#fff" strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" /><Tx x={-262} s={56} a="start">{children}</Tx></g></Pop>;

const Rad: React.FC<G> = ({ t, E }) => { const k = 1 + 0.06 * Math.exp(-t * 5) * Math.cos(t * 26); return (<g>
  <Pop t={t} a={-2} b={E.etf - 0.55} x={500} y={288}><g transform={`rotate(-2) scale(${k * (1 + 0.01 * Math.sin(t * 9))})`}><rect x={-411} y={-83} width={840} height={184} rx={24} fill="rgba(17,19,24,0.2)" /><rect x={-420} y={-92} width={840} height={184} rx={24} fill="#fff" stroke={C.ink} strokeWidth={7} /><path d="M-420,-26 V-68 Q-420,-92 -396,-92 H396 Q420,-92 420,-68 V-26 Z" fill={RED} stroke={C.ink} strokeWidth={7} /><Tx y={-59} s={43} c="#fff" ls={3}>NVIDIA, OPENAI &amp; ORACLE</Tx><Tx y={36} s={100} ls={1}>MILLIARDEN IM KREIS</Tx></g></Pop>
  <Stamp t={t} a={E.etf - 0.02} b={ST.rad.t1 - 0.14} x={500} y={300} w={820} s={94}>DU BIST MITTENDRIN</Stamp></g>); };

const Limo: React.FC<G> = ({ t, E }) => { const m = E.wow - 0.2, b = ST.limo.t1 - 0.2; return (<g>
  <Pop t={t} a={ST.limo.t0 + 0.3} b={m} x={500} y={282}><Big s={122}>STELL DIR VOR …</Big></Pop>
  <Pop t={t} a={E.wow - 0.02} b={b} x={500} y={286}><Big s={140} c={C.green}>+{Math.round(100 * eo((t - E.wow + 0.02) / 0.55))} € UMSATZ!</Big></Pop><Pop t={t} a={E.umsatz + 0.02} b={b} x={500} y={420}><Pill w={660} c={RED} s={42} h={80}>Dabei war’s mein eigenes Geld</Pill></Pop></g>); };

const Wurf: React.FC<G> = ({ t, E }) => { const m = E.nvidia1 - 0.2, b = ST.wurf.t1 - 0.2; return (<g>
  <Pop t={t} a={ST.wurf.t0 + 0.34} b={m} x={500} y={286}><Big s={104}>SO ÄHNLICH BEI DER KI</Big></Pop>
  <Pop t={t} a={E.nvidia1 - 0.02} b={b} x={500} y={262}><Weg t={t} a="NVIDIA" b="OPENAI" ca={NV} cb={OA} /></Pop><Pop t={t} a={E.dreissig - 0.08} b={b} x={500} y={424}><Big s={180} c={C.green}>{Math.max(1, Math.round(30 * eo((t - E.dreissig + 0.1) / 1.0)))} MRD. $</Big></Pop>
  <Pop t={t} a={E.dreissig + 0.5} b={b} x={330} y={1835}><Pill w={400} c={C.ink} s={32} h={60}>1 Bündel = 1 Mrd. $</Pill></Pop><Quelle t={t} a={E.dreissig + 0.2} b={b} y={560}>Finanzierungsrunde, 27.02.2026</Quelle></g>); };

const Server: React.FC<G> = ({ t, E }) => { const b = ST.server.t1 - 0.22; return (<g>
  <Pop t={t} a={ST.server.t0 + 0.3} b={b} x={500} y={262}><Weg t={t} a="OPENAI" b="ORACLE" ca={OA} cb={OR} /></Pop><Pop t={t} a={E.m300 - 0.1} b={b} x={500} y={424}><Big s={136} c={RED}>RUND {Math.round(300 * eo((t - E.m300 + 0.12) / 0.8))} MRD. $</Big></Pop>
  <Pop t={t} a={E.rechen + 0.7} b={b} x={470} y={1800}><Pill w={440} c={C.ink} s={32} h={60}>1 Schrank = 1 Mrd. $</Pill></Pop><Quelle t={t} a={E.m300 + 0.15} b={b} y={560}>Vertrag über rund 5 Jahre, ab 2027</Quelle></g>); };

const Laden: React.FC<G> = ({ t, E }) => { const b = ST.laden.t1 - 0.2, m = E.wem - 0.32; return (<g>
  <Pop t={t} a={ST.laden.t0 + 0.3} b={m} x={500} y={286}><Big s={108}><tspan fill={OR}>ORACLE</tspan> KAUFT CHIPS</Big></Pop><Pop t={t} a={E.wem - 0.18} b={E.nvidia - 0.24} x={500} y={286}><Big s={170} c={RED}>BEI WEM?</Big></Pop>
  <Stamp t={t} a={E.nvidia - 0.04} b={b} x={500} y={300} w={700} s={138} c={NV}>BEI NVIDIA!</Stamp></g>); };

const Kreis: React.FC<G> = ({ t, E, K }) => { const b = ST.kreis.t1 - 0.2, L: [string, string, string, number][] = [["ab", "30 Mrd. $", OA, 0], ["bc", "300 Mrd. $", OR, 0.14], ["ca", "Chips", NV, 0.28]]; return (<g>
  <Pop t={t} a={E.kreis - 0.08} b={b} x={500} y={290}><Big s={124} c={RED}>DER KREIS IST ZU!</Big></Pop>
  {L.map(([q, s, c, d]) => K[q] && <Pop key={q} t={t} a={E.kreis + 0.1 + d} b={b} x={cl(K[q][0], 190, 860)} y={K[q][1]}><Pill w={s.length * 24 + 80} c={c} s={42} h={78}>{s}</Pill></Pop>)}</g>); };

const Automat: React.FC<G> = ({ t, E }) => { const b = ST.automat.t1 - 0.2, m = E.amd - 0.2; return (<g>
  <Pop t={t} a={ST.automat.t0 + 0.3} b={m} x={500} y={286}><Big s={130} c={RED}>NOCH VERRÜCKTER</Big></Pop><Pop t={t} a={E.amd - 0.05} b={E.cent - 0.62} x={500} y={280}><Weg t={t} a="AMD" b="OPENAI" ca={AM} cb={OA} /></Pop>
  <Pop t={t} a={E.cent - 0.4} b={b} x={500} y={284}><Big s={128}><tspan fill={AM}>1 CENT</tspan> PRO AKTIE</Big></Pop><Pop t={t} a={E.cent + 0.12} b={b} x={500} y={410}><Pill w={760} c={C.ink} s={36} h={72}>bis zu 160 Mio. Aktien, mit Bedingungen</Pill></Pop><Quelle t={t} a={E.cent + 0.2} b={b} y={492}>OpenAI und AMD, 06.10.2025</Quelle></g>); };

const Tausch: React.FC<G> = ({ t, E }) => { const b = ST.tausch.t1 - 0.2; return (<g>
  <Pop t={t} a={ST.tausch.t0 + 0.3} b={b} x={500} y={286}><Big s={108}><tspan fill={OA}>OPENAI</tspan> KAUFT CHIPS</Big></Pop><Pop t={t} a={E.chips2 + 0.1} b={b} x={500} y={410}><Pill w={420} c={AM} s={44} h={80}>bei AMD</Pill></Pop></g>); };

const Kurs: React.FC<G> = ({ t, E }) => { const b = ST.kurs.t1 - 0.2; return (<g>
  <Pop t={t} a={ST.kurs.t0 + 0.24} b={JUMP - 0.12} x={500} y={280}><Big s={120}>AMD-AKTIE</Big></Pop><Pop t={t} a={JUMP + 0.02} b={b} x={500} y={302}><Big s={164} c={C.green}>ÜBER {Math.round(20 * eo((t - JUMP) / 0.9))} %</Big></Pop><Pop t={t} a={E.p20 + 0.15} b={b} x={500} y={436}><Pill w={470} c={C.ink} s={40} h={76}>an einem Tag</Pill></Pop><Quelle t={t} a={E.p20 + 0.2} b={b} y={520}>Kurssprung am 06.10.2025</Quelle></g>); };

const Hamster: React.FC<G> = ({ t, E }) => { const b = ST.hamster.t1 - 0.2; return (<g>
  <Pop t={t} a={ST.hamster.t0 + 0.28} b={b} x={500} y={250}><Pill w={420} c={C.ink} s={40} h={74}>Kritiker sagen</Pill></Pop><Pop t={t} a={E.dasselbe - 0.1} b={b} x={500} y={376}><Big s={138} c={RED}>DASSELBE GELD</Big></Pop><Pop t={t} a={E.ring - 0.3} b={b} x={500} y={512}><Big s={92}>IMMER IM KREIS</Big></Pop></g>); };

const Steine: React.FC<G> = ({ t, E }) => { const b = ST.steine.t1 - 0.2, m = E.wackeln - 0.2; return (<g>
  <Pop t={t} a={ST.steine.t0 + 0.3} b={b} x={500} y={238}><Pill w={300} c={C.ink} s={36} h={66}>Szenario</Pill></Pop><Pop t={t} a={E.einer - 0.08} b={m} x={500} y={362}><Big s={102}>EINER ZAHLT NICHT …</Big></Pop><Stamp t={t} a={E.wackeln - 0.02} b={b} x={500} y={378} w={740} s={126}>ALLE WACKELN</Stamp></g>); };

const Echt: React.FC<G> = ({ t, E }) => { const b = ST.echt.t1 - 0.2; return (<g>
  <Pop t={t} a={E.fair - 0.02} b={b} x={500} y={256}><Big s={112} c={C.green}>FAIRERWEISE</Big></Pop><Pop t={t} a={E.echt - 0.5} b={b} x={500} y={0} from={1}><g><Haken t={t} a={E.echt - 0.12} y={390}>Die Chips sind echt</Haken><Haken t={t} a={E.verdient - 0.12} y={512}>Nvidia verdient Milliarden</Haken></g></Pop></g>); };

const Kasse: React.FC<G> = ({ t, E }) => { const b = ST.kasse.t1 - 0.2, m = E.rechnung - 0.3; return (<g>
  <Pop t={t} a={ST.kasse.t0 + 0.3} b={m} x={500} y={286}><Big s={86}>ES BRAUCHT ECHTE KUNDEN</Big></Pop><Pop t={t} a={E.rechnung - 0.12} b={b} x={500} y={290}><Big s={108} c={RED}>WER ZAHLT AM ENDE?</Big></Pop></g>); };

const Welt: React.FC<G> = ({ t, E }) => { const b = ST.welt.t1 - 0.2, m = E.fuenf - 0.22; return (<g>
  <Pop t={t} a={ST.welt.t0 + 0.3} b={E.msci - 0.2} x={500} y={286}><Big s={150} c={RED}>UND DU?</Big></Pop><Pop t={t} a={E.msci - 0.05} b={m} x={500} y={270}><Big s={98}>DEIN MSCI-WORLD-ETF</Big></Pop>
  <Pop t={t} a={E.fuenf - 0.08} b={b} x={500} y={284}><Big s={128} c={NV}>RUND 5 % NVIDIA</Big></Pop><Pop t={t} a={E.fuenf + 0.35} b={b} x={500} y={412}><Pill w={350} c={C.ink} s={36} h={68}>1 Würfel = 1 %</Pill></Pop><Quelle t={t} a={E.fuenf + 0.3} b={b} y={490}>MSCI-Factsheet, 30.10.2026: 5,25 %</Quelle></g>); };

const Finale: React.FC<G> = ({ t, E }) => { const m = E.schreib - 0.2; return (<g>
  <Pop t={t} a={E.genial - 0.1} b={E.riesig - 0.3} x={500} y={290}><Big s={146} c={C.green}>GENIALER PLAN?</Big></Pop><Pop t={t} a={E.riesig - 0.12} b={m} x={500} y={290}><Big s={146} c={RED}>RIESIGE BLASE?</Big></Pop>
  <Pop t={t} a={E.schreib - 0.05} x={500} y={312}><g><path d="M-400,-120 H400 Q426,-120 426,-94 V94 Q426,120 400,120 H-60 L-140,196 L-146,120 H-400 Q-426,120 -426,94 V-94 Q-426,-120 -400,-120 Z" fill="#fff" stroke={C.ink} strokeWidth={8} strokeLinejoin="round" /><Tx y={-46} s={96} c={RED}>PLAN ODER BLASE?</Tx><Tx y={58} s={46} f={I} w={800}>Schreib’s in die Kommentare</Tx></g></Pop></g>); };

const R: Record<string, React.FC<G>> = { rad: Rad, limo: Limo, wurf: Wurf, server: Server, laden: Laden, kreis: Kreis, automat: Automat, tausch: Tausch, kurs: Kurs, hamster: Hamster, steine: Steine, echt: Echt, kasse: Kasse, welt: Welt, finale: Finale };
export const KreislaufGraphics: React.FC<G> = ({ t, E, K }) => <g>{Object.entries(R).map(([r, Q]) => t >= ST[r].t0 - 0.05 && t < ST[r].t1 + 0.1 && <Q key={r} t={t} E={E} K={K} />)}</g>;
