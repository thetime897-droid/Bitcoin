// Gelenk-Panda („Hampelmann-Rig“) aus den ORIGINAL-Bildern: Kopf mit 5 original gezeichneten Mündern, Rumpf, Beine und
// Hände sind Bildteile (tools/panda_puppet.py → assets/puppet), nur die Ärmel werden gezeichnet, damit Schulter, Ellbogen
// und Handgelenk frei beweglich sind. Alles in Einheiten des Bilds tipp_geben; Ursprung (0,0) = Punkt zwischen den Füßen.
import React from "react";
import { staticFile } from "remotion";
import rig from "../generated/puppet.json";

const R: any = rig;
const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const RAD = Math.PI / 180;
export type Mouth = "zu" | "klein" | "mittel" | "gross" | "oh";
export type HandName = "finger" | "offen" | "faust" | "zeig";
export type ArmPose = { a1: number; a2: number; h: HandName; hr: number; prop?: string };   // Oberarm-/Unterarm-Winkel (0 = außen, −90 = oben), Hand, Hand-Drehung
export type Gesture = { r: ArmPose; l: ArmPose; lean?: number; turn?: number; tilt?: number };
const REST: ArmPose = { a1: 74, a2: 88, h: "faust", hr: 0 };
const HIP: ArmPose = { a1: 58, a2: 118, h: "faust", hr: 0 };
// Gesten (Bildseite r = rechts im Bild = Seite der Einblendung, l = links)
export const GEST: Record<string, Gesture> = {
  blatt: { r: { a1: 62, a2: 132, h: "faust", hr: 78, prop: "PICHAI" }, l: HIP, lean: -1, turn: -1, tilt: 2 },
  ruhe: { r: REST, l: HIP },
  praes: { r: { a1: 40, a2: -14, h: "offen", hr: 8 }, l: HIP, lean: 1.5, turn: 2 },
  oben: { r: { a1: 14, a2: -62, h: "finger", hr: 6 }, l: HIP, lean: -2, turn: 2, tilt: -2 },
  finger: { r: { a1: 48, a2: -76, h: "finger", hr: -4 }, l: HIP, lean: 1, turn: 0, tilt: 2 },
  hoch: { r: { a1: 2, a2: -66, h: "offen", hr: 0 }, l: { a1: 2, a2: -66, h: "offen", hr: 0 }, turn: 0, tilt: 1 },
  offen: { r: { a1: 44, a2: -18, h: "offen", hr: 10 }, l: { a1: 44, a2: -18, h: "offen", hr: 10 }, turn: -1, tilt: 3 },
  zeig: { r: { a1: 28, a2: -14, h: "zeig", hr: 0 }, l: HIP, lean: 2, turn: 3, tilt: 1 },
  stopp: { r: { a1: 52, a2: -58, h: "offen", hr: -14 }, l: REST, lean: -2, turn: -1, tilt: -3 },
  jubel: { r: { a1: 12, a2: -72, h: "faust", hr: 0 }, l: { a1: 12, a2: -72, h: "faust", hr: 0 }, tilt: 0 },
  links: { r: REST, l: { a1: 14, a2: -62, h: "finger", hr: 6 }, lean: 2, turn: -3, tilt: 2 },
  runter: { r: { a1: 52, a2: 38, h: "zeig", hr: 0 }, l: HIP, lean: 2, turn: 2, tilt: 5 },
};

// gedämpfte Feder 0 → 1 mit leichtem Überschwingen
export const spring = (t: number, f = 2.6, d = 0.55) => (t <= 0 ? 0 : 1 - Math.exp(-d * 2 * Math.PI * f * t) *
  (Math.cos(2 * Math.PI * f * Math.sqrt(1 - d * d) * t) + (d / Math.sqrt(1 - d * d)) * Math.sin(2 * Math.PI * f * Math.sqrt(1 - d * d) * t)));

const L1 = 92, L2 = 78, HIP_Y = -214;
const Pic: React.FC<{ p: any; x: number; y: number }> = ({ p, x, y }) => <image href={staticFile(p.src)} x={x} y={y} width={p.w} height={p.h} />;

