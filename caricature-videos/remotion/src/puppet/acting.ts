// Bewegungs-Motor: Schlüsselposen (acts) → jeder Kanal federt mit eigener Frequenz (Körper träge, Hände schnell, Finger + Blick
// am schnellsten), Füße bleiben stehen und machen echte Schritte, Ohren schwingen nach. Einmal über das ganze Video simuliert.
import { ActorState, Disc, L1, L2, Num, SH, clamp } from "./PandaActor";

export type Part = Partial<Num> & Disc;
export type Key = { t: number; p: Part };
const DEG = 180 / Math.PI;
// Hand-Ziel im Rumpf-Raum (Handgelenk; x nach außen positiv) → Gelenkwinkel, Ellbogen nach unten/außen
export const ik = (wx: number, wy: number) => {
  const x = wx - SH[0], y = wy - SH[1], d = Math.hypot(x, y), k = Math.max(1, Math.min(1.35, d / (L1 + L2 - 3))), a = L1 * k, b = L2 * k, D = Math.min(d, a + b - 0.5);
  const base = Math.atan2(y, x), c = Math.acos(clamp((a * a + D * D - b * b) / (2 * a * D), -1, 1));
  const cand = [base + c, base - c].map((q) => { const e = [a * Math.cos(q), a * Math.sin(q)]; return { q, e, s: e[0] + 0.7 * e[1] }; }).sort((m, n) => n.s - m.s)[0];
  let a1 = cand.q * DEG, a2 = Math.atan2(y - cand.e[1], x - cand.e[0]) * DEG;
  if (a1 < -170) a1 += 360;
  if (a2 < -120) a2 += 360;
  return { a1, a2, k };
};

