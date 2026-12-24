// Info-Grafiken „Bargeld“: Kanalname oben, 1–2 große Aussagen je Ort, Boten tragen den Blick über den Schnitt.
import React from "react";
import { C, Pill, Pop, Src, Tx, cl, eo } from "./graphics";
import { ST } from "./bargeldActs";

type G = { t: number; E: Record<string, number>; K: any };
const RED = "#E2434F", BLUE = "#2F6FDB", INK = "#080808";
const Big: React.FC<{ s: number; c?: string; children: React.ReactNode; y?: number }> = ({ s, c = C.ink, children, y = 0 }) => <Tx y={y} s={s} c={c} halo={s * 0.16} ls={1}>{children}</Tx>;
const Stamp: React.FC<{ t: number; a: number; b: number; y: number; w: number; s: number; c?: string; children: string }> = ({ t, a, b, y, w, s, c = RED, children }) => {
  if (t < a || t > b + 0.2) return null; const u = t - a, k = 1 + 1.1 * Math.exp(-u * 17) + 0.03 * Math.exp(-u * 6) * Math.sin(u * 45), h = s * 1.62;
  return <g transform={`translate(500,${y}) rotate(-3) scale(${k})`} opacity={cl(u / 0.06) * (1 - cl((t - b) / 0.2))}><rect x={-w / 2} y={-h / 2} width={w} height={h} rx={14} fill="#fff" stroke={c} strokeWidth={11} /><rect x={-w / 2 + 13} y={-h / 2 + 13} width={w - 26} height={h - 26} rx={7} fill="none" stroke={c} strokeWidth={4} /><Tx s={s} c={c} ls={2}>{children}</Tx></g>;
};
const Q: React.FC<{ t: number; a: number; b: number; y: number; children: string }> = ({ t, a, b, y, children }) => <g transform={`translate(-40,${y - 856})`}><Src t={t} a={a} b={b}>{children}</Src></g>;
const Kanal = () => <g transform="translate(540,216)"><rect x={-262} y={-26} width={524} height={52} rx={26} fill={C.ink} /><rect x={118} y={-26} width={144} height={52} rx={26} fill={RED} /><Tx x={-74} s={29} c="#fff" f="Inter, sans-serif" w={800}>PANDA INVESTIERT</Tx><Tx x={190} s={29} c="#fff" f="Inter, sans-serif" w={800}>TALKS</Tx></g>;

const Start: React.FC<G> = ({ t, E }) => { const k = 1 + 0.06 * Math.exp(-t * 5) * Math.cos(t * 26), b = ST.start.t1 - 0.18; return (<g>
  <Pop t={t} a={-2} b={E.kurz - 0.1} x={500} y={352}><g transform={`rotate(-2) scale(${k * (1 + 0.01 * Math.sin(t * 9))})`}><rect x={-391} y={-83} width={800} height={184} rx={24} fill="rgba(17,19,24,0.2)" /><rect x={-400} y={-92} width={800} height={184} rx={24} fill="#fff" stroke={C.ink} strokeWidth={7} /><path d="M-400,-26 V-68 Q-400,-92 -376,-92 H376 Q400,-92 400,-68 V-26 Z" fill={RED} stroke={C.ink} strokeWidth={7} /><Tx y={-59} s={43} c="#fff" ls={3}>HAST DU GENUG?</Tx><Tx y={36} s={108} ls={2}>BARGELD ZU HAUSE</Tx></g></Pop>
  <Pop t={t} a={E.weihn - 0.1} b={E.mio - 0.2} x={500} y={344}><Big s={104}>VOR WEIHNACHTEN</Big></Pop>
  <Pop t={t} a={E.mio - 0.06} b={b} x={500} y={344}><Big s={140} c={RED}>{(2.6 * eo((t - E.mio + 0.06) / 0.7)).toFixed(1).replace(".", ",")} MILLIONEN</Big></Pop>
  <Pop t={t} a={E.ploetz + 0.1} b={b} x={500} y={462}><Pill w={680} c={C.ink} s={44} h={80}>ohne Online-Banking</Pill></Pop><Q t={t} a={E.mio + 0.5} b={E.ploetz - 0.05} y={448}>rund 2,6 Mio. Kunden laut ECO, 22.12.</Q></g>); };

