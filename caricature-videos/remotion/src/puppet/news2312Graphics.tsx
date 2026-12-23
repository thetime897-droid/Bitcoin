// Info-Grafiken „Tagesnews“: fester Themenzähler oben, 1–2 große Aussagen je Ort, Boten tragen den Blick über den Schnitt.
import React from "react";
import { C, Pill, Pop, Src, Tx, cl, eo } from "./graphics";
import { ChipG, ST } from "./news2312Acts";

type G = { t: number; E: Record<string, number>; K: any };
const RED = "#E2434F", BLUE = "#2F6FDB", INK = "#080808";
const Big: React.FC<{ s: number; c?: string; children: React.ReactNode; y?: number }> = ({ s, c = C.ink, children, y = 0 }) => <Tx y={y} s={s} c={c} halo={s * 0.16} ls={1}>{children}</Tx>;
const Stamp: React.FC<{ t: number; a: number; b: number; y: number; w: number; s: number; c?: string; children: string }> = ({ t, a, b, y, w, s, c = RED, children }) => {
  if (t < a || t > b + 0.2) return null; const u = t - a, k = 1 + 1.1 * Math.exp(-u * 17) + 0.03 * Math.exp(-u * 6) * Math.sin(u * 45), h = s * 1.62;
  return <g transform={`translate(500,${y}) rotate(-3) scale(${k})`} opacity={cl(u / 0.06) * (1 - cl((t - b) / 0.2))}><rect x={-w / 2} y={-h / 2} width={w} height={h} rx={14} fill="#fff" stroke={c} strokeWidth={11} /><rect x={-w / 2 + 13} y={-h / 2 + 13} width={w - 26} height={h - 26} rx={7} fill="none" stroke={c} strokeWidth={4} /><Tx s={s} c={c} ls={2}>{children}</Tx></g>;
};
const Q: React.FC<{ t: number; a: number; b: number; y: number; children: string }> = ({ t, a, b, y, children }) => <g transform={`translate(-40,${y - 856})`}><Src t={t} a={a} b={b}>{children}</Src></g>;

// ---- Themenzähler: fünf Felder, das aktive wächst und trägt den Namen
const THEMEN: [string, string, string][] = [["kiew", "UKRAINE", BLUE], ["western", "CLINT EASTWOOD", "#C77A1E"], ["robo", "KI-CHIPS", "#168F7C"], ["berlin", "ROBOTAXIS", "#7A55D6"], ["handy", "SOCIAL MEDIA", RED]];
const Zaehler: React.FC<{ t: number }> = ({ t }) => {
  const on = cl((t - ST.kiew.t0) / 0.3); if (!on) return null;
  const g = THEMEN.map(([r], i) => { const a = ST[r].t0, b = i < 4 ? ST[THEMEN[i + 1][0]].t0 : 1e9; return eo((t - a) / 0.4) * (1 - eo((t - b) / 0.4)); }), w = g.map((q) => 54 + 296 * q), W = w.reduce((a, b) => a + b, 0) + 4 * 12; let x = 540 - W / 2;
  return <g opacity={on} transform={`translate(0,${222 - 14 * (1 - on)})`}>{THEMEN.map(([r, n, c], i) => { const X = x; x += w[i] + 12; const done = t > ST[r].t0; return <g key={r} transform={`translate(${X},0)`}><rect y={-23} width={w[i]} height={46} rx={23} fill={g[i] > 0.02 ? c : done ? "#8B93A3" : "#fff"} stroke={C.ink} strokeWidth={5} /><Tx x={g[i] > 0.3 ? 28 : 27} s={26} c={done ? "#fff" : C.ink} f="Inter, sans-serif" w={800}>{String(i + 1)}</Tx>{g[i] > 0.6 && <g opacity={cl((g[i] - 0.6) / 0.4)}><Tx x={(w[i] + 26) / 2} s={27} c="#fff" f="Inter, sans-serif" w={800}>{n}</Tx></g>}</g>; })}</g>;
};

