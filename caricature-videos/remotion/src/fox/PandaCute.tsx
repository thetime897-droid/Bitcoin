// Panda_investiert v2 – „knuddelig wie das Original“ (toonfin/panda/*.png): großer flauschiger Kopf mit Haarbüschel,
// warme Fellschattierung, große glänzende Kulleraugen hinter runder Brille, schräge Augenflecken, schwarze Pfoten,
// schwarzer Anzug. Gleiche Schnittstelle wie PandaBust (Face, Gesture, Extras), damit Mimik/Lippensync weiterlaufen.
import React from "react";
import { Face, Gesture, Extras, VIS } from "./PandaBust";

const INK = "#1B1517";
const FUR0 = "#FFF9F0";   // Fell Mitte
const FUR1 = "#F7DEC4";   // Fell Rand (pfirsich)
const FUR_LINE = "#E6C3A1";
const PATCH = "#1C1B21";
const PATCH_HI = "#3A3943";
const SUIT = "#17171C";
const SUIT_HI = "#2C2C35";
const PAW = "#222127";
const PAW_HI = "#4A4954";
const LIP = "#6E1712";
const TONGUE = "#F2694A";

// Ellipse mit Fellbüscheln (wie PandaBust, aber mit vielen kleinen Büscheln rundum)
const fluff = (cx: number, cy: number, rx: number, ry: number, tufts: [number, number, number][], n = 220, pw = 2.4) => {
  const pts: [number, number][] = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * 360;
    let r = 0;
    for (const [ta, h, wd] of tufts) {
      const d = Math.abs(((a - ta + 540) % 360) - 180);
      if (d < wd) r += h * Math.pow(1 - d / wd, pw);
    }
    const rad = (a * Math.PI) / 180;
    pts.push([cx + (rx + r) * Math.cos(rad), cy + (ry + r) * Math.sin(rad)]);
  }
  let d = `M${pts[0][0].toFixed(1)},${pts[0][1].toFixed(1)}`;
  for (let i = 0; i < n; i++) {
    const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n];
    const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6];
    const c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
    d += ` C${c1[0].toFixed(1)},${c1[1].toFixed(1)} ${c2[0].toFixed(1)},${c2[1].toFixed(1)} ${p2[0].toFixed(1)},${p2[1].toFixed(1)}`;
  }
  return d + "Z";
};

// Kleine Büschel rundum (deterministisch) + große an Wangen/Stirn
const ring = (from: number, to: number, step: number, h: number, w: number, jit: number): [number, number, number][] => {
  const out: [number, number, number][] = [];
  let k = 0;
  for (let a = from; a < to; a += step, k++) out.push([a + ((k * 37) % 7) - 3, h + ((k * 53) % 5) * jit, w]);
  return out;
};

const HEAD = fluff(500, 462, 332, 282, [
  // Haarbüschel oben (nach links gekämmt wie im Original): ein großer + zwei kleine Spitzen
  [248, 30, 12], [258, 78, 8], [272, 22, 8],
  // Wangen-Fell: kleine Fellspitzen (Koteletten) + pausbäckiger Unterkiefer
  [166, 22, 7], [178, 30, 7], [190, 24, 7], [202, 14, 6],
  [14, 22, 7], [2, 30, 7], [-10, 24, 7], [-22, 14, 6],
  [140, 20, 30], [40, 20, 30],
  [90, 12, 60],
], 280, 1.7)

const EAR = (s: number) => fluff(0, 0, 104, 98, ring(0, 360, 36, 7 * s, 16, 1), 140, 1.6);

// ------------------------------------------------------------------ Teile
const Ear: React.FC<{ x: number; y: number; flip?: boolean }> = ({ x, y, flip }) => (
  <g transform={`translate(${x},${y}) scale(${flip ? -1 : 1},1) rotate(-14)`}>
    <path d={EAR(1)} fill={PATCH} stroke={INK} strokeWidth={10} strokeLinejoin="round" />
    <ellipse cx={14} cy={16} rx={56} ry={52} fill="url(#pcEarIn)" />
    <path d="M-62,-46 Q-30,-80 16,-76" stroke="#55545F" strokeWidth={9} fill="none" strokeLinecap="round" />
  </g>
);

