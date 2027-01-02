// Panda-Schauspieler (Rig v2): Kopf in Schichten aus dem ORIGINAL-Bild (Ohren, Brauen, 7 original gezeichnete Münder,
// 21 Drehungen × 5 Neigungen), Blick über gezeichnete Iris, Rumpf + Schuhe original. Ärmel, Hosenbeine (echtes Knie, 2-Gelenk-IK)
// und Handschuhe (jeder Finger einzeln steuerbar) werden im Stil des Originals gezeichnet. Einheiten wie tipp_geben, (0,0) = zwischen den Füßen.
import { Mund } from "./Mund";
import React from "react";
import { staticFile } from "remotion";
import rig from "../generated/actor.json";

const R: any = rig;
export const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const RAD = Math.PI / 180;
export const HIP_Y = -214, L1 = 92, L2 = 78, SH = [115, -410];
const INK = "#080808", CLOTH = "#1d1d20", GLOVE = "#2b2a2c";

// ---------------------------------------------------------------- Pose = flache Zahlenliste (jeder Kanal federt einzeln)
export type Num = {
  x: number; wx: number; y: number; fs: number; toe: number; lean: number;            // Standort, Gewicht, Hocke(+), Fußabstand, Zehenstand, Oberkörper
  turn: number; nod: number; tilt: number; hx: number; hy: number;                    // Kopf
  gx: number; gy: number; iris: number; lidL: number; lidR: number; low: number;      // Augen
  bl: number; br: number; ang: number; angR: number;                                  // Brauen: Höhe links/rechts, Zorn(+)/Sorge(−), Extra rechts
  ra1: number; ra2: number; rh: number; rk: number; la1: number; la2: number; lh: number; lk: number;
  rT: number; rI: number; rM: number; rR: number; rP: number; rA: number; rS: number;
  lT: number; lI: number; lM: number; lR: number; lP: number; lA: number; lS: number;
  blush: number;
};
export type Disc = { rOver?: boolean; lOver?: boolean; rOk?: boolean; lOk?: boolean; mood?: "froh" | "ernst" | "traurig"; mouth?: string };
export type ActorState = Num & Disc & {
  mouth: string; air: number; flx: number; fly: number; flr: number; frx: number; fry: number; frr: number;
  earL: number; earR: number; breath: number; rProp?: React.ReactNode; lProp?: React.ReactNode; rTop?: React.ReactNode; lTop?: React.ReactNode; fls?: number; frs?: number; dangle: number; sway: number; mouthK: number; mo?: number; mr?: number; mf?: number;
};

const Pic: React.FC<{ p: any; x: number; y: number }> = ({ p, x, y }) => <image href={staticFile(p.src)} x={x} y={y} width={p.w} height={p.h} />;

// weicher Schlauch über drei Punkte (Schulter–Ellbogen–Handgelenk bzw. Hüfte–Knie–Knöchel)
const tube = (S: number[], E: number[], W: number[], w0: number, w1: number, u0 = 0, r = 0.62) => {
  const n = 28, pts: number[][] = [];
  const A = [S[0] + (E[0] - S[0]) * (1 - r), S[1] + (E[1] - S[1]) * (1 - r)], B = [E[0] + (W[0] - E[0]) * r, E[1] + (W[1] - E[1]) * r];
  for (let i = 0; i <= n; i++) {
    const u = u0 + (1 - u0) * (i / n);
    if (u < 0.2) { const k = u / 0.2; pts.push([S[0] + (A[0] - S[0]) * k, S[1] + (A[1] - S[1]) * k]); }
    else if (u > 0.8) { const k = (u - 0.8) / 0.2; pts.push([B[0] + (W[0] - B[0]) * k, B[1] + (W[1] - B[1]) * k]); }
    else { const k = (u - 0.2) / 0.6, q = 1 - k; pts.push([q * q * A[0] + 2 * q * k * E[0] + k * k * B[0], q * q * A[1] + 2 * q * k * E[1] + k * k * B[1]]); }
  }
  const side = (f: number, d = 0) => pts.map((p, i) => {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, w = (w0 + (w1 - w0) * (u0 + (1 - u0) * (i / n))) * f + d;
    return [p[0] - (dy / l) * w, p[1] + (dx / l) * w];
  });
  const path = (a: number[][]) => a.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join("");
  return { shape: path(side(-1)) + path([...side(1)].reverse()).replace("M", "L") + "Z", hi: path(side(-0.62).slice(5, 23)), lo: path(side(0.55).slice(3, 24)) };
};