const Heute: React.FC<G> = ({ t, E }) => { const k = 1 + 0.06 * Math.exp(-t * 5) * Math.cos(t * 26); return (<g>
  <Pop t={t} a={-2} b={E.holly - 0.42} x={500} y={300}><g transform={`rotate(-2) scale(${k * (1 + 0.01 * Math.sin(t * 9))})`}><rect x={-391} y={-83} width={800} height={184} rx={24} fill="rgba(17,19,24,0.2)" /><rect x={-400} y={-92} width={800} height={184} rx={24} fill="#fff" stroke={C.ink} strokeWidth={7} /><path d="M-400,-26 V-68 Q-400,-92 -376,-92 H376 Q400,-92 400,-68 V-26 Z" fill={RED} stroke={C.ink} strokeWidth={7} /><Tx y={-59} s={43} c="#fff" ls={3}>5 THEMEN IN 47 SEKUNDEN</Tx><Tx y={36} s={112} ls={2}>DAS WAR HEUTE</Tx></g></Pop>
  <Pop t={t} a={E.holly - 0.04} b={E.ki - 0.22} x={500} y={300}><Big s={112}>HOLLYWOOD TRAUERT</Big></Pop>
  <Pop t={t} a={E.ki - 0.06} b={ST.heute.t1 - 0.16} x={500} y={300}><Big s={116} c={RED}>KI-WELT WACKELT</Big></Pop></g>); };

const Kiew: React.FC<G> = ({ t, E }) => { const b = ST.kiew.t1 - 0.18, m = E.kiew2 - 0.24; return (<g>
  <Pop t={t} a={ST.kiew.t0 + 0.34} b={E.schwer - 0.2} x={500} y={330}><Pill w={760} c={C.ink} s={42} h={78}>Stunden vor der Waffenruhe</Pill></Pop>
  <Pop t={t} a={E.schwer - 0.06} b={m} x={500} y={346}><Big s={110} c={RED}>SCHWERE ANGRIFFE</Big></Pop><Pop t={t} a={E.schwer + 0.3} b={m} x={500} y={458}><Pill w={560} c={C.ink} s={36} h={68}>von beiden Seiten</Pill></Pop>
  <Pop t={t} a={E.kiew2 - 0.06} b={b} x={500} y={346}><Big s={124}>TOTE IN KIEW</Big></Pop><Q t={t} a={E.kiew2 + 0.2} b={b} y={446}>Bürgermeister: 4 Tote in der Stadt, Stand 23.12.</Q></g>); };

const Ruhe: React.FC<G> = ({ t, E }) => { const b = ST.ruhe.t1 - 0.18; return (<g>
  <Pop t={t} a={E.acht - 0.08} b={b} x={500} y={352}><Big s={124} c={BLUE}>{Math.round(48 * eo((t - E.acht + 0.1) / 0.6))} STUNDEN RUHE</Big></Pop>
  <Pop t={t} a={E.acht + 0.42} b={b} x={500} y={478}><Pill w={520} c={C.ink} s={40} h={74}>24. und 25. Dezember</Pill></Pop></g>); };

const Western: React.FC<G> = ({ t, E }) => { const b = ST.western.t1 - 0.18; return (<g>
  <Pop t={t} a={ST.western.t0 + 0.34} b={E.clint - 0.2} x={500} y={340}><Big s={104}>UND DANN DAS …</Big></Pop>
  <Pop t={t} a={E.clint - 0.06} b={b} x={500} y={346}><Big s={122}>CLINT EASTWOOD</Big></Pop><Pop t={t} a={E.tot - 0.08} b={E.jahre - 0.2} x={500} y={466}><Big s={78} c="#A85C12">1930 – 2026</Big></Pop><Pop t={t} a={E.jahre - 0.06} b={b} x={500} y={466}><Big s={90} c="#A85C12">{Math.round(60 + 36 * eo((t - E.jahre + 0.06) / 0.6))} JAHRE</Big></Pop></g>); };

const Kino: React.FC<G> = ({ t, E }) => { const b = ST.kino.t1 - 0.18, m = E.mehr - 0.16, n = E.aera - 0.2; return (<g>
  <Pop t={t} a={E.vier - 0.02} b={m} x={500} y={362}><Big s={150} c="#C98A12">{Math.max(1, Math.min(4, 1 + Math.floor((t - E.vier) / 0.13)))} OSCAR{t - E.vier < 0.13 ? "" : "S"}</Big></Pop>
  <Pop t={t} a={E.mehr - 0.02} b={n} x={500} y={334}><Big s={112}>ÜBER 60 ROLLEN</Big></Pop><Pop t={t} a={E.mehr + 0.3} b={n} x={500} y={444}><Pill w={740} c="#A85C12" s={40} h={76}>und Regie bei über 40 Filmen</Pill></Pop>
  <Pop t={t} a={E.aera - 0.04} b={b} x={500} y={336}><Big s={126}>EINE ÄRA ENDET</Big></Pop></g>); };

