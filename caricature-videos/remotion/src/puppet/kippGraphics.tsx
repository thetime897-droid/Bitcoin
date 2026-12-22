// Info-Grafiken des Kipp-Shorts: wenige, große Zahlen oben (y 200–870); vieles steht als 3D-Text direkt im Ort.
import React from "react";
import { C, Card, Pill, Pop, Src, Tx, cl, eo, io } from "./graphics";
import { spring } from "./PandaPuppet";
import { ST } from "./kippActs";

type G = { t: number; E: Record<string, number> };
const I = "Inter, sans-serif", de = (v: number, n = 1) => v.toFixed(n).replace(".", ",");
const Big: React.FC<{ s: number; c?: string; children: React.ReactNode; y?: number }> = ({ s, c = C.ink, children, y = 0 }) => <Tx y={y} s={s} c={c} halo={s * 0.16} ls={1}>{children}</Tx>;
const Sub: React.FC<{ y?: number; children: React.ReactNode; s?: number; c?: string }> = ({ y = 0, children, s = 34, c = C.ink }) => <Tx y={y} s={s} c={c} f={I} w={800} halo={12}>{children}</Tx>;

// Stabilitäts-Anzeige (ohne erfundene Prozente): Balken links, fällt mit jedem Stein
const Meter: React.FC<{ t: number; a: number; b: number; steps: [number, number][]; x?: number }> = ({ t, a, b, steps, x = 118 }) => {
  if (t < a || t > b + 0.25) return null;
  let v = steps[0][1]; for (const [z, q] of steps.slice(1)) v += (q - v) * cl(spring(t - z, 2, 0.55), 0, 1.15);
  v = cl(v, 0.02, 1); const H = 330, col = v > 0.6 ? C.green : v > 0.32 ? C.gold : C.red, sh = v < 0.32 ? 3 * Math.sin(t * 40) : 0;
  return (<Pop t={t} a={a} b={b} x={x + sh} y={560}><g><rect x={-35} y={-H / 2 + 8} width={84} height={H} rx={24} fill="rgba(17,19,24,0.16)" /><rect x={-42} y={-H / 2} width={84} height={H} rx={24} fill="#fff" stroke={C.ink} strokeWidth={7} />
    <rect x={-27} y={H / 2 - 15 - (H - 30) * v} width={54} height={(H - 30) * v} rx={13} fill={col} />{[0.25, 0.5, 0.75].map((q) => <path key={q} d={`M-27,${H / 2 - 15 - (H - 30) * q} h20`} stroke={C.ink} strokeWidth={4} />)}<Tx y={H / 2 + 34} s={33} halo={10}>STABILITÄT</Tx></g></Pop>);
};
const Cross: React.FC<{ k: number; r: number }> = ({ k, r }) => <g fill="none" strokeLinecap="round">{[["#111318", 40], [C.red, 24]].map(([c, w]) => <g key={c as string} stroke={c as string} strokeWidth={w as number}><path d={`M${-r},${-r} L${-r + 2 * r * cl(k * 2)},${-r + 2 * r * cl(k * 2)}`} />{k > 0.5 && <path d={`M${r},${-r} L${r - 2 * r * cl(k * 2 - 1)},${-r + 2 * r * cl(k * 2 - 1)}`} />}</g>)}</g>;

