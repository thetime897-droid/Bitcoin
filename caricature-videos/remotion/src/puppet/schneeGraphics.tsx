// Schnee, Schirm und Schrift für „Schnee in NRW“
import React from "react";
import { staticFile } from "remotion";
import data from "../generated/schnee.json";
import { Hand } from "./PandaActor";
import { cl } from "./graphics";
import { BLUE, Q, RED, T, W } from "./textNews";

const D: any = data, ST: Record<string, { t0: number; t1: number }> = Object.fromEntries(D.st.map((s: any) => [s.room, s])), INK = "#0d0d0f";
const sm = (u: number) => { const q = cl(u); return q * q * (3 - 2 * q); }, zuf = (i: number, k = 0) => { const v = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return v - Math.floor(v); };
const Bild: React.FC<{ n: string; x: number; y: number; w: number; r?: number; o?: number }> = ({ n, x, y, w, r = 0, o = 1 }) => <image href={staticFile(`quant/schnee_${n}.webp`)} x={-w / 2} y={-w / 2} width={w} height={w} transform={`translate(${x},${y}) rotate(${r})`} opacity={o} preserveAspectRatio="xMidYMid meet" />;

/** Schneeladung im Kopf-Raum: fällt, klatscht auf, sitzt als Haube, fliegt beim Schütteln in Brocken weg */
export const Kappe: React.FC<{ t: number; treff: number; ab: readonly [number, number] }> = ({ t, treff, ab }) => {
  if (t > ab[1] + 0.05) return null;
  const f = cl((treff - t) / treff), u = t - treff, q = u > 0 ? Math.exp(-13 * u) * Math.cos(26 * u) : 0, weg = cl((t - ab[0] - 0.05) / (ab[1] - ab[0])), sy = u < 0 ? 1.28 : 1 - 0.34 * q, sx = u < 0 ? 0.92 : 1 + 0.18 * q;
  return <g transform={`translate(${236 + 26 * weg},${64 - 190 * f + 10 * weg}) rotate(${-7 + 5 * weg}) scale(${sx * (1 - 0.72 * weg)},${sy * (1 - 0.8 * weg)})`}><image href={staticFile("quant/schnee_kappe.webp")} x={-236} y={-190} width={472} height={236} preserveAspectRatio="none" /></g>;
};
/** Schirm in der Hand (Griffpunkt 0,-40): um = 0 aufgespannt, 1 vom Sturm umgeklappt */
export const Schirm: React.FC<{ dreh: number; um: number }> = ({ dreh, um }) => { const L = 392, k = 1 - 2 * um, r = 292, Y = (y: number) => y * k, P = [-1, -0.36, 0.36, 1];
  return <g transform={`translate(4,-36) rotate(${dreh})`} strokeLinejoin="round" strokeLinecap="round"><path d={`M0,58 q0,30 24,30 q22,0 22,-22`} fill="none" stroke={INK} strokeWidth={20} /><path d={`M0,58 q0,30 24,30 q22,0 22,-22`} fill="none" stroke="#7a4a26" strokeWidth={9} /><path d={`M0,60 V${-L - 34}`} stroke={INK} strokeWidth={15} /><path d={`M0,60 V${-L - 34}`} stroke="#8d939c" strokeWidth={6} />
    <g transform={`translate(0,${-L})`}>{um > 0.5 && [-1, -0.5, 0, 0.5, 1].map((x) => <path key={x} d={`M0,${Y(-20)} Q${x * r * 0.7},${Y(-30)} ${x * r},${Y(118)}`} stroke={INK} strokeWidth={5} fill="none" />)}
      {P.slice(0, 3).map((a, i) => { const b = P[i + 1], m = (a + b) / 2; return <path key={i} d={`M0,${Y(-22)} C${a * r * 0.62},${Y(-18)} ${a * r},${Y(42)} ${a * r},${Y(118)} Q${m * r},${Y(88)} ${b * r},${Y(118)} C${b * r},${Y(42)} ${b * r * 0.62},${Y(-18)} 0,${Y(-22)} Z`} fill={i === 1 ? "#E0392F" : "#C4261E"} stroke={INK} strokeWidth={9} />; })}
      <path d={`M${-r * 0.62},${Y(52)} Q${-r * 0.5},${Y(8)} ${-r * 0.2},${Y(-4)}`} stroke="#fff" strokeOpacity={0.4} strokeWidth={8} fill="none" /></g></g>; };