const Robo: React.FC<G> = ({ t, E }) => { const b = ST.robo.t1 - 0.18; return (<g>
  <Pop t={t} a={ST.robo.t0 + 0.3} b={E.ohne - 0.18} x={500} y={346}><Big s={102}>JETZT ZU DEN CHIPS</Big></Pop><Stamp t={t} a={E.keine - 0.02} b={b} y={356} w={820} s={88}>OHNE CHIP KEINE KI</Stamp></g>); };

const Kongress: React.FC<G> = ({ t, E }) => { const b = ST.kongress.t1 - 0.18, m = E.verbieten - 0.22; return (<g>
  <Pop t={t} a={E.us - 0.02} b={m} x={500} y={340}><Big s={138}>US-KONGRESS</Big></Pop><Pop t={t} a={E.us + 0.4} b={m} x={500} y={452}><Pill w={650} c={C.ink} s={38} h={72}>Beide Kammern haben Ja gesagt</Pill></Pop>
  <Stamp t={t} a={E.verbieten - 0.04} b={b} y={352} w={800} s={96}>STOPP NACH CHINA</Stamp><Pop t={t} a={E.verbieten + 0.1} b={b} x={500} y={492}><Pill w={640} c={C.ink} s={38} h={72}>für die stärksten KI-Chips</Pill></Pop></g>); };

const Gesetz: React.FC<G> = ({ t, E }) => { const b = ST.unterschrift.t1 - 0.18, m = E.trump - 0.2; return (<g>
  <Pop t={t} a={ST.unterschrift.t0 + 0.3} b={m} x={500} y={344}><Big s={140} c={RED}>NVIDIA −{(4.6 * eo((t - ST.unterschrift.t0 - 0.3) / 0.6)).toFixed(1).replace(".", ",")} %</Big></Pop><Q t={t} a={ST.unterschrift.t0 + 0.4} b={m} y={446}>Handelsschluss am 22.12.2026</Q>
  <Pop t={t} a={E.trump} b={E.unter - 0.2} x={500} y={344}><Big s={128}>UND TRUMP?</Big></Pop><Stamp t={t} a={E.unter - 0.06} b={E.mal - 0.2} y={352} w={820} s={78}>NICHT UNTERSCHRIEBEN</Stamp>
  <Pop t={t} a={E.mal - 0.08} b={b} x={500} y={352}><g transform={`rotate(${-2 + 0.8 * Math.sin(t * 7)})`}><path d="M-300,-92 H300 Q330,-92 330,-62 V52 Q330,82 300,82 H-40 L-110,140 L-104,82 H-300 Q-330,82 -330,52 V-62 Q-330,-92 -300,-92 Z" fill="#fff" stroke={C.ink} strokeWidth={8} strokeLinejoin="round" /><Tx y={-4} s={118} c={BLUE} ls={1}>„MAL SEHEN“</Tx></g></Pop></g>); };

const Berlin: React.FC<G> = ({ t, E }) => { const b = ST.berlin.t1 - 0.18, m = E.fruehjahr - 0.3, n = E.testfahrten - 0.16; return (<g>
  <Pop t={t} a={E.berlin - 0.02} b={m} x={500} y={344}><Big s={98}>ROBOTAXIS IN BERLIN</Big></Pop><Pop t={t} a={E.fruehjahr - 0.14} b={n} x={500} y={348}><Big s={108} c="#6A45C8">AB FRÜHJAHR 2027</Big></Pop>
  <Pop t={t} a={E.testfahrten - 0.02} b={b} x={500} y={340}><Big s={126}>ERST NUR TESTS</Big></Pop><Pop t={t} a={E.ohne2 - 0.04} b={b} x={500} y={452}><Pill w={600} c={RED} s={42} h={76}>noch ohne zahlende Gäste</Pill></Pop></g>); };