const Turm: React.FC<G> = ({ t, E }) => (<g>
  <Pop t={t} a={0.08} b={E.bank - 0.55} x={500} y={330} from={0.75}><Card w={800} h={250}><Tx y={-52} s={74} ls={1}>KIPPT UNSER</Tx><Tx y={46} s={92} c={C.red}>WIRTSCHAFTSSYSTEM?</Tx></Card></Pop>
  <Pop t={t} a={1.5} b={E.bank - 0.55} x={500} y={496}><Pill w={470} c={C.ink} s={36}>in den nächsten 5 Jahren</Pill></Pop>
  <Pop t={t} a={E.bank - 0.14} b={E.turm - 0.55} x={272} y={400} r={-3}><Card w={330} h={300}><g stroke={C.ink} strokeWidth={7} strokeLinejoin="round" transform="translate(0,-34)"><path d="M-92,-34 L0,-92 L92,-34 Z" fill={C.gold} />{[-62, -21, 21, 62].map((x) => <rect key={x} x={x - 11} y={-30} width={22} height={74} fill="#E9ECF2" />)}<rect x={-96} y={44} width={192} height={22} fill="#fff" /></g><Tx y={96} s={62}>BANK</Tx><Cross k={(t - E.bank - 0.1) / 0.3} r={104} /></Card></Pop>
  <Pop t={t} a={E.ki - 0.1} b={E.turm - 0.55} x={272} y={736} r={3}><Card w={330} h={286} bc={C.red}><g transform="translate(0,-34)" stroke={C.ink} strokeWidth={7}>{[-34, 0, 34].map((q) => <path key={q} d={`M${q},-62 v-20 M${q},62 v20 M-62,${q} h-20 M62,${q} h20`} strokeLinecap="round" />)}<rect x={-62} y={-62} width={124} height={124} rx={18} fill={C.red} /><g stroke="none"><Tx s={76} c="#fff">KI</Tx></g></g><Tx y={98} s={42}>IST DER AUSLÖSER</Tx></Card></Pop>
  <Pop t={t} a={E.wirtschaft - 0.12} b={ST.turm.t1 - 0.3} x={500} y={300}><Big s={92}>UNSERE WIRTSCHAFT</Big></Pop>
</g>);

const Buero: React.FC<G> = ({ t, E }) => {
  const b = ST.buero.t1 - 0.22, n = Math.round(50 * eo((t - E.haelfte + 0.05) / 0.6));
  return (<g>
    <Pop t={t} a={E.chef - 0.72} b={b} x={500} y={300}><Card w={790} h={196}>
      <g transform="translate(-296,0)"><circle r={72} fill="#DDF3E9" stroke={C.ink} strokeWidth={6} /><clipPath id="kpA"><circle r={69} /></clipPath><g clipPath="url(#kpA)"><circle cy={-16} r={27} fill="#fff" stroke={C.ink} strokeWidth={5} /><path d="M-56,76 Q-52,18 0,18 Q52,18 56,76 Z" fill={C.ink} /></g></g>
      <Tx x={-196} y={-36} s={62} a="start">DARIO AMODEI</Tx><Tx x={-196} y={34} s={34} c={C.mute} a="start" f={I} w={700}>Chef der KI-Firma Anthropic</Tx><g transform="translate(300,-98)"><Pill w={176} c={C.red} s={32} h={58}>warnt</Pill></g></Card></Pop>
    <Pop t={t} a={E.haelfte - 0.08} b={b} x={500} y={556}><g><g transform="translate(-228,0)"><circle r={116} fill="#fff" stroke={C.ink} strokeWidth={7} /><path d={(() => { const w = (n / 100) * 2 * Math.PI, R = 98; return `M0,0 L0,${-R} A${R},${R} 0 0 1 ${R * Math.sin(w)},${-R * Math.cos(w)} Z`; })()} fill={C.red} stroke={C.ink} strokeWidth={5} strokeLinejoin="round" /></g>
      <Tx x={-84} y={-44} s={170} c={C.red} a="start" halo={22}>{n} %</Tx><Tx x={-80} y={74} s={42} a="start" halo={14}>DER EINSTIEGSJOBS IM BÜRO</Tx></g></Pop>
    <g transform="translate(-40,-136)"><Src t={t} a={E.haelfte + 0.5} b={b}>Axios-Interview, Mai 2025 · Zeitraum: 1 bis 5 Jahre</Src></g>
  </g>);
};