const Eye: React.FC<{ x: number; f: Face; side: -1 | 1 }> = ({ x, f, side }) => {
  const y = 448;
  const big = f.eyes === "wide";
  const R = big ? 76 : 72, IR = big ? 46 : 56, PR = big ? 15 : 24;
  const gx = f.gaze[0] * (big ? 18 : 12), gy = f.gaze[1] * (big ? 16 : 10);
  const id = `pce${side}`;
  const top = Math.max(f.lid, f.eyes === "half" ? 0.34 : f.eyes === "squint" ? 0.28 : 0);
  const bot = f.eyes === "happy" ? 0.32 : f.eyes === "squint" ? 0.2 : 0;
  const lidY = y - R + 2 * R * top;
  const botY = y + R - 2 * R * bot;
  const ix = x + gx, iy = y + gy + 6;
  return (
    <g>
      <defs>
        <clipPath id={id}><circle cx={x} cy={y} r={R} /></clipPath>
        <radialGradient id={`${id}ir`} cx="50%" cy="72%" r="62%">
          <stop offset="0%" stopColor="#FF9A4D" /><stop offset="45%" stopColor="#C84616" />
          <stop offset="80%" stopColor="#6B1C08" /><stop offset="100%" stopColor="#3A0F05" />
        </radialGradient>
      </defs>
      <circle cx={x} cy={y} r={R} fill="#FFFFFF" stroke={INK} strokeWidth={5} />
      <g clipPath={`url(#${id})`}>
        <circle cx={ix} cy={iy} r={IR} fill={`url(#${id}ir)`} stroke={INK} strokeWidth={5} />
        <circle cx={ix} cy={iy - IR * 0.08} r={PR} fill="#140806" />
        {/* Glanzlichter: groß oben links, klein unten rechts, Funken */}
        <ellipse cx={ix - IR * 0.34} cy={iy - IR * 0.38} rx={IR * 0.36} ry={IR * 0.32} fill="#FFFFFF" />
        <circle cx={ix + IR * 0.4} cy={iy + IR * 0.36} r={IR * 0.14} fill="#FFFFFF" />
        <circle cx={ix + IR * 0.12} cy={iy - IR * 0.62} r={IR * 0.07} fill="#FFFFFF" opacity={0.9} />
        {top > 0.01 && (
          <path d={`M${x - R - 4},${y - R - 4} L${x + R + 4},${y - R - 4} L${x + R + 4},${lidY} Q${x},${lidY + 16 * (1 - top)} ${x - R - 4},${lidY} Z`}
            fill={PATCH} />
        )}
        {bot > 0.01 && (
          <path d={`M${x - R - 4},${y + R + 4} L${x + R + 4},${y + R + 4} L${x + R + 4},${botY + 10} Q${x},${botY - 24} ${x - R - 4},${botY + 10} Z`}
            fill={PATCH} />
        )}
      </g>
      {top > 0.01 && <path d={`M${x - R * 0.95},${lidY + 2} Q${x},${lidY + 18 * (1 - top)} ${x + R * 0.95},${lidY + 2}`}
        stroke="#7E7D88" strokeWidth={4} fill="none" strokeLinecap="round" />}
      {bot > 0.01 && <path d={`M${x - R * 0.9},${botY + 8} Q${x},${botY - 22} ${x + R * 0.9},${botY + 8}`}
        stroke="#7E7D88" strokeWidth={4} fill="none" strokeLinecap="round" />}
    </g>
  );
};

const Glasses: React.FC = () => (
  <g>
    {[384, 616].map((x) => (
      <g key={x}>
        <circle cx={x} cy={448} r={100} fill="rgba(210,230,255,0.07)" stroke={INK} strokeWidth={13} />
        <path d={`M${x - 70},${392} A90,90 0 0 1 ${x - 22},${360}`} stroke="rgba(255,255,255,0.75)" strokeWidth={8} fill="none" strokeLinecap="round" />
        <path d={`M${x + 64},${500} A90,90 0 0 1 ${x + 40},${528}`} stroke="rgba(255,255,255,0.35)" strokeWidth={6} fill="none" strokeLinecap="round" />
      </g>
    ))}
    <path d="M482,438 Q500,422 518,438" stroke={INK} strokeWidth={12} fill="none" strokeLinecap="round" />
    <path d="M286,430 L200,410" stroke={INK} strokeWidth={11} strokeLinecap="round" />
    <path d="M714,430 L800,410" stroke={INK} strokeWidth={11} strokeLinecap="round" />
  </g>
);