const Bank: React.FC<G> = ({ t, E }) => { const b = ST.bank.t1 - 0.18, m = E.angegr - 0.2, n = E.gehoert - 0.2; return (<g>
  <Pop t={t} a={E.groesste - 0.1} b={m} x={500} y={340}><Big s={100}>PORTUGALS</Big></Pop><Pop t={t} a={E.groesste + 0.04} b={m} x={500} y={452}><Big s={112} c={BLUE}>GRÖSSTE BANK</Big></Pop>
  <Stamp t={t} a={E.angegr - 0.04} b={n} y={390} w={800} s={122}>CYBERANGRIFF</Stamp>
  <Pop t={t} a={E.staat - 0.24} b={b} x={500} y={344}><Big s={118}>GEHÖRT DEM STAAT</Big></Pop></g>); };

const App: React.FC<G> = ({ t, E }) => { const b = ST.app.t1 - 0.18, m = E.ueber - 0.14, n = E.keine - 0.14, o = E.tagelang - 0.16; return (<g>
  <Stamp t={t} a={E.tot - 0.08} b={m} y={386} w={560} s={130}>APP TOT</Stamp>
  <Pop t={t} a={E.ueber - 0.04} b={n} x={500} y={346}><Big s={128}>ÜBERWEISUNG?</Big></Pop><Pop t={t} a={E.keine - 0.04} b={o} x={500} y={346}><Big s={138} c={RED}>KEINE CHANCE</Big></Pop>
  <Pop t={t} a={E.tagelang - 0.06} b={b} x={500} y={346}><Big s={160}>TAGELANG</Big></Pop></g>); };

const Tresor: React.FC<G> = ({ t, E }) => { const b = ST.tresor.t1 - 0.18, m = E.karten - 0.22, n = E.jetzt - 0.22; return (<g>
  <Pop t={t} a={E.geld - 0.04} b={m} x={500} y={344}><Big s={126} c={C.green}>GELD IST SICHER</Big></Pop><Q t={t} a={E.geld + 0.4} b={m} y={446}>nach Angaben der Bank</Q>
  <Pop t={t} a={E.karten - 0.06} b={n} x={500} y={344}><Big s={104} c={C.green}>KARTEN LIEFEN WEITER</Big></Pop>
  <Pop t={t} a={E.jetzt - 0.12} b={b} x={500} y={346}><g transform={`rotate(${1.2 * Math.sin(t * 14)})`}><Big s={132} c={RED}>ABER JETZT …</Big></g></Pop></g>); };

const Podium: React.FC<G> = ({ t, E }) => { const b = ST.podium.t1 - 0.18, m = E.habt - 0.16; return (<g>
  <Pop t={t} a={E.chef - 0.06} b={b} x={500} y={312}><Pill w={760} c={C.ink} s={42} h={78}>Portugals Zentralbankchef</Pill></Pop>
  <Pop t={t} a={m} b={b} x={500} y={466}><g transform={`rotate(${-2 + 0.7 * Math.sin(t * 7)})`}><path d="M-370,-92 H370 Q400,-92 400,-62 V52 Q400,82 370,82 H170 L230,142 L96,82 H-370 Q-400,82 -400,52 V-62 Q-400,-92 -370,-92 Z" fill="#fff" stroke={C.ink} strokeWidth={8} strokeLinejoin="round" /><Tx y={-4} s={88} c={RED} ls={1}>BARGELD ZU HAUSE!</Tx></g></Pop><Q t={t} a={m + 0.3} b={b} y={626}>sinngemäß, 22.12.2026</Q></g>); };

const Europa: React.FC<G> = ({ t, E }) => { const b = ST.europa.t1 - 0.18, m = E.ezb - 0.24; return (<g>
  <Pop t={t} a={E.denkt - 0.02} b={m} x={500} y={340}><Big s={118}>NUR <tspan fill={RED}>PORTUGAL?</tspan></Big></Pop>
  <Pop t={t} a={E.ezb - 0.08} b={b} x={500} y={340}><Big s={104} c={BLUE}>EZB-BANKENAUFSICHT</Big></Pop></g>); };

