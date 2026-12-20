import React, { useEffect, useMemo, useState } from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  OffthreadVideo,
  Sequence,
  continueRender,
  delayRender,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// ---------------------------------------------------------------- Daten aus tools/prep_remotion.py
export type CardD = {
  src: string; start: number; dur: number; y0: number; y1: number; s: number; cy: number;
  beats: number[]; accent: string;
};
type PartD = { src: string; w: number; h: number; x: number; y: number; px: number; py: number; sg?: number };
export type PoseD = {
  mirror?: boolean;
  body: { src: string; w: number; h: number }; fx: number; oy?: number;
  head: { x: number; y: number; px: number; py: number }; arms: PartD[]; front: PartD | null;
};
export type Word = { w: string; s: number; e: number };
export type DeskData = {
  name: string; fps: number; frames: number; total: number; w: number; h: number;
  cards: CardD[];
  zooms: { t: number; scale: number; hold: number; focus: [number, number] }[];
  cam: [number, number, number][];
  panda: { x: number; feet: number; poses: PoseD[]; heads: { src: string; w: number; h: number }[]; frames: number[][] };
  caps: Word[][];
  ticker: { src: string; w: number };
  desk: string; audio: string; font: string;
  geo: { top_front: number; panel_bot: number; dx0: number; dx1: number };
  clean?: { cuts: [number, number][]; origin: [number, number]; cap_y: number;
            pills: { at: number; text: string }[]; disclaimer: string };
};

const TOP_BACK = 1398;
const FONT = "PandaInter";
const GREEN = "#16c784";
const RED = "#ef4444";

const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const ease = (u: number) => { const x = clamp(u); return x * x * (3 - 2 * x); };
const easeOutCubic = (u: number) => 1 - Math.pow(1 - clamp(u), 3);

