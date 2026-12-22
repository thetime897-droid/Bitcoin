// Comic-Info-Grafiken des Quanten-Shorts: weiße Karten, dicke schwarze Kontur, harter Schatten. Alles im Bereich y 200–870.
import React from "react";
import { staticFile } from "remotion";
import { spring } from "./PandaPuppet";

export const C = { ink: "#111318", green: "#12A66E", greenL: "#5FD0A4", greenD: "#0B7D52", gold: "#F2A516", goldD: "#B97707", red: "#DB2B45", redD: "#A3182E", mute: "#6B7080", line: "#D9DCE3" };
export const cl = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const eo = (u: number) => 1 - Math.pow(1 - cl(u), 3);
export const io = (u: number) => { u = cl(u); return u * u * (3 - 2 * u); };
const F = "Anton, sans-serif", I = "Inter, sans-serif";
export type T = { t: number; E: Record<string, number> };

// federnd rein (Skalierung), kurz und klein raus
export const Pop: React.FC<{ t: number; a: number; b?: number; x: number; y: number; r?: number; children: React.ReactNode; from?: number }> = ({ t, a, b = 1e9, x, y, r = 0, children, from = 0.55 }) => {
  if (t < a || t > b + 0.22) return null;
  const k = spring(t - a, 2.6, 0.6), o = cl((t - b) / 0.22), s = (from + (1 - from) * k) * (1 - 0.18 * o);
  return <g transform={`translate(${x},${y - 26 * o}) rotate(${r * k}) scale(${s})`} opacity={cl((t - a) / 0.1) * (1 - o)}>{children}</g>;
};
export const Tx: React.FC<{ x?: number; y?: number; s: number; c?: string; children: React.ReactNode; a?: "middle" | "start" | "end"; f?: string; w?: number; ls?: number; halo?: number }> = ({ x = 0, y = 0, s, c = C.ink, children, a = "middle", f = F, w = 400, ls = 0, halo = 0 }) => (
  <text x={x} y={y + s * 0.36} fontSize={s} fill={c} textAnchor={a} fontFamily={f} fontWeight={w} letterSpacing={ls} stroke={halo ? "#fff" : undefined} strokeWidth={halo} paintOrder="stroke" strokeLinejoin="round">{children}</text>
);
export const Card: React.FC<{ w: number; h: number; head?: string; hc?: string; r?: number; bc?: string; children?: React.ReactNode }> = ({ w, h, head, hc = C.green, r = 22, bc = C.ink, children }) => (
  <g>
    <rect x={-w / 2 + 9} y={-h / 2 + 11} width={w} height={h} rx={r} fill="rgba(17,19,24,0.16)" />
    <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={r} fill="#fff" stroke={bc} strokeWidth={7} />
    {head && <g><path d={`M${-w / 2},${-h / 2 + 74} V${-h / 2 + r} Q${-w / 2},${-h / 2} ${-w / 2 + r},${-h / 2} H${w / 2 - r} Q${w / 2},${-h / 2} ${w / 2},${-h / 2 + r} V${-h / 2 + 74} Z`} fill={hc} stroke={C.ink} strokeWidth={7} strokeLinejoin="round" /><Tx y={-h / 2 + 38} s={42} c="#fff" ls={1}>{head}</Tx></g>}
    {children}
  </g>
);
export const Pill: React.FC<{ w: number; c?: string; children: React.ReactNode; s?: number; h?: number }> = ({ w, c = C.green, children, s = 40, h = 68 }) => (
  <g><rect x={-w / 2} y={-h / 2} width={w} height={h} rx={h / 2} fill={c} stroke={C.ink} strokeWidth={6} /><Tx s={s} c="#fff" f={I} w={800}>{children}</Tx></g>
);
const Stamp: React.FC<{ w: number; h?: number; c?: string; children: React.ReactNode; s?: number }> = ({ w, h = 96, c = C.red, children, s = 62 }) => (
  <g><rect x={-w / 2} y={-h / 2} width={w} height={h} rx={12} fill="#fff" stroke={c} strokeWidth={9} /><rect x={-w / 2 + 11} y={-h / 2 + 11} width={w - 22} height={h - 22} rx={6} fill="none" stroke={c} strokeWidth={3} /><Tx s={s} c={c} ls={2}>{children}</Tx></g>
);
const Bar3: React.FC<{ x: number; y0: number; w: number; h: number; c: string; d: string; l: string }> = ({ x, y0, w, h, c, d, l }) => {
  const q = 16;
  if (h < 1) return null;
  return (
    <g stroke={C.ink} strokeWidth={6} strokeLinejoin="round">
      <path d={`M${x},${y0 - h} l${q},${-q} h${w} l${-q},${q} Z`} fill={l} /><path d={`M${x + w},${y0 - h} l${q},${-q} V${y0 - q} l${-q},${q} Z`} fill={d} /><rect x={x} y={y0 - h} width={w} height={h} fill={c} />
    </g>
  );
};
const Img: React.FC<{ s: string; x: number; y: number; w: number; h?: number }> = ({ s, x, y, w, h }) => <image href={staticFile(s)} x={x - w / 2} y={y - (h ?? w) / 2} width={w} height={h ?? w} />;
export const Kryo: React.FC<{ t: number; w: number }> = ({ t, w }) => {
  const f = Math.floor((t * 10) % 20);
  return <Img s={`quant/kryo/k_${String(f).padStart(2, "0")}.webp`} x={0} y={0} w={w} h={(w * 760) / 560} />;
};
const Arrow: React.FC<{ d: string; k: number; len: number; c?: string; w?: number }> = ({ d, k, len, c = C.red, w = 9 }) => <path d={d} fill="none" stroke={c} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={len} strokeDashoffset={len * (1 - cl(k))} />;
export const Src: React.FC<{ t: number; a: number; b: number; children: string }> = ({ t, a, b, children }) => {
  const o = cl((t - a) / 0.3) * (1 - cl((t - b) / 0.2));
  if (o <= 0) return null;
  const w = children.length * 11.6 + 40;
  return <g opacity={o} transform="translate(540,856)"><rect x={-w / 2} y={-20} width={w} height={40} rx={10} fill="rgba(255,255,255,0.85)" /><Tx s={22} c={C.mute} f={I} w={600}>{children}</Tx></g>;
};

