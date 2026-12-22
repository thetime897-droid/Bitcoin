// Info-Grafiken „Türkei-Skandal“: 1–2 große Aussagen je Ort; Vorwürfe immer als Vorwurf, Dementi gleich groß daneben, keine echten Gesichter.
import React from "react";
import { C, Card, Pill, Pop, Src, Tx, cl, eo } from "./graphics";
import { spring } from "./PandaPuppet";
import { SLAM, SL, ST } from "./tuerkeiActs";

type G = { t: number; E: Record<string, number> };
const I = "Inter, sans-serif", TR = "#E30A17", de = (v: number, n = 1) => v.toFixed(n).replace(".", ",");
const Big: React.FC<{ s: number; c?: string; children: React.ReactNode; y?: number }> = ({ s, c = C.ink, children, y = 0 }) => <Tx y={y} s={s} c={c} halo={s * 0.16} ls={1}>{children}</Tx>;
const Sub: React.FC<{ y?: number; children: React.ReactNode; s?: number; c?: string }> = ({ y = 0, children, s = 36, c = C.ink }) => <Tx y={y} s={s} c={c} f={I} w={800} halo={13}>{children}</Tx>;
// Stempel schlägt ein (groß → klein), leichtes Nachwackeln
const Stamp: React.FC<{ t: number; a: number; b: number; x: number; y: number; w: number; s: number; r?: number; c?: string; children: string }> = ({ t, a, b, x, y, w, s, r = -5, c = TR, children }) => {
  if (t < a || t > b + 0.2) return null; const u = t - a, k = 1 + 1.1 * Math.exp(-u * 17) + 0.03 * Math.exp(-u * 6) * Math.sin(u * 45), h = s * 1.62;
  return <g transform={`translate(${x},${y}) rotate(${r}) scale(${k})`} opacity={cl(u / 0.06) * (1 - cl((t - b) / 0.2))}><rect x={-w / 2} y={-h / 2} width={w} height={h} rx={14} fill="#fff" stroke={c} strokeWidth={11} /><rect x={-w / 2 + 13} y={-h / 2 + 13} width={w - 26} height={h - 26} rx={7} fill="none" stroke={c} strokeWidth={4} /><Tx s={s} c={c} ls={2}>{children}</Tx></g>;
};
// neutrale Silhouette statt Foto
const Head: React.FC<{ dutt?: boolean; c: string }> = ({ dutt, c }) => <g><circle r={78} fill={c} stroke={C.ink} strokeWidth={6} /><clipPath id={`hd${dutt ? 1 : 0}`}><circle r={75} /></clipPath><g clipPath={`url(#hd${dutt ? 1 : 0})`}>{dutt && <><circle cy={-58} r={15} fill="#2A2E45" /><circle cy={-18} r={38} fill="#2A2E45" /></>}<circle cy={dutt ? -10 : -16} r={28} fill="#8C93B0" /><path d="M-60,84 Q-56,22 0,22 Q56,22 60,84 Z" fill="#2A2E45" /></g></g>;
const Burst: React.FC<{ t: number; a: number; r: number; c: string }> = ({ t, a, r, c }) => { const u = t - a, k = spring(u, 3, 0.5); return <path transform={`rotate(${u * 12}) scale(${k})`} d={Array.from({ length: 28 }).map((_, i) => { const q = (i * Math.PI) / 14, R = i % 2 ? r * 0.8 : r * (1 + 0.1 * Math.sin(i * 2.3)); return `${i ? "L" : "M"}${(1.55 * R * Math.cos(q)).toFixed(1)},${(R * 0.86 * Math.sin(q)).toFixed(1)}`; }).join(" ") + "Z"} fill={c} stroke={C.ink} strokeWidth={8} strokeLinejoin="round" />; };