// Brauen als gefüllte, spitz zulaufende Bögen (wie im Original), über den Gläsern
const Brows: React.FC<{ f: Face }> = ({ f }) => {
  const lift = f.brow * 24;
  return (
    <g>
      {[-1, 1].map((s) => {
        const cx = 500 + s * 126, cy = 302 - lift;
        const tin = -f.browTilt * 16 + (f.brow < 0 ? -f.brow * 14 : 0);
        const x0 = cx - s * 60, x1 = cx + s * 56;
        const y0 = cy + tin, y1 = cy + (f.brow < 0 ? f.brow * 4 : 4);
        const top = Math.min(y0, y1) - 30;
        return (
          <path key={s} d={`M${x0},${y0} Q${cx},${top} ${x1},${y1} Q${cx},${top + 34} ${x0},${y0 + 6} Z`}
            fill={PATCH} stroke={PATCH} strokeWidth={8} strokeLinejoin="round" />
        );
      })}
    </g>
  );
};

const Mouth: React.FC<{ f: Face }> = ({ f }) => {
  const cx = 500, cy = 640;
  const v = VIS[f.vis] ?? VIS.X;
  const [vw, vo, vr, tt, tb] = v;
  const sm = f.smile;
  let W = 158 * vw * (1 + 0.12 * Math.max(0, sm));
  let H = 112 * vo * f.open;
  if (f.shock > 0) { W = W * (1 - f.shock) + 132 * f.shock; H = H * (1 - f.shock) + 112 * f.shock; }
  if (H < 6) {
    // geschlossen: kleines Katzenmäulchen „ω“ unter der Nase, Mundwinkel lächeln
    const c = 22 * sm, hw = W * 0.42;
    return (
      <g fill="none" stroke={INK} strokeLinecap="round" strokeLinejoin="round">
        <path d={`M${cx - hw},${cy - c * 0.5} Q${cx - hw / 2},${cy + 12 + c * 0.7} ${cx},${cy - 2} Q${cx + hw / 2},${cy + 12 + c * 0.7} ${cx + hw},${cy - c * 0.5}`} strokeWidth={8} />
      </g>
    );
  }
  const cornerY = cy - 4 - 14 * Math.max(0, sm);
  const topY = cy - H * 0.18 - 2;
  const botY = cy + H * 0.82;
  const k = 0.35 + 0.5 * vr;
  const d = `M${cx - W / 2},${cornerY}
    C${cx - W * 0.28},${topY + 4} ${cx - W * 0.1},${topY - 4} ${cx},${topY + 2}
    C${cx + W * 0.1},${topY - 4} ${cx + W * 0.28},${topY + 4} ${cx + W / 2},${cornerY}
    C${cx + W / 2 - W * 0.02},${cornerY + H * k} ${cx + W * 0.32},${botY} ${cx},${botY}
    C${cx - W * 0.32},${botY} ${cx - W / 2 + W * 0.02},${cornerY + H * k} ${cx - W / 2},${cornerY} Z`;
  return (
    <g>
      <defs><clipPath id="pcm"><path d={d} /></clipPath></defs>
      <path d={d} fill={LIP} />
      <g clipPath="url(#pcm)">
        <ellipse cx={cx} cy={botY - H * 0.08} rx={W * 0.36} ry={Math.max(9, H * 0.38)} fill={TONGUE} />
        <path d={`M${cx},${botY - H * 0.38} L${cx},${botY - H * 0.12}`} stroke="#D04A30" strokeWidth={4} strokeLinecap="round" />
        {tt > 0.05 && <rect x={cx - W * 0.38} y={topY - 18} width={W * 0.76} height={18 + 10 * tt} rx={6} fill="#FFFFFF" />}
        {tb > 0.05 && H > 26 && <rect x={cx - W * 0.28} y={botY - 8 * tb} width={W * 0.56} height={14} rx={5} fill="#FFFFFF" />}
      </g>
      <path d={d} fill="none" stroke={INK} strokeWidth={7} strokeLinejoin="round" />
    </g>
  );
};