/** Brocken und Pulver, die wegfliegen (Bahn in Panda-Einheiten, damit sie der Kamera folgen) */
const Wurf: React.FC<{ t: number; a: number; n: number; x: number; y: number; vx: number; vy: number; br?: number; saat?: number; gr?: number; boden?: number; puder?: number }> = ({ t, a, n, x, y, vx, vy, br = 120, saat = 1, gr = 1, boden = 9e3, puder = 0.6 }) => { const u = t - a; if (u < 0 || u > 1.3) return null;
  return <g>{Array.from({ length: n }, (_, i) => { const z = (k: number) => zuf(i + saat * 53, k), s = z(0) * 2 - 1, X = x + s * br + s * vx * (0.35 + 0.65 * z(1)) * u, Y0 = y + (z(2) - 0.5) * 50 - vy * (0.3 + 0.7 * z(3)) * u + 1750 * u * u, w = (16 + 62 * z(4) ** 2.2) * gr, o = cl((1.25 - u) / 0.35); if (Y0 > boden) return null; return <Bild key={i} n={`klumpen${i % 6}`} x={X} y={Y0} w={w * 1.25} r={s * 260 * u + 360 * z(5)} o={o} />; })}
    {puder > 0 && Array.from({ length: Math.round(n * 0.7) }, (_, i) => { const z = (k: number) => zuf(i + saat * 91, k + 9), s = z(0) * 2 - 1, e = 1 - Math.exp(-5 * u); return <circle key={"p" + i} cx={x + s * br + s * vx * 0.42 * e} cy={y - vy * 0.26 * z(1) * e + 90 * u * u} r={(26 + 62 * z(2)) * (0.45 + 0.9 * e) * gr} fill="url(#pulver)" opacity={puder * cl((0.75 - u) / 0.6)} />; })}</g>; };

/** nahe Flocken vor dem Panda, groß und weich */
const Nah: React.FC<{ t: number; n: number; v: number; wind?: number; saat?: number }> = ({ t, n, v, wind = 60, saat = 3 }) => <g>{Array.from({ length: n }, (_, i) => { const z = (k: number) => zuf(i + saat * 17, k), g = 0.6 + 0.8 * z(0), y = ((z(1) * 2200 + t * v * g) % 2200) - 140, x = ((((z(2) * 1400 + t * wind * g + 34 * Math.sin(t * 1.4 + i)) % 1400) + 1400) % 1400) - 160, sch = Math.abs(wind) > 600; return <ellipse key={i} cx={x} cy={y} rx={(9 + 15 * z(3)) * (sch ? 3.4 : 1)} ry={9 + 15 * z(3)} fill="url(#pulver)" opacity={0.55 + 0.35 * z(4)} />; })}</g>;
const Schild: React.FC<{ x: number; y: number; t: string; u?: string; k: number }> = ({ x, y, t, u, k }) => { const b = Math.max(t.length * 11, (u ?? "").length * 7.6) + 26; return k <= 0 ? null : <g transform={`translate(${x},${y}) scale(${0.8 + 0.2 * sm(k)})`} opacity={cl(k * 1.6)} fontFamily="Inter" fontWeight={800} textAnchor="middle"><rect x={-b} y={-38} width={2 * b} height={u ? 104 : 62} rx={12} fill="rgba(255,255,255,.95)" /><text y={9} fontSize={38} fill="#12151B">{t}</text>{u && <text y={48} fontSize={27} fill="#3C424E">{u}</text>}</g>; };

/** Vergleich der Gläser: Linie vom 30er-Stand hinüber, Pfeil vom 15er-Stand hinauf */
const Vergleich: React.FC<{ t: number; a: number; K: any }> = ({ t, a, K }) => { if (t < a || !K.l30) return null; const u = sm((t - a) / 0.45), v = sm((t - a - 0.4) / 0.4), [x0, y0] = K.l30, [x1, y1] = K.r30, [x2, y2] = K.r15, X = x0 + (x1 + 26 - x0) * u, Y = y0 + (y1 - y0) * u, y = y2 + (y1 + 10 - y2) * v, w = sm((t - a - 0.62) / 0.3), m = (x0 + x1) / 2 - 14, p = 1 + 0.05 * Math.sin((t - a) * 5) * v;
  return <g><path d={`M${x0},${y0} L${X},${Y}`} stroke="#fff" strokeWidth={13} strokeLinecap="round" opacity={0.85} /><path d={`M${x0},${y0} L${X},${Y}`} stroke={RED} strokeWidth={7} strokeLinecap="round" strokeDasharray="20 14" />
    {v > 0 && <g strokeLinecap="round" strokeLinejoin="round" fill="none">{[["#fff", 18], [RED, 10]].map(([c, b]) => <path key={c as string} d={`M${x2},${y2} V${y} M${x2 - 17},${y + 21} L${x2},${y} L${x2 + 17},${y + 21}`} stroke={c as string} strokeWidth={b as number} />)}</g>}
    {w > 0 && <g transform={`translate(${m},${(y0 + y1) / 2 - 62}) scale(${(0.8 + 0.2 * w) * p})`} opacity={w} fontFamily="Inter" fontWeight={800} textAnchor="middle"><rect x={-146} y={-34} width={292} height={64} rx={12} fill={RED} /><text y={12} fontSize={34} fill="#fff">doppelt so viel</text></g>}</g>; };

