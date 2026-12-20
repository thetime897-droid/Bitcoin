// Panda_investiert als Vektor-Brustbild (Fuchs-Referenzstil): dicke dunkle Kontur, flache Farben mit leichter
// Zellschattierung. Alles parametrisch: Blick, Lider, Brauen, Mundform (Viseme), Hände, Extras (Schweiß, Zeichen).
import React from "react";

export const INK = "#141417";
const FUR = "#FFF4E2";
const FUR_SH = "#F0DCC0";
const PATCH = "#17181D";
const SUIT = "#1E2027";
const SUIT_HI = "#2F323C";
const SKIN = "#F7E6D0";   // Hände (wie beim Original-Panda hell)
const SKIN_SH = "#E4CBAE";
const LIP = "#5C1A22";
const TONGUE = "#EE6F6A";
const IRIS0 = "#7A3410";
const IRIS1 = "#D9782E";

// Mundform-Tabelle wie toonfin/pandarig.VIS: (Breite, Öffnung, Rundung, Zähne oben, Zähne unten, Lächeln)
export const VIS: Record<string, [number, number, number, number, number, number]> = {
  X: [0.9, 0, 0, 0, 0, 1], MBP: [0.7, 0, 0, 0, 0, 0.15], FV: [0.78, 0.16, 0.1, 1, 0, 0.35],
  C: [0.8, 0.22, 0.1, 0.8, 0.5, 0.45], E: [0.92, 0.36, 0, 0.9, 0.4, 0.55], I: [0.98, 0.26, 0, 1, 0.7, 0.7],
  A: [0.84, 0.7, 0.15, 0.7, 0, 0.4], O: [0.56, 0.58, 0.85, 0.3, 0, 0.1], U: [0.44, 0.38, 1, 0, 0, 0.05],
  WIDE: [1.02, 0.5, 0, 1, 0.5, 1.1],
};

export type Face = {
  eyes: "open" | "wide" | "happy" | "half" | "squint";  // happy = Lachaugen (unten angehoben, Augen bleiben sichtbar)
  gaze: [number, number];      // -1..1
  lid: number;                 // 0 offen … 1 zu (Blinzeln, max. ~0.55)
  brow: number;                // -1 böse/zusammen … 0 … 1 hoch
  browTilt: number;            // + innen hoch (besorgt), − innen runter (entschlossen)
  vis: string; open: number;   // Viseme + Öffnung 0..1
  smile: number;               // −1 traurig … 1 breites Lächeln (Grundform des geschlossenen Munds)
  shock: number;               // 0..1 großer offener Schock-Mund überlagert
  blush: number;
};

export type Gesture = "none" | "finger" | "point" | "pointUp" | "chin" | "cheeks" | "thumb" | "fists";

export type Extras = { sweat?: number; marks?: number; question?: number; sparkle?: number };