// ------------------------------------------------------------------------------------------------ Szenen
const Hook: React.FC<T> = ({ t, E }) => (<g>
  <Pop t={t} a={0.1} b={E.titel - 0.25} x={540} y={390} from={0.7}>
    <Card w={760} h={300}><Tx y={-62} s={76} ls={1}>DAS NÄCHSTE GROSSE</Tx><Tx y={48} s={112} c={C.green} ls={1}>BÖRSENTHEMA?</Tx></Card>
  </Pop>
  <Pop t={t} a={E.titel} b={E.markt - 0.3} x={540} y={284}><Tx s={120} c={C.green} ls={2} halo={16}>QUANTENCOMPUTER</Tx></Pop>
  <Pop t={t} a={E.titel + 0.42} b={E.markt - 0.3} x={232} y={420}><g><path d="M112,6 L196,22" stroke={C.ink} strokeWidth={5} /><Pill w={226} c="#fff" s={30} h={60}><tspan fill={C.ink}>Kühlturm</tspan></Pill></g></Pop>
  <Pop t={t} a={E.titel + 0.66} b={E.markt - 0.3} x={818} y={716}><g><path d="M-112,8 L-240,52" stroke={C.ink} strokeWidth={5} /><Pill w={226} c="#fff" s={30} h={60}><tspan fill={C.ink}>Quantenchip</tspan></Pill></g></Pop>
</g>);

