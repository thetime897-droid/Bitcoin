// Info-Grafiken „Mehrwertsteuer“: eine große Aussage je Moment, kleine Quellenzeile, Boten über den Schnitt.
import React from "react";
import { C, Pill, Pop, Tx } from "./graphics";
import { Big, Bote, Note, Q, Stamp } from "./bargeldGraphics";
import { ST } from "./mwstActs";

// Safezone (TikTok): alles Wichtige im roten Rahmen des Nutzers, siehe tools/safezone.py. Szene über "safe" in der JSON, Grafiken über GK.
const GK = 0.98, SZ = "translate(496,874) scale(0.82) translate(-540,-960)";
type G = { t: number; E: Record<string, number>; K: any };
const RED = "#E2434F", BLUE = "#2F6FDB", INK = "#080808";
const Zitat: React.FC<{ t: number; z: string[]; s: number; h?: number }> = ({ t, z, s, h = 1 }) => <g transform={`rotate(${-1 + 0.5 * Math.sin(t * 5)})`}><path transform={`scale(1,${h})`} d="M-380,-104 H380 Q410,-104 410,-74 V74 Q410,104 380,104 H150 L190,160 L70,104 H-380 Q-410,104 -410,74 V-74 Q-410,-104 -380,-104 Z" fill="#fff" stroke={C.ink} strokeWidth={8} strokeLinejoin="round" />{z.map((q, i) => <Tx key={i} y={(i - (z.length - 1) / 2) * s * 1.22} s={s} c={i === z.length - 1 ? RED : C.ink} ls={1}>{q}</Tx>)}</g>;

// weicher Staub beim Bruch: erst am Einschlag, dann eine Wolke am Boden (Teilchen: Ort, Weg, Beginn, Größe)
const RND = (i: number, k: number) => { const v = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return v - Math.floor(v); };
const STAUB = Array.from({ length: 58 }, (_, i) => { const u = i >= 18; return { x: u ? 540 + (RND(i, 1) - 0.5) * 1000 : 590 + (RND(i, 1) - 0.5) * 460, y: u ? 1560 + RND(i, 2) * 190 : 780 + (RND(i, 2) - 0.5) * 300, dx: (RND(i, 3) - 0.5) * (u ? 460 : 260), dy: u ? -90 - 230 * RND(i, 4) : 60 + 130 * RND(i, 4), a: u ? 0.42 + 0.5 * RND(i, 5) : 0.2 * RND(i, 5), d: u ? 1.0 + 0.6 * RND(i, 6) : 0.8, r: u ? 110 + 150 * RND(i, 7) : 60 + 90 * RND(i, 7), o: u ? 0.5 : 0.42 }; });
const Staub: React.FC<{ t: number; a: number; nur?: number }> = ({ t, a, nur = 99 }) => t < a || t > a + 2.6 ? null : (<g><defs><radialGradient id="staub"><stop offset="0" stopColor="#EFEADF" stopOpacity={1} /><stop offset="0.45" stopColor="#E6DFD1" stopOpacity={0.62} /><stop offset="1" stopColor="#DCD4C4" stopOpacity={0} /></radialGradient></defs>
  {STAUB.map((p, i) => { const u = (t - a - p.a) / p.d; if (i >= nur || u <= 0 || u >= 1) return null; const e = 1 - (1 - u) ** 2.4; return <ellipse key={i} cx={p.x + p.dx * e} cy={p.y + p.dy * e} rx={p.r * (0.35 + 0.9 * e)} ry={p.r * (0.3 + 0.7 * e)} fill="url(#staub)" opacity={p.o * Math.min(1, u / 0.12) * (1 - u) ** 1.2} />; })}</g>);