// ---------------------------------------------------------------- Karte (TR-Clip mit Alpha)
const Card: React.FC<{ c: CardD; last: boolean; data: DeskData; first: boolean }> = ({ c, last, data, first }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const loc = f / fps;
  const t = c.start + loc;
  const gf = Math.min(data.frames - 1, Math.round(t * fps));
  const camS = data.cam[gf][0];
  const W = data.w;
  const rh = c.y1 - c.y0 + 1;

  // Auftritt: federt mit leichter 3D-Kippung rein (Clip animiert sich zusätzlich selbst)
  const ent = first ? 1 : spring({ frame: f, fps, config: { damping: 14, stiffness: 150, mass: 0.7 } });
  const rotX = 0;
  const entScale = 0.9 + 0.1 * ent;
  const ty = (1 - ent) * 30;
  const op = first ? 1 : clamp(loc / 0.1);

  // Mikro-Punch auf jeden Listenpunkt / jede Pille
  let punch = 1;
  for (const b of c.beats) {
    const d = loc - b;
    if (d >= 0 && d < 0.55) punch += 0.015 * Math.sin(Math.PI * Math.min(1, d / 0.3)) * (d < 0.3 ? 1 : Math.exp(-(d - 0.3) * 8) * -0.25);
  }
  // ruhiger Push über die Szene + Fokus-Zooms auf Wörter (gedämpft, wenn die Kamera schon nah ist)
  let s = 1 + 0.02 * ease(loc / c.dur);
  let fx = 0.5, fy = 0.5;
  const damp = 1;
  for (const z of data.zooms) {
    const u = t - z.t;
    if (u < -0.05 || u > z.hold + 0.45) continue;
    const k = u < 0.25 ? easeOutCubic(u / 0.25) : u < z.hold ? 1 : 1 - ease((u - z.hold) / 0.4);
    const kk = k * damp;
    s *= 1 + (z.scale - 1) * kk;
    fx += (z.focus[0] - fx) * kk;
    fy += (z.focus[1] - fy) * kk;
  }
  // Clip-Zoom (statt Kamera): gleiche weiche Kurve, bleibt ganz im Bereich y 40–930 und max. 1040 px breit
  const zmax = Math.min(1040 / (1020 * c.s), 890 / (rh * c.s));
  s *= Math.min(camS, Math.max(1, zmax / s));
  // Abgang wie Referenz: schrumpft zum Punkt weg (0,2 s)
  const ex = c.dur - loc;
  const out = !last && ex < 0.2 ? ease((0.2 - ex) / 0.2) : 0;

  const bw = W * c.s, bh = rh * c.s;
  const left = W / 2 - bw / 2, top = c.cy - bh / 2;
  const S = entScale * punch * s * (1 - 0.8 * out);
  const keepIn = out > 0 ? 0 : Math.max(0, 40 - (c.cy - (bh * S) / 2)) - Math.max(0, c.cy + (bh * S) / 2 - 930);
  // Lichtwisch über die neue Karte
  const sw = (loc - 0.35) / 0.7;
  const swPos = -40 + 180 * ease(sw);

  return (
    <div style={{ position: "absolute", left, top, width: bw, height: bh, perspective: 1400 }}>
      <div
        style={{
          position: "absolute", inset: 0,
          transformOrigin: out > 0 ? "50% 50%" : `${fx * 100}% ${fy * 100}%`,
          transform: `translateY(${ty + keepIn}px) rotateX(${rotX}deg) scale(${S})`,
          opacity: op * (1 - out),
        }}
      >
        {/* weicher Akzent-Schein hinter der Karte (atmet langsam) – hebt helle Clips vom weißen Grund ab */}
        <div
          style={{
            display: data.clean ? "none" : "block",
            position: "absolute", left: "6%", right: "6%", top: "10%", bottom: "4%", borderRadius: 60,
            background: `radial-gradient(ellipse at ${50 + 8 * Math.sin(t * 0.6)}% 55%, ${c.accent}33 0%, ${c.accent}14 45%, rgba(255,255,255,0) 72%)`,
            filter: "blur(38px)", opacity: 0.75 + 0.25 * Math.sin(t * 1.3),
          }}
        />
        <div style={{ position: "absolute", inset: 0, overflow: "hidden",
                      filter: "drop-shadow(0 18px 34px rgba(15,23,42,0.16)) drop-shadow(0 3px 8px rgba(15,23,42,0.10))" }}>
          <OffthreadVideo
            src={staticFile(c.src)}
            transparent
            muted
            style={{ position: "absolute", left: 0, top: -c.y0 * c.s, width: W * c.s, height: data.h * c.s }}
          />
        </div>
        {false && sw > 0 && sw < 1 && (
          <div
            style={{
              position: "absolute", inset: 0, mixBlendMode: "overlay", pointerEvents: "none",
              background: `linear-gradient(105deg, rgba(255,255,255,0) ${swPos - 14}%, rgba(255,255,255,0.75) ${swPos}%, rgba(255,255,255,0) ${swPos + 14}%)`,
            }}
          />
        )}
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- Monitore auf dem Tisch (animierte Charts)
const rand = (seed: number) => {
  let a = seed >>> 0;
  return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
};
const gauss = (r: () => number) => { let s = 0; for (let i = 0; i < 6; i++) s += r(); return (s - 3) / 0.7071; };

const Monitor: React.FC<{ x0: number; kind: "line" | "candles"; seed: number; t: number }> = ({ x0, kind, seed, t }) => {
  const mw = 228, mh = 150;
  const y0 = TOP_BACK - 40 - mh - 70;
  const content = useMemo(() => {
    const r = rand(seed);
    if (kind === "line") {
      const n = 26; let v = 0; const b: number[] = [];
      for (let i = 0; i < n; i++) { v += 0.35 + gauss(r); b.push(v); }
      const lo = Math.min(...b), hi = Math.max(...b);
      return b.map((x) => (x - lo) / (hi - lo + 1e-6));
    }
    const out: number[][] = []; let p = 0.5;
    for (let i = 0; i < 14; i++) {
      const o = p; p = Math.min(0.95, Math.max(0.08, p + 0.02 + 0.09 * gauss(r)));
      out.push([o, p, Math.max(o, p) + 0.02 + 0.05 * r(), Math.min(o, p) - 0.02 - 0.05 * r()]);
    }
    return out;
  }, [kind, seed]);
  let inner: React.ReactNode;
  if (kind === "line") {
    const b = content as number[];
    const n = b.length;
    const prog = (t * 0.22) % 1.25;
    const k = Math.min(n - 1, Math.max(1, Math.floor(prog * (n - 1))));
    const pts = b.slice(0, k + 1).map((v, i) => [10 + (i * (mw - 20)) / (n - 1), mh - 16 - v * (mh - 40) + 3 * Math.sin(t * 2 + i)]);
    const d = pts.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" ");
    const lp = pts[pts.length - 1];
    inner = (
      <>
        <path d={`${d} L${lp[0]},${mh - 4} L${pts[0][0]},${mh - 4} Z`} fill={GREEN} opacity={0.22} />
        <path d={d} stroke={GREEN} strokeWidth={4} fill="none" strokeLinejoin="round" strokeLinecap="round" />
        <circle cx={lp[0]} cy={lp[1]} r={12 + 4 * Math.sin(t * 6)} fill={GREEN} opacity={0.18} />
        <circle cx={lp[0]} cy={lp[1]} r={6 + 1.5 * Math.sin(t * 6)} fill="#78ffc8" />
      </>
    );
  } else {
    const cs = content as number[][];
    inner = cs.map(([o, c0, hi, lo], i) => {
      const c = i === cs.length - 1 ? c0 + 0.015 * Math.sin(t * 3 + i) : c0;
      const x = 14 + (i * (mw - 28)) / 13;
      const yy = (v: number) => mh - 12 - v * (mh - 30);
      const col = c >= o ? GREEN : RED;
      const top = yy(Math.max(o, c)), bot = Math.max(yy(Math.min(o, c)), top + 2);
      return (
        <g key={i}>
          <line x1={x} x2={x} y1={yy(hi)} y2={yy(lo)} stroke={col} strokeWidth={2} />
          <rect x={x - 4} y={top} width={8} height={bot - top} fill={col} />
        </g>
      );
    });
  }
  return (
    <svg style={{ position: "absolute", left: x0 - 20, top: y0 - 10 }} width={mw + 40} height={mh + 140} viewBox={`-20 -10 ${mw + 40} ${mh + 140}`}>
      <rect x={mw / 2 - 9} y={mh} width={18} height={62} fill="#282c34" stroke="#0e1014" strokeWidth={3} />
      <ellipse cx={mw / 2} cy={mh + 63} rx={52} ry={9} fill="#282c34" stroke="#0e1014" strokeWidth={3} />
      <rect x={-8} y={-8} width={mw + 16} height={mh + 16} rx={14} fill="#121418" stroke="#0e1014" strokeWidth={4} />
      <rect x={0} y={0} width={mw} height={mh} rx={6} fill="#0c121e" />
      {[1, 2, 3].map((g) => <line key={g} x1={6} x2={mw - 6} y1={(g * mh) / 4} y2={(g * mh) / 4} stroke="#1c2638" strokeWidth={1} />)}
      {inner}
      <polygon points={`0,0 ${mw * 0.45},0 ${mw * 0.2},${mh} 0,${mh}`} fill="white" opacity={0.06} />
    </svg>
  );
};

// ---------------------------------------------------------------- Panda
// Cut-out-Rig: Körper (Atmen, Wiegen, Gewicht verlagern) → darin Arm (Zeigen/Tippen), Kopf (Nicken, Neigen,
// Schütteln, Mund/Brauen/Lider), Mikrofon-Hand. Frame: [pose, kopf, bdx, bdy, bang, bsy, hang, hdx, hdy, aang, fdy]
export const Panda: React.FC<{ data: DeskData; frame: number }> = ({ data, frame }) => {
  const f = data.panda.frames[Math.min(frame, data.panda.frames.length - 1)];
  const [pi, hi, bdx, bdy, bang, bsy, hang, hdx, hdy, aang, fdy] = f;
  const P = data.panda.poses[pi];
  const hd = data.panda.heads[hi];
  const B = P.body;
  const part = (q: PartD, rot: number, dy: number) => (
    <div style={{ position: "absolute", left: q.x, top: q.y + dy, width: q.w, height: q.h,
                  transformOrigin: `${q.px}px ${q.py}px`, transform: `rotate(${rot}deg)` }}>
      <Img src={staticFile(q.src)} style={{ width: q.w, height: q.h, display: "block" }} />
    </div>
  );
  return (
    <div
      style={{
        position: "absolute", left: data.panda.x - P.fx + bdx, top: data.panda.feet - B.h + bdy + (P.oy ?? 0), width: B.w, height: B.h,
        transformOrigin: `${P.fx}px ${B.h * 0.8}px`, transform: `rotate(${-bang}deg)${P.mirror ? " scaleX(-1)" : ""}`,
      }}
    >
      <div style={{ position: "absolute", inset: 0, transformOrigin: "50% 100%", transform: `scaleY(${bsy})` }}>
        <Img src={staticFile(B.src)} style={{ width: B.w, height: B.h, display: "block" }} />
        {P.arms.map((q, j) => <React.Fragment key={j}>{part(q, aang * (q.sg ?? 1), 0)}</React.Fragment>)}
        <div style={{ position: "absolute", left: P.head.x + hdx, top: P.head.y + hdy, width: hd.w, height: hd.h,
                      transformOrigin: `${P.head.px}px ${P.head.py}px`, transform: `rotate(${-hang}deg)` }}>
          <Img src={staticFile(hd.src)} style={{ width: hd.w, height: hd.h, display: "block" }} />
        </div>
        {P.front ? part(P.front, 0, fdy) : null}
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- Untertitel (Feld im Tisch-Panel, nach der Kamera)
let measureCtx: CanvasRenderingContext2D | null = null;
const textW = (s: string, size: number) => {
  if (!measureCtx) measureCtx = document.createElement("canvas").getContext("2d");
  measureCtx!.font = `${size}px ${FONT}`;
  return measureCtx!.measureText(s).width;
};

const Captions: React.FC<{ data: DeskData; t: number; fps: number; frame: number; camS: number }> = ({ data, t, fps, frame, camS }) => {
  const g = data.geo;
  const top0 = Math.round((g.top_front + 68 + g.panel_bot - 46) / 2 - 75);
  // bei Kamera-Zoom wird das Feld zur durchgehenden Bauchbinde (deckt den vergrößerten Tisch sauber ab)
  const zk = ease((camS - 1) / 0.12);
  const left = (g.dx0 + 22) * (1 - zk), width = data.w - 2 * left;
  const top = top0 - 24 * zk;
  const height = 150 + (data.h - top0 - 150 + 24) * zk;
  let cur: Word[] | null = null;
  for (const c of data.caps) if (c[0].s - 0.05 <= t) cur = c;
  if (cur && t > cur[cur.length - 1].e + 1.2) cur = null;
  let content: React.ReactNode = null;
  if (cur) {
    let size = 58;
    const toks = cur.map((w) => w.w);
    const sp = textW(" ", size);
    let tw = toks.reduce((a, x) => a + textW(x, size), 0) + sp * (toks.length - 1);
    if (tw > 900) { size = Math.floor((size * 900) / tw); }
    let act = 0;
    cur.forEach((w, i) => { if (w.s <= t + 0.03) act = i; });
    const cf = Math.floor((cur[0].s - 0.05) * fps);
    const inK = spring({ frame: frame - cf, fps, config: { damping: 16, stiffness: 220 } });
    content = (
      <div style={{ display: "flex", gap: size * 0.26, alignItems: "center", justifyContent: "center", height: "100%",
        transform: `translateY(${(1 - inK) * 16}px)`, opacity: clamp(inK * 1.6) }}>
        {cur.map((w, i) => {
          const spoken = w.s <= t + 0.03;
          const isAct = i === act;
          const pk = spring({ frame: frame - Math.round(w.s * fps), fps, config: { damping: 9, stiffness: 260, mass: 0.6 } });
          const sc = isAct ? 1 + 0.12 * (1 - pk) + 0.03 : 1;
          return (
            <span key={i} style={{
              fontFamily: FONT, fontSize: size, lineHeight: 1, letterSpacing: 0.5,
              color: isAct ? "#ffd400" : "#ffffff", opacity: spoken ? 1 : 0.42,
              transform: `scale(${sc}) translateY(${isAct ? -2 * pk : 0}px)`, display: "inline-block", padding: `0 ${size * 0.05}px`,
              margin: `0 ${((sc - 1) * textW(w.w, size)) / 2}px`,   // aktives Wort wächst → Nachbarn rücken mit, nie kleben
              textShadow: isAct ? "0 0 18px rgba(255,212,0,0.25)" : "none", whiteSpace: "nowrap",
            }}>{w.w}</span>
          );
        })}
      </div>
    );
  }
  return (
    <div style={{ position: "absolute", left, top, width, height, borderRadius: 18 * (1 - zk), background: "#111419", overflow: "hidden" }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 6, background: GREEN, opacity: zk }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 24 * zk, height: 150 }}>{content}</div>
      <div style={{ position: "absolute", right: 30, top: 150 + 24 * zk + 40, fontFamily: FONT, fontSize: 19, color: "#78808e", opacity: zk, letterSpacing: 0.5 }}>KEINE ANLAGEBERATUNG</div>
    </div>
  );
};

// ---------------------------------------------------------------- Ganzes Video
export const DeskShort: React.FC<{ data: DeskData }> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const [handle] = useState(() => delayRender("font"));
  useEffect(() => {
    const ff = new FontFace(FONT, `url(${staticFile(data.font)})`);
    ff.load().then((f) => { (document.fonts as any).add(f); continueRender(handle); }).catch(() => continueRender(handle));
  }, [data.font, handle]);

  if (data.clean) return <CleanBody data={data} t={t} fps={fps} frame={frame} />;
  const [s, px, py] = data.cam[Math.min(frame, data.cam.length - 1)];
  const g = data.geo;
  return (
    <AbsoluteFill style={{ background: "#ffffff" }}>
      <Audio src={staticFile(data.audio)} />
      <AbsoluteFill>
        {data.cards.map((c, i) => {
          const from = Math.round(c.start * fps);
          const to = i === data.cards.length - 1 ? data.frames : Math.round((c.start + c.dur) * fps);
          return (
            <Sequence key={i} from={from} durationInFrames={Math.max(1, to - from)} layout="none">
              <Card c={c} last={i === data.cards.length - 1} first={i === 0} data={data} />
            </Sequence>
          );
        })}
        <Panda data={data} frame={frame} />
        <Img src={staticFile(data.desk)} style={{ position: "absolute", left: 0, top: 0, width: data.w, height: data.h }} />
        <div style={{
          position: "absolute", left: g.dx0 + 30, top: g.top_front + 20, width: g.dx1 - g.dx0 - 60, height: 36,
          backgroundImage: `url(${staticFile(data.ticker.src)})`, backgroundRepeat: "repeat-x",
          backgroundPositionX: -((t * 70) % data.ticker.w),
        }} />
      </AbsoluteFill>
      <Captions data={data} t={t} fps={fps} frame={frame} camS={1} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- Clean-Stil (Referenz: nur Figur, Wort über dem Kopf)
const CleanBody: React.FC<{ data: DeskData; t: number; fps: number; frame: number }> = ({ data, t, fps, frame }) => {
  const C = data.clean!;
  // harter Schnitt Totale/Nah je Satzteil + minimaler Push innerhalb der Einstellung
  let cs = 1, c0 = 0;
  for (const [a, sc] of C.cuts) if (a <= t) { cs = sc; c0 = a; }
  const S = cs * (1 + 0.012 * Math.min(1, (t - c0) / 3));
  const [ox, oy] = C.origin;
  // aktuelles Wort (einzeln, schwarz, Versalien) direkt über dem Kopf – wandert mit dem Schnitt
  let cur: Word | null = null;
  for (const c of data.caps) for (const w of c) if (w.s - 0.04 <= t && t < w.e + 0.25) cur = w;
  // Kopf-Oberkante der aktuellen Pose (Posen haben unterschiedliche Kopfhöhen) → Wort sitzt immer knapp darüber
  const pf = data.panda.frames[Math.min(frame, data.panda.frames.length - 1)];
  const P = data.panda.poses[pf[0]];
  const headTop = data.panda.feet - P.body.h + pf[3] + (P.oy ?? 0) + P.head.y;
  const capY = Math.min(C.cap_y, oy + (headTop - 18 - oy) * S);
  let pill: string | null = null; let pillAt = 0;
  for (const p of C.pills) if (p.at <= t) { pill = p.text; pillAt = p.at; }
  const pk = spring({ frame: frame - Math.round(pillAt * fps), fps, config: { damping: 14, stiffness: 200 } });
  let word: React.ReactNode = null;
  if (cur) {
    const wk = spring({ frame: frame - Math.round((cur.s - 0.04) * fps), fps, config: { damping: 11, stiffness: 320, mass: 0.6 } });
    let size = 92; const tw = textW(cur.w, size); if (tw > 900) size = Math.floor((size * 900) / tw);
    word = (
      <div style={{ position: "absolute", left: 0, right: 0, top: capY - size, textAlign: "center" }}>
        <span style={{ fontFamily: FONT, fontSize: size, lineHeight: 1, color: "#0b0b0f", letterSpacing: 1,
          display: "inline-block", transform: `scale(${0.82 + 0.18 * wk})`, opacity: clamp(wk * 2),
          textShadow: "0 0 3px #fff, 0 0 3px #fff, 0 0 3px #fff, 0 0 3px #fff, 0 0 3px #fff, 0 0 3px #fff" }}>{cur.w.replace(/[.,!?;:]+$/, "")}</span>
      </div>
    );
  }
  return (
    <AbsoluteFill style={{ background: "#ffffff" }}>
      <Audio src={staticFile(data.audio)} />
      <AbsoluteFill style={{ transformOrigin: `${ox}px ${oy}px`, transform: `scale(${S})` }}>
        <Panda data={data} frame={frame} />
      </AbsoluteFill>
      {data.cards.map((c, i) => {
        const from = Math.round(c.start * fps);
        const to = i === data.cards.length - 1 ? data.frames : Math.round((c.start + c.dur) * fps);
        return (
          <Sequence key={i} from={from} durationInFrames={Math.max(1, to - from)} layout="none">
            <Card c={c} last={i === data.cards.length - 1} first={i === 0} data={data} />
          </Sequence>
        );
      })}
      {word}
      {pill && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 46, textAlign: "center" }}>
          <span style={{ display: "inline-block", background: "#111419", color: "#fff", fontFamily: FONT, fontSize: 30,
            letterSpacing: 1, padding: "12px 26px", borderRadius: 40, transform: `scale(${0.85 + 0.15 * pk})`, opacity: clamp(pk * 2) }}>
            {pill}
          </span>
        </div>
      )}
      <div style={{ position: "absolute", right: 168, top: 112, fontFamily: FONT, fontSize: 17, color: "#9aa1ad", letterSpacing: 0.5 }}>
        {C.disclaimer.toUpperCase()}
      </div>
    </AbsoluteFill>
  );
};