const Fahrt: React.FC<G> = ({ t, E }) => { const b = ST.fahrt.t1 - 0.18, m = E.ganz - 0.2; return (<g>
  <Pop t={t} a={E.bis - 0.06} b={m} x={500} y={346}><Big s={138} c="#6A45C8">BIS ENDE 2027</Big></Pop><Q t={t} a={E.bis + 0.3} b={m} y={446}>Ziel der Anbieter</Q>
  <Pop t={t} a={E.ganz - 0.04} b={b} x={500} y={340}><Big s={110} c={RED}>GANZ OHNE FAHRER</Big></Pop>
  {(["VERNE", "PONY.AI", "UBER"] as const).map((n, i) => <Pop key={n} t={t} a={E.uber - 0.3 + 0.12 * i} b={b} x={262 + 238 * i} y={456}><Pill w={220} c={i === 2 ? C.ink : "#5A6275"} s={38} h={72}>{n}</Pill></Pop>)}</g>); };

const Handy: React.FC<G> = ({ t, E }) => { const b = ST.handy.t1 - 0.18; return (<g>
  <Pop t={t} a={E.social - 0.06} b={b} x={500} y={344}><Big s={98}>SOCIAL MEDIA AB <tspan fill={RED}>13?</tspan></Big></Pop></g>); };

const Umfrage: React.FC<G> = ({ t, E }) => { const m = E.darunter + 0.36; return (<g>
  <Pop t={t} a={ST.umfrage.t0 + 0.3} b={E.einund - 0.32} x={500} y={346}><Big s={126}>NEUE UMFRAGE</Big></Pop>
  <Pop t={t} a={E.einund - 0.08} x={500} y={362}><Big s={210} c={C.green}>{Math.round(81 * eo((t - E.einund + 0.08) / 0.75))} %</Big></Pop><Pop t={t} a={E.verbot - 0.3} b={m} x={500} y={516}><Pill w={640} c={C.ink} s={42} h={76}>für ein Verbot unter 13</Pill></Pop>
  <Pop t={t} a={m + 0.12} x={500} y={516}><Pill w={420} c={RED} s={52} h={90}>Und du?</Pill></Pop><Q t={t} a={E.einund + 0.4} b={99} y={606}>IW-Umfrage, 5.425 Erwachsene</Q></g>); };