// Titelkarte „WORTBRUCH?“: ruckt beim ersten Treffer, reißt beim zweiten in zwei Hälften
const RISS = "L-6,-60 L34,-28 L-20,14 L26,52 L-10,92 L8,150";
const Karte = () => <g><rect x={-431} y={-111} width={880} height={254} rx={26} fill="rgba(17,19,24,0.2)" /><rect x={-440} y={-120} width={880} height={254} rx={26} fill="#fff" stroke={C.ink} strokeWidth={7} /><path d="M-440,-52 V-94 Q-440,-120 -414,-120 H414 Q440,-120 440,-94 V-52 Z" fill={RED} stroke={C.ink} strokeWidth={7} /><Tx y={-86} s={43} c="#fff" ls={3}>MEHRWERTSTEUER</Tx><Tx y={42} s={144} ls={2}>WORTBRUCH?</Tx></g>;
const Titel: React.FC<G> = ({ t, E }) => { const a = E.merz - 0.03, b = E.brechen - 0.12, u = t - b, v = t - a, r = v > 0 ? Math.exp(-7 * v) : 0; if (u > 0.75) return null;
  const q = Math.max(0, u), o = 1 - Math.min(1, Math.max(0, (u - 0.42) / 0.3)), h = (d: number) => `translate(${d * (14 * Math.min(1, q / 0.05) + 190 * q)},${-70 * q + 620 * q * q}) rotate(${d * (3 * Math.min(1, q / 0.05) + 34 * q)})`;
  return (<g transform={`translate(${500 + 13 * r * Math.sin(58 * v)},${392 + 10 * r * Math.sin(71 * v)}) rotate(${-2 + 2.4 * r * Math.sin(40 * v)}) scale(${1 + 0.07 * r})`} opacity={o}>
    <clipPath id="hl"><path d={`M-600,-300 H10 V-130 ${RISS} V400 H-600 Z`} /></clipPath><clipPath id="hr"><path d={`M600,-300 H10 V-130 ${RISS} V400 H600 Z`} /></clipPath>
    {u < 0 ? <Karte /> : [["hl", -1], ["hr", 1]].map(([id, d]) => <g key={id} transform={h(d as number)}><g clipPath={`url(#${id})`}><Karte /></g><path d={`M10,-120 ${RISS.replace("L8,150", "L4,134")}`} fill="none" stroke={C.ink} strokeWidth={7} strokeLinejoin="round" /></g>)}</g>); };

const Start: React.FC<G> = (p) => { const { t, E } = p, b = ST.start.t1 - 0.18; return (<g>
  <Titel {...p} /><Q t={t} a={-2} b={E.brechen - 0.3} y={566}>Wahlkampf 2025: Absage an höhere Mehrwertsteuer (dpa)</Q>
  <Pop t={t} a={E.hoehere - 0.06} b={b} x={500} y={352}><Big s={128} c={RED}>WIRD ES TEURER?</Big></Pop></g>); };

const Kanzler: React.FC<G> = ({ t, E }) => { const b = ST.kanzler.t1 - 0.18, m = E.legt - 0.12, n = E.wisse - 0.16; return (<g>
  <Pop t={t} a={E.kann - 0.02} b={m} x={500} y={340}><Big s={108}>NICHT MEHR</Big></Pop><Pop t={t} a={E.nicht - 0.04} b={m} x={500} y={458}><Big s={108} c={RED}>AUSGESCHLOSSEN</Big></Pop>
  <Pop t={t} a={E.legt - 0.02} b={n} x={500} y={344}><Big s={112}>LEGT SICH NICHT FEST</Big></Pop>
  <Pop t={t} a={E.wisse - 0.02} b={b} x={500} y={390}><Zitat t={t} s={60} z={["„Ich weiß nicht, was", "alles noch auf uns zukommt“"]} /></Pop><Q t={t} a={E.wisse + 0.25} b={b} y={578}>Merz im Podcast „Machtwechsel“, 22.12.2026 (gekürzt)</Q></g>); };

const Haushalt: React.FC<G> = ({ t, E }) => { const b = ST.haushalt.t1 - 0.18, m = E.mittel - 0.25, n = E.schraube - 0.34; return (<g>
  <Pop t={t} a={E.haushalt - 0.06} b={m} x={500} y={362}><Big s={126} c={RED}>GROSSE LÜCKEN</Big></Pop>
  <Pop t={t} a={E.hoert - 0.2} b={n} x={500} y={370}><Zitat t={t} s={56} h={0.86} z={["„Ihr könnt ruhig ein bisschen", "mehr Steuern erheben“"]} /></Pop><Q t={t} a={E.hoert} b={n} y={531}>so gibt Merz Stimmen aus der Wirtschaft wieder</Q>
  <Pop t={t} a={E.schraube - 0.1} b={b} x={500} y={352}><Big s={128} c={RED}>STEUERSCHRAUBE</Big></Pop></g>); };