// ------------------------------------------------------------------ Hilfen
const fluffPath = (cx: number, cy: number, rx: number, ry: number, tufts: [number, number, number][], n = 140) => {
  // Ellipse mit spitzen Fellbüscheln: tufts = [Winkel°, Höhe px, Breite°]
  const pts: [number, number][] = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * 360;
    let r = 0;
    for (const [ta, h, wd] of tufts) {
      let d = Math.abs(((a - ta + 540) % 360) - 180);
      if (d < wd) r += h * Math.pow(1 - d / wd, 3.0);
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

const HEAD = fluffPath(500, 440, 298, 262, [
  [262, 44, 9], [276, 30, 7],                       // Haarbüschel oben
  [166, 18, 9], [182, 30, 10], [199, 20, 8],        // Wange links
  [14, 18, 9], [-2, 30, 10], [341, 20, 8],          // Wange rechts
  [90, -10, 40],
]);

// ------------------------------------------------------------------ Teile
const Ear: React.FC<{ x: number; y: number; flip?: boolean }> = ({ x, y, flip }) => (
  <g transform={`translate(${x},${y}) scale(${flip ? -1 : 1},1)`}>
    <ellipse cx={0} cy={0} rx={92} ry={86} fill={PATCH} stroke={INK} strokeWidth={10} />
    <ellipse cx={8} cy={8} rx={46} ry={42} fill="#3A3C45" />
    <path d="M-50,-40 Q-20,-70 20,-66" stroke="#4A4D57" strokeWidth={8} fill="none" strokeLinecap="round" />
  </g>
);

const Eye: React.FC<{ x: number; f: Face; side: -1 | 1 }> = ({ x, f, side }) => {
  const y = 436;
  const big = f.eyes === "wide";
  const R = big ? 62 : 56, IR = big ? 27 : 43, PR = big ? 12 : 19;
  const gx = f.gaze[0] * (big ? 18 : 13), gy = f.gaze[1] * (big ? 16 : 11);
  const id = `eye${side}`;
  // Lider: oben (Blinzeln / halb / squint), unten (Lachaugen)
  const top = Math.max(f.lid, f.eyes === "half" ? 0.36 : f.eyes === "squint" ? 0.3 : 0);
  const bot = f.eyes === "happy" ? 0.36 : f.eyes === "squint" ? 0.22 : 0;
  const lidY = y - R + 2 * R * top;
  const botY = y + R - 2 * R * bot;
  return (
    <g>
      <defs>
        <clipPath id={id}><circle cx={x} cy={y} r={R} /></clipPath>
        <radialGradient id={`${id}ir`} cx="50%" cy="35%" r="70%">
          <stop offset="0%" stopColor={IRIS1} /><stop offset="100%" stopColor={IRIS0} />
        </radialGradient>
      </defs>
      <circle cx={x} cy={y} r={R} fill="#FFFFFF" stroke={INK} strokeWidth={5} />
      <g clipPath={`url(#${id})`}>
        <circle cx={x + gx} cy={y + gy + 4} r={IR} fill={`url(#${id}ir)`} stroke={INK} strokeWidth={4} />
        <circle cx={x + gx} cy={y + gy + 4} r={PR} fill="#120A06" />
        <circle cx={x + gx - IR * 0.36} cy={y + gy - IR * 0.3} r={IR * 0.34} fill="#FFFFFF" />
        <circle cx={x + gx + IR * 0.42} cy={y + gy + IR * 0.36} r={IR * 0.12} fill="#FFFFFF" />
        {top > 0.01 && (
          <path d={`M${x - R - 4},${y - R - 4} L${x + R + 4},${y - R - 4} L${x + R + 4},${lidY} Q${x},${lidY + 16 * (1 - top)} ${x - R - 4},${lidY} Z`}
            fill={PATCH} />
        )}
        {bot > 0.01 && (
          <path d={`M${x - R - 4},${y + R + 4} L${x + R + 4},${y + R + 4} L${x + R + 4},${botY + 10} Q${x},${botY - 22} ${x - R - 4},${botY + 10} Z`}
            fill={PATCH} />
        )}
      </g>
      {top > 0.01 && <path d={`M${x - R * 0.95},${lidY + 2} Q${x},${lidY + 18 * (1 - top)} ${x + R * 0.95},${lidY + 2}`}
        stroke="#8C8F99" strokeWidth={4} fill="none" strokeLinecap="round" />}
      {bot > 0.01 && <path d={`M${x - R * 0.9},${botY + 8} Q${x},${botY - 20} ${x + R * 0.9},${botY + 8}`}
        stroke="#8C8F99" strokeWidth={4} fill="none" strokeLinecap="round" />}
    </g>
  );
};

const Glasses: React.FC = () => (
  <g>
    {[385, 615].map((x) => (
      <g key={x}>
        <circle cx={x} cy={436} r={94} fill="rgba(200,220,255,0.06)" stroke={INK} strokeWidth={20} />
        <circle cx={x} cy={436} r={83} fill="none" stroke="#3B3E48" strokeWidth={3} />
        <path d={`M${x - 62},${386} A84,84 0 0 1 ${x - 20},${356}`} stroke="rgba(255,255,255,0.55)" strokeWidth={7} fill="none" strokeLinecap="round" />
      </g>
    ))}
    <path d="M478,424 Q500,406 522,424" stroke={INK} strokeWidth={16} fill="none" strokeLinecap="round" />
    <path d="M292,420 L214,404" stroke={INK} strokeWidth={14} strokeLinecap="round" />
    <path d="M708,420 L786,404" stroke={INK} strokeWidth={14} strokeLinecap="round" />
  </g>
);

const Brows: React.FC<{ f: Face }> = ({ f }) => {
  const lift = f.brow * 26;
  return (
    <g>
      {[-1, 1].map((s) => {
        const cx = 500 + s * 118, cy = 318 - lift;
        const tin = f.browTilt * 16 * -1;          // innen
        const x0 = cx - s * 62, x1 = cx + s * 58;  // innen → außen
        const yIn = cy + tin + (f.brow < 0 ? -f.brow * 14 : 0), yOut = cy - (f.brow < 0 ? -f.brow * 6 : 0);
        return (
          <path key={s} d={`M${x0},${yIn} Q${cx},${Math.min(yIn, yOut) - 18} ${x1},${yOut}`}
            stroke={PATCH} strokeWidth={20} fill="none" strokeLinecap="round" />
        );
      })}
    </g>
  );
};

const Mouth: React.FC<{ f: Face }> = ({ f }) => {
  const cx = 500, cy = 632;
  const v = VIS[f.vis] ?? VIS.X;
  const [vw, vo, vr, tt, tb] = v;
  const sm = f.smile;
  let W = 150 * vw * (1 + 0.12 * Math.max(0, sm));
  let H = 110 * vo * f.open;
  if (f.shock > 0) { W = W * (1 - f.shock) + 150 * f.shock; H = H * (1 - f.shock) + 120 * f.shock; }
  if (H < 6) {
    // geschlossen: Lächel-/Neutral-/Traurig-Linie + Mundwinkel
    const c = 26 * sm;
    return (
      <g fill="none" stroke={INK} strokeLinecap="round">
        <path d={`M${cx - W / 2},${cy - c * 0.35} Q${cx - W / 4},${cy + c * 0.9} ${cx},${cy - 4} Q${cx + W / 4},${cy + c * 0.9} ${cx + W / 2},${cy - c * 0.35}`} strokeWidth={9} />
        {sm > 0.3 && <>
          <path d={`M${cx - W / 2 - 10},${cy - c * 0.3 - 8} Q${cx - W / 2 - 2},${cy - c * 0.3} ${cx - W / 2 - 8},${cy - c * 0.3 + 10}`} strokeWidth={6} />
          <path d={`M${cx + W / 2 + 10},${cy - c * 0.3 - 8} Q${cx + W / 2 + 2},${cy - c * 0.3} ${cx + W / 2 + 8},${cy - c * 0.3 + 10}`} strokeWidth={6} />
        </>}
      </g>
    );
  }
  // offen: Oberlippe (leicht lächelnd), Unterkante rund; Rundung zieht die Ecken zusammen
  const cornerY = cy - 6 - 14 * Math.max(0, sm);
  const topY = cy - H * 0.22 - 4;
  const botY = cy + H * 0.78;
  const k = 0.35 + 0.5 * vr;     // Rundung
  const d = `M${cx - W / 2},${cornerY}
    C${cx - W * 0.3},${topY - 2} ${cx + W * 0.3},${topY - 2} ${cx + W / 2},${cornerY}
    C${cx + W / 2 - W * 0.02},${cornerY + H * k} ${cx + W * 0.32},${botY} ${cx},${botY}
    C${cx - W * 0.32},${botY} ${cx - W / 2 + W * 0.02},${cornerY + H * k} ${cx - W / 2},${cornerY} Z`;
  const id = "mclip";
  return (
    <g>
      <defs><clipPath id={id}><path d={d} /></clipPath></defs>
      <path d={d} fill={LIP} />
      <g clipPath={`url(#${id})`}>
        <ellipse cx={cx} cy={botY - H * 0.12} rx={W * 0.34} ry={Math.max(8, H * 0.34)} fill={TONGUE} />
        {tt > 0.05 && <rect x={cx - W * 0.42} y={topY - 20} width={W * 0.84} height={20 + 12 * tt} rx={6} fill="#FFFFFF" />}
        {tb > 0.05 && H > 26 && <rect x={cx - W * 0.3} y={botY - 9 * tb} width={W * 0.6} height={14} rx={5} fill="#FFFFFF" />}
      </g>
      <path d={d} fill="none" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
    </g>
  );
};

// Hand (hell, Kontur) – Typen: index (Zeigefinger), open (offene Pfote), fist (Faust), thumb (Daumen hoch)
export const Hand: React.FC<{ kind: "index" | "open" | "fist" | "thumb"; x: number; y: number; rot?: number; s?: number; flip?: boolean;
  sleeve?: [number, number] }> = ({ kind, x, y, rot = 0, s = 1, flip, sleeve }) => {
  const st = { stroke: INK, strokeWidth: 9, strokeLinejoin: "round" as const, strokeLinecap: "round" as const };
  return (
    <g>
      {sleeve && (() => {
        // Ärmel vom Bildrand zur Hand (schwarzer Anzug + weiße Manschette)
        const [sx, sy] = sleeve;
        const ang = Math.atan2(y - sy, x - sx), nx = -Math.sin(ang), ny = Math.cos(ang), w = 74 * s;
        const ex = x - Math.cos(ang) * 58 * s, ey = y - Math.sin(ang) * 58 * s;
        return (
          <g>
            <path d={`M${sx + nx * w * 1.15},${sy + ny * w * 1.15} L${ex + nx * w},${ey + ny * w} L${ex - nx * w},${ey - ny * w} L${sx - nx * w * 1.15},${sy - ny * w * 1.15} Z`}
              fill={SUIT} {...st} />
            <path d={`M${ex + nx * w * 0.86},${ey + ny * w * 0.86} L${ex + Math.cos(ang) * 22 * s + nx * w * 0.8},${ey + Math.sin(ang) * 22 * s + ny * w * 0.8}
              L${ex + Math.cos(ang) * 22 * s - nx * w * 0.8},${ey + Math.sin(ang) * 22 * s - ny * w * 0.8} L${ex - nx * w * 0.86},${ey - ny * w * 0.86} Z`} fill="#FFFFFF" {...st} strokeWidth={7} />
          </g>
        );
      })()}
      <g transform={`translate(${x},${y}) rotate(${rot}) scale(${(flip ? -1 : 1) * s},${s})`}>
        {kind === "index" && <>
          <path d="M-14,-40 L-14,-150 Q-14,-176 8,-176 Q30,-176 30,-150 L30,-40 Z" fill={SKIN} {...st} />
          <path d="M-58,-46 Q-62,-70 -36,-74 L44,-74 Q70,-72 66,-44 L62,30 Q58,62 20,64 L-30,64 Q-62,60 -64,28 Z" fill={SKIN} {...st} />
          <path d="M-40,-46 L44,-46 M-38,-14 L46,-14 M-34,18 L44,18" stroke={SKIN_SH} strokeWidth={6} />
          <path d="M-62,10 Q-30,-14 10,-6 Q30,4 14,22 Q-14,34 -60,40" fill={SKIN} {...st} />
          <path d="M-2,-160 Q10,-168 20,-160" stroke="#FFFFFF" strokeWidth={5} fill="none" opacity={0.7} />
        </>}
        {kind === "thumb" && <>
          <path d="M-58,-30 Q-62,-54 -36,-58 L44,-58 Q70,-56 66,-28 L62,36 Q58,66 20,68 L-30,68 Q-62,64 -64,34 Z" fill={SKIN} {...st} />
          <path d="M-40,-30 L44,-30 M-38,2 L46,2 M-34,32 L44,32" stroke={SKIN_SH} strokeWidth={6} />
          <path d="M-46,-50 L-40,-140 Q-38,-168 -14,-166 Q8,-162 6,-136 L2,-56" fill={SKIN} {...st} />
        </>}
        {kind === "fist" && <>
          <path d="M-62,-44 Q-66,-70 -38,-72 L46,-72 Q72,-70 68,-42 L64,28 Q60,60 20,62 L-32,62 Q-64,58 -66,26 Z" fill={SKIN} {...st} />
          <path d="M-44,-44 L48,-44 M-42,-12 L50,-12 M-38,20 L46,20" stroke={SKIN_SH} strokeWidth={6} />
          <path d="M-64,-10 Q-90,-6 -84,24 Q-74,44 -50,34" fill={SKIN} {...st} />
        </>}
        {kind === "open" && <>
          <path d="M-70,40 L-74,-60 Q-74,-86 -52,-86 Q-34,-86 -34,-64 L-32,-110 Q-30,-136 -8,-136 Q14,-136 14,-110 L16,-116
            Q18,-140 40,-138 Q60,-134 58,-110 L58,-80 Q62,-100 82,-96 Q100,-90 96,-66 L86,40 Q80,86 20,88 L-30,88 Q-68,84 -70,40 Z" fill={SKIN} {...st} />
          <path d="M-34,-60 L-32,-30 M14,-100 L14,-40 M58,-80 L56,-34" stroke={SKIN_SH} strokeWidth={6} fill="none" />
        </>}
      </g>
    </g>
  );
};

// ------------------------------------------------------------------ ganze Figur
export const PandaBust: React.FC<{ f: Face; g: Gesture; gk?: number; ex?: Extras; t?: number }> = ({ f, g, gk = 1, ex = {}, t = 0 }) => {
  const k = Math.min(1, Math.max(0, gk));        // Einblendung der Geste (0 → 1, Hand fährt hoch)
  const up = (1 - k) * 260;
  return (
    <svg viewBox="0 0 1000 1100" width="100%" height="100%" style={{ overflow: "visible" }}>
      {/* Körper */}
      <defs><clipPath id="pbBody"><path d="M30,1110 L48,980 C60,880 150,840 320,790 L680,790 C850,840 940,880 952,980 L970,1110 Z" /></clipPath></defs>
      <path d="M30,1110 L48,980 C60,880 150,840 320,790 L680,790 C850,840 940,880 952,980 L970,1110 Z" fill={SUIT} stroke={INK} strokeWidth={11} strokeLinejoin="round" />
      <ellipse cx={500} cy={790} rx={170} ry={40} fill="#0B0B0E" opacity={0.5} clipPath="url(#pbBody)" />
      <path d="M160,880 C220,820 300,795 350,786" stroke={SUIT_HI} strokeWidth={14} fill="none" strokeLinecap="round" />
      <path d="M840,880 C780,820 700,795 650,786" stroke={SUIT_HI} strokeWidth={14} fill="none" strokeLinecap="round" />
      <path d="M392,736 L500,930 L608,736 Z" fill="#FFFFFF" stroke={INK} strokeWidth={9} strokeLinejoin="round" />
      {/* Revers */}
      <path d="M372,748 L470,900 L420,960 L300,800 Z" fill={SUIT_HI} stroke={INK} strokeWidth={9} strokeLinejoin="round" />
      <path d="M628,748 L530,900 L580,960 L700,800 Z" fill={SUIT_HI} stroke={INK} strokeWidth={9} strokeLinejoin="round" />
      {/* Kragen + Krawatte */}
      <path d="M418,712 L470,790 L500,752 Z M582,712 L530,790 L500,752 Z" fill="#FFFFFF" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
      <path d="M478,758 L522,758 L514,800 L486,800 Z" fill="#26272E" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
      <path d="M486,800 L514,800 L540,1010 L500,1060 L460,1010 Z" fill="#26272E" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
      <path d="M492,812 L470,1000" stroke="#3A3C45" strokeWidth={6} />
      {/* Kopf */}
      <Ear x={256} y={218} />
      <Ear x={744} y={218} flip />
      <path d={HEAD} fill={FUR} stroke={INK} strokeWidth={11} strokeLinejoin="round" />
      <path d="M250,560 Q300,660 420,690 M750,560 Q700,660 580,690" stroke={FUR_SH} strokeWidth={22} fill="none" strokeLinecap="round" opacity={0.8} />
      <ellipse cx={500} cy={616} rx={124} ry={80} fill="#FFFBF4" />
      {/* Augenflecken */}
      <path d="M300,380 C330,330 430,336 468,388 C500,436 470,520 410,548 C350,574 284,540 276,476 C270,436 282,404 300,380 Z" fill={PATCH} />
      <path d="M700,380 C670,330 570,336 532,388 C500,436 530,520 590,548 C650,574 716,540 724,476 C730,436 718,404 700,380 Z" fill={PATCH} />
      <Brows f={f} />
      <Eye x={385} f={f} side={-1} />
      <Eye x={615} f={f} side={1} />
      <Glasses />
      {f.blush > 0 && <>
        <ellipse cx={300} cy={590} rx={42} ry={20} fill="#FF8C8C" opacity={0.35 * f.blush} />
        <ellipse cx={700} cy={590} rx={42} ry={20} fill="#FF8C8C" opacity={0.35 * f.blush} />
      </>}
      {/* Nase */}
      <path d="M456,552 Q500,532 544,552 Q542,584 500,598 Q458,584 456,552 Z" fill={INK} />
      <ellipse cx={486} cy={556} rx={14} ry={6} fill="#6A6C76" />
      <path d="M500,598 L500,628" stroke={INK} strokeWidth={8} strokeLinecap="round" />
      <Mouth f={f} />
      {/* Gesten */}
      <g transform={`translate(0,${up})`} opacity={k > 0 ? 1 : 0}>
        {g === "finger" && <Hand kind="index" x={838} y={640} rot={10} s={1.3} sleeve={[940, 1130]} />}
        {g === "pointUp" && <Hand kind="index" x={175} y={610} rot={-30} s={1.3} flip sleeve={[70, 1130]} />}
        {g === "point" && <Hand kind="index" x={255} y={860} rot={-18} s={1.7} flip sleeve={[90, 1180]} />}
        {g === "thumb" && <Hand kind="thumb" x={820} y={720} rot={6} s={1.15} sleeve={[930, 1120]} />}
        {g === "chin" && <Hand kind="fist" x={610} y={770} rot={-10} s={1.05} sleeve={[900, 1130]} />}
        {g === "fists" && <>
          <Hand kind="fist" x={210} y={760} rot={10} s={1.05} flip sleeve={[120, 1120]} />
          <Hand kind="fist" x={790} y={760} rot={-10} s={1.05} sleeve={[880, 1120]} />
        </>}
        {g === "cheeks" && <>
          <Hand kind="open" x={196} y={600} rot={-14} s={1.0} flip sleeve={[110, 1120]} />
          <Hand kind="open" x={804} y={600} rot={14} s={1.0} sleeve={[890, 1120]} />
        </>}
      </g>
      {/* Extras */}
      {(ex.sweat ?? 0) > 0 && <g opacity={ex.sweat} transform={`translate(0,${6 * Math.sin(t * 6)})`}>
        {[[790, 250, 1], [840, 320, 0.7]].map(([x, y, s], i) => (
          <path key={i} d={`M${x},${y - 34 * s} Q${x + 24 * s},${y} ${x},${y + 18 * s} Q${x - 24 * s},${y} ${x},${y - 34 * s} Z`}
            fill="#7CC8FF" stroke={INK} strokeWidth={6} />
        ))}
      </g>}
      {(ex.marks ?? 0) > 0 && <g opacity={ex.marks} stroke={INK} strokeWidth={12} strokeLinecap="round">
        <path d="M188,300 L128,262" /><path d="M176,372 L104,366" /><path d="M812,300 L872,262" /><path d="M824,372 L896,366" />
      </g>}
      {(ex.question ?? 0) > 0 && <text x={800} y={200} fontSize={150} fontWeight={900} fill="#F2B705" stroke={INK} strokeWidth={8}
        paintOrder="stroke" opacity={ex.question} transform={`rotate(12 800 200)`}>?</text>}
    </svg>
  );
};