/** Pandahand auf der Zeitung: wischt flach, kommt mit rotem Stift zurück */
const Wischhand: React.FC<{ t: number; E: Record<string, number>; K: any }> = ({ t, E, K }) => { const a = E.wischt - 0.36, e1 = E.wischt + 1.58, b1 = E.kringel - 0.42, e2 = E.kringel + 0.72; if (!K.hand || t < a || t > e2 + 0.45) return null;
  const stift = t > E.kringel - 0.6, da = stift ? sm((t - b1) / 0.4) * (1 - sm((t - e2) / 0.4)) : sm((t - a) / 0.34) * (1 - sm((t - e1 - 0.02) / 0.34)); if (da <= 0) return null;
  const S = stift ? 1.7 : 2.15, X = K.hand[0] + (1 - da) * 560, Y = K.hand[1] + (1 - da) * 700, w = stift ? -34 : -46 + (K.hand[0] - 540) * 0.05, rad = (w * Math.PI) / 180, l = stift ? 118 : 84, wx = X - Math.sin(rad) * l * S, wy = Y + Math.cos(rad) * l * S, ex = 1290, ey = 2060, d = `M${wx},${wy} Q${wx + (ex - wx) * 0.42 + 30},${wy + (ey - wy) * 0.6} ${ex},${ey}`;
  return <g style={{ filter: "drop-shadow(-10px 26px 18px rgba(4,6,10,.42))" }}><path d={d} fill="none" stroke="#0c0c0e" strokeWidth={96 * S} /><path d={d} fill="none" stroke="#232327" strokeWidth={84 * S} /><path d={d} fill="none" stroke="#3a3a41" strokeWidth={5} transform={`translate(${-30 * S},${-8 * S})`} />
    {stift && <g transform={`translate(${X},${Y}) rotate(28)`} stroke={INK} strokeWidth={8} strokeLinejoin="round"><path d="M0,0 L-15,-34 H15 Z" fill="#F4E3C4" /><path d="M0,0 L-6,-14 H6 Z" fill="#C4161C" strokeWidth={4} /><rect x={-17} y={-290} width={34} height={256} rx={5} fill="#D8232B" /></g>}
    <g transform={`translate(${wx},${wy}) rotate(${w}) scale(${S})`}><Hand h={stift ? { T: 0.9, I: 0.75, M: 0.35, R: 0.2, P: 0.2, A: 18, S: 0.1 } : { T: 0.9, I: 1, M: 1, R: 1, P: 1, A: -34, S: 0.25 }} /></g></g>; };