const Istanbul: React.FC<G> = ({ t, E }) => { const v = 20 * eo((t - E.zwanzig + 0.1) / 0.85), b = E.politik - 0.6, k = 1 + 0.06 * Math.exp(-t * 5) * Math.cos(t * 26); return (<g>
  <Pop t={t} a={-2} b={E.zwanzig - 0.24} x={500} y={296}><g transform={`rotate(-2) scale(${k * (1 + 0.012 * Math.sin(t * 9))})`}><rect x={-411} y={-86} width={840} height={190} rx={24} fill="rgba(17,19,24,0.2)" /><rect x={-420} y={-95} width={840} height={190} rx={24} fill="#fff" stroke={C.ink} strokeWidth={7} /><path d="M-420,-28 V-71 Q-420,-95 -396,-95 H396 Q420,-95 420,-71 V-28 Z" fill={TR} stroke={C.ink} strokeWidth={7} /><circle cx={-250} cy={-61} r={11} fill="#fff" opacity={Math.sin(t * 11) > -0.3 ? 1 : 0.25} /><Tx y={-61} s={44} c="#fff" ls={3}>BREAKING NEWS TÜRKEI</Tx><Tx y={37} s={98} ls={1}>KORRUPTIONSSKANDAL</Tx></g></Pop>
  <Pop t={t} a={E.zwanzig - 0.06} b={b} x={500} y={290}><Big s={186} c={TR}>{Math.round(v)} MRD. $</Big></Pop>
  <Stamp t={t} a={E.skandal - 0.02} b={b} x={500} y={1440} w={860} s={92} r={-4}>KORRUPTIONSSKANDAL</Stamp>
  <Pop t={t} a={E.zwanzig + 0.75} b={b} x={500} y={1745}><Pill w={400} c={C.ink} s={34} h={62}>1 Stufe = 1 Mrd. $</Pill></Pop>
  <Stamp t={t} a={E.politik - 0.42} b={ST.istanbul.t1 - 0.12} x={500} y={1455} w={800} s={104} r={-4}>BIS IN DIE POLITIK</Stamp></g>); };

const Saal: React.FC<G> = ({ t, E }) => { const b = ST.saal.t1 - 0.22; return (<g>
  <Pop t={t} a={ST.saal.t0 + 0.3} b={b} x={500} y={284}><Big s={92}>WER IST VERWICKELT?</Big></Pop>
  <Pop t={t} a={E.minist + 0.12} b={E.chef - 0.3} x={500} y={410}><Pill w={560} c={C.ink} s={38} h={74}>Vorwurf: Insiderhandel</Pill></Pop><Pop t={t} a={E.chef + 0.2} b={E.boerse - 0.3} x={500} y={410}><Pill w={540} c={C.ink} s={38} h={74}>Vorwurf: Schmiergeld</Pill></Pop>
  <Pop t={t} a={E.blutet - 0.1} b={b} x={500} y={440}><Big s={150} c={TR}>−25 %</Big></Pop></g>); };

const Eis: React.FC<G> = ({ t, E }) => { const m = E.halbe - 0.22, b = ST.eis.t1 - 0.22, v = 455 * eo((t - E.halbe + 0.05) / 0.8); return (<g>
  <Pop t={t} a={ST.eis.t0 + 0.34} b={E.fonds - 0.3} x={500} y={330}><g><rect x={-161} y={-116} width={340} height={260} rx={24} fill="rgba(17,19,24,0.16)" /><rect x={-170} y={-125} width={340} height={260} rx={24} fill="#fff" stroke={C.ink} strokeWidth={7} /><path d="M-170,-40 V-101 Q-170,-125 -146,-125 H146 Q170,-125 170,-101 V-40 Z" fill={TR} stroke={C.ink} strokeWidth={7} /><Tx y={-82} s={42} c="#fff" ls={2}>RÜCKBLICK</Tx><Tx y={22} s={66}>SEPTEMBER</Tx><Tx y={92} s={48} c={C.mute}>2026</Tx></g></Pop>
  <Pop t={t} a={E.fonds - 0.1} b={m} x={500} y={296}><Big s={150}>131 FONDS</Big></Pop><Pop t={t} a={E.zw2 - 0.08} b={m} x={500} y={452}><Big s={128} c={TR}>≈ 20 MRD. $</Big></Pop><Stamp t={t} a={E.koll + 0.1} b={m} x={500} y={620} w={560} s={82} c="#1F78C8">EINGEFROREN</Stamp>
  <Pop t={t} a={E.halbe - 0.08} b={b} x={500} y={310}><g><Big s={190} c={TR}>{v > 454 ? "455.000" : `${Math.round(v)}.000`}</Big><Big s={76} y={132}>ANLEGER BETROFFEN</Big></g></Pop><Pop t={t} a={E.nicht - 0.1} b={b} x={500} y={560}><Pill w={610} c={C.ink} s={40} h={78}>kommen nicht ans Geld</Pill></Pop>
  <g transform="translate(-40,-180)"><Src t={t} a={E.anleger} b={b}>Türkische Börsenaufsicht, 17.09.2026</Src></g></g>); };