// Ärmel als weich gebogener, zum Handgelenk schmaler werdender Schlauch
const sleeve = (S: number[], E: number[], W: number[]) => {
  const n = 26, pts: number[][] = [], r = 0.62;
  const A = [S[0] + (E[0] - S[0]) * (1 - r), S[1] + (E[1] - S[1]) * (1 - r)], B = [E[0] + (W[0] - E[0]) * r, E[1] + (W[1] - E[1]) * r];
  for (let i = 0; i <= n; i++) {
    const u = i / n;
    if (u < 0.2) { const k = u / 0.2; pts.push([S[0] + (A[0] - S[0]) * k, S[1] + (A[1] - S[1]) * k]); }
    else if (u > 0.8) { const k = (u - 0.8) / 0.2; pts.push([B[0] + (W[0] - B[0]) * k, B[1] + (W[1] - B[1]) * k]); }
    else { const k = (u - 0.2) / 0.6, q = 1 - k; pts.push([q * q * A[0] + 2 * q * k * E[0] + k * k * B[0], q * q * A[1] + 2 * q * k * E[1] + k * k * B[1]]); }
  }
  const side = (w: (u: number) => number) => pts.map((p, i) => {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1;
    return [p[0] - (dy / l) * w(i / n), p[1] + (dx / l) * w(i / n)];
  });
  const hw = (u: number) => 45 - 8 * u;
  const path = (a: number[][]) => a.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join("");
  const up = side((u) => -hw(u)), dn = side((u) => hw(u));
  return { shape: path(up) + path([...dn].reverse()).replace("M", "L") + "Z", hi: path(side((u) => -hw(u) * 0.62).slice(5, 23)), lo: path(side((u) => hw(u) * 0.55).slice(3, 24)) };
};

const Arm: React.FC<{ side: 1 | -1; sh: number[]; a: ArmPose; hs: number }> = ({ side, sh, a, hs }) => {
  // gerechnet wird immer für die rechte Bildseite, die linke ist gespiegelt
  const S = [0, 0], E = [L1 * Math.cos(a.a1 * RAD), L1 * Math.sin(a.a1 * RAD)];
  const W = [E[0] + L2 * Math.cos(a.a2 * RAD), E[1] + L2 * Math.sin(a.a2 * RAD)];
  const c = sleeve(S, E, W), H = R.hands[a.h];
  return (
    <g transform={`translate(${sh[0]},${sh[1]}) scale(${side},1)`}>
      <circle r={45} fill="#080808" /><path d={c.shape} fill="#1d1d20" stroke="#080808" strokeWidth={9} strokeLinejoin="round" />
      <circle r={40} fill="#1d1d20" />
      <path d={c.lo} fill="none" stroke="#131315" strokeWidth={20} strokeLinecap="round" opacity={0.75} />
      <path d={c.hi} fill="none" stroke="#55555c" strokeWidth={2.6} strokeLinecap="round" opacity={0.65} />
      {a.prop && (
        <g transform={`translate(${W[0] - 112},${W[1] - 58}) rotate(${-4}) scale(1.08)`}>
          <path d="M-76,-92 H52 L78,-66 V96 H-76 Z" fill="#FFFDF6" stroke="#080808" strokeWidth={7} strokeLinejoin="round" /><path d="M52,-92 V-66 H78" fill="#E8E2D2" stroke="#080808" strokeWidth={5} strokeLinejoin="round" />
          <text x={-2} y={-34} textAnchor="middle" fontFamily="Anton" fontSize={42} fill="#111318">{a.prop}</text>
          {[-6, 14, 34].map((y, i) => <rect key={y} x={-56} y={y} width={i === 2 ? 70 : 112} height={7} rx={3.5} fill="#C9C3B4" />)}
        </g>
      )}
      <g transform={`translate(${W[0]},${W[1]}) rotate(${a.a2 + a.hr - H.ang}) scale(${hs})`}><Pic p={H} x={-H.ax} y={-H.ay} /></g>
    </g>
  );
};

export type PuppetState = {
  g: Gesture; mouth: Mouth; turn: number; tilt: number; lean: number; lid: number;
  walk: number;            // Schritt-Phase (rad), 0 = stehen mit walkK 0
  walkK: number; breath: number; bob: number; hsR?: number; hsL?: number; headY?: number;
};