export const SchneeGraphics: React.FC<{ t: number; E: Record<string, number>; K: any }> = ({ t, E, K }) => {
  const e = (r: string) => ST[r].t1 - 0.2, S = (a: number, b: number, s: number, vor: string, wort: string, c = RED) => <T t={t} a={a} b={b} s={s}>{vor && <span>{vor}</span>}<W t={t} a={a} c={c}>{wort}</W></T>, Z = (a: number, b: number, x: string) => <Q t={t} a={a} b={b} y={460}>{x}</Q>;
  const f = Math.min(D.frames - 1, Math.round(t * D.fps)), P = D.panda[f], raum = D.st.find((s: any) => t < s.t1)?.room ?? "modelle", in_ = (r: string) => t >= ST[r].t0 && t < ST[r].t1;
  const spr = E.sprung;
  return <><defs><radialGradient id="pulver"><stop offset="0" stopColor="#fff" stopOpacity={0.95} /><stop offset="0.45" stopColor="#FBFAF8" stopOpacity={0.6} /><stop offset="1" stopColor="#F6F4F2" stopOpacity={0} /></radialGradient></defs>
    {in_("pegel") && P && <g transform={`translate(${P[0]},${P[1]}) scale(${P[2]})`}>
      <Wurf t={t} a={0.13} n={26} x={0} y={-450} vx={760} vy={520} br={190} saat={2} gr={1.05} puder={0.75} />
      <Wurf t={t} a={0.66} n={12} x={-20} y={-420} vx={900} vy={420} br={150} saat={3} gr={0.9} puder={0.35} /><Wurf t={t} a={0.80} n={14} x={20} y={-420} vx={1000} vy={460} br={160} saat={4} gr={0.9} puder={0.35} /><Wurf t={t} a={0.96} n={10} x={0} y={-420} vx={860} vy={380} br={150} saat={5} gr={0.8} puder={0.3} />
      <Wurf t={t} a={E.drei - 0.20} n={12} x={-235} y={-130} vx={330} vy={620} br={46} saat={6} gr={0.62} puder={0.4} />
      <Wurf t={t} a={spr + 0.02} n={38} x={0} y={-150} vx={820} vy={980} br={230} saat={7} gr={1.05} puder={1} /><Wurf t={t} a={spr + 0.12} n={20} x={0} y={-150} vx={560} vy={620} br={200} saat={8} gr={0.9} puder={1} />
      <Wurf t={t} a={spr + 0.62} n={24} x={0} y={-6} vx={720} vy={330} br={150} saat={9} gr={0.7} puder={0.8} boden={26} /></g>}
    {in_("pegel") && <Nah t={t} n={12} v={420} />}{in_("windsack") && <Nah t={t} n={16} v={300} wind={2600} saat={5} />}{in_("rakete") && <Nah t={t} n={9} v={420} wind={420} saat={6} />}{in_("schwanken") && <Nah t={t} n={9} v={400} saat={7} />}{in_("zeitung") && <Nah t={t} n={5} v={260} saat={8} />}
    {in_("zeitung") && K.hand && [0, 0.56, 1.12].map((d, i) => <g key={i} transform={`translate(${K.hand[0]},${K.hand[1]})`}><Wurf t={t} a={E.wischt + d + 0.12} n={14} x={(i % 2 ? -1 : 1) * 90} y={-20} vx={620} vy={420} br={70} saat={20 + i} gr={0.95} puder={0.6} /></g>)}
    <Wischhand t={t} E={E} K={K} />
    {in_("berge") && K.m30 && <Schild x={K.m30[0]} y={K.m30[1]} t="etwa 300 bis 400 m" k={Math.min((t - E.m300 + 0.05) / 0.3, (ST.berge.t1 - 0.5 - t) / 0.2)} />}
    {in_("modelle") && K.zl && <><Vergleich t={t} a={E.gebirge - 0.1} K={K} /><Schild x={Math.max(238, K.zl[0])} y={K.zl[1] + 74} t="bis 30 cm" u="europäisches Modell" k={(t - E.einzelne - 0.1) / 0.3} /><Schild x={Math.min(738, K.zr[0])} y={K.zr[1] + 74} t="bis 15 cm" u="deutsches Modell" k={(t - E.wettermodelle - 0.1) / 0.3} /></>}
    <g transform="translate(40,0)">
      {S(E.nrw - 0.04, e("pegel"), 112, "Schnee in", "NRW")}
      {S(E.was + 0.02, e("zeitung"), 120, "Was", "stimmt?")}
      {S(E.silvester - 0.05, e("thermometer"), 112, "Es wird", "kälter", BLUE)}{Z(E.silvester + 0.1, e("thermometer"), "an Silvester, Beispielwerte")}
      {S(E.neujahr - 0.05, e("berge"), 112, "Oben", "Schnee", BLUE)}{Z(E.rechnet, E.schnee4 - 0.1, "Laut Deutschem Wetterdienst, Nacht zu Neujahr")}{Z(E.schnee4 + 0.12, e("berge"), "oder Schneeregen, Nacht zu Neujahr")}
      {S(E.unten, e("tal"), 112, "Unten eher", "Regen", BLUE)}{Z(E.stellenweise, e("tal"), "stellenweise")}
      {S(E.stuermisch - 0.1, e("windsack"), 104, "Es kann", "stürmen")}{Z(E.hoeheren - 0.2, e("windsack"), "vor allem in höheren Lagen")}
      {S(E.feuerwerk - 0.05, e("rakete"), 88, "Feuerwerk:", "aufpassen")}
      {S(E.droht, e("strasse"), 108, "Achtung,", "Glätte")}{Z(E.eifel - 0.25, e("strasse"), "zum Beispiel in der Eifel oder im Sauerland")}
      {S(E.d30 - 0.05, E.keine - 0.2, 118, "", "30 cm?")}{S(E.keine - 0.02, e("schwanken"), 94, "30 cm:", "nicht sicher")}
      {S(E.einzelne - 0.05, 1e9, 108, "Modelle", "uneinig")}{Z(E.gebirge, 1e9, "Sauerland, von Donnerstagabend bis Samstag")}
    </g></>;
};