// ------------------------------------------------------------------------------------------------ Bausteine
export const SIGN: Record<string, number[]> = {   // Daumen, Zeige-, Mittel-, Ring-, Kleiner Finger, Daumenwinkel (−außen … +quer), Spreizung
  faust: [0.5, 0, 0, 0, 0, 62, 0.3], offen: [1, 1, 1, 1, 1, -52, 0.75], flach: [0.8, 1, 1, 1, 1, -30, 0.1], eins: [0.5, 1, 0, 0, 0, 62, 0.2], zwei: [0.5, 1, 1, 0, 0, 62, 1.1], drei: [0.5, 1, 1, 1, 0, 66, 0.8],
  vier: [0.6, 1, 1, 1, 1, 70, 0.7], daumen: [1.3, 0, 0, 0, 0, -84, 0.3], locker: [0.6, 0.55, 0.55, 0.55, 0.5, -22, 0.1], greif: [0.8, 0.35, 0.35, 0.35, 0.35, 40, 0.1], pinz: [0.9, 0.62, 0.2, 0.1, 0.1, 30, 0.1], kralle: [0.9, 0.7, 0.7, 0.7, 0.7, -40, 1],
  telefon: [1.2, 0, 0, 0, 1.05, -58, 1],
};
const A = (a1: number, a2: number, h: number, k = 1) => ({ a1, a2, h, k });
const K = (x: number, y: number, dir: number) => { const q = ik(x, y); return { a1: q.a1, a2: q.a2, h: dir - q.a2, k: q.k }; };   // dir = Richtung der Hand auf dem Schirm
export const ARM: Record<string, { a1: number; a2: number; h: number; k: number }> = {
  haeng: A(76, 90, 0), huefte: A(40, 132, 6), praes: A(40, -14, 10), praesHoch: A(18, -44, 12), oben: A(14, -62, 6), ganzOben: A(-4, -62, -8, 1.16), hoch: A(2, -66, 0), offen: A(44, -8, 12), breit: A(12, -10, 4, 0.98), zeig: A(24, -20, 4), stopp: A(52, -56, -16),
  jubel: A(6, -76, 0), runter: A(58, 60, 4), vorn: A(62, -30, -20), zaehl: A(26, -64, 2), hinten: A(22, -40, 40), schulter: A(60, 8, 0),
kinn: K(46, -368, -98), wange: K(226, -470, -86), kopf: K(232, -560, -98), mund: K(214, -424, -96), brust: K(40, -318, -150), lesen: K(48, -262, -96), uhr: K(6, -330, 172), salut: K(236, -556, -112), reib: K(34, -330, -128), tasche: K(118, -262, 90), kratz: K(236, -640, -118), like: A(48, -4, 0), knopf: A(-14, -72, -10, 1.3)
};
export const FACE: Record<string, Part> = {
  neutral: { bl: 0, br: 0, ang: 0 }, froh: { bl: -7, br: -7, low: 0.13, mood: "froh" }, begeistert: { bl: -15, br: -15, low: 0.07, iris: 1.06, blush: 0.7, mood: "froh" }, staun: { bl: -21, br: -21, iris: 0.84, ang: -3 },
  skeptisch: { bl: 7, br: -17, ang: 12, angR: -10, lidL: 0.26, lidR: 0.06, mood: "ernst" }, ernst: { bl: 5, br: 5, ang: 13, lidL: 0.12, lidR: 0.12, mood: "ernst" }, sorge: { bl: -7, br: -7, ang: -21, mood: "traurig" }, panik: { bl: -19, br: -19, ang: -18, iris: 0.74 },
  wut: { bl: 9, br: 9, ang: 21, lidL: 0.2, lidR: 0.2, mood: "ernst" }, denk: { bl: 2, br: -13, ang: 4, angR: -4, gx: 0.8, gy: -0.9, lidL: 0.08 }, schelm: { bl: 3, br: -14, ang: 5, angR: -8, low: 0.2, gx: 0.5, mood: "froh" }, stolz: { bl: -9, br: -9, low: 0.2, lidL: 0.12, lidR: 0.12, mood: "froh" },
  muede: { bl: -2, br: -2, ang: -10, lidL: 0.42, lidR: 0.42, mood: "traurig" },
};
export const NEUTRAL: Num = {
  x: 0, wx: 0, y: 5, fs: 72, toe: 0, lean: 0, turn: 0, nod: 0, tilt: 0, hx: 0, hy: 0, gx: 0, gy: 0, iris: 1, lidL: 0, lidR: 0, low: 0, bl: 0, br: 0, ang: 0, angR: 0,
  ra1: 76, ra2: 90, rh: 0, rk: 1, la1: 76, la2: 90, lh: 0, lk: 1, rT: 0.6, rI: 0.55, rM: 0.55, rR: 0.55, rP: 0.5, rA: -22, rS: 0.1, lT: 0.6, lI: 0.55, lM: 0.55, lR: 0.55, lP: 0.5, lA: -22, lS: 0.1, blush: 0,
};
// Pose bauen: r/l = [Arm, Handzeichen, Extra-Drehung?], face = Mimik, Rest überschreibt
export type Spec = { r?: [string, string, number?]; l?: [string, string, number?]; f?: string } & Part;
export const pose = ({ r = ["haeng", "locker"], l = ["huefte", "faust"], f = "neutral", ...o }: Spec): Part => {
  const p: any = { ...FACE[f] };
  for (const [s, [arm, sign, dh = 0]] of [["r", r], ["l", l]] as ["r" | "l", [string, string, number?]][]) {
    const a = ARM[arm], g = SIGN[sign];
    Object.assign(p, { [`${s}a1`]: a.a1, [`${s}a2`]: a.a2, [`${s}h`]: a.h + dh, [`${s}k`]: a.k, [`${s}T`]: g[0], [`${s}I`]: g[1], [`${s}M`]: g[2], [`${s}R`]: g[3], [`${s}P`]: g[4], [`${s}A`]: g[5], [`${s}S`]: g[6] });
    if (["kinn", "wange", "kopf", "mund", "salut", "kratz", "uhr", "ganzOben", "knopf"].includes(arm)) p[`${s}Over`] = true;
  }
  return { ...p, ...o };
};