// ---------------------------------------------------------------- Handschuh: Handgelenk (0,0), Finger zeigen nach oben, Daumen innen (links)
export type HandN = { T: number; I: number; M: number; R: number; P: number; A: number; S: number; ok?: boolean };
const Cap: React.FC<{ d: string; w: number }> = ({ d, w }) => (<><path d={d} stroke={INK} strokeWidth={w + 13} strokeLinecap="round" strokeLinejoin="round" fill="none" /><path d={d} stroke={GLOVE} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" fill="none" /></>);
export const Hand: React.FC<{ h: HandN; under?: React.ReactNode; over?: React.ReactNode }> = ({ h, under, over }) => {
  const F = [[-23, -78, -15, 58, h.I], [-6, -83, -3, 63, h.M], [12, -80, 9, 57, h.R], [28, -71, 22, 45, h.P]];
  const ta = (h.A - 90) * RAD, tl = 20 + 30 * clamp(h.T, 0, 1.4), tb = [-25, -36], tm = [tb[0] - 9 * (1 - clamp((h.A - 10) / 40)), tb[1] - 9];
  const tip = [tm[0] + Math.cos(ta) * tl, tm[1] + Math.sin(ta) * tl], front = h.A > 18;
  const thumb = h.ok ? <Cap d="M-26,-38 Q-62,-62 -50,-92" w={20} /> : <Cap d={`M${tb[0]},${tb[1]} Q${tm[0]},${tm[1]} ${tip[0]},${tip[1]}`} w={21} />;
  return (
    <g>
      {under}
      {!front && !h.ok && thumb}
      {F.map(([x, y, a, l, e], i) => {
        if (h.ok && i === 0) return <Cap key={i} d="M-22,-74 Q-20,-118 -50,-98" w={20} />;
        if (e < 0.12) return null;
        const t = (a * (0.35 + 1.25 * h.S) - 90) * RAD, L = l * clamp(e, 0, 1.08);
        return <Cap key={i} d={`M${x},${y + 12} L${x + Math.cos(t) * L},${y + Math.sin(t) * L}`} w={20.5} />;
      })}
      {h.ok && thumb}
      <path d="M-27,-4 C-46,-22 -46,-62 -34,-80 C-20,-94 26,-92 38,-74 C48,-54 44,-20 27,-3 Z" fill={GLOVE} stroke={INK} strokeWidth={7.5} strokeLinejoin="round" />
      <path d="M30,-66 C37,-46 34,-26 24,-12" fill="none" stroke="#454347" strokeWidth={5} strokeLinecap="round" opacity={0.6} />
      {F.map(([x, y, , , e], i) => e < 0.55 && !(h.ok && i === 0) && <g key={i} opacity={clamp((0.55 - e) / 0.2)}>
        <rect x={x - 11.5} y={y - 5 + 12 * e} width={23} height={33} rx={11} fill="#333235" stroke={INK} strokeWidth={6} /></g>)}
      {front && !h.ok && thumb}
      <path d="M-31,-9 Q0,7 31,-9 L29,9 Q0,24 -29,9 Z" fill="#FBFAF7" stroke={INK} strokeWidth={6.5} strokeLinejoin="round" />
      {over}
    </g>
  );
};

const wrist = (a1: number, a2: number, k: number) => {
  const E = [L1 * k * Math.cos(a1 * RAD), L1 * k * Math.sin(a1 * RAD)];
  return { E, W: [E[0] + L2 * k * Math.cos(a2 * RAD), E[1] + L2 * k * Math.sin(a2 * RAD)] };
};
const Arm: React.FC<{ side: 1 | -1; a1: number; a2: number; hr: number; k: number; h: HandN; prop?: React.ReactNode; top?: React.ReactNode; fore?: boolean; handless?: boolean }> = ({ side, a1, a2, hr, k, h, prop, top, fore, handless }) => {
  const { E, W } = wrist(a1, a2, k), c = tube([0, 0], E, W, 45, 37, fore ? 0.5 : 0);
  return (
    <g transform={`translate(${side * SH[0]},${SH[1]}) scale(${side},1)`}>
      {!fore && <circle r={45} fill={INK} />}
      <path d={c.shape} fill={CLOTH} stroke={INK} strokeWidth={9} strokeLinejoin="round" />
      {!fore && <circle r={40} fill={CLOTH} />}
      <path d={c.lo} fill="none" stroke="#131315" strokeWidth={20} strokeLinecap="round" opacity={fore ? 0 : 0.75} />
      <path d={c.hi} fill="none" stroke="#55555c" strokeWidth={2.6} strokeLinecap="round" opacity={0.65} />
      {!handless && <g transform={`translate(${W[0]},${W[1]}) rotate(${a2 + hr + 90})`}><Hand h={h} under={prop} over={top} /></g>}
    </g>
  );
};

// Bein: Hüfte → Knie (außen) → Knöchel; Schuh steht fest auf dem Boden
const Leg: React.FC<{ side: 1 | -1; hip: number[]; fx: number; fy: number; rot: number; k?: number }> = ({ side, hip, fx, fy, rot, k = 1 }) => {
  const Sh = side < 0 ? R.shoe_L : R.shoe_R, ank = [fx, fy - 72], dx = ank[0] - hip[0], dy = ank[1] - hip[1];
  const T = 78, d = Math.min(Math.hypot(dx, dy), 2 * T - 0.5), l = Math.hypot(dx, dy) || 1, h = Math.sqrt(Math.max(0, T * T - (d * d) / 4));
  const K = [hip[0] + dx / 2 + side * (Math.abs(dy) / l) * h, hip[1] + dy / 2 + (dx / l) * h * -side * 0.5];
  const c = tube(hip, K, [ank[0], ank[1] + 8], 50, 47, 0, 0.55);
  return (
    <g>
      <path d={c.shape} fill="#1b1b1e" stroke={INK} strokeWidth={9} strokeLinejoin="round" />
      <path d={c.hi} fill="none" stroke="#4d4d54" strokeWidth={2.4} strokeLinecap="round" opacity={0.5} />
      <g transform={`translate(${ank[0]},${ank[1]}) rotate(${rot}) scale(${k})`}><Pic p={Sh} x={-Sh.ax} y={-Sh.ay} /></g>
    </g>
  );
};

const Eye: React.FC<{ e: any; i: number; s: ActorState; id: string; dx: number; dy: number }> = ({ e, i, s, id, dx, dy }) => {
  const lid = Math.min(0.55, i ? s.lidR : s.lidL), k = s.iris * (i ? 0.92 : 1), gx = s.gx * 10.5 + (i ? -3 : 3), gy = s.gy * 10 - 1;
  return (
    <g transform={`translate(${e.x + dx},${e.y + dy}) rotate(${e.a})`}>
      <clipPath id={`${id}eye${i}`}><ellipse rx={e.rx + 0.5} ry={e.ry + 0.5} /></clipPath>
      <g clipPath={`url(#${id}eye${i})`}>
        <g transform={`rotate(${-e.a}) translate(${gx},${gy}) scale(${k})`}>
          <ellipse rx={29} ry={33} fill="#060606" /><ellipse cy={3} rx={24.5} ry={27} fill={`url(#${id}ir)`} /><ellipse cy={-5} rx={20} ry={22.5} fill="#050505" />
          <ellipse cx={-9} cy={-15} rx={8.6} ry={10} fill="#fff" transform="rotate(-18,-9,-15)" /><circle cx={11} cy={13} r={3.6} fill="#fff" opacity={0.85} />
        </g>
        {lid > 0.02 && <path d={`M${-e.rx - 4},${-e.ry - 4} H${e.rx + 4} V${-e.ry + 2 * e.ry * lid} Q0,${-e.ry + 2 * e.ry * lid + 11} ${-e.rx - 4},${-e.ry + 2 * e.ry * lid} Z`} fill="#26262a" stroke="#050505" strokeWidth={6} />}
        {s.low > 0.02 && <path d={`M${-e.rx - 4},${e.ry + 6} H${e.rx + 4} V${e.ry - 2 * e.ry * s.low} Q0,${e.ry - 2 * e.ry * s.low - 13} ${-e.rx - 4},${e.ry - 2 * e.ry * s.low} Z`} fill="#26262a" stroke="#050505" strokeWidth={5} />}
      </g>
    </g>
  );
};

export const PandaActor: React.FC<{ s: ActorState; id?: string; head?: React.ReactNode; beard?: number; helmet?: number; front?: React.ReactNode }> = ({ s, id = "p", head, beard = 0, helmet = -1, front }) => {
  const T = R.torso, J = R.joints;
  const hipY = HIP_Y + s.y - s.air - s.toe * 16, hipX = s.x + s.wx;
  const turn = clamp(Math.round(s.turn * 2) / 2, -5, 5), nod = clamp(Math.round(s.nod), -2, 2);
  const tw = clamp(s.turn, -5, 5), nw = clamp(s.nod, -2, 2), dx = tw * 4.35, dy = nw * 3.2, rx = (tw - turn) * 4.6, ry = (nw - nod) * 3.4;      // Kopfbilder gibt es in Stufen; der Rest bis zur genauen Drehung wird stufenlos nachgeschoben (rx, ry)
  const tx = -J.hip[0], ty = HIP_Y - J.hip[1], nx = J.neck[0] + tx + s.hx, ny = J.neck[1] + ty - s.breath * 2.5 + s.hy + 2.2 * (s.nod - nw);
  const M = R.mouths[s.mouth];
  const rh: HandN = { T: s.rT, I: s.rI, M: s.rM, R: s.rR, P: s.rP, A: s.rA, S: s.rS, ok: s.rOk }, lh: HandN = { T: s.lT, I: s.lI, M: s.lM, R: s.lR, P: s.lP, A: s.lA, S: s.lS, ok: s.lOk };
  const br = (k: "L" | "R", up: number, a: number) => { const B = R[`brow_${k}`]; return <g transform={`translate(${B.px + dx},${B.py + dy + up}) rotate(${a})`}><Pic p={B} x={B.x - B.px} y={B.y - B.py} /></g>; };
  const ear = (k: "L" | "R", a: number) => { const E = R[`ear_${k}`]; return <g transform={`translate(${E.px - dx * 0.25},${E.py - dy * 0.4}) rotate(${a})`}><Pic p={E} x={E.x - E.px} y={E.y - E.py} /></g>; };
  const body = (n: React.ReactNode) => <g transform={`translate(${hipX},${hipY - HIP_Y}) rotate(${s.lean + s.sway},0,${HIP_Y}) translate(0,${HIP_Y}) scale(${1 + s.breath * 0.006},${1 + s.breath * 0.01}) translate(0,${-HIP_Y})`}>{n}</g>;
  const lift = s.air * (1 - 0) + s.toe * 0;
  return (
    <g>
      <defs><radialGradient id={`${id}ir`} cx="0.5" cy="0.35" r="0.7"><stop offset="0.45" stopColor="#5b1f0a" /><stop offset="0.78" stopColor="#b8501c" /><stop offset="1" stopColor="#d97a3a" /></radialGradient><radialGradient id={`${id}gs`}><stop offset="0.8" stopColor="#fff" /><stop offset="1" stopColor="#fff" stopOpacity={0} /></radialGradient></defs>
      <Leg side={-1} hip={[hipX - 54, hipY - 8]} fx={s.flx} fy={-s.fly - lift + s.dangle * 10} rot={s.flr + s.toe * 9} k={s.fls} />
      <Leg side={1} hip={[hipX + 54, hipY - 8]} fx={s.frx} fy={-s.fry - lift + s.dangle * 10} rot={s.frr - s.toe * 9} k={s.frs} />
      {body(<>
        <Pic p={T} x={tx} y={ty} />
        <Arm side={-1} a1={s.la1} a2={s.la2} hr={s.lh} k={s.lk} h={lh} prop={s.lProp} top={s.lTop} handless={s.lOver} />
        <Arm side={1} a1={s.ra1} a2={s.ra2} hr={s.rh} k={s.rk} h={rh} prop={s.rProp} top={s.rTop} handless={s.rOver} />
        <g transform={`translate(${nx},${ny}) rotate(${s.tilt}) translate(${-R.neck[0]},${-R.neck[1]})`}>
          {ear("L", s.earL)}{ear("R", s.earR)}
          <image href={staticFile(R.base[`${turn}_${nod}`])} width={R.bw} height={R.bh} />
          <mask id={`${id}gm`} maskUnits="userSpaceOnUse" x={0} y={0} width={R.bw} height={R.bh}><ellipse cx={262 + dx} cy={238 + dy} rx={158} ry={128} fill={`url(#${id}gs)`} /></mask><g mask={`url(#${id}gm)`}><image href={staticFile(R.base[`${turn}_${nod}`])} x={rx} y={ry} width={R.bw} height={R.bh} /></g>
          {s.blush > 0.03 && <g opacity={0.5 * s.blush}><ellipse cx={158 + dx} cy={338 + dy} rx={26} ry={13} fill="#FF7A7A" /><ellipse cx={392 + dx} cy={300 + dy} rx={20} ry={13} fill="#FF7A7A" /></g>}
          {R.eyes.map((e: any, i: number) => <Eye key={i} e={e} i={i} s={s} id={id} dx={dx} dy={dy} />)}
          {br("L", s.bl, s.ang)}{br("R", s.br, -s.ang - s.angR)}
          {beard > 0.01 && <g transform={`translate(${285 + dx},${322 + dy}) scale(${0.55 + 0.45 * beard},${beard})`}>
            <path d="M-92,-26 C-70,0 -40,6 0,2 C34,4 62,-10 78,-38 C104,40 78,130 52,200 C44,250 22,300 -2,344 C-28,300 -48,246 -56,200 C-92,130 -112,40 -92,-26 Z" fill="#E9EAF0" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
            {[-44, -18, 10, 36].map((x, i) => <path key={x} d={`M${x},30 C${x - 12},100 ${x * 0.7 + 8},160 ${x * 0.35},${232 + i * 9}`} fill="none" stroke="#B9BCC8" strokeWidth={6} strokeLinecap="round" />)}</g>}
          {s.mo !== undefined ? <g transform={`translate(${dx},${dy})`}><Mund o={s.mo} r={s.mr ?? 0} leid={s.mf ?? 0} id={id} /></g> : M && <g transform={`translate(${292 + dx},${300 + dy}) scale(${s.mouthK}) translate(-292,-300)`}><Pic p={M} x={M.x} y={M.y} /></g>}
          {helmet >= 0 && <g transform={`translate(214,${118 - helmet}) rotate(-9)`}><path d="M-176,36 C-176,-86 -86,-132 0,-132 C86,-132 176,-86 176,36 Z" fill="#FFC72B" stroke={INK} strokeWidth={9} strokeLinejoin="round" /><path d="M-30,-140 h60 v176 h-60 Z" fill="#FFDD73" stroke={INK} strokeWidth={8} strokeLinejoin="round" /><path d="M-206,24 Q0,-14 206,24 Q214,56 190,56 Q0,14 -190,56 Q-214,56 -206,24 Z" fill="#F2A516" stroke={INK} strokeWidth={9} strokeLinejoin="round" /><path d="M-140,-22 Q-126,-76 -78,-98" fill="none" stroke="#fff" strokeWidth={10} strokeLinecap="round" opacity={0.8} /></g>}
          {head}
        </g>
        {front}
        {s.lOver && <Arm side={-1} a1={s.la1} a2={s.la2} hr={s.lh} k={s.lk} h={lh} prop={s.lProp} top={s.lTop} fore />}
        {s.rOver && <Arm side={1} a1={s.ra1} a2={s.ra2} hr={s.rh} k={s.rk} h={rh} prop={s.rProp} top={s.rTop} fore />}
      </>)}
    </g>
  );
};