// ---- Boten: ein Gegenstand fliegt über den Schnitt in die nächste Szene (Bahn über a = Schnitt −0,42 … +0,5 s)
const Bote: React.FC<{ t: number; at: number; p: [number, number, number][]; dreh?: number; children: React.ReactNode }> = ({ t, at, p, dreh = 0, children }) => {
  const u = (t - at + 0.42) / 0.92; if (u <= 0 || u >= 1) return null; const q = 1 - u, f = (i: number) => q * q * p[0][i] + 2 * q * u * p[1][i] + u * u * p[2][i];
  return <g transform={`translate(${f(0)},${f(1)}) rotate(${dreh * u}) scale(${f(2)})`}>{children}</g>;
};
const Ring: React.FC<{ t: number; at: number; reel?: boolean }> = ({ t, at, reel }) => {           // Kamera taucht durch Filmrolle bzw. Reifen
  const u = (t - at + 0.36) / 0.6; if (u <= 0 || u >= 1) return null; const s = 0.12 + 5.2 * u ** 2.6, o = cl(u / 0.15);
  return <g transform={`translate(540,900) rotate(${u * 160}) scale(${s})`} opacity={o}><circle r={190} fill="none" stroke={INK} strokeWidth={104} /><circle r={190} fill="none" stroke={reel ? "#C9D3E4" : "#3A4256"} strokeWidth={90} />{[0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map((i) => { const a = (i / 10) * Math.PI * 2; return reel ? <circle key={i} cx={190 * Math.cos(a)} cy={190 * Math.sin(a)} r={26} fill="#5B6178" stroke={INK} strokeWidth={6} /> : <path key={i} d="M-16,0 H16" transform={`rotate(${i * 36}) translate(218,0)`} stroke="#6C7690" strokeWidth={14} strokeLinecap="round" />; })}</g>;
};
const Taube: React.FC<{ t: number }> = ({ t }) => { const w = Math.sin(t * 20); return <g stroke={INK} strokeWidth={6} strokeLinejoin="round" fill="#fff"><path d={`M-6,-8 L-34,${-62 - 40 * w} Q14,${-70 - 40 * w} 34,-10 Z`} fill="#EDF2FA" /><path d="M-92,12 L-60,-4 Q-20,-26 40,-18 Q58,-40 80,-26 L98,-18 L82,-10 Q70,22 20,26 Q-26,30 -60,14 Z" /><path d={`M4,-8 L-10,${-70 - 44 * w} Q44,${-72 - 44 * w} 50,-6 Z`} /><circle cx={74} cy={-20} r={4} fill={INK} stroke="none" /></g>; };
const HutG = () => <g stroke={INK} strokeWidth={8} strokeLinejoin="round"><path d="M-110,20 Q-120,-14 -84,0 Q-50,8 -46,-6 L-34,-70 Q-14,-86 0,-70 Q14,-86 34,-70 L46,-6 Q50,8 84,0 Q120,-14 110,20 Q0,56 -110,20 Z" fill="#B9824F" /><path d="M-46,-6 Q0,14 46,-6 L42,-26 Q0,-8 -42,-26 Z" fill="#6B4226" /></g>;
const Blatt = () => <g><rect x={-62} y={-84} width={124} height={168} rx={8} fill="#FFFDF4" stroke={INK} strokeWidth={8} /><rect x={-40} y={-60} width={80} height={16} fill={C.ink} />{[0, 1, 2, 3].map((i) => <path key={i} d={`M-40,${-22 + i * 24} H${i % 2 ? 22 : 40}`} stroke="#A7AEBD" strokeWidth={8} strokeLinecap="round" />)}</g>;
const Herz: React.FC<{ c: string }> = ({ c }) => <path d="M0,42 C-60,2 -52,-44 -22,-44 C-8,-44 0,-32 0,-24 C0,-32 8,-44 22,-44 C52,-44 60,2 0,42 Z" fill={c} stroke={INK} strokeWidth={8} strokeLinejoin="round" />;
const Stimme = () => <g><rect x={-66} y={-84} width={132} height={168} rx={8} fill="#fff" stroke={INK} strokeWidth={8} />{[-36, 36].map((y, i) => <g key={y}><rect x={-46} y={y - 20} width={40} height={40} fill="#fff" stroke={INK} strokeWidth={6} /><path d={`M8,${y} H46`} stroke="#A7AEBD" strokeWidth={9} strokeLinecap="round" />{i === 0 && <path d={`M-42,${y - 2} l13,15 l26,-36`} fill="none" stroke={C.green} strokeWidth={12} strokeLinecap="round" strokeLinejoin="round" />}</g>)}</g>;
const Boten: React.FC<{ t: number }> = ({ t }) => (<g>
  <Bote t={t} at={ST.ruhe.t0} p={[[640, 880, 0.15], [700, 760, 1.9], [1260, 400, 1.4]]} dreh={-14}><Taube t={t} /></Bote>
  <Bote t={t} at={ST.western.t0} p={[[1240, 620, 1.3], [560, 380, 1.9], [-190, 900, 1.6]]} dreh={-420}><HutG /></Bote>
  <Ring t={t} at={ST.kino.t0} reel /><Ring t={t} at={ST.berlin.t0} />
  <Bote t={t} at={ST.robo.t0} p={[[-170, 560, 1.6], [520, 380, 2.4], [1240, 980, 1.8]]} dreh={300}><ChipG /></Bote>
  <Bote t={t} at={ST.unterschrift.t0} p={[[1220, 1100, 1.3], [560, 620, 2.0], [-190, 520, 1.5]]} dreh={-200}><Blatt /></Bote>
  <Bote t={t} at={ST.umfrage.t0} p={[[-190, 640, 1.5], [560, 620, 2.3], [1240, 1080, 1.7]]} dreh={24}><Stimme /></Bote>
  {[[110, RED, 0], [650, "#F78FB3", 0.1], [880, "#8E6BE8", 0.05]].map(([x, c, d]: any) => <Bote key={x} t={t - d - 0.16} at={ST.handy.t0} p={[[x, 2050, 1.5], [x + 70, 900, 2.1], [x - 30, -160, 1.7]]} dreh={26}><Herz c={c} /></Bote>)}
</g>);

export const NewsGraphics: React.FC<G> = (p) => (<g><Heute {...p} /><Kiew {...p} /><Ruhe {...p} /><Western {...p} /><Kino {...p} /><Robo {...p} /><Kongress {...p} /><Gesetz {...p} /><Berlin {...p} /><Fahrt {...p} /><Handy {...p} /><Umfrage {...p} /><Zaehler t={p.t} /><Boten t={p.t} /></g>);