const Domino: React.FC<G> = ({ t, E }) => {
  const b = ST.domino.t1 - 0.25, L: [string, number][] = [["JOB", E.job], ["AKTIEN", E.aktien], ["ERSPARTES", E.erspart], ["HYPOTHEK", E.hypo]];
  return (<g><Pop t={t} a={E.kette - 0.1} b={b} x={500} y={280}><Big s={104} c={C.red}>KETTENREAKTION</Big></Pop>
    {L.map(([l, z], i) => { const k = cl(spring(t - z - 0.2, 2.6, 0.55), 0, 1.2), x = 152 + i * 232; return <Pop key={l} t={t} a={E.kette + 0.15 + i * 0.08} b={b} x={x} y={410}><g>{i < 3 && <path d="M100,0 h28 m-11,-11 l12,11 l-12,11" stroke={C.ink} strokeWidth={6} fill="none" strokeLinecap="round" strokeLinejoin="round" />}<g transform={`rotate(${9 * k}) translate(0,${8 * k})`}><rect x={-94} y={-36} width={188} height={72} rx={16} fill={k > 0.4 ? C.red : "#fff"} stroke={C.ink} strokeWidth={6} /><Tx s={36} c={k > 0.4 ? "#fff" : C.ink}>{l}</Tx></g></g></Pop>; })}</g>);
};

const Halle: React.FC<G> = ({ t, E }) => {
  const c = E.aaa - 0.15, Row = ({ y, a, s }: { y: number; a: number; s: string }) => <Pop t={t} a={a} b={c} x={500} y={y}><g><rect x={-300} y={-42} width={600} height={84} rx={20} fill="#fff" stroke={C.ink} strokeWidth={6} /><circle cx={-246} r={27} fill={C.green} stroke={C.ink} strokeWidth={5} /><path d="M-258,0 l9,10 l17,-20" stroke="#fff" strokeWidth={8} fill="none" strokeLinecap="round" strokeLinejoin="round" /><Tx x={-196} s={44} a="start" f={I} w={800}>{s}</Tx></g></Pop>;
  return (<g><Pop t={t} a={E.mensch - 0.1} b={c} x={500} y={300}><g><Big s={62} y={-50}>ES TRIFFT AUSGERECHNET</Big><Big s={98} c={C.red} y={42}>DIE SICHERSTEN</Big></g></Pop>
    <Row y={476} a={E.schuldner - 0.05} s="sicherste Schuldner" /><Row y={582} a={E.gut - 0.05} s="gut bezahlt im Büro" />
    <Pop t={t} a={E.aaa + 0.2} b={ST.halle.t1 - 0.25} x={500} y={330}><g><Big s={86}>BESTNOTE</Big><Sub y={78}>für ihre Kredite</Sub></g></Pop></g>);
};

const Berg: React.FC<G & { K: any }> = ({ t, E, K }) => {
  const b = ST.berg.t1 - 0.25, m = E.mehr - 0.3, v = 13.4 * eo((t - E.bio + 0.08) / 0.7), lab = (p: any, a: number, big: string, s: string, c: string) => p && <Pop t={t} a={a} b={b} x={p[0]} y={p[1] - 62}><g><Tx y={-26} s={82} c={c} halo={16}>{big}</Tx><Sub y={38} s={32}>{s}</Sub></g></Pop>;
  return (<g><Pop t={t} a={E.bio - 0.08} b={m} x={500} y={330}><g><Big s={176} c={C.red}>{de(v)} BIO. $</Big><Sub y={118} s={40}>Hypotheken in den USA</Sub></g></Pop>
    <Pop t={t} a={E.usa + 0.1} b={E.bio - 0.2} x={500} y={330}><Big s={92}>HYPOTHEKEN IN DEN USA</Big></Pop>
    {lab(K.haeuser26, E.mehr + 0.45, "13,4 BIO. $", "heute", C.red)}{lab(K.haeuser08, E.mehr + 0.7, "9,3 BIO. $", "2008", C.mute)}
    <Pop t={t} a={E.jahr08 - 0.1} b={b} x={500} y={340}><Big s={150} c={C.red}>+44 %</Big></Pop>
    <Pop t={t} a={E.berg + 0.4} b={b} x={500} y={1580}><Pill w={430} c="#fff" s={32} h={62}><tspan fill={C.ink}>1 Haus = 0,5 Billionen $</tspan></Pill></Pop>
    <g transform="translate(-40,788)"><Src t={t} a={E.bio + 0.5} b={b}>New York Fed, Q3 2026 und Q3 2008</Src></g></g>);
};