const Kasse: React.FC<G> = ({ t, E }) => { const b = ST.kasse.t1 - 0.18, m = E.familie - 0.28; return (<g>
  <Pop t={t} a={E.disk + 0.02} b={m} x={500} y={350}><Big s={112}>WIRD <tspan fill={RED}>DISKUTIERT</tspan></Big></Pop><Q t={t} a={E.disk + 0.4} b={m} y={450}>laut Focus Online in Regierungskreisen</Q>
  <Pop t={t} a={E.monat - 0.04} b={b} x={500} y={364}><Big s={150} c={BLUE}>1.800 €</Big></Pop><Pop t={t} a={E.tausend + 0.3} b={b} x={500} y={486}><Pill w={480} c={C.ink} s={44} h={80}>Einkauf im Monat</Pill></Pop><Q t={t} a={E.dinge - 0.1} b={b} y={547}>Waren mit vollem Satz, Lebensmittel meist 7 %</Q></g>); };

const Jahr: React.FC<G> = ({ t, E }) => { const b = ST.jahr.t1 - 0.18, z = 30 * Math.max(1, Math.min(12, Math.floor((t - E.rund - 0.04) / 0.075) + 1)); return (<g>
  <Pop t={t} a={E.rund - 0.06} b={b} x={500} y={366}><Big s={150} c={RED}>+{z} € IM JAHR</Big></Pop>
  <Pop t={t} a={E.wenn - 0.04} b={b} x={500} y={492}><Pill w={760} c={C.ink} s={42} h={80}>wenn Händler alles weitergeben</Pill></Pop></g>); };

const Tuer: React.FC<G> = ({ t, E }) => { const m = E.aber - 0.14, n = E.wuerdest - 0.16; return (<g>
  <Stamp t={t} a={E.beschl + 0.1} b={m} y={386} w={840} s={92} c={C.green}>NICHTS BESCHLOSSEN</Stamp>
  <Pop t={t} a={E.aber - 0.02} b={n} x={500} y={360}><Big s={116}>DIE TÜR IST <tspan fill={RED}>NICHT ZU</tspan></Big></Pop>
  <Pop t={t} a={E.wuerdest - 0.02} x={500} y={356}><Big s={112}>MACHST DU DAS MIT?</Big></Pop><Pop t={t} a={E.frage} x={500} y={482}><Pill w={700} c={RED} s={44} h={84}>Schreib’s in die Kommentare</Pill></Pop></g>); };

const BonG = () => <g><path d="M-80,150 L-60,132 L-40,150 L-20,132 L0,150 L20,132 L40,150 L60,132 L80,150 V-150 H-80 Z" fill="#FFFEFA" stroke={INK} strokeWidth={9} strokeLinejoin="round" />{[-112, -84, -56].map((y) => <path key={y} d={`M-56,${y} H4 M30,${y} H56`} stroke="#8A90A0" strokeWidth={9} />)}<text y={12} textAnchor="middle" fontFamily="Inter, sans-serif" fontWeight={800} fontSize={38} fill={INK}>MwSt.</text><text y={100} textAnchor="middle" fontFamily="Anton" fontSize={82} fill={RED}>?? %</text></g>;
const TueteG = () => <g><path d="M-34,-84 V-112 Q-34,-136 0,-136 Q34,-136 34,-112 V-84" fill="none" stroke={INK} strokeWidth={11} /><path d="M-92,-90 H92 L106,120 H-106 Z" fill="#E8773C" stroke={INK} strokeWidth={10} strokeLinejoin="round" /><circle cy={18} r={48} fill="#fff" stroke={INK} strokeWidth={8} /><text y={40} textAnchor="middle" fontFamily="Inter, sans-serif" fontWeight={800} fontSize={62} fill={INK}>€</text></g>;
const Boten: React.FC<{ t: number }> = ({ t }) => (<g>
  <Bote t={t} at={ST.kanzler.t0} p={[[300, 2100, 1.2], [760, 900, 1.9], [860, -220, 1.3]]} dreh={-26}><BonG /></Bote>
  <Bote t={t} at={ST.kasse.t0} p={[[1280, 1250, 1.2], [620, 700, 1.9], [-240, 560, 1.3]]} dreh={-30}><TueteG /></Bote>
  <Bote t={t} at={ST.jahr.t0} p={[[1260, 620, 1.2], [760, 900, 1.9], [360, 2100, 1.4]]} dreh={40}><Note /></Bote>
</g>);

export const MwstGraphics: React.FC<G> = (p) => (<><g transform={SZ}><g transform="translate(40,30)"><Staub t={p.t} a={p.E.merz - 0.03} nur={18} /></g><Staub t={p.t} a={p.E.brechen - 0.12} /></g><g transform={`translate(540,-36) scale(${GK}) translate(-500,0)`}><Start {...p} /><Kanzler {...p} /><Haushalt {...p} /><Kasse {...p} /><Jahr {...p} /><Tuer {...p} /></g><Boten t={p.t} /></>);