const Zaehl: React.FC<G> = ({ t, E }) => { const b = ST.zaehl.t1 - 0.18, m = E.auch - 0.1; const n = (a: number, z: number, d: number) => Math.round(z * eo((t - a) / d)); return (<g>
  <Pop t={t} a={E.meldet - 0.02} b={m} x={262} y={400}><Big s={190} c="#6E84AE">{n(E.meldet, 45, 0.4)}</Big></Pop>
  <Pop t={t} a={E.doppelt - 0.04} b={m} x={652} y={400}><Big s={220} c={RED}>{n(E.doppelt, 90, 1.1)}</Big></Pop><Pop t={t} a={E.doppelt + 0.02} b={m} x={446} y={400}><Tx s={96} c={C.ink} halo={14}>→</Tx></Pop>
  <Pop t={t} a={E.cyber - 0.04} b={m} x={500} y={556}><Pill w={720} c={C.ink} s={40} h={76}>Cybervorfälle bei Banken</Pill></Pop><Q t={t} a={E.cyber + 0.3} b={m} y={644}>der EZB gemeldet</Q>
  <Pop t={t} a={E.raet - 0.06} b={b} x={500} y={344}><Big s={104}>EZB-AUFSICHT RÄT:</Big></Pop><Pop t={t} a={E.bar3 - 0.1} b={b} x={500} y={474}><Big s={160} c={C.green}>BARGELD</Big></Pop></g>); };

const Kueche: React.FC<G> = ({ t, E }) => { const b = ST.kueche.t1 - 0.18, m = E.siebzig - 0.2, n = E.drei - 0.22; return (<g>
  <Pop t={t} a={E.wieviel - 0.16} b={m} x={500} y={344}><Big s={160}>WIE VIEL?</Big></Pop>
  <Pop t={t} a={E.siebzig - 0.06} b={n} x={500} y={348}><Big s={158} c={C.green}>{t < E.hundert - 0.1 ? "70 €" : "70–100 €"}</Big></Pop><Pop t={t} a={E.person - 0.08} b={n} x={500} y={478}><Pill w={420} c={C.ink} s={46} h={82}>pro Person</Pill></Pop>
  <Pop t={t} a={E.drei - 0.08} b={b} x={500} y={344}><Big s={138}>FÜR 3 TAGE</Big></Pop><Q t={t} a={E.drei + 0.2} b={b} y={450}>Richtwert, u. a. in Österreich und Finnland</Q></g>); };

const Museum: React.FC<G> = ({ t, E }) => { const b = E.frage - 0.2; return (<g>
  <Pop t={t} a={E.bar4 - 0.06} b={b} x={500} y={340}><Big s={98} c={RED}>BARGELD ABSCHAFFEN?</Big></Pop>
  <Pop t={t} a={E.abschaffen - 0.1} b={b} x={500} y={456}><Pill w={760} c={C.green} s={44} h={82}>EU-Plan: Bargeld bleibt</Pill></Pop>
  <Pop t={t} a={E.frage} x={500} y={340}><Big s={150}>UND DU?</Big></Pop><Pop t={t} a={E.frage + 0.16} x={500} y={468}><Pill w={800} c={RED} s={42} h={84}>Wie viel Bargeld hast du daheim?</Pill></Pop></g>); };