const Paket: React.FC<G> = ({ t, E }) => {
  const b = ST.paket.t1 - 0.25, x = [190, 500, 810], T = [ST.paket.t0 + 0.3, E.gebuendelt, E.fonds - 0.1], N = ["KREDITE", "PAKET", "RENTEN"];
  const ic = [<g key={0}>{[14, 0, -14].map((q) => <g key={q} transform={`translate(${q},${-q * 0.6})`}><rect x={-42} y={-52} width={84} height={104} rx={8} fill="#fff" stroke={C.ink} strokeWidth={6} /><path d="M-24,-26 h48 M-24,-4 h48 M-24,18 h28" stroke={C.mute} strokeWidth={6} strokeLinecap="round" /></g>)}</g>,
    <g key={1} stroke={C.ink} strokeWidth={6} strokeLinejoin="round"><rect x={-62} y={-46} width={124} height={96} rx={6} fill="#E3B87C" /><rect x={-13} y={-46} width={26} height={96} fill={C.red} /></g>,
    <g key={2} stroke={C.ink} strokeWidth={6} strokeLinejoin="round"><path d="M0,-8 V42 Q0,58 -15,58 Q-28,58 -28,44" fill="none" strokeLinecap="round" /><path d="M-72,-2 Q-66,-58 0,-60 Q66,-58 72,-2 Q48,-18 24,-2 Q0,-18 -24,-2 Q-48,-18 -72,-2 Z" fill="#8E6BE8" /></g>];
  return (<g>{x.map((q, i) => <g key={i}><Pop t={t} a={T[i]} b={b} x={q} y={350}><Card w={250} h={256}><g transform="translate(0,-32) scale(1.12)">{ic[i]}</g><Tx y={86} s={52}>{N[i]}</Tx></Card></Pop>{i > 0 && <Pop t={t} a={T[i] - 0.05} b={b} x={q - 155} y={350}><path d="M-15,-24 L13,0 L-15,24" stroke={C.ink} strokeWidth={13} fill="none" strokeLinecap="round" strokeLinejoin="round" /></Pop>}</g>)}</g>);
};

const Garten: React.FC<G> = ({ t, E }) => {
  const b = ST.garten.t1 - 0.22, u = cl((t - E.platzt - 0.25) / 0.7), P = (s: number) => <g transform={`translate(${s * 46 * io(u * 1.4)},${70 * u * u}) rotate(${s * 11 * io(u * 1.4)})`}><path d={s < 0 ? "M-122,-140 H6 L-10,-92 L14,-46 L-8,2 L12,50 L-6,96 L4,140 H-122 Z" : "M122,-140 H6 L-10,-92 L14,-46 L-8,2 L12,50 L-6,96 L4,140 H122 Z"} fill="#fff" stroke={C.ink} strokeWidth={7} strokeLinejoin="round" /></g>;
  return (<g><Pop t={t} a={E.platzt - 0.45} b={b} x={350} y={430} r={-4}><g>{P(-1)}{P(1)}<g opacity={1 - cl(u * 3)}><Tx y={-84} s={54}>KREDIT</Tx><path d="M-78,-34 h156 M-78,0 h156 M-78,34 h96" stroke={C.mute} strokeWidth={8} strokeLinecap="round" /></g>{t > E.platzt - 0.02 && <g transform={`rotate(-12) scale(${1 + 0.6 * Math.exp(-(t - E.platzt) * 14)})`}><rect x={-140} y={-44} width={280} height={88} rx={12} fill="#fff" stroke={C.red} strokeWidth={9} /><Tx s={60} c={C.red} ls={2}>GEPLATZT</Tx></g>}</g></Pop></g>);
};