const Markt: React.FC<T & { b: number }> = ({ t, E, b }) => {
  const a = E.markt, y0 = 764, o = cl((t - b) / 0.22);
  if (t < a || t > b + 0.22) return null;
  return (<g opacity={1 - o} transform={`translate(0,${-26 * o})`}>
    <path d={`M130,${y0} H950`} stroke={C.ink} strokeWidth={7} strokeLinecap="round" />
    {[0, 1, 2, 3, 4, 5].map((i) => {
      const h = 76 * Math.pow(1.42, i) * 0.94, k = spring(t - a - 0.12 - i * 0.13, 2.2, 0.62), last = i === 5;
      return <g key={i}><Bar3 x={150 + i * 132} y0={y0 - 4} w={86} h={h * k} c={last ? C.gold : C.green} d={last ? C.goldD : C.greenD} l={last ? "#FFD27A" : C.greenL} /><Tx x={193 + i * 132} y={y0 + 34} s={36} c={i === 0 || last ? C.ink : C.mute}>{2025 + i}</Tx></g>;
    })}
    <Pop t={t} a={E.proz - 0.1} x={308} y={252}><Pill w={420}>Ø +42 % pro Jahr</Pill></Pop>
    {t > E.sechs - 0.35 && <><Arrow d="M196,646 C330,560 520,470 768,306" k={(t - E.sechs + 0.35) / 0.5} len={690} />
      {t > E.sechs + 0.1 && <path d="M728,304 L772,303 L758,346" fill="none" stroke={C.red} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" />}</>}
    <Pop t={t} a={E.sechs - 0.05} x={330} y={392} r={-3}><Tx s={128} c={C.red} halo={18}>FAST 6×</Tx></Pop>
    <Src t={t} a={a + 0.5} b={b}>Prognose MarketsandMarkets: 3,5 → 20,2 Mrd. $ (2025–2030)</Src>
  </g>);
};

const Chip: React.FC<T & { m: number; b: number }> = ({ t, E, m, b }) => {
  const quant = (static_: boolean) => (<Card w={400} h={460} head="QUANTENCHIP">
      <g transform="translate(0,-62)"><rect x={-56} y={-56} width={112} height={112} rx={16} fill={C.green} stroke={C.ink} strokeWidth={7} /><rect x={-26} y={-26} width={52} height={52} rx={8} fill={C.gold} stroke={C.ink} strokeWidth={5} />
        {[-32, 0, 32].map((q) => <path key={q} d={`M${q},-58 v-20 M${q},58 v20 M-58,${q} h-20 M58,${q} h20`} stroke={C.ink} strokeWidth={8} strokeLinecap="round" />)}</g>
      <Pop t={t} a={static_ ? -9 : E.fuenf - 0.05} x={0} y={92}><Tx s={104} c={C.green}>&lt; 5 MIN</Tx></Pop><Tx y={182} s={28} c={C.mute} f={I} w={700}>für eine Testaufgabe</Tx></Card>);
  const zeros = Math.floor(cl((t - E.super - 0.9) / 1.0) * 25);
  return (<g>
    <Pop t={t} a={E.chip - 0.1} b={m} x={540} y={262}><g><Card w={330} h={108} r={54} /><Img s="quant/google.svg" x={-108} y={0} w={58} /><Tx x={34} s={56} f={I} w={800}>Google</Tx></g></Pop>
    <Pop t={t} a={E.rechnung - 0.1} b={m} x={540} y={590} r={-2}>{quant(false)}</Pop>
    <Pop t={t} a={E.super - 0.28} b={b} x={300} y={560} r={-2}>{quant(true)}</Pop>
    <Pop t={t} a={E.super - 0.1} b={b} x={756} y={560} r={2}><Card w={400} h={460} head="SUPERCOMPUTER" hc={C.ink}>
      <g transform="translate(0,-66)">{[-1, 0, 1].map((k) => <g key={k} transform={`translate(${k * 84},0)`}><rect x={-34} y={-70} width={68} height={140} rx={8} fill="#E9ECF2" stroke={C.ink} strokeWidth={6} />{[-44, -18, 8, 34].map((y, i) => <g key={y}><rect x={-22} y={y} width={30} height={9} rx={4} fill={C.mute} /><circle cx={19} cy={y + 4} r={5} fill={(Math.floor(t * 6) + i + k) % 3 ? C.red : C.gold} /></g>)}</g>)}</g>
      {t > E.super + 0.85 && <g><Tx y={78} s={zeros >= 25 ? 92 : 40} c={C.red}>{zeros >= 25 ? <>10<tspan fontSize={54} dy={-36}>25</tspan><tspan dy={36} fontSize={64}> JAHRE</tspan></> : "1" + "0".repeat(Math.min(zeros, 14))}</Tx></g>}
      <Pop t={t} a={E.universum - 0.1} x={0} y={166}><Tx s={29} c={C.ink} f={I} w={800}>länger als das Alter</Tx><Tx y={34} s={29} c={C.ink} f={I} w={800}>des Universums</Tx></Pop></Card></Pop>
    <Src t={t} a={E.chip + 0.4} b={b}>Google-Chip „Willow“, Dez. 2024 · spezielle Rechen-Testaufgabe</Src>
  </g>);
};

const Zitat: React.FC<T & { b: number }> = ({ t, E, b }) => (<g>
  <Pop t={t} a={E.pichai - 0.1} b={b} x={252} y={520} r={-3}><Card w={310} h={420}>
    <clipPath id="ph"><rect x={-128} y={-184} width={256} height={236} rx={12} /></clipPath>
    <g clipPath="url(#ph)"><rect x={-128} y={-184} width={256} height={236} fill="#DDF3E9" /><circle cy={-76} r={54} fill="#fff" stroke={C.ink} strokeWidth={6} /><path d="M-100,70 Q-96,-6 0,-6 Q96,-6 100,70 Z" fill={C.ink} /><path d="M-20,-4 L0,34 L20,-4 Z" fill="#fff" /><Tx y={-76} s={46}>SP</Tx></g>
    <rect x={-128} y={-184} width={256} height={236} rx={12} fill="none" stroke={C.ink} strokeWidth={5} /><Tx y={96} s={44}>SUNDAR PICHAI</Tx><Tx y={152} s={28} c={C.mute} f={I} w={700}>Google-Chef</Tx></Card></Pop>
  <Pop t={t} a={E.quanten - 0.15} b={b} x={694} y={474}><g>
    <path d="M-236,120 L-292,176 L-168,146 Z" fill="#fff" stroke={C.ink} strokeWidth={7} strokeLinejoin="round" /><Card w={510} h={326} r={36} /><path d="M-224,118 L-176,140 L-200,110 Z" fill="#fff" />
    <Tx y={-88} s={64} c={C.green}>QUANTEN HEUTE</Tx>
    <Pop t={t} a={E.ki - 0.25} x={0} y={-8}><Tx s={60} c={C.mute}>=</Tx></Pop><Pop t={t} a={E.ki - 0.1} x={0} y={78}><Tx s={64}>KI VOR 5 JAHREN</Tx></Pop></g></Pop>
  <Src t={t} a={E.pichai + 0.4} b={b}>Sundar Pichai sinngemäß, BBC Newsnight, Nov. 2025</Src>
</g>);

const Zeit: React.FC<T & { b: number }> = ({ t, E, b }) => {
  const o = cl((t - b) / 0.22), a = E.damals - 0.15;
  const n = [{ x: 220, t: E.damals, h: "VOR 5 JAHREN", c: C.mute }, { x: 540, t: E.damals + 0.35, h: "HEUTE", c: C.green }, { x: 860, t: E.zukunft, h: "IN 5 JAHREN", c: C.gold }];
  if (t < a || t > b + 0.22) return null;
  return (<g opacity={1 - o}>
    <path d="M130,600 H950" stroke={C.line} strokeWidth={16} strokeLinecap="round" /><path d={`M130,600 H${130 + 410 * eo((t - a) / 0.8) + 410 * eo((t - E.zukunft) / 0.7)}`} stroke={C.ink} strokeWidth={9} strokeLinecap="round" />
    {n.map((q, i) => <Pop key={i} t={t} a={q.t} x={q.x} y={600}><g><circle r={26} fill={q.c} stroke={C.ink} strokeWidth={7} /><Tx y={70} s={44} halo={12}>{q.h}</Tx></g></Pop>)}
    <Pop t={t} a={E.chatgpt - 0.45} x={220} y={400}><Card w={264} h={228}><Tx y={-62} s={52}>KI</Tx><Tx y={6} s={29} f={I} w={800} c={C.mute}>noch kein</Tx><Tx y={56} s={38} f={I} w={800}>ChatGPT</Tx><g opacity={cl((t - E.chatgpt - 0.3) / 0.1)}><path d="M-92,86 L92,28" stroke={C.red} strokeWidth={9} strokeLinecap="round" /></g></Card></Pop>
    <Pop t={t} a={E.damals + 0.5} x={540} y={400}><Card w={264} h={228} bc={C.ink}><g transform="translate(0,-24)"><Kryo t={t} w={104} /></g><Tx y={82} s={40} c={C.green}>QUANTEN</Tx></Card></Pop>
    <Pop t={t} a={E.zukunft + 0.25} x={860} y={400}><Card w={228} h={228}><Tx y={-6} s={150} c={C.gold}>?</Tx><Tx y={82} s={34}>SPANNEND</Tx></Card></Pop>
    <Src t={t} a={a + 0.4} b={b}>Pichai: „in fünf Jahren eine sehr spannende Phase“ (sinngemäß, 2025)</Src>
  </g>);
};

const NAMES = ["IonQ", "Quantinuum", "D-Wave"];
const Slots: React.FC<T & { b: number }> = ({ t, E, b }) => {
  const a = E.drei - 0.1, m = io((t - E.ionq + 0.75) / 0.5), o = cl((t - b) / 0.22);
  if (t < a || t > b + 0.22) return null;
  const act = t >= E.dwave - 0.3 ? 2 : t >= E.quantinuum - 0.3 ? 1 : t >= E.ionq - 0.3 ? 0 : -1, rev = [E.ionq, E.quantinuum, E.dwave];
  return (<g opacity={1 - o}>{NAMES.map((n, i) => {
    const s = 0.94 - 0.14 * m, y = 480 + (264 - 480) * m, k = spring(t - a - i * 0.13, 2.6, 0.6), on = act === i, r = spring(t - rev[i] - 0.05, 2.8, 0.55);
    return (<g key={n} transform={`translate(${540 + (i - 1) * (326 - 26 * m)},${y}) scale(${s * k * (1 + (on ? 0.05 : 0))})`}>
      <Card w={300} h={130} bc={on ? C.gold : C.ink} r={20} />
      {t < rev[i] + 0.05 ? <><rect x={-126} y={-44} width={252} height={88} rx={12} fill="none" stroke="#B9BEC9" strokeWidth={4} strokeDasharray="12 9" /><Tx s={70} c="#A9AFBC">?</Tx></> : <g transform={`scale(${r})`}><Tx s={i === 1 ? 45 : 58} f={I} w={800} ls={-1}>{n}</Tx></g>}
      <circle cx={-146} cy={-60} r={29} fill={on ? C.gold : C.ink} stroke="#fff" strokeWidth={5} /><Tx x={-146} y={-60} s={34} c="#fff">{i + 1}</Tx>
    </g>);
  })}</g>);
};

const Ionq: React.FC<T & { b: number }> = ({ t, E, b }) => {
  const a = E.umsatz, y0 = 778, o = cl((t - b) / 0.22), k1 = spring(t - a, 2.2, 0.62), k2 = spring(t - a - 0.35, 2, 0.62);
  if (t < a - 0.1 || t > b + 0.22) return null;
  return (<g opacity={1 - o}>
    <Tx x={250} y={382} s={42} c={C.mute} halo={12}>UMSATZ IONQ</Tx>
    <path d={`M130,${y0} H620`} stroke={C.ink} strokeWidth={7} strokeLinecap="round" />
    <Bar3 x={180} y0={y0 - 4} w={120} h={76 * k1} c={C.green} d={C.greenD} l={C.greenL} /><Bar3 x={410} y0={y0 - 4} w={120} h={298 * k2} c={C.gold} d={C.goldD} l="#FFD27A" />
    <Tx x={240} y={y0 + 36} s={40}>2025</Tx><Tx x={470} y={y0 + 36} s={40}>2026</Tx>
    <Pop t={t} a={a + 0.3} x={240} y={644}><Tx s={44} halo={14}>0,13</Tx></Pop><Pop t={t} a={a + 0.75} x={474} y={428}><Tx s={50} halo={14} c={C.goldD}>≈ 0,5 MRD. $</Tx></Pop>
    <Pop t={t} a={E.vier - 0.05} x={802} y={422} r={-4}><Tx s={104} c={C.red} halo={18}>FAST 4×</Tx></Pop>
    <Pop t={t} a={E.fabrik - 0.35} x={790} y={664}><Card w={320} h={300}><g transform="translate(0,-34)" stroke={C.ink} strokeWidth={7} strokeLinejoin="round"><path d="M-110,76 V-6 L-58,-46 V-6 L-6,-46 V-6 L46,-46 V-90 H84 V-6 H110 V76 Z" fill="#E9ECF2" /><rect x={-84} y={18} width={34} height={30} fill={C.gold} /><rect x={-20} y={18} width={34} height={30} fill={C.gold} /><rect x={44} y={18} width={34} height={58} fill={C.green} />
      {[0, 1, 2].map((i) => { const q = (t * 0.7 + i / 3) % 1; return <circle key={i} cx={65 + q * 34} cy={-104 - q * 34} r={8 + q * 12} fill="#fff" strokeWidth={4} opacity={1 - q} />; })}</g><Tx y={82} s={40}>+ CHIPFABRIK</Tx><Tx y={122} s={24} c={C.mute} f={I} w={700}>SkyWater, Juli 2026</Tx></Card></Pop>
    <Src t={t} a={a + 0.4} b={b}>IonQ: 130 Mio. $ (2025), Prognose 505–515 Mio. $ (2026)</Src>
  </g>);
};

const Quantinuum: React.FC<T & { b: number }> = ({ t, E, b }) => {
  const n = 15.7 * eo((t - E.wert) / 0.8), hon = E.honeywell - 0.8;
  return (<g>
    <Pop t={t} a={E.juni - 0.25} b={hon - 0.1} x={266} y={590} r={-3}><g><Card w={330} h={360} head="BÖRSENSTART"><Tx y={36} s={132}>JUNI</Tx><Tx y={130} s={44} c={C.mute} f={I} w={800}>2026</Tx></Card>{[-134, 134].map((x) => <rect key={x} x={x - 9} y={-212} width={18} height={46} rx={9} fill="#fff" stroke={C.ink} strokeWidth={6} />)}</g></Pop>
    <Pop t={t} a={E.wert - 0.1} b={hon - 0.1} x={712} y={530}><g><Tx y={-62} s={42} c={C.mute} halo={12}>WERT ZUM START</Tx><Tx y={24} s={112} c={C.green} halo={18}>&gt; {Math.min(15, Math.floor(n))} MRD. $</Tx></g></Pop>
    <Pop t={t} a={E.rekord - 0.05} b={hon - 0.1} x={712} y={700} r={-6} from={1.8}><Stamp w={330}>REKORD</Stamp></Pop>
    <Pop t={t} a={hon} b={b} x={540} y={590}><Card w={700} h={330}><Tx y={-92} s={42} c={C.mute}>DAHINTER STECKT</Tx><Pop t={t} a={E.honeywell - 0.1} x={0} y={8}><Tx s={104} c={C.red} f={I} w={800} ls={-3}>Honeywell</Tx></Pop><Pop t={t} a={E.honeywell + 0.3} x={0} y={108}><Tx s={32} c={C.mute} f={I} w={700}>hält knapp die Hälfte der Stimmen</Tx></Pop></Card></Pop>
    <Src t={t} a={E.juni + 0.3} b={b}>Nasdaq-Start 4.6.2026, Schlusskurs-Wert rund 15,7 Mrd. $ (CNBC)</Src>
  </g>);
};

const Dwave: React.FC<T & { b: number }> = ({ t, E, b }) => {
  const w = Math.sin(t * 4) * 5;
  return (<g>
    <Pop t={t} a={E.verkauf - 0.2} b={E.juelich - 0.75} x={360} y={590}><Kryo t={t} w={330} /></Pop>
    <Pop t={t} a={E.verkauf + 0.25} b={E.juelich - 0.75} x={740} y={580} r={4}><g><path d="M-150,-60 H110 L160,0 L110,60 H-150 Q-166,60 -166,44 V-44 Q-166,-60 -150,-60 Z" fill={C.gold} stroke={C.ink} strokeWidth={7} strokeLinejoin="round" /><circle cx={112} r={12} fill="#fff" stroke={C.ink} strokeWidth={6} /><Tx x={-30} s={56}>VERKAUFT</Tx></g></Pop>
    <Pop t={t} a={E.juelich - 0.6} b={b} x={540} y={600}><g><rect x={-300} y={-216} width={14} height={440} rx={7} fill={C.mute} stroke={C.ink} strokeWidth={5} />
      <g stroke={C.ink} strokeWidth={7} strokeLinejoin="round">{["#1A1A1A", "#D8202F", "#FFCB1F"].map((c, i) => <path key={c} d={`M-286,${-200 + i * 100} C-150,${-200 + i * 100 - 26 + w} 100,${-200 + i * 100 + 30 - w} 290,${-200 + i * 100 - 6} V${-100 + i * 100 - 6} C100,${-100 + i * 100 + 30 - w} -150,${-100 + i * 100 - 26 + w} -286,${-100 + i * 100} Z`} fill={c} />)}</g>
      <Pop t={t} a={E.juelich - 0.28} x={6} y={-40} from={1.7}><g><Card w={380} h={130} /><g transform="translate(-128,0)"><path d="M0,44 C-40,0 -34,-44 0,-44 C34,-44 40,0 0,44 Z" fill={C.red} stroke={C.ink} strokeWidth={6} /><circle cy={-12} r={12} fill="#fff" /></g><Tx x={36} s={84}>JÜLICH</Tx></g></Pop></g></Pop>
    <Src t={t} a={E.juelich} b={b}>D-Wave-System am Forschungszentrum Jülich (NRW)</Src>
  </g>);
};

const Staat: React.FC<T & { b: number }> = ({ t, E, b }) => {
  const sw = E.dafuer - 0.1;
  return (<g>
    <Pop t={t} a={E.staat - 0.1} b={b} x={262} y={560} r={-2}><g><rect x={-176} y={-124} width={370} height={250} rx={14} fill="rgba(17,19,24,0.16)" /><clipPath id="us"><rect x={-185} y={-135} width={370} height={250} rx={14} /></clipPath><g clipPath="url(#us)">{Array.from({ length: 13 }).map((_, i) => <rect key={i} x={-185} y={-135 + (i * 250) / 13} width={370} height={20} fill={i % 2 ? "#fff" : "#C8263C"} />)}<rect x={-185} y={-135} width={160} height={135} fill="#26397A" />{Array.from({ length: 20 }).map((_, i) => <circle key={i} cx={-168 + (i % 5) * 31} cy={-118 + Math.floor(i / 5) * 33} r={5.5} fill="#fff" />)}</g><rect x={-185} y={-135} width={370} height={250} rx={14} fill="none" stroke={C.ink} strokeWidth={7} /><Tx y={172} s={50} halo={12}>US-STAAT</Tx></g></Pop>
    <Pop t={t} a={E.mio - 0.45} b={sw - 0.1} x={730} y={510}><g><Tx y={-54} s={52} c={C.mute} halo={12}>BIS ZU</Tx><Tx y={44} s={128} c={C.green} halo={18}>100 MIO. $</Tx></g></Pop>
    {t > E.mio - 0.3 && t < b && <g transform="translate(0,662)"><Arrow d="M500,0 H920" k={(t - E.mio + 0.3) / 0.5} len={420} c={C.green} w={11} />{t > E.mio + 0.1 && <path d="M890,-26 L924,0 L890,26" fill="none" stroke={C.green} strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" />}</g>}
    <Pop t={t} a={sw} b={b} x={730} y={482} r={3}><g><Card w={400} h={262} r={14} /><rect x={-180} y={-112} width={360} height={224} rx={8} fill="none" stroke={C.gold} strokeWidth={6} /><Tx y={-52} s={80} c={C.ink} ls={4}>AKTIE</Tx>{[14, 38].map((y) => <rect key={y} x={-140} y={y} width={y === 14 ? 210 : 160} height={9} rx={4} fill={C.line} />)}<circle cx={124} cy={50} r={36} fill={C.gold} stroke={C.ink} strokeWidth={6} /><path d="M108,50 l12,13 l22,-26" fill="none" stroke="#fff" strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" /></g></Pop>
    <Src t={t} a={E.staat + 0.4} b={b}>US-Handelsministerium 2026 (CHIPS-Programm), Minderheitsanteil</Src>
  </g>);
};

const Haken: React.FC<T & { m: number; b: number }> = ({ t, E, m, b }) => {
  const y0 = 790, c = E.aus - 0.55, d = m, k1 = spring(t - c, 2.2, 0.62), k2 = spring(t - c - 0.3, 1.8, 0.62), oo = cl((t - d) / 0.2), g = t < E.runter ? 0.42 * cl((t - d - 0.95) / (E.runter - d - 0.95)) : 0.42 + 0.58 * eo((t - E.runter) / 0.75);
  const pts = [[130, 430], [220, 380], [310, 430], [400, 390], [500, 450], [590, 590], [690, 640], [780, 730], [900, 770]];
  const N = g * (pts.length - 1), vis = pts.slice(0, Math.floor(N) + 1), q = pts[Math.min(pts.length - 1, Math.floor(N) + 1)], p = pts[Math.min(pts.length - 1, Math.floor(N))], u = N % 1;
  const tip = [p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u];
  return (<g>
    <Pop t={t} a={E.haken - 0.1} b={c - 0.15} x={540} y={520} r={-5} from={1.9}><Stamp w={660} h={210} s={138}>DER HAKEN</Stamp></Pop>
    {t > c && oo < 1 && <g opacity={1 - oo}><path d={`M200,${y0} H880`} stroke={C.ink} strokeWidth={7} strokeLinecap="round" />
      <Bar3 x={270} y0={y0 - 4} w={170} h={96 * k1} c={C.green} d={C.greenD} l={C.greenL} /><Bar3 x={620} y0={y0 - 4} w={170} h={430 * k2} c={C.red} d={C.redD} l="#F08B9B" />
      <Tx x={362} y={634} s={50} halo={12}>EINNAHMEN</Tx><Tx x={712} y={298} s={50} halo={12} c={C.red}>AUSGABEN</Tx>
      <Img s="fox/emoji/wings.webp" x={712} y={574 + Math.sin(t * 5) * 8} w={120} /></g>}
    <Src t={t} a={c + 0.2} b={d}>Schematisch · Beispiel IonQ 2025: 130 Mio. $ Umsatz, 510 Mio. $ Verlust</Src>
    {t > d + 0.75 && t < b + 0.22 && <g opacity={1 - cl((t - b) / 0.22)}>
      <Tx x={540} y={262} s={64} halo={12}>KURSE SEIT JAHRESBEGINN</Tx><path d="M110,330 V796 H950" fill="none" stroke={C.ink} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" />{[450, 570, 690].map((y) => <path key={y} d={`M116,${y} H950`} stroke={C.line} strokeWidth={4} strokeDasharray="12 12" />)}
      <path d={[...vis, tip].map((v, i) => `${i ? "L" : "M"}${v[0]},${v[1]}`).join("")} fill="none" stroke={C.red} strokeWidth={14} strokeLinejoin="round" strokeLinecap="round" /><circle cx={tip[0]} cy={tip[1]} r={17} fill={C.red} stroke="#fff" strokeWidth={6} />
      {[["IonQ", "−20 %", 566, 372], ["Rigetti", "−42 %", 782, 464], ["D-Wave", "−61 %", 806, 556]].map(([n, v, x, y], i) => <Pop key={n as string} t={t} a={E.runter - 0.15 + i * 0.2} x={x as number} y={y as number}><g><Card w={286} h={76} r={38} /><Tx x={-118} s={30} a="start" f={I} w={800}>{n}</Tx><Tx x={118} s={36} a="end" f={I} w={800} c={C.red}>{v}</Tx></g></Pop>)}</g>}
    <Src t={t} a={d + 1.0} b={b}>Linie schematisch · Werte gerundet, Stand 18.12.2026</Src>
  </g>);
};

const Finale: React.FC<T & { b: number }> = ({ t, E, b }) => {
  const f = E.folg, on = spring(t - f - 0.95, 3, 0.5), fol = t > f + 0.95;
  return (<g>
    <Pop t={t} a={E.boom - 0.12} b={E.boom + 1.35} x={300} y={300} r={-3}><g><Tx s={116} c={C.green} halo={20}>KI-BOOM?</Tx></g></Pop>
    <Pop t={t} a={E.blase - 0.1} b={f - 0.2} x={730} y={440} r={3}><g><Tx s={124} c={C.red} halo={20}>BLASE?</Tx></g></Pop>
    <Pop t={t} a={f - 0.05} x={540} y={510}><Card w={740} h={430} r={34}><clipPath id="av"><circle cx={-246} cy={-72} r={84} /></clipPath><circle cx={-246} cy={-72} r={88} fill="#DDF3E9" stroke={C.ink} strokeWidth={7} /><g clipPath="url(#av)"><image href={staticFile("fox/3d/avatar.png")} x={-338} y={-152} width={184} height={162} /></g>
      <Tx x={-132} y={-102} s={52} a="start" f={I} w={800} ls={-1}>Panda_investiert</Tx><Tx x={-132} y={-44} s={30} a="start" c={C.mute} f={I} w={700}>Börse einfach erklärt</Tx>
      <g transform={`translate(-60,112) scale(${fol ? 0.9 + 0.1 * on : 1 - 0.06 * cl((t - f - 0.8) / 0.12)})`}><rect x={-256} y={-50} width={512} height={100} rx={50} fill={fol ? "#fff" : C.green} stroke={C.ink} strokeWidth={7} /><Tx s={48} f={I} w={800} c={fol ? C.ink : "#fff"}>{fol ? "✓ Gefolgt" : "Folgen"}</Tx></g>
      <g transform={`translate(276,112) scale(${t > f + 1.35 ? 0.7 + 0.45 * spring(t - f - 1.35, 3, 0.45) : 0.9})`}><path d="M0,40 C-70,-8 -44,-58 0,-24 C44,-58 70,-8 0,40 Z" fill={t > f + 1.35 ? C.red : "#fff"} stroke={C.ink} strokeWidth={7} strokeLinejoin="round" /></g></Card></Pop>
    <Pop t={t} a={f + 0.5} x={540} y={786}><Tx s={34} f={I} w={800} c={C.mute} halo={10}>Keine Anlageberatung, nur Bildung</Tx></Pop>
  </g>);
};

export const Graphics: React.FC<T & { cuts: number[] }> = ({ t, E, cuts }) => {
  const c = cuts.map((x) => x - 0.42);       // Grafik verschwindet, kurz bevor die Kamera losfliegt
  const p = { t, E };
  return (<>
    <Hook {...p} /><Markt {...p} b={c[0]} /><Chip {...p} m={c[1]} b={c[2]} /><Zitat {...p} b={c[3]} /><Zeit {...p} b={E.drei - 0.35} /><Slots {...p} b={c[7]} />
    <Ionq {...p} b={c[5]} /><Quantinuum {...p} b={c[6]} /><Dwave {...p} b={c[7]} /><Staat {...p} b={c[8]} /><Haken {...p} m={c[9]} b={c[10]} /><Finale {...p} b={1e9} />
  </>);
};

// Comic-Wolken rauschen im Kameraflug an der Kamera vorbei (u = 0…1)
export const FlyClouds: React.FC<{ t: number; cuts: number[]; fl: number }> = ({ t, cuts, fl }) => {
  const i = cuts.findIndex((c) => Math.abs(t - c) < fl / 2 + 0.1);
  if (i < 0) return null;
  const u = (t - cuts[i]) / fl + 0.5;
  return (<g>{Array.from({ length: 11 }).map((_, k) => {
    const v = (u - 0.12 - ((k * 0.618) % 1) * 0.42) / 0.42; if (v <= 0 || v >= 1) return null;
    const a = k * 2.399 + i * 0.9, z = 0.12 + 3.4 * v ** 2.4, d = 130 + 900 * v ** 2;
    return <g key={k} transform={`translate(${540 + Math.cos(a) * d},${900 + Math.sin(a) * d * 1.35}) scale(${z})`} opacity={cl(v * 5) * cl((1 - v) * 4)}><path d="M-150,50 C-210,50 -210,-30 -140,-34 C-140,-110 -30,-130 4,-72 C50,-112 130,-84 124,-22 C190,-20 190,50 134,50 Z" fill="#fff" stroke="#2A2E45" strokeWidth={8 / Math.max(0.5, z)} strokeLinejoin="round" /></g>;
  })}</g>);
};