// Schwarze Pfote (Handschuh-Look des Originals) mit Glanzkante
export const Paw: React.FC<{ kind: "index" | "open" | "fist" | "thumb"; x: number; y: number; rot?: number; s?: number; flip?: boolean;
  sleeve?: [number, number] }> = ({ kind, x, y, rot = 0, s = 1, flip, sleeve }) => {
  const st = { stroke: INK, strokeWidth: 8, strokeLinejoin: "round" as const, strokeLinecap: "round" as const };
  const hi = { stroke: PAW_HI, strokeWidth: 7, fill: "none", strokeLinecap: "round" as const };
  return (
    <g>
      {sleeve && (() => {
        const [sx, sy] = sleeve;
        const ang = Math.atan2(y - sy, x - sx), nx = -Math.sin(ang), ny = Math.cos(ang), w = 76 * s;
        const ex = x - Math.cos(ang) * 56 * s, ey = y - Math.sin(ang) * 56 * s;
        return (
          <g>
            <path d={`M${sx + nx * w * 1.15},${sy + ny * w * 1.15} L${ex + nx * w},${ey + ny * w} L${ex - nx * w},${ey - ny * w} L${sx - nx * w * 1.15},${sy - ny * w * 1.15} Z`}
              fill={SUIT} {...st} strokeWidth={10} />
            <path d={`M${sx + nx * w * 0.7},${sy + ny * w * 0.7} L${ex + nx * w * 0.62},${ey + ny * w * 0.62}`} stroke={SUIT_HI} strokeWidth={12} strokeLinecap="round" />
            <path d={`M${ex + nx * w * 0.86},${ey + ny * w * 0.86} L${ex + Math.cos(ang) * 20 * s + nx * w * 0.8},${ey + Math.sin(ang) * 20 * s + ny * w * 0.8}
              L${ex + Math.cos(ang) * 20 * s - nx * w * 0.8},${ey + Math.sin(ang) * 20 * s - ny * w * 0.8} L${ex - nx * w * 0.86},${ey - ny * w * 0.86} Z`} fill="#FFFFFF" {...st} strokeWidth={6} />
          </g>
        );
      })()}
      <g transform={`translate(${x},${y}) rotate(${rot}) scale(${(flip ? -1 : 1) * s},${s})`}>
        {kind === "index" && <>
          <path d="M-16,-40 L-16,-150 Q-16,-180 8,-180 Q32,-180 32,-150 L32,-40 Z" fill={PAW} {...st} />
          <path d="M-60,-44 Q-66,-74 -36,-78 L44,-78 Q74,-76 70,-44 L64,30 Q58,66 18,68 L-30,68 Q-66,64 -66,28 Z" fill={PAW} {...st} />
          <path d="M-62,10 Q-30,-16 12,-6 Q32,6 14,24 Q-14,36 -62,42" fill={PAW} {...st} />
          <path d="M-4,-164 Q8,-172 20,-164" {...hi} />
          <path d="M-46,-60 Q-20,-68 10,-64" {...hi} />
        </>}
        {kind === "thumb" && <>
          <path d="M-60,-30 Q-66,-58 -36,-62 L44,-62 Q74,-60 70,-28 L64,38 Q58,70 18,72 L-30,72 Q-66,68 -66,34 Z" fill={PAW} {...st} />
          <path d="M-40,-28 L46,-28 M-38,6 L48,6 M-34,38 L44,38" stroke="#0E0D12" strokeWidth={6} />
          <path d="M-48,-52 L-42,-144 Q-40,-172 -14,-170 Q10,-166 8,-138 L4,-58" fill={PAW} {...st} />
          <path d="M-30,-150 Q-20,-160 -6,-156" {...hi} />
          <path d="M-44,-46 Q-10,-54 30,-50" {...hi} />
        </>}
        {kind === "fist" && <>
          <path d="M-64,-46 Q-70,-74 -38,-76 L46,-76 Q76,-74 72,-42 L66,30 Q60,64 18,66 L-34,66 Q-68,62 -68,26 Z" fill={PAW} {...st} />
          <path d="M-44,-42 L50,-42 M-42,-8 L52,-8 M-38,24 L48,24" stroke="#0E0D12" strokeWidth={6} />
          <path d="M-66,-10 Q-94,-6 -88,26 Q-78,48 -52,36" fill={PAW} {...st} />
          <path d="M-46,-62 Q-10,-70 34,-64" {...hi} />
        </>}
        {kind === "open" && <>
          <path d="M-70,40 L-74,-60 Q-74,-88 -52,-88 Q-34,-88 -34,-64 L-32,-112 Q-30,-140 -8,-140 Q14,-140 14,-112 L16,-118
            Q18,-144 40,-142 Q62,-138 60,-112 L60,-82 Q64,-102 84,-98 Q104,-92 98,-66 L88,40 Q82,88 20,90 L-30,90 Q-68,86 -70,40 Z" fill={PAW} {...st} />
          <path d="M-34,-60 L-32,-24 M14,-104 L14,-34 M60,-80 L58,-30" stroke="#0E0D12" strokeWidth={6} fill="none" />
          <path d="M-60,-72 Q-50,-82 -42,-76 M-20,-124 Q-8,-132 4,-126 M26,-126 Q38,-134 50,-126" {...hi} />
          {/* Ballen hell wie Pfotenpolster */}
          <ellipse cx={10} cy={30} rx={36} ry={26} fill="#4B3A3E" />
        </>}
      </g>
    </g>
  );
};