const Bank: React.FC<G> = ({ t, E }) => { const b = ST.notenbank.t1 - 0.25; return (<g>
  <Pop t={t} a={E.staat - 0.25} b={E.drucken - 0.3} x={500} y={310}><Big s={112}>UND DER STAAT?</Big></Pop><Pop t={t} a={E.wie08 - 0.1} b={E.drucken - 0.3} x={500} y={440}><Pill w={330} s={40}>wie 2008</Pill></Pop>
  <Pop t={t} a={E.drucken - 0.02} b={b} x={500} y={310}><Big s={132} c={C.green}>GELD DRUCKEN</Big></Pop><Pop t={t} a={E.qe - 0.08} b={b} x={500} y={440}><Pill w={560} c={C.ink} s={36}>„Quantitative Lockerung“</Pill></Pop></g>); };

const Bilanz: React.FC<G & { K: any }> = ({ t, E, K }) => {
  const b = ST.bilanz.t1 - 0.2, L = K.stapel08, R = K.stapel22, v = 0.9 + 8.1 * io((t - E.auf - 0.1) / 1.0);
  return (<g><Pop t={t} a={E.bilanz - 0.02} b={E.auf + 0.2} x={500} y={300}><g><Big s={64} y={-46}>BILANZ DER</Big><Big s={104} y={40} c={C.green}>US-NOTENBANK</Big></g></Pop>
    {L && <Pop t={t} a={E.einer - 0.08} b={b} x={Math.max(250, L[0])} y={L[1] - 74}><g><Tx y={-26} s={84} c={C.ink} halo={16}>0,9 BIO. $</Tx><Sub y={42}>2008</Sub></g></Pop>}
    {R && <Pop t={t} a={E.neun - 0.02} b={b} x={360} y={420}><g><Sub y={-104} s={38}>fast</Sub><Tx y={0} s={166} c={C.red} halo={22}>{v > 8.6 ? "9" : de(v)}</Tx><Tx y={116} s={70} c={C.red} halo={16}>BILLIONEN $</Tx><Sub y={186}>Rekord 2022</Sub></g></Pop>}</g>);
};

const Markt: React.FC<G> = ({ t, E }) => { const b = ST.markt.t1 - 0.25, v = 1.05 * eo((t - E.zinsen + 1.0) / 0.7); return (<g>
  <Pop t={t} a={ST.markt.t0 + 0.12} b={E.inflation - 0.3} x={500} y={300}><Big s={120} c={C.red}>DER HAKEN</Big></Pop>
  <Pop t={t} a={E.zinsen - 1.0} b={E.fuenfte - 0.35} x={500} y={300}><g><Big s={160} c={C.red}>{de(v, 2)} BIO. $</Big><Sub y={108} s={40}>Zinsen pro Jahr – nur die USA</Sub></g></Pop>
  <Pop t={t} a={E.fuenfte - 0.15} b={b} x={500} y={300}><g><Big s={72} y={-50}>FAST JEDER</Big><Big s={122} y={52} c={C.red}>5. STEUERDOLLAR</Big></g></Pop>
  <Src t={t} a={E.zinsen - 0.5} b={b}>US-Finanzministerium, Haushaltsjahr 2026: 19,5 % der Einnahmen</Src></g>); };