// ------------------------------------------------------------------------------------------------ Zusatz-Bewegungen
export type Hop = { t: number; h: number; d?: number };
export type Osc = { a: number; b: number; ch: keyof Num; amp: number; hz: number; ph?: number };        // rhythmisch: winken, reiben, wippen, schütteln
export type Program = { keys: Key[]; hops: Hop[]; osc: Osc[]; lift?: (t: number) => { up: number; dangle: number; sway: number }; run?: { a: number; b: number }[]; beats: number[]; looks?: number[]; alive?: boolean; lead?: boolean; walks?: Walk[]; resets?: number[]; kontakt?: [number, number][]; zwinker?: number[]; nah?: { a: number; b: number; n: number; amp?: number }[] };
// Gehen/Laufen: von a bis b in Panda-Einheiten; c = Weg je Doppelschritt, free = Arme gehören der Pose (trägt/zieht etwas), back = rückwärts
export type Walk = { a: number; b: number; from: number; to: number; c?: number; free?: boolean; sneak?: boolean; band?: boolean };   // band = läuft auf der Stelle, während die Kamera durch die große Welt mitfährt (from muss 0 sein)
const FQ: Partial<Record<keyof Num, [number, number]>> = {
  x: [1.7, 0.85], wx: [1.25, 0.8], y: [2.3, 0.6], lean: [1.8, 0.62], turn: [2.4, 0.72], nod: [2.7, 0.62], tilt: [2.0, 0.58], hx: [2.2, 0.6], hy: [2.4, 0.6], gx: [6, 0.95], gy: [6, 0.95], ra1: [2.2, 0.66], la1: [2.0, 0.66], ra2: [2.6, 0.56], la2: [2.4, 0.56], rh: [3, 0.48], lh: [2.8, 0.48],
};
const fq = (k: keyof Num): [number, number] => FQ[k] ?? (/^[rl][TIMRPAS]$/.test(k) ? [4.2, 0.78] : [4.6, 0.8]);
const hopAt = (t: number, h: Hop) => {
  const d = h.d ?? 0.42, u = (t - h.t) / d;
  if (u < -0.42 || u > 2) return { up: 0, cr: 0 };
  if (u < 0) return { up: 0, cr: Math.sin(((u + 0.42) / 0.42) * Math.PI) * 0.42 * h.h };                                 // ausholen
  if (u <= 1) return { up: 4 * h.h * u * (1 - u), cr: -4 * u * (1 - u) * 8 };
  return { up: 0, cr: Math.exp(-(u - 1) * 5) * Math.sin(Math.min(1, (u - 1) * 3.2) * Math.PI) * 0.62 * h.h };          // abfedern
};
type FlyFn = (f: number) => number;