const Studio: React.FC<G> = ({ t, E }) => { const b = ST.studio.t1 - 0.2; return (<g>
  {t > SLAM && t < E.fatma && <Pop t={t} a={SLAM} b={E.fatma - 0.34} x={500} y={480} r={-4}><g><Burst t={t} a={SLAM} r={250} c="#FFD21F" /><Tx s={150} c={TR} halo={24}>BÄM!</Tx></g></Pop>}
  <Pop t={t} a={E.fatma - 0.16} b={b} x={500} y={470}><Card w={820} h={400} bc={C.ink}><g transform="translate(-292,-50) scale(1.15)"><Head dutt c="#E7DDFA" /></g><Tx x={-170} y={-108} s={56} a="start">FATMA BETÜL</Tx><Tx x={-170} y={-36} s={72} a="start" c={TR}>SAYAN KAYA</Tx><Tx x={-168} y={34} s={34} c={C.mute} a="start" f={I} w={700}>Ex-Familienministerin</Tx></Card></Pop>
  <Pop t={t} a={E.erdo - 0.12} b={b} x={500} y={600}><Pill w={700} c={C.ink} s={42} h={80}>lange Erdoğan-Vertraute</Pill></Pop></g>); };

const Crash: React.FC<G> = ({ t, E }) => { const m = E.bestr - 0.24, b = ST.crash.t1 - 0.22; return (<g>
  <Pop t={t} a={ST.crash.t0 + 0.32} b={m} x={500} y={250}><Pill w={330} c={C.ink} s={38} h={70}>Der Vorwurf</Pill></Pop><Pop t={t} a={E.aktien - 0.08} b={m} x={500} y={368}><Big s={112}>AKTIEN VERKAUFT</Big></Pop><Pop t={t} a={E.tag - 0.08} b={m} x={500} y={506}><Big s={100} c={TR}>1 TAG VOR DEM CRASH</Big></Pop>
  <Pop t={t} a={E.bestr - 0.08} b={b} x={500} y={360}><g><path d="M-400,-120 H400 Q426,-120 426,-94 V94 Q426,120 400,120 H-90 L-170,196 L-176,120 H-400 Q-426,120 -426,94 V-94 Q-426,-120 -400,-120 Z" fill="#fff" stroke={C.ink} strokeWidth={8} strokeLinejoin="round" /><Tx y={-52} s={96} c={C.green}>SIE BESTREITET</Tx><Tx y={56} s={58}>INSIDERWISSEN</Tx></g></Pop>
  <Stamp t={t} a={E.haus - 0.16} b={b} x={500} y={660} w={620} s={100}>HAUSARREST</Stamp></g>); };

const Koffer: React.FC<G> = ({ t, E }) => { const b = ST.koffer.t1 - 0.22, m = E.lira - 0.26; return (<g>
  <Pop t={t} a={ST.koffer.t0 + 0.34} b={E.ermittler + 0.32} x={500} y={300}><g><Big s={118} c={TR}>NOCH HÖHER</Big>{[0, 1, 2].map((i) => <path key={i} transform={`translate(${-110 + i * 110},${150 - 22 * ((t * 2 + i * 0.3) % 1)})`} d="M-34,24 L0,-14 L34,24" fill="none" stroke={C.ink} strokeWidth={17} strokeLinecap="round" strokeLinejoin="round" />)}</g></Pop>
  <Pop t={t} a={E.chef2 - 0.12} b={m} x={500} y={320}><Card w={820} h={230}><g transform="translate(-300,0)"><Head c="#DCE9FF" /></g><Tx x={-196} y={-30} s={76} a="start">EX-NOTENBANKCHEF</Tx><Tx x={-194} y={48} s={34} c={C.mute} a="start" f={I} w={700}>im Visier der Ermittler</Tx></Card></Pop>
  <Pop t={t} a={E.lira - 0.06} b={b} x={500} y={290}><Big s={158} c={TR}>20 MRD. LIRA</Big></Pop><Pop t={t} a={E.schmier - 0.1} b={b} x={500} y={428}><Big s={90}>SCHMIERGELD?</Big></Pop><Pop t={t} a={E.lira + 0.12} b={b} x={500} y={526}><Pill w={560} c={C.ink} s={36} h={68}>Vorwurf, nicht bewiesen</Pill></Pop></g>); };