const Kipp: React.FC<G> = ({ t, E }) => { const b = ST.kipp.t1 - 0.22, q = t - E.stopp, zr = cl((t - E.zurueck) / 0.1) * (1 - cl((t - E.heil) / 0.15)); return (<g>
  {q > 0 && t < E.zurueck + 0.02 && <Pop t={t} a={E.stopp} x={500} y={760}><g><circle r={150} fill="rgba(255,255,255,0.92)" stroke={C.ink} strokeWidth={10} /><rect x={-62} y={-72} width={44} height={144} rx={10} fill={C.ink} /><rect x={18} y={-72} width={44} height={144} rx={10} fill={C.ink} /></g></Pop>}
  {zr > 0 && <g opacity={zr} transform="translate(500,760)"><circle r={150} fill="rgba(255,255,255,0.92)" stroke={C.ink} strokeWidth={10} />{[0, 1].map((i) => <path key={i} transform={`translate(${-14 + i * 74 - 10 * ((t * 3) % 1)},0)`} d="M22,-62 L-54,0 L22,62 Z" fill={C.ink} stroke={C.ink} strokeWidth={10} strokeLinejoin="round" />)}</g>}
  <Pop t={t} a={E.szenario - 0.08} b={b} x={500} y={316}><Big s={128} c={C.green}>EIN SZENARIO</Big></Pop><Pop t={t} a={E.prognose - 0.35} b={b} x={500} y={446}><Pill w={430} c={C.ink} s={42} h={76}>keine Prognose</Pill></Pop></g>); };

const Schluss: React.FC<G> = ({ t, E }) => { const k = eo((t - E.kaum + 0.05) / 0.8); return (<g>
  <Pop t={t} a={ST.buero2.t0 + 0.35} x={500} y={296}><g><Big s={62} y={-48}>VIELE ÖKONOMEN SEHEN</Big><Big s={104} y={42} c={C.green}>BISHER KAUM</Big></g></Pop>
  <Pop t={t} a={E.oekonomen + 0.1} x={500} y={546}><Card w={700} h={224}><Tx y={-56} s={48}>JOBVERLUSTE DURCH KI</Tx><rect x={-290} y={-4} width={580} height={44} rx={22} fill="#E9ECF2" stroke={C.ink} strokeWidth={6} /><rect x={-284} y={2} width={Math.max(32, 62 * k)} height={32} rx={16} fill={C.green} /><Tx x={-286} y={74} s={28} c={C.mute} a="start" f={I} w={700}>wenig</Tx><Tx x={286} y={74} s={28} c={C.mute} a="end" f={I} w={700}>viel</Tx></Card></Pop></g>); };

export const KippGraphics: React.FC<{ t: number; E: Record<string, number>; K: any }> = ({ t, E, K }) => {
  const on = (r: string) => t >= ST[r].t0 - 0.05 && t < ST[r].t1 + 0.1, p = { t, E };
  return (<g>{on("turm") && <Turm {...p} />}{on("buero") && <Buero {...p} />}{on("domino") && <Domino {...p} />}{on("halle") && <Halle {...p} />}{on("berg") && <Berg {...p} K={K} />}{on("paket") && <Paket {...p} />}{on("garten") && <Garten {...p} />}{on("notenbank") && <Bank {...p} />}{on("bilanz") && <Bilanz {...p} K={K} />}{on("markt") && <Markt {...p} />}{on("kipp") && <Kipp {...p} />}{on("buero2") && <Schluss {...p} />}
    <Meter t={t} a={E.turm + 0.5} b={ST.turm.t1 - 0.25} steps={[[0, 0.9]]} /><Meter t={t} a={E.zieht - 0.1} b={ST.garten.t1 - 0.25} steps={[[0, 0.62], [E.stein + 0.5, 0.36]]} x={96} />
    <Meter t={t} a={ST.kipp.t0 + 0.4} b={ST.kipp.t1 - 0.25} x={112} steps={[[0, 0.5], [E.schwerer - 0.6, 0.4], [E.schwerer + 0.2, 0.28], [E.zug + 0.3, 0.02], [E.heil - 0.3, 0.8]]} /></g>);
};