// ------------------------------------------------------------------ ganze Figur
export const PandaCute: React.FC<{ f: Face; g: Gesture; gk?: number; ex?: Extras; t?: number }> = ({ f, g, gk = 1, ex = {}, t = 0 }) => {
  const k = Math.min(1, Math.max(0, gk));
  const up = (1 - k) * 260;
  const BODY = "M84,1110 L94,1000 C104,900 200,852 340,814 L660,814 C800,852 896,900 906,1000 L916,1110 Z";
  const blush = 0.28 + 0.5 * f.blush;
  return (
    <svg viewBox="0 0 1000 1100" width="100%" height="100%" style={{ overflow: "visible" }}>
      <defs>
        <radialGradient id="pcFur" cx="50%" cy="46%" r="62%">
          <stop offset="0%" stopColor={FUR0} /><stop offset="68%" stopColor="#FCEBD8" /><stop offset="100%" stopColor={FUR1} />
        </radialGradient>
        <radialGradient id="pcEarIn" cx="45%" cy="45%" r="60%">
          <stop offset="0%" stopColor="#4A4954" /><stop offset="100%" stopColor="#2A2930" />
        </radialGradient>
        <linearGradient id="pcSuit" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#24242B" /><stop offset="100%" stopColor={SUIT} />
        </linearGradient>
        <clipPath id="pcBody"><path d={BODY} /></clipPath>
        <clipPath id="pcHead"><path d={HEAD} /></clipPath>
      </defs>
      {/* Körper */}
      <path d={BODY} fill="url(#pcSuit)" stroke={INK} strokeWidth={11} strokeLinejoin="round" />
      <ellipse cx={500} cy={806} rx={180} ry={40} fill="#060608" opacity={0.55} clipPath="url(#pcBody)" />
      <path d="M170,890 C230,836 310,812 360,804" stroke={SUIT_HI} strokeWidth={14} fill="none" strokeLinecap="round" />
      <path d="M830,890 C770,836 690,812 640,804" stroke={SUIT_HI} strokeWidth={14} fill="none" strokeLinecap="round" />
      <path d="M396,750 L500,940 L604,750 Z" fill="#FFFFFF" stroke={INK} strokeWidth={9} strokeLinejoin="round" />
      <path d="M376,760 L472,910 L424,968 L306,812 Z" fill={SUIT_HI} stroke={INK} strokeWidth={9} strokeLinejoin="round" />
      <path d="M624,760 L528,910 L576,968 L694,812 Z" fill={SUIT_HI} stroke={INK} strokeWidth={9} strokeLinejoin="round" />
      <path d="M420,726 L470,800 L500,764 Z M580,726 L530,800 L500,764 Z" fill="#FFFFFF" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
      <path d="M480,770 L520,770 L513,808 L487,808 Z" fill="#1F1F25" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
      <path d="M487,808 L513,808 L538,1016 L500,1066 L462,1016 Z" fill="#1F1F25" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
      <path d="M494,822 L474,1004" stroke="#3B3B45" strokeWidth={6} />
      {/* Kopf (etwas größer als der Körper – Kindchenschema) */}
      <g transform="translate(500 760) scale(1.07) translate(-500 -760)">
      <Ear x={236} y={210} />
      <Ear x={764} y={210} flip />
      <path d={HEAD} fill="url(#pcFur)" stroke={INK} strokeWidth={11} strokeLinejoin="round" />
      <g clipPath="url(#pcHead)">
        {/* weiche Schattierung am Kinn + Fellstriche */}
        <ellipse cx={500} cy={760} rx={330} ry={90} fill={FUR1} opacity={0.75} />
        <g stroke={FUR_LINE} strokeWidth={6} fill="none" strokeLinecap="round" opacity={0.9}>
          <path d="M452,236 Q470,214 496,212" />
          <path d="M206,520 Q190,540 186,566" /><path d="M222,560 Q206,584 206,610" /><path d="M794,520 Q810,540 814,566" /><path d="M778,560 Q794,584 794,610" /><path d="M520,226 Q540,214 562,222" />
        </g>
      </g>
      {/* Schnauze heller */}
      <ellipse cx={500} cy={616} rx={132} ry={92} fill="#FFFDF8" opacity={0.95} />
      {/* Augenflecken: groß, außen nach unten gekippt */}
      <ellipse cx={372} cy={458} rx={112} ry={98} fill={PATCH} transform="rotate(-24 372 458)" />
      <ellipse cx={628} cy={458} rx={112} ry={98} fill={PATCH} transform="rotate(24 628 458)" />
      <path d="M300,384 Q330,360 368,356" stroke={PATCH_HI} strokeWidth={7} fill="none" strokeLinecap="round" />
      <path d="M700,384 Q670,360 632,356" stroke={PATCH_HI} strokeWidth={7} fill="none" strokeLinecap="round" />
      <Brows f={f} />
      <Eye x={384} f={f} side={-1} />
      <Eye x={616} f={f} side={1} />
      <Glasses />
      {/* Bäckchen */}
      <ellipse cx={292} cy={600} rx={50} ry={24} fill="#FF8E86" opacity={blush * 0.55} />
      <ellipse cx={708} cy={600} rx={50} ry={24} fill="#FF8E86" opacity={blush * 0.55} />
      {/* Nase: rundes Dreieck mit Glanz */}
      <path d="M462,560 Q500,540 538,560 Q540,586 500,604 Q460,586 462,560 Z" fill={INK} />
      <ellipse cx={488} cy={562} rx={14} ry={7} fill="#FFFFFF" opacity={0.75} />
      <path d="M500,604 L500,634" stroke={INK} strokeWidth={7} strokeLinecap="round" />
      <Mouth f={f} />
      </g>
      {/* Gesten */}
      <g transform={`translate(0,${up})`} opacity={k > 0 ? 1 : 0}>
        {g === "finger" && <Paw kind="index" x={838} y={650} rot={10} s={1.3} sleeve={[940, 1130]} />}
        {g === "pointUp" && <Paw kind="index" x={175} y={620} rot={-30} s={1.3} flip sleeve={[70, 1130]} />}
        {g === "point" && <Paw kind="index" x={255} y={870} rot={-18} s={1.7} flip sleeve={[90, 1180]} />}
        {g === "thumb" && <Paw kind="thumb" x={820} y={730} rot={6} s={1.15} sleeve={[930, 1120]} />}
        {g === "chin" && <Paw kind="fist" x={610} y={790} rot={-10} s={1.05} sleeve={[900, 1130]} />}
        {g === "fists" && <>
          <Paw kind="fist" x={210} y={770} rot={10} s={1.05} flip sleeve={[120, 1120]} />
          <Paw kind="fist" x={790} y={770} rot={-10} s={1.05} sleeve={[880, 1120]} />
        </>}
        {g === "cheeks" && <>
          <Paw kind="open" x={190} y={612} rot={-14} s={1.0} flip sleeve={[110, 1120]} />
          <Paw kind="open" x={810} y={612} rot={14} s={1.0} sleeve={[890, 1120]} />
        </>}
      </g>
      {/* Extras */}
      {(ex.sweat ?? 0) > 0 && <g opacity={ex.sweat} transform={`translate(0,${6 * Math.sin(t * 6)})`}>
        {[[800, 250, 1], [852, 322, 0.7]].map(([x, y, s], i) => (
          <path key={i} d={`M${x},${y - 34 * s} Q${x + 24 * s},${y} ${x},${y + 18 * s} Q${x - 24 * s},${y} ${x},${y - 34 * s} Z`}
            fill="#7CC8FF" stroke={INK} strokeWidth={6} />
        ))}
      </g>}
      {(ex.marks ?? 0) > 0 && <g opacity={ex.marks} stroke="#2BB24C" strokeWidth={16} strokeLinecap="round">
        <path d="M150,290 L94,246" /><path d="M136,372 L66,364" /><path d="M850,290 L906,246" /><path d="M864,372 L934,364" />
      </g>}
      {(ex.question ?? 0) > 0 && <text x={800} y={200} fontSize={150} fontWeight={900} fill="#F2B705" stroke={INK} strokeWidth={8}
        paintOrder="stroke" opacity={ex.question} transform={`rotate(12 800 200)`}>?</text>}
    </svg>
  );
};