export const PandaPuppet: React.FC<{ s: PuppetState; id?: string }> = ({ s, id = "p" }) => {
  const T = R.torso, J = R.joints, LL = R.legL, LR = R.legR;
  const st = (ph: number) => ({ rot: Math.sin(ph) * 17 * s.walkK, up: Math.max(0, Math.cos(ph)) * 20 * s.walkK });
  const a = st(s.walk), b = st(s.walk + Math.PI);
  const by = -Math.abs(Math.sin(s.walk)) * 9 * s.walkK + s.bob;
  const tx = -J.hip[0], ty = HIP_Y - J.hip[1];
  const nx = J.neck[0] + tx, ny = J.neck[1] + ty - s.breath * 2.5 + (s.headY ?? 0);
  const turn = clamp(Math.round(s.turn), -4, 4);
  const H = R.heads[`${s.mouth}_${turn}`];
  const fdx = turn * 4.4;
  const leg = (L: any, x: number, m: { rot: number; up: number }) => (
    <g transform={`translate(${x},${HIP_Y - 6 - m.up + by * 0.4}) rotate(${m.rot})`}><Pic p={L} x={-L.jx} y={-L.jy} /></g>
  );
  return (
    <g>
      {leg(LL, -62, a)}{leg(LR, 62, b)}
      <g transform={`translate(0,${by}) rotate(${s.lean},0,${HIP_Y}) `}>
        <g transform={`translate(0,${HIP_Y}) scale(${1 + s.breath * 0.006},${1 + s.breath * 0.01}) translate(0,${-HIP_Y})`}>
          <Pic p={T} x={tx} y={ty} />
          <Arm side={-1} sh={[J.shL[0] + tx + 6, J.shL[1] + ty + 2]} a={s.g.l} hs={s.hsL ?? 1} />
          <Arm side={1} sh={[J.shR[0] + tx - 6, J.shR[1] + ty + 2]} a={s.g.r} hs={s.hsR ?? 1} />
        </g>
        <g transform={`translate(${nx},${ny}) rotate(${s.tilt}) translate(${-R.neck[0]},${-R.neck[1]})`}>
          <Pic p={H} x={0} y={0} />
          {s.lid > 0.02 && R.eyes.map((e: any, i: number) => (
            <g key={i} transform={`translate(${e.x + fdx},${e.y}) rotate(${e.a})`}>
              <clipPath id={`${id}lid${i}`}><ellipse rx={e.rx + 1} ry={e.ry + 1} /></clipPath>
              <g clipPath={`url(#${id}lid${i})`}>
                <path d={`M${-e.rx - 4},${-e.ry - 4} H${e.rx + 4} V${-e.ry + 2 * e.ry * s.lid} Q0,${-e.ry + 2 * e.ry * s.lid + 12} ${-e.rx - 4},${-e.ry + 2 * e.ry * s.lid} Z`} fill="#26262a" stroke="#050505" strokeWidth={6} />
              </g>
            </g>
          ))}
        </g>
      </g>
    </g>
  );
};

// Zwischen zwei Gesten federn; der Unterarm kommt etwas später als der Oberarm, die Hand wechselt auf halbem Weg
export const mixGesture = (p: Gesture, c: Gesture, u: number): { g: Gesture; hsR: number; hsL: number } => {
  const k1 = spring(u, 2.3, 0.62), k2 = spring(u - 0.045, 2.5, 0.5), k3 = spring(u - 0.08, 2.8, 0.45);
  const arm = (x: ArmPose, y: ArmPose): ArmPose => ({ a1: x.a1 + (y.a1 - x.a1) * k1, a2: x.a2 + (y.a2 - x.a2) * k2, hr: x.hr + (y.hr - x.hr) * k3, h: u < 0.12 ? x.h : y.h, prop: u < 0.12 ? x.prop : y.prop });
  const pop = (x: ArmPose, y: ArmPose) => (x.h === y.h ? 1 : u < 0.12 ? 1 - 0.12 * clamp(u / 0.12) : 0.88 + 0.12 * spring(u - 0.12, 3, 0.5));
  const f = (a = 0, b = 0) => a + (b - a) * k1;
  return { g: { r: arm(p.r, c.r), l: arm(p.l, c.l), lean: f(p.lean, c.lean), turn: f(p.turn, c.turn), tilt: f(p.tilt, c.tilt) }, hsR: pop(p.r, c.r), hsL: pop(p.l, c.l) };
};

export const PuppetTest: React.FC = () => {
  const m: Mouth[] = ["mittel", "klein", "gross", "zu", "oh"];
  return (
    <svg width={2400} height={2000} style={{ background: "#F4F6F8" }}>
      {Object.entries(GEST).map(([n, g], i) => (
        <g key={n} transform={`translate(${300 + (i % 4) * 600},${640 + Math.floor(i / 4) * 640}) scale(0.74)`}>
          <ellipse rx={190} ry={22} fill="rgba(40,40,70,0.14)" />
          <PandaPuppet id={n} s={{ g, mouth: m[i % 5], turn: g.turn ?? 0, tilt: g.tilt ?? 0, lean: g.lean ?? 0, lid: i === 8 ? 0.5 : 0, walk: i === 9 ? 1.2 : 0, walkK: i === 9 ? 1 : 0, breath: 0, bob: 0 }} />
          <text x={-280} y={-740} fontSize={34} fontFamily="sans-serif">{n}</text>
        </g>
      ))}
    </svg>
  );
};