// ---- Boten: ein Gegenstand fliegt über den Schnitt in die nächste Szene (Bahn über a = Schnitt −0,42 … +0,5 s)
const Bote: React.FC<{ t: number; at: number; p: [number, number, number][]; dreh?: number; children: React.ReactNode }> = ({ t, at, p, dreh = 0, children }) => {
  const u = (t - at + 0.42) / 0.92; if (u <= 0 || u >= 1) return null; const q = 1 - u, f = (i: number) => q * q * p[0][i] + 2 * q * u * p[1][i] + u * u * p[2][i];
  return <g transform={`translate(${f(0)},${f(1)}) rotate(${dreh * u}) scale(${f(2)})`}>{children}</g>;
};
const Note: React.FC<{ c?: string; n?: string }> = ({ c = "#F08A3C", n = "50" }) => <g><rect x={-104} y={-54} width={208} height={108} rx={9} fill={c} stroke={INK} strokeWidth={8} /><rect x={-88} y={-38} width={176} height={76} rx={5} fill="none" stroke="#fff" strokeWidth={4} opacity={0.8} /><circle cx={46} r={25} fill="#FFFDF4" stroke={INK} strokeWidth={4} /><text x={46} y={13} textAnchor="middle" fontFamily="Inter, sans-serif" fontWeight={800} fontSize={36} fill={INK}>€</text><text x={-34} y={23} textAnchor="middle" fontFamily="Anton" fontSize={64} fill="#fff">{n}</text></g>;
const Kaefer = () => <g stroke={INK} strokeWidth={8} strokeLinecap="round">{[-34, 0, 34].map((x) => <path key={x} d={`M${x},-40 l-14,-34 M${x},40 l-14,34`} fill="none" />)}<ellipse rx={74} ry={48} fill={RED} /><circle cx={78} r={28} fill="#3A2A3C" /><path d="M-70,0 H52" /><circle cx={-24} cy={-20} r={8} fill={INK} stroke="none" /><circle cx={20} cy={20} r={8} fill={INK} stroke="none" /></g>;
const KarteG = () => <g><rect x={-100} y={-64} width={200} height={128} rx={16} fill={BLUE} stroke={INK} strokeWidth={9} /><rect x={-100} y={-36} width={200} height={24} fill="#1C2B52" /><rect x={-76} y={12} width={44} height={32} rx={6} fill="#F2B632" stroke={INK} strokeWidth={4} /><path d="M4,30 H72" stroke="#CFE0FF" strokeWidth={9} strokeLinecap="round" /></g>;
const Pin = () => <g><path d="M0,96 C-22,40 -62,16 -62,-28 A62,62 0 0 1 62,-28 C62,16 22,40 0,96 Z" fill={RED} stroke={INK} strokeWidth={9} strokeLinejoin="round" /><circle cy={-28} r={24} fill="#fff" stroke={INK} strokeWidth={6} /></g>;
const Boten: React.FC<{ t: number }> = ({ t }) => (<g>
  {([[-190, 520, 0, 30], [-210, 980, 0.09, 22]] as const).map(([x, y, d, w]) => <Bote key={y} t={t - d} at={ST.bank.t0} p={[[x, y, 1.3], [520, y - 180, 2.1], [1260, y + 60, 1.4]]} dreh={w}><Kaefer /></Bote>)}
  <Bote t={t} at={ST.app.t0} p={[[1240, 520, 1.2], [560, 640, 2.0], [-220, 700, 1.4]]} dreh={-24}><Note /></Bote>
  <Bote t={t} at={ST.tresor.t0} p={[[1250, 1250, 1.2], [600, 640, 2.0], [-220, 420, 1.3]]} dreh={-200}><KarteG /></Bote>
  <Bote t={t} at={ST.europa.t0} p={[[700, -190, 1.2], [560, 620, 2.2], [380, 1000, 0.5]]} dreh={0}><Pin /></Bote>
  <Bote t={t} at={ST.kueche.t0} p={[[1240, 700, 1.3], [560, 560, 2.1], [-230, 900, 1.5]]} dreh={-340}><Note c="#3F8CF0" n="20" /></Bote>
  <Bote t={t} at={ST.museum.t0} p={[[330, 2060, 1.3], [820, 900, 2.1], [820, -170, 1.4]]} dreh={30}><Note /></Bote>
</g>);

export const BargeldGraphics: React.FC<G> = (p) => (<g><Start {...p} /><Bank {...p} /><App {...p} /><Tresor {...p} /><Podium {...p} /><Europa {...p} /><Zaehl {...p} /><Kueche {...p} /><Museum {...p} /><Kanal /><Boten t={p.t} /></g>);