const Grenze: React.FC<G> = ({ t, E }) => { const b = ST.grenze.t1 - 0.2; return (<g>
  <Pop t={t} a={E.er - 0.05} b={b} x={500} y={330}><g><path d="M-370,-84 H370 Q396,-84 396,-58 V58 Q396,84 370,84 H-60 L-130,146 L-136,84 H-370 Q-396,84 -396,58 V-58 Q-396,-84 -370,-84 Z" fill="#fff" stroke={C.ink} strokeWidth={8} strokeLinejoin="round" /><Tx s={96} c={C.green}>ER BESTREITET DAS</Tx></g></Pop>
  <Stamp t={t} a={E.nichtaus + 0.02} b={b} x={500} y={620} w={760} s={100} r={-5}>AUSREISEVERBOT</Stamp></g>); };

const Anklage: React.FC<G> = ({ t, E }) => { const b = ST.anklage.t1 - 0.22, m = E.verd - 0.24, u = cl((t - E.anklage + 0.05) / 1.35), L = [250, 380, 380, 350, 380, 240], tot = L.reduce((a, q) => a + q, 0); let rest = u * tot, px = -190, py = -60;
  const lines = L.map((w, i) => { const d = cl(rest, 0, w); if (rest > 0) { px = -190 + d; py = -60 + i * 58; } rest -= w; return d > 0 && <path key={i} d={`M-190,${-60 + i * 58} h${d}`} stroke={i ? C.mute : C.ink} strokeWidth={15} strokeLinecap="round" />; });
  return (<g><Pop t={t} a={ST.anklage.t0 + 0.3} b={m} x={490} y={700} r={-3}><g><rect x={-248} y={-300} width={516} height={640} rx={16} fill="rgba(17,19,24,0.18)" /><rect x={-260} y={-314} width={520} height={640} rx={16} fill="#fff" stroke={C.ink} strokeWidth={8} /><Tx y={-196} s={116} c={TR} ls={2}>ANKLAGE</Tx><path d="M-190,-118 h380" stroke={C.ink} strokeWidth={7} />{lines}
    <g transform={`translate(${px + 8},${py + 4 * Math.sin(t * 38)}) rotate(28)`}><path d="M0,0 L-17,-46 V-210 H17 V-46 Z" fill="#3F8CF0" stroke={C.ink} strokeWidth={7} strokeLinejoin="round" /><path d="M0,0 L-17,-46 H17 Z" fill={C.gold} stroke={C.ink} strokeWidth={7} strokeLinejoin="round" /></g></g></Pop>
    <Pop t={t} a={E.verd - 0.1} b={b} x={500} y={296}><g><Big s={196}>{Math.round(678 * eo((t - E.verd + 0.08) / 1.0))}</Big><Big s={82} y={136}>VERDÄCHTIGE</Big></g></Pop><Pop t={t} a={E.u140 - 0.08} b={b} x={500} y={566}><Big s={112} c={TR}>≈ 140 IN U-HAFT</Big></Pop>
    <Pop t={t} a={E.verd + 0.9} b={b} x={500} y={1790}><Pill w={390} c={C.ink} s={32} h={60}>1 Figur = 1 Person</Pill></Pop></g>); };

const Hafen: React.FC<G> = ({ t, E }) => { const m = E.jets - 0.36, b = ST.hafen.t1 - 0.2, v = 3.8 * eo((t - E.mrd38 + 0.06) / 0.8); return (<g>
  <Pop t={t} a={E.p214 + 0.22} b={E.mrd38 - 0.2} x={500} y={310}><g><Big s={200}>214</Big><Big s={82} y={140}>PERSONEN &amp; FIRMEN</Big></g></Pop>
  <Pop t={t} a={E.mrd38 - 0.06} b={m} x={500} y={310}><Big s={184} c={TR}>{de(v)} MRD. $</Big></Pop><Pop t={t} a={E.abk - 0.1} b={m} x={500} y={460}><Pill w={630} c={C.ink} s={40} h={78}>sollen sie kassiert haben</Pill></Pop>
  <Stamp t={t} a={E.beschl - 0.24} b={b} x={500} y={330} w={780} s={112}>BESCHLAGNAHMT</Stamp></g>); };