export const simulate = (pr: Program, frames: number, fps: number, lev: number[], mouth: string[], blinks: number[], fly: FlyFn): ActorState[] => {
  const ks = Object.keys(NEUTRAL) as (keyof Num)[], v: any = { ...NEUTRAL }, d: any = {}; ks.forEach((k) => (d[k] = 0));
  const out: ActorState[] = [], keys = [...pr.keys].sort((a, b) => a.t - b.t), SUB = 4, dt = 1 / fps / SUB;
  let i = -1, cur: Part = {};
  const foot = { l: { p: -72, from: -72, to: -72, t0: -9 }, r: { p: 72, from: 72, to: 72, t0: -9 } }, SD = 0.24;
  let resetI = 0, pX = 0, band: Walk | undefined, bX = 0;
  let eL = 0, eR = 0, dL = 0, dR = 0, pTilt = 0, pY = 0, disc: Disc = {}, first = true;
  for (let f = 0; f < frames; f++) {
    const T = f / fps, F = clamp(fly(f)), L = lev[f] ?? 0;
    let air = 0, cr = 0;
    for (let s = 0; s < SUB; s++) {
      const t = T + s * dt;
      while (i < keys.length - 1 && keys[i + 1].t <= t) { i++; cur = keys[i].p; if (cur.x === undefined) cur = { ...cur, x: v._x ?? 0 }; v._x = cur.x; const pd = disc; disc = { rOver: cur.rOver, lOver: cur.lOver, rOk: cur.rOk, lOk: cur.lOk, mood: cur.mood, mouth: cur.mouth }; (disc as any).prev = i ? pd : null; (disc as any).t = keys[i].t; }
      air = 0; cr = 0;
      for (const h of pr.hops) { const q = hopAt(t, h); air += q.up; cr += q.cr; }
      const tg: any = { ...NEUTRAL, ...cur };
      // Leben: Gewicht wandert, Kopf arbeitet beim Sprechen, Blick springt kurz weg, Arme atmen mit
      tg.wx += 13 * Math.sin(t * 0.83) + 5 * Math.sin(t * 1.9 + 1); tg.lean += 0.7 * Math.sin(t * 0.83 + 0.5);
      tg.tilt += 1.5 * Math.sin(t * 1.27 + 0.4) + 2.4 * L * Math.sin(t * 3.3); tg.nod += 0.9 * L + 0.25 * Math.sin(t * 1.6); tg.turn += 0.6 * Math.sin(t * 0.77 + 2);
      tg.y += 5 * L; tg.bl -= 5 * L; tg.br -= 5 * L;
      const sac = Math.floor(t / 1.9), r1 = ((sac * 7919) % 13) / 13, on = (t / 1.9) % 1 < 0.28 && Math.abs(tg.gx) + Math.abs(tg.gy) < 0.35 && !(pr.kontakt ?? []).some(([a, b]) => t >= a && t < b);
      if (on) { tg.gx += (r1 - 0.5) * 0.9; tg.gy += (((sac * 104729) % 11) / 11 - 0.6) * 0.5; }
      for (const q of pr.looks ?? []) if (t > q && t < q + 0.42 && tg.gy > -0.5) { tg.gx = 0.25; tg.gy = -0.95; tg.nod -= 1.2; }        // kurzer Blick zur neuen Grafik
      const ar = 6 * L * Math.sin(t * 4.1), ar2 = 5 * L * Math.sin(t * 3.7 + 1.4);
      if (tg.ra2 < 60) { tg.ra2 += ar - 5 * L; tg.ra1 += 0.4 * ar; } tg.ra2 += 1.6 * Math.sin(t * 1.9);
      if (tg.la2 < 60) { tg.la2 += ar2 - 5 * L; tg.la1 += 0.4 * ar2; } tg.la2 += 1.6 * Math.sin(t * 1.7 + 1);
      for (const b of pr.beats) { const u = t - b; if (u > -0.05 && u < 0.16) { tg.nod += 1.7; tg.y += 7; } }                  // betontes Wort: kurzes Nicken + Federn
      for (const o of pr.osc) if (t >= o.a && t < o.b) tg[o.ch] += o.amp * Math.sin((t - o.a) * Math.PI * 2 * o.hz + (o.ph ?? 0));
      if (F > 0) {                                                                                                          // Kameraflug: locker mitlaufen
        const ph = t * Math.PI * 2 * 1.75, sw = Math.sin(ph), m = (k: string, z: number) => (tg[k] = tg[k] + (z - tg[k]) * F);
        m("ra1", 70 + sw * 22); m("ra2", 48 + sw * 40); m("la1", 70 - sw * 22); m("la2", 48 - sw * 40); m("rh", 0); m("lh", 0); m("rk", 1); m("lk", 1); m("wx", sw * 9); m("lean", sw * 2); m("turn", 0.6); m("tilt", sw * 2.5); m("y", 8 - Math.abs(Math.cos(ph)) * 9);
        const g = SIGN.faust; ["T", "I", "M", "R", "P", "A", "S"].forEach((c, q) => { m("r" + c, g[q]); m("l" + c, g[q]); });
      }
      // --- Leben 2 (nur Story-Shorts): Ausholen vor jeder neuen Pose, unregelmäßiges Wiegen, spielende Finger, Hände ziehen nach
      if (pr.alive) {
        const nx = keys[i + 1], q = nx ? nx.t - t : 9;
        if (q < 0.15 && q > 0) for (const c of ["ra1", "ra2", "la1", "la2", "lean", "turn", "tilt"] as const) { const z = (nx.p as any)[c]; if (z !== undefined) tg[c] += clamp((tg[c] - z) * 0.16, -11, 11); }
        if (q < 0.15 && q > 0) tg.y += 6;
        const n = (h: number, p: number) => Math.sin(t * h + p) * 0.6 + Math.sin(t * h * 1.73 + p * 2.1) * 0.4;
        tg.wx += 9 * n(0.61, 1.3); tg.lean += 1.1 * n(0.47, 0.2); tg.hx += 3 * n(0.9, 2) + d.x * 0.004; tg.hy += 2 * n(1.1, 0.7); tg.tilt += 1.6 * n(0.71, 3) - clamp(d.x * 0.012, -5, 5) + clamp(-d.wx * 0.03, -2.5, 2.5);
        tg.ra1 += 2.4 * n(0.83, 0.4); tg.la1 += 2.4 * n(0.77, 2.4); tg.ra2 += 3 * n(1.07, 1.1); tg.la2 += 3 * n(0.97, 3.2);
        for (const [c, p] of [["rI", 0], ["rM", 0.5], ["rR", 1], ["rP", 1.5], ["lI", 2.6], ["lM", 3.1], ["lR", 3.6], ["lP", 4.1]] as const) if (tg[c] > 0.3 && tg[c] < 0.95) tg[c] += 0.07 * n(2.1, p);
        tg.rh += clamp(-d.ra2 * 0.055 - d.ra1 * 0.03, -24, 24); tg.lh += clamp(-d.la2 * 0.055 - d.la1 * 0.03, -24, 24);                       // Handgelenk schleppt nach
      }
      // --- Leben 3: Augen und Kopf sind vor der Geste am Ziel, Gewicht geht vor dem ersten Schritt aufs Standbein, nach dem Gehen weich auslaufen
      if (pr.lead) {
        const nx = keys[i + 1], q = nx ? nx.t - t : 9;
        if (q < 0.2 && q > 0) { const p = nx.p as any; tg.gx = p.gx ?? 0; tg.gy = p.gy ?? 0; tg.turn += ((p.turn ?? 0) - tg.turn) * 0.4; tg.nod += ((p.nod ?? 0) - tg.nod) * 0.4; }
        for (const z of pr.walks ?? []) {
          const dr = Math.sign(z.to - z.from), b = z.a - t, e = t - z.b;
          if (b > 0 && b < 0.22) { const u = Math.sin((1 - b / 0.22) * Math.PI * 0.5); tg.wx -= dr * 20 * u; tg.lean -= dr * 2.5 * u; tg.y += 9 * u; }
          if (e >= 0 && e < 0.7) { const u = Math.exp(-e * 5) * Math.cos(e * 9); tg.lean += dr * 5 * u; tg.wx += dr * 16 * u; tg.hx += dr * 9 * u; tg.y += 8 * Math.exp(-e * 7); }
        }
      }
      if ((pr.kontakt ?? []).some(([a, b]) => t >= a && t < b)) { tg.gx = 0; tg.gy = 0.05; tg.turn *= 0.15; tg.tilt *= 0.7; tg.iris = Math.max(tg.iris, 1.05); }      // Blickkontakt: Augen bleiben in der Kamera
      const nh = (pr.nah ?? []).find((z) => t >= z.a && t < z.b);                                                             // geht auf den Zuschauer zu: Gewicht aufs Standbein, Hüfte wiegt, Gegenarm schwingt
      if (nh) {
        const w = clamp((t - nh.a) / 0.14) * clamp((nh.b - t) / 0.2) * (nh.amp ?? 1), ph = (Math.PI * nh.n * (t - nh.a)) / (nh.b - nh.a), q = Math.sin(ph), c = Math.cos(ph);
        tg.wx += 21 * q * w; tg.lean += 2.4 * q * w; tg.tilt -= 2.2 * q * w; tg.hx -= 5 * q * w; tg.y += (3 + 8 * Math.cos(2 * ph)) * w; tg.turn += 0.7 * c * w;
        if (cur.la1 === 76) { tg.la1 -= (16 - 5 * c) * w; tg.la2 += (20 - 26 * c) * w; tg.lk -= 0.17 * w; } if (cur.ra1 === 76) { tg.ra1 -= (16 + 5 * c) * w; tg.ra2 += (20 + 26 * c) * w; tg.rk -= 0.17 * w; }
      }
      const wk = (pr.walks ?? []).find((z) => t >= z.a && t < z.b);
      if (band && wk !== band) { v.x -= bX; v._x = 0; cur = { ...cur, x: 0 }; for (const c of ["l", "r"] as const) { foot[c].p -= bX; foot[c].from -= bX; foot[c].to -= bX; } band = undefined; bX = 0; }
      let W = 0, X = 0, C = 300;
      if (wk) {
        const u = (t - wk.a) / (wk.b - wk.a), z = u - Math.sin(2 * Math.PI * u) / (2 * Math.PI) * 0.62; C = wk.c ?? 300; X = wk.from + (wk.to - wk.from) * z; W = clamp((t - wk.a) / 0.12) * clamp((wk.b - t) / 0.2);
        const ph = (X / C) * 2 * Math.PI, dr = Math.sign(wk.to - wk.from), sp = clamp(Math.abs(X - pX) / dt / 900, 0, 1.2), m = (k: string, z2: number, w = W) => (tg[k] = tg[k] + (z2 - tg[k]) * w), sw = Math.sin(ph + 0.6);
        tg.lean += dr * W * (wk.sneak ? 3 : 3 + 6 * sp); tg.turn += dr * 3.4 * W; tg.y += W * (wk.sneak ? 26 : 10 + 13 * Math.cos(2 * ph)); tg.wx += 12 * Math.cos(ph) * W; tg.tilt += (2.6 * Math.sin(ph) + dr * 2) * W; tg.gx += dr * 0.35 * W;
        if (!wk.free) { const A0 = wk.sneak ? 9 : 16 + 20 * sp; m("ra1", 72 + sw * A0); m("ra2", (wk.sneak ? 78 : 62 - 46 * sp) + sw * A0 * 1.4); m("la1", 72 - sw * A0); m("la2", (wk.sneak ? 78 : 62 - 46 * sp) - sw * A0 * 1.4); m("rh", 0); m("lh", 0); const g = SIGN[sp > 0.55 ? "faust" : "locker"]; ["T", "I", "M", "R", "P", "A", "S"].forEach((c, q) => { m("r" + c, g[q]); m("l" + c, g[q]); }); }
      }
      if (pr.resets && resetI < pr.resets.length && t >= pr.resets[resetI]) { resetI++; ks.forEach((k) => { v[k] = tg[k]; d[k] = 0; }); const x0 = wk ? X : (tg.x as number); v.x = x0; v._x = wk ? wk.to : cur.x; for (const c of ["l", "r"] as const) { const p = x0 + (c === "l" ? -1 : 1) * tg.fs; Object.assign(foot[c], { p, from: p, to: p, t0: -9 }); } eL = eR = dL = dR = 0; pY = -v.y; pTilt = v.tilt; }
      if (first) { ks.forEach((k) => (v[k] = tg[k])); first = false; }
      for (const k of ks) { const [q, z] = fq(k), w = 2 * Math.PI * q * (F > 0.3 && /a[12]$/.test(k) ? 2 : 1); d[k] += (w * w * (tg[k] - v[k]) - 2 * z * w * d[k]) * dt; v[k] += d[k] * dt; }
      if (wk) { d.x = (X - pX) / dt; if (Math.abs(d.x) > 4000) d.x = 0; v.x = X; cur = { ...cur, x: wk.to }; v._x = wk.to; } pX = wk ? X : v.x; if (wk?.band) { band = wk; bX = X; }
      // Schritte: erst der Fuß in Laufrichtung, dann der andere
      const goal = { l: (cur.x ?? 0) - (tg.fs as number), r: (cur.x ?? 0) + (tg.fs as number) }, dir = goal.l + goal.r > foot.l.to + foot.r.to ? "r" : "l";
      if (wk) for (const c of ["l", "r"] as const) {                                                                         // Stand (Fuß klebt am Boden) / Schwung
        const o = foot[c], off = c === "l" ? 0 : 0.5, sd = (c === "l" ? -1 : 1) * 40, dr = Math.sign(wk.to - wk.from), q = (dr * X) / C + off, n = Math.floor(q), u = q - n, at = (m: number) => dr * (m - off + 0.29) * C + sd;
        const e = clamp((u - 0.58) / 0.42), want = at(n) + (at(n + 1) - at(n)) * e * e * (3 - 2 * e), sd2 = X + (c === "l" ? -1 : 1) * (tg.fs as number); o.p = want * W + (Math.abs(want - o.p) < 260 ? o.p : sd2) * (1 - W); o.from = o.to = o.p; o.t0 = -9; (o as any).sw = u > 0.58 ? Math.sin(e * Math.PI) * W : 0;
      }
      else { (foot.l as any).sw = (foot.r as any).sw = 0; }
      if (!wk) for (const c of (dir === "r" ? ["r", "l"] : ["l", "r"]) as ("l" | "r")[]) {
        const o = foot[c], q = foot[c === "l" ? "r" : "l"], step = clamp(goal[c] - o.to, -78, 78);
        if (Math.abs(step) > 5 && t > o.t0 + SD && t > q.t0 + SD * 0.72) { o.from = o.p; o.to = o.p + step; o.t0 = t; }
        const u = clamp((t - o.t0) / SD), e = u * u * (3 - 2 * u); o.p = o.from + (o.to - o.from) * e;
      }
      // Ohren: weiche Feder, getrieben von Kopfdrehung + Auf/Ab
      const yy = air - v.y - cr - v.nod * 3, vy = (yy - pY) / dt, vt = (v.tilt - pTilt) / dt; pY = yy; pTilt = v.tilt;
      const w = 2 * Math.PI * 3.1; dL += (w * w * (clamp(-vt * 0.1 - vy * 0.03, -13, 13) - eL) - 2 * 0.24 * w * dL) * dt; eL += dL * dt; dR += (w * w * (clamp(-vt * 0.1 + vy * 0.03, -13, 13) - eR) - 2 * 0.24 * w * dR) * dt; eR += dR * dt;
    }
    const lf = (o: any) => { const u = clamp((T - o.t0) / SD); if (o.sw) return o.sw * 46; return u > 0 && u < 1 ? Math.sin(u * Math.PI) * 24 : 0; };
    const run = (pr.run ?? []).find((q) => T >= q.a && T < q.b), RK = Math.max(F, run ? clamp((T - run.a) / 0.15) * clamp((run.b - T) / 0.15) : 0), ph = T * Math.PI * 2 * (run ? 2.6 : 1.75);
    const L2f = pr.lift?.(T) ?? { up: 0, dangle: 0, sway: 0 };
    const bl = blinks.reduce((a, b) => Math.max(a, 0.55 * clamp(1 - Math.abs(T - b - 0.07) / 0.09)), 0);
    const dt0 = T - ((disc as any).t ?? 0), dd: Disc = dt0 < 0.1 && (disc as any).prev ? (disc as any).prev : disc;
    let m = dd.mouth ?? mouth[f]; if (m === "leid") m = mouth[f] === "zu" || mouth[f] === "klein" ? "traurig" : "oh";                                      // „leid“: spricht, ohne je zu lächeln
    if (!dd.mouth && dd.mood === "traurig") m = m === "zu" ? "traurig" : m === "gross" ? "mittel" : m; if (!dd.mouth && dd.mood === "ernst") m = m === "zu" ? "ernst" : m === "gross" ? "mittel" : m;
    const hang = L2f.dangle, nz = (pr.nah ?? []).find((q) => T >= q.a && T < q.b), nw = nz ? clamp((T - nz.a) / 0.14) * clamp((nz.b - T) / 0.2) * (nz.amp ?? 1) : 0, np = nz ? (Math.PI * nz.n * (T - nz.a)) / (nz.b - nz.a) : 0;
    const vz = -Math.cos(np) * nw, sl = Math.max(0, Math.sin(np)) * nw, sr = Math.max(0, -Math.sin(np)) * nw;              // vz: linker Fuß vorn (+) / hinten (−); vorn = tiefer und etwas größer
    const st: any = { ...v, y: v.y + cr, rOver: dd.rOver && F < 0.4, lOver: dd.lOver && F < 0.4, rOk: dd.rOk, lOk: dd.lOk, mood: dd.mood };
    st.lidL = Math.max(v.lidL, bl); st.lidR = Math.max(v.lidR, bl); for (const z of pr.zwinker ?? []) st.lidR = Math.max(st.lidR, clamp(1.35 - Math.abs(T - z) / 0.13));
    for (const k of ["rT", "rI", "rM", "rR", "rP", "lT", "lI", "lM", "lR", "lP"]) st[k] = clamp(st[k], 0, 1.3);
    if (band) st.x -= bX;
    out.push({
      ...st, mouth: m, mf: dd.mouth === "leid" || dd.mouth === "oh" || dd.mouth === "traurig" || (!dd.mouth && (dd.mood === "traurig" || dd.mood === "ernst")) ? 1 : 0, air: air + L2f.up, dangle: hang, sway: L2f.sway, mouthK: 1 + 0.05 * L,
      flx: foot.l.p - bX + Math.sin(L2f.sway * 0.4 + T * 7) * 9 * hang, frx: foot.r.p - bX + Math.sin(L2f.sway * 0.4 + T * 7 + 1.7) * 9 * hang,
      fls: 1 + 0.09 * vz, frs: 1 - 0.09 * vz, fly: 50 * sl - 15 * vz + lf(foot.l) + Math.max(0, Math.sin(ph)) * 44 * RK, fry: 50 * sr + 15 * vz + lf(foot.r) + Math.max(0, -Math.sin(ph)) * 44 * RK,
      flr: -Math.max(0, Math.sin(ph)) * 10 * RK + hang * (12 + 8 * Math.sin(T * 7)) - air * 0.12 - ((foot.l as any).sw ?? 0) * 13 * Math.sign(d.x || 1), frr: Math.max(0, -Math.sin(ph)) * 10 * RK - hang * (12 + 8 * Math.sin(T * 7 + 1.2)) + air * 0.12 - ((foot.r as any).sw ?? 0) * 13 * Math.sign(d.x || 1),
      earL: eL, earR: eR, breath: Math.sin(T * 2.1),
    });
  }
  return out;
};