const Rutsche: React.FC<G> = ({ t, E }) => { const b = ST.rutsche.t1 - 0.22, m = SL[0] - 0.2; return (<g>
  <Pop t={t} a={E.bist - 0.1} b={m} x={500} y={300}><g><Big s={156}>BIST 100</Big><Sub y={112}>der türkische Leitindex</Sub></g></Pop>
  <Pop t={t} a={E.p25 - 0.06} b={b} x={500} y={310}><Big s={226} c={TR}>−{Math.round(25 * eo((t - E.p25 + 0.08) / 0.8))} %</Big></Pop><Pop t={t} a={E.keine - 0.1} b={b} x={500} y={480}><Pill w={620} c={C.ink} s={42} h={80}>keine Erholung in Sicht</Pill></Pop>
  <g transform="translate(-40,945)"><Src t={t} a={E.unter} b={b}>BIST 100: 11.09.2026 → Mitte Dezember 2026, gerundet</Src></g></g>); };

const Tresor: React.FC<G> = ({ t, E }) => { const b = ST.tresor2.t1 - 0.2, m = E.mrd17 - 0.24; return (<g>
  <Pop t={t} a={ST.tresor2.t0 + 0.34} b={m} x={500} y={294}><Big s={102}>RESERVEN SCHMELZEN</Big></Pop><Pop t={t} a={E.reserven + 0.1} b={m} x={500} y={410}><Pill w={430} c={C.ink} s={34} h={64}>1 Barren = 1 Mrd. $</Pill></Pop>
  <Pop t={t} a={E.mrd17 - 0.08} b={b} x={500} y={300}><Big s={186} c={TR}>−17 MRD. $</Big></Pop><Pop t={t} a={E.mrd17 + 0.16} b={b} x={500} y={446}><Pill w={440} c={C.ink} s={40} h={76}>in nur 1 Woche</Pill></Pop>
  <g transform="translate(-40,-316)"><Src t={t} a={E.mrd17 + 0.1} b={b}>Zentralbank, Woche bis 20.11.2026: 159 → 142 Mrd. $</Src></g></g>); };

const Zins: React.FC<G> = ({ t, E }) => <Pop t={t} a={E.zins - 0.05} b={ST.zins.t1 - 0.2} x={500} y={254}><Big s={104}>LEITZINS <tspan fill={TR}>BLEIBT</tspan></Big></Pop>;

const Uhr: React.FC<G> = ({ t, E }) => { const m = E.sonst - 0.24; return (<g>
  <Pop t={t} a={E.uhr - 0.12} b={E.juni - 0.16} x={500} y={290}><Big s={130} c={TR}>DIE UHR TICKT</Big></Pop>
  <Pop t={t} a={E.juni - 0.05} b={m} x={500} y={280}><g><Tx y={-54} s={52} halo={12}>FRIST BIS</Tx><Big s={150} y={50} c={TR}>JUNI 2027</Big></g></Pop>
  <Pop t={t} a={E.msci - 0.1} b={m} x={500} y={444}><Pill w={600} c={C.ink} s={38} h={74}>Index-Anbieter MSCI prüft</Pill></Pop>
  <Stamp t={t} a={E.droht - 0.04} b={99} x={500} y={310} w={800} s={122} r={-4}>HERABSTUFUNG?</Stamp><Pop t={t} a={E.herab} x={500} y={478}><Pill w={700} c={C.ink} s={38} h={74}>raus aus den Emerging Markets</Pill></Pop></g>); };

const R: Record<string, React.FC<G>> = { istanbul: Istanbul, saal: Saal, eis: Eis, studio: Studio, crash: Crash, koffer: Koffer, grenze: Grenze, anklage: Anklage, hafen: Hafen, rutsche: Rutsche, tresor2: Tresor, zins: Zins, uhr: Uhr };
export const TuerkeiGraphics: React.FC<G & { K: any }> = ({ t, E }) => <g>{Object.entries(R).map(([r, Q]) => t >= ST[r].t0 - 0.05 && t < ST[r].t1 + 0.1 && <Q key={r} t={t} E={E} />)}</g>;
