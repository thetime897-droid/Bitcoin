// Grafiken im Fuchs-Referenzstil: freistehende, glänzende 3D-artige Objekte auf hellem Grund, dunkle Label-Pillen,
// federnde Auftritte. Jede Grafik bekommt lt = Sekunden seit ihrem Auftritt.
import React from "react";
import { Img, staticFile } from "remotion";
import { PandaBust, Face } from "./PandaBust";
import { PandaCute } from "./PandaCute";

export const ANTON = "FoxAnton";
export const INTER = "FoxInter";
const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const ease = (u: number) => { const x = clamp(u); return x * x * (3 - 2 * x); };
const outBack = (u: number, k = 1.7) => { const x = clamp(u) - 1; return 1 + (k + 1) * x * x * x + k * x * x; };
// gedämpfte Feder 0→1 (ohne fps-Abhängigkeit)
export const spr = (t: number, f = 7, d = 0.42) => (t <= 0 ? 0 : 1 - Math.exp(-t * f * d * 2) * Math.cos(t * f * Math.sqrt(1 - d * d) * 2));

export const Emoji: React.FC<{ n: string; size: number; style?: React.CSSProperties }> = ({ n, size, style }) => (
  <Img src={staticFile(`fox/emoji/${n}.webp`)} style={{ width: size, height: size, display: "block",
    filter: "drop-shadow(0 14px 18px rgba(40,30,20,0.25))", ...style }} />
);

export const Pill: React.FC<{ text: string; color?: string; size?: number; k?: number }> = ({ text, color = "#1D2A4A", size = 40, k = 1 }) => (
  <div style={{ display: "inline-block", transform: `scale(${0.6 + 0.4 * outBack(k)})`, opacity: clamp(k * 3),
    background: `linear-gradient(180deg, ${color} 0%, ${color}EE 100%)`, color: "#fff", fontFamily: ANTON, fontSize: size,
    letterSpacing: 1.5, padding: `${size * 0.16}px ${size * 0.6}px ${size * 0.12}px`, borderRadius: 999,
    border: "4px solid #FFFFFF", boxShadow: "0 8px 18px rgba(20,25,40,0.28)", whiteSpace: "nowrap" }}>{text}</div>
);

const Pop: React.FC<{ lt: number; delay?: number; children: React.ReactNode; style?: React.CSSProperties; rot?: number }> = ({ lt, delay = 0, children, style, rot = -8 }) => {
  const k = spr(lt - delay, 7, 0.45);
  if (lt < delay) return null;
  return <div style={{ transform: `scale(${0.3 + 0.7 * k}) rotate(${rot * (1 - k)}deg)`, opacity: clamp((lt - delay) * 8), ...style }}>{children}</div>;
};

// Schalter für Blender-Renders (setzt FoxShort pro Bild aus data.style)
export const OPT = { coin3d: false, card3d: false, cute: false, raster: false };
const seq = (dir: string, n: number, deg: number) => {
  const i = Math.round((((deg % 360) + 360) % 360) / (360 / n)) % n;
  return staticFile(`fox/3d/${dir}/${dir}_${String(i).padStart(3, "0")}.webp`);
};

// Münze: Blender-Euro-Münze (dreht sich um die Hochachse) oder 3D-Emoji
export const Coin: React.FC<{ x: number; y: number; s?: number; r?: number }> = ({ x, y, s = 1, r = 0 }) => (
  OPT.coin3d
    ? <Img src={seq("coin", 36, r * 1.4)} style={{ position: "absolute", left: x - 64 * s, top: y - 64 * s, width: 128 * s, height: 128 * s,
        filter: "drop-shadow(0 10px 12px rgba(60,40,0,0.28))" }} />
    : <div style={{ position: "absolute", left: x - 45 * s, top: y - 45 * s, transform: `rotate(${r}deg)` }}><Emoji n="coin" size={90 * s} /></div>
);

// ---------------------------------------------------------------- Blender-Karte (echte 3D-Drehung, Licht wandert mit)
export const Card3D: React.FC<{ lt: number; w?: number; coins?: boolean; label?: string }> = ({ lt, w = 760, coins, label }) => {
  const k = spr(lt, 5.0, 0.55);
  // Auftritt: 1¼ Drehungen auslaufend, danach sanftes Pendeln
  const spin = (1 - clamp(k)) * -450 + (-16 + 6 * Math.sin(lt * 1.25)) * clamp(lt * 1.6);
  const h = w * (620 / 820);
  return (
    <div style={{ position: "relative", width: w, height: h + 40 }}>
      {label && <div style={{ position: "absolute", left: 0, right: 0, top: 0, textAlign: "center", zIndex: 3 }}><Pill text={label} k={clamp((lt - 0.25) * 3)} /></div>}
      {/* Bodenschatten wird kleiner, wenn die Karte seitlich steht */}
      <div style={{ position: "absolute", left: w * 0.22, right: w * 0.22, top: h * 0.86, height: 40, borderRadius: "50%",
        background: "radial-gradient(ellipse at center, rgba(30,25,20,0.35), rgba(30,25,20,0) 70%)",
        transform: `scaleX(${0.35 + 0.65 * Math.abs(Math.cos((spin * Math.PI) / 180))})`, opacity: clamp(lt * 4) }} />
      <Img src={seq("card", 72, spin)} style={{ position: "absolute", left: 0, top: 30, width: w, height: h,
        transform: `scale(${0.55 + 0.45 * k}) translateY(${(1 - k) * 60}px)`, opacity: clamp(lt * 6) }} />
      {coins && [0, 1, 2, 3, 4].map((i) => {
        const u = clamp((lt - 0.75 - i * 0.12) / 0.75);
        if (u <= 0) return null;
        const x0 = w * 0.5, y0 = 30 + h * 0.5, x1 = w * (0.06 + i * 0.22), y1 = 10 - 50 * Math.sin(i * 1.7);
        const x = x0 + (x1 - x0) * ease(u), y = y0 + (y1 - y0) * ease(u) - Math.sin(Math.PI * u) * 130;
        return <Coin key={i} x={x} y={y + 6 * Math.sin(lt * 3 + i)} s={0.85 + 0.2 * Math.sin(i)} r={lt * 260 + i * 70} />;
      })}
    </div>
  );
};

// ---------------------------------------------------------------- Metallkarte
export const MetalCard: React.FC<{ lt: number; w?: number; coins?: boolean; label?: string; tilt?: number }> = ({ lt, w = 600, coins, label, tilt = 1 }) => {
  const h = w * 0.63;
  const k = spr(lt, 5.5, 0.5);
  const ry = (1 - k) * -120 + tilt * 8 * Math.sin(lt * 1.3);
  const rx = tilt * 4 * Math.sin(lt * 1.1 + 1);
  const sheen = ((lt * 0.55) % 1.6) - 0.3;
  return (
    <div style={{ position: "relative", width: w, height: h + 120, perspective: 1400 }}>
      {label && <div style={{ position: "absolute", left: 0, right: 0, top: -6, textAlign: "center", zIndex: 3 }}><Pill text={label} k={clamp((lt - 0.25) * 3)} /></div>}
      <div style={{ position: "absolute", left: 0, top: 60, width: w, height: h, borderRadius: w * 0.055, transformStyle: "preserve-3d",
        transform: `rotateY(${ry}deg) rotateX(${rx}deg) scale(${0.5 + 0.5 * k})`, opacity: clamp(lt * 6),
        background: "linear-gradient(135deg, #3A3D45 0%, #16171B 45%, #2A2C33 70%, #0E0F12 100%)",
        boxShadow: "0 30px 50px rgba(20,20,30,0.35), inset 0 0 0 3px rgba(255,255,255,0.12)", overflow: "hidden" }}>
        <div style={{ position: "absolute", inset: 0, background: "repeating-linear-gradient(90deg, rgba(255,255,255,0.025) 0px, rgba(255,255,255,0.025) 2px, transparent 2px, transparent 5px)" }} />
        <div style={{ position: "absolute", inset: 0, background: `linear-gradient(105deg, transparent ${sheen * 100 - 12}%, rgba(255,255,255,0.28) ${sheen * 100}%, transparent ${sheen * 100 + 12}%)` }} />
        <div style={{ position: "absolute", left: w * 0.08, top: h * 0.1, fontFamily: INTER, fontSize: w * 0.05, color: "#E9E9EE", letterSpacing: 2 }}>TRADE REPUBLIC</div>
        <div style={{ position: "absolute", left: w * 0.08, top: h * 0.36, width: w * 0.14, height: w * 0.105, borderRadius: 10,
          background: "linear-gradient(135deg,#F6DE8D,#C9A043 55%,#F2D27A)", boxShadow: "inset 0 0 0 2px rgba(120,90,20,0.5)" }}>
          <div style={{ position: "absolute", inset: "30% 0 auto 0", height: 2, background: "rgba(120,90,20,0.55)" }} />
          <div style={{ position: "absolute", inset: "auto 0 30% 0", height: 2, background: "rgba(120,90,20,0.55)" }} />
          <div style={{ position: "absolute", left: "45%", top: 0, bottom: 0, width: 2, background: "rgba(120,90,20,0.55)" }} />
        </div>
        <svg style={{ position: "absolute", left: w * 0.26, top: h * 0.37 }} width={w * 0.08} height={w * 0.1} viewBox="0 0 40 50">
          {[10, 18, 26].map((r, i) => <path key={i} d={`M${6 + i * 7},8 Q${16 + i * 9},25 ${6 + i * 7},42`} stroke="#CFCFD6" strokeWidth={3.5} fill="none" strokeLinecap="round" />)}
        </svg>
        <div style={{ position: "absolute", left: w * 0.08, bottom: h * 0.12, fontFamily: INTER, fontSize: w * 0.045, color: "#CFCFD6", letterSpacing: 6 }}>•••• 2026</div>
        <div style={{ position: "absolute", right: w * 0.08, bottom: h * 0.1, fontFamily: ANTON, fontSize: w * 0.085, color: "#F2F2F5", fontStyle: "italic" }}>DEBIT</div>
      </div>
      {coins && [0, 1, 2, 3, 4].map((i) => {
        const u = clamp((lt - 0.55 - i * 0.12) / 0.7);
        if (u <= 0) return null;
        const x0 = w * 0.5, y0 = 60 + h * 0.5, x1 = w * (0.05 + i * 0.22), y1 = 30 - 40 * Math.sin(i * 1.7);
        const x = x0 + (x1 - x0) * ease(u), y = y0 + (y1 - y0) * ease(u) - Math.sin(Math.PI * u) * 120;
        return <Coin key={i} x={x} y={y} s={0.8 + 0.2 * Math.sin(i)} r={u * 360} />;
      })}
    </div>
  );
};

// ---------------------------------------------------------------- große Zahl
export const BigNumber: React.FC<{ lt: number; value: number; prefix?: string; suffix?: string; label?: string; color?: string; emoji?: string }> = ({ lt, value, prefix = "", suffix = "", label, color = "#10B26C", emoji }) => {
  const u = ease(clamp((lt - 0.1) / 0.9));
  const v = Math.round(value * u);
  const k = spr(lt, 6, 0.4);
  return (
    <div style={{ position: "relative", textAlign: "center", width: 760 }}>
      {label && <div style={{ marginBottom: 6 }}><Pill text={label} k={clamp((lt - 0.2) * 3)} color="#14532D" /></div>}
      <div style={{ display: "inline-block", transform: `scale(${0.4 + 0.6 * k})`, fontFamily: ANTON, fontSize: 250, lineHeight: 1.05,
        color, WebkitTextStroke: "10px #FFFFFF", paintOrder: "stroke fill", fontStyle: "italic",
        textShadow: "0 16px 30px rgba(16,120,70,0.35)" }}>{prefix}{v.toLocaleString("de-DE")}{suffix}</div>
      {emoji && <div style={{ position: "absolute", right: -10, top: 70, transform: `translateY(${-10 * Math.sin(lt * 3)}px) rotate(${10 * Math.sin(lt * 2)}deg)` }}>
        <Pop lt={lt} delay={0.5}><Emoji n={emoji} size={170} /></Pop></div>}
    </div>
  );
};

// ---------------------------------------------------------------- großes 3D-Icon mit Ring
export const BigEmoji: React.FC<{ lt: number; n: string; label?: string; ring?: string; size?: number; labelColor?: string }> = ({ lt, n, label, ring, size = 330, labelColor }) => {
  const k = spr(lt, 6, 0.38);
  const pulse = (lt % 1.2) / 1.2;
  return (
    <div style={{ position: "relative", width: 700, height: size + 120, display: "flex", flexDirection: "column", alignItems: "center" }}>
      {label && <Pill text={label} k={clamp((lt - 0.15) * 3)} color={labelColor} />}
      <div style={{ position: "relative", marginTop: 14 }}>
        {ring && <div style={{ position: "absolute", left: "50%", top: "50%", width: size * (1.05 + 0.35 * pulse), height: size * (1.05 + 0.35 * pulse),
          transform: "translate(-50%,-50%)", borderRadius: "50%", border: `8px solid ${ring}`, opacity: 0.6 * (1 - pulse) * clamp(lt * 3) }} />}
        <div style={{ transform: `scale(${0.3 + 0.7 * k}) rotate(${(1 - k) * -18 + 3 * Math.sin(lt * 2.2)}deg) translateY(${-8 * Math.sin(lt * 2.6)}px)` }}>
          <Emoji n={n} size={size} />
        </div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- Einkauf → 1 % fliegt ins Handy (Sparplan)
export const Payment: React.FC<{ lt: number }> = ({ lt }) => {
  const kR = spr(lt, 6, 0.45), kP = spr(lt - 0.35, 6, 0.45);
  const fly = clamp((lt - 1.0) / 0.9);
  const draw = clamp((lt - 1.6) / 1.4);
  const pts = [0, 0.15, 0.1, 0.32, 0.28, 0.5, 0.46, 0.7, 0.66, 0.9];
  const path = pts.map((p, i) => `${i ? "L" : "M"}${20 + i * 25},${170 - p * 140}`).join(" ");
  return (
    <div style={{ position: "relative", width: 820, height: 560 }}>
      {/* Beleg */}
      <div style={{ position: "absolute", left: 30, top: 90, width: 320, height: 380, transform: `scale(${0.4 + 0.6 * kR}) rotate(${-6 + 6 * (1 - kR)}deg)`,
        background: "#FFFFFF", borderRadius: 22, boxShadow: "0 22px 40px rgba(30,30,40,0.22)", padding: 26, boxSizing: "border-box", opacity: clamp(lt * 6) }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}><Emoji n="bags" size={70} style={{ filter: "none" }} />
          <div style={{ fontFamily: INTER, fontSize: 30, color: "#222" }}>Einkauf</div></div>
        {[0, 1, 2].map((i) => <div key={i} style={{ height: 12, margin: "18px 0", width: `${80 - i * 18}%`, background: "#ECEDF1", borderRadius: 6 }} />)}
        <div style={{ borderTop: "3px dashed #D5D7DE", paddingTop: 16, display: "flex", justifyContent: "space-between", fontFamily: INTER, fontSize: 34, color: "#111" }}>
          <span>Summe</span><span>100 €</span></div>
        <div style={{ position: "absolute", left: 26, bottom: 22, fontFamily: ANTON, fontSize: 44, color: "#10B26C", opacity: clamp((lt - 0.7) * 4) }}>1 % = 1 €</div>
      </div>
      {/* Handy */}
      <div style={{ position: "absolute", right: 30, top: 20, width: 290, height: 520, transform: `scale(${0.4 + 0.6 * kP})`, opacity: clamp((lt - 0.35) * 6),
        background: "linear-gradient(160deg,#2B2E36,#0F1013)", borderRadius: 52, padding: 14, boxSizing: "border-box", boxShadow: "0 26px 46px rgba(20,20,30,0.3)" }}>
        <div style={{ position: "relative", width: "100%", height: "100%", background: "#FFFFFF", borderRadius: 40, overflow: "hidden" }}>
          <div style={{ position: "absolute", left: "50%", top: 12, width: 80, height: 22, marginLeft: -40, background: "#0F1013", borderRadius: 12 }} />
          <div style={{ position: "absolute", left: 22, top: 56, fontFamily: INTER, fontSize: 22, color: "#8A8F99", letterSpacing: 2 }}>DEIN SPARPLAN</div>
          <svg style={{ position: "absolute", left: 6, top: 110 }} width={250} height={190} viewBox="0 0 250 190">
            <path d={path} fill="none" stroke="#16C784" strokeWidth={7} strokeLinecap="round" strokeLinejoin="round"
              strokeDasharray={600} strokeDashoffset={600 * (1 - draw)} />
          </svg>
          <div style={{ position: "absolute", left: 18, right: 18, bottom: 26, padding: "14px 0", textAlign: "center", borderRadius: 18,
            background: "#E9FBF2", border: "3px solid #16C784", fontFamily: ANTON, fontSize: 34, color: "#0E8F58",
            transform: `scale(${0.6 + 0.4 * spr(lt - 1.9, 7, 0.4)})`, opacity: clamp((lt - 1.9) * 5) }}>+1 € INVESTIERT</div>
        </div>
      </div>
      {fly > 0 && fly < 1 && <Coin x={200 + 440 * ease(fly)} y={300 - 260 * Math.sin(Math.PI * fly) + 40 * fly} s={1.1} r={fly * 720} />}
      {fly >= 1 && lt < 2.3 && <div style={{ position: "absolute", left: 600, top: 300, width: 120, height: 120, marginLeft: -60, marginTop: -60,
        borderRadius: "50%", border: "8px solid #16C784", transform: `scale(${1 + (lt - 1.9) * 3})`, opacity: clamp(1 - (lt - 1.9) * 2.5) }} />}
    </div>
  );
};

// ---------------------------------------------------------------- Deckel: Balken füllt sich bis 15 € + Schloss
export const CapBar: React.FC<{ lt: number }> = ({ lt }) => {
  const k = spr(lt, 6, 0.45);
  const fill = ease(clamp((lt - 0.25) / 1.0));
  const lock = spr(lt - 1.2, 7, 0.35);
  return (
    <div style={{ position: "relative", width: 720, transform: `scale(${0.5 + 0.5 * k})`, opacity: clamp(lt * 6) }}>
      <div style={{ textAlign: "center", marginBottom: 18 }}><Pill text="SAVEBACK PRO MONAT" k={clamp((lt - 0.1) * 3)} /></div>
      <div style={{ background: "#FFFFFF", borderRadius: 34, padding: "34px 40px 40px", boxShadow: "0 24px 44px rgba(30,30,40,0.18)" }}>
        <div style={{ display: "flex", alignItems: "baseline", justifyContent: "space-between", fontFamily: ANTON }}>
          <span style={{ fontSize: 120, color: "#111", fontStyle: "italic" }}>{(15 * fill).toFixed(0)} €</span>
          <span style={{ fontSize: 44, color: "#8A8F99" }}>MAX. 15 €</span>
        </div>
        <div style={{ position: "relative", height: 58, borderRadius: 30, background: "#EEF0F4", overflow: "hidden", marginTop: 10 }}>
          <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: `${fill * 100}%`, borderRadius: 30,
            background: "linear-gradient(90deg,#34D399,#10B26C)" }} />
          <div style={{ position: "absolute", left: 0, top: 8, height: 12, width: `${fill * 100}%`, borderRadius: 8, background: "rgba(255,255,255,0.35)" }} />
        </div>
        <div style={{ fontFamily: INTER, fontSize: 28, color: "#6B7280", marginTop: 16 }}>entspricht 1.500 € Kartenzahlungen</div>
      </div>
      {lt > 1.2 && <div style={{ position: "absolute", right: -40, top: 40, transform: `scale(${0.2 + 0.8 * lock}) rotate(${(1 - lock) * 40 + 8}deg)` }}><Emoji n="lock" size={190} /></div>}
    </div>
  );
};

// ---------------------------------------------------------------- Regel-Karte (Sparplan ab 50 €) / ohne Sparplan = 0 €
export const RuleCard: React.FC<{ lt: number; fail?: boolean }> = ({ lt, fail }) => {
  const k = spr(lt, 6, 0.45);
  const chk = spr(lt - 0.75, 7, 0.4);
  return (
    <div style={{ position: "relative", width: 740, transform: `scale(${0.5 + 0.5 * k})`, opacity: clamp(lt * 6) }}>
      <div style={{ textAlign: "center", marginBottom: 18 }}><Pill text={fail ? "OHNE SPARPLAN" : "DIE REGEL"} color={fail ? "#991B1B" : "#1D2A4A"} k={clamp((lt - 0.1) * 3)} /></div>
      <div style={{ background: "#FFFFFF", borderRadius: 34, padding: "30px 40px", boxShadow: "0 24px 44px rgba(30,30,40,0.18)",
        border: fail ? "5px solid #EF4444" : "5px solid transparent" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 26 }}>
          <Emoji n="calendar" size={150} style={{ filter: "none" }} />
          <div>
            <div style={{ fontFamily: INTER, fontSize: 34, color: "#6B7280" }}>{fail ? "Sparplan pausiert" : "Sparplan läuft"}</div>
            <div style={{ fontFamily: ANTON, fontSize: 84, color: "#111", lineHeight: 1.05, textDecoration: fail ? "line-through" : "none",
              textDecorationColor: "#EF4444", textDecorationThickness: 10 }}>AB 50 € / MONAT</div>
          </div>
        </div>
        <div style={{ height: 3, background: "#EEF0F4", margin: "22px 0" }} />
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", fontFamily: ANTON, fontSize: 60 }}>
          <span style={{ color: "#111" }}>SAVEBACK</span>
          <span style={{ color: fail ? "#EF4444" : "#10B26C", transform: `scale(${0.4 + 0.6 * chk})`, opacity: clamp((lt - 0.75) * 5), display: "inline-block" }}>
            {fail ? "0 €" : "1 % ✓"}</span>
        </div>
      </div>
      {lt > 0.75 && <div style={{ position: "absolute", right: -48, top: 20, transform: `scale(${0.3 + 0.7 * chk}) rotate(${(1 - chk) * -30}deg)` }}>
        <Emoji n={fail ? "cross" : "check"} size={150} /></div>}
    </div>
  );
};

// ---------------------------------------------------------------- kein Saveback auf: Bargeld / Überweisung / PayPal
export const NoTiles: React.FC<{ lt: number; at: number[] }> = ({ lt, at }) => {
  const items: [string, string | null][] = [["Bargeld", "euro"], ["Überweisung", "bank"], ["PayPal", null]];
  return (
    <div style={{ width: 860, textAlign: "center" }}>
      <div style={{ marginBottom: 22 }}><Pill text="KEIN SAVEBACK AUF" color="#991B1B" k={clamp(lt * 3)} /></div>
      <div style={{ display: "flex", justifyContent: "center", gap: 26 }}>
        {items.map(([name, emo], i) => {
          const t0 = at[i] ?? i * 0.5;
          const k = spr(lt - t0, 7, 0.42), x = spr(lt - t0 - 0.35, 8, 0.35);
          return (
            <div key={i} style={{ position: "relative", width: 250, height: 290, background: "#FFFFFF", borderRadius: 30,
              boxShadow: "0 20px 36px rgba(30,30,40,0.18)", transform: `scale(${lt < t0 ? 0 : 0.3 + 0.7 * k})`,
              display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 10 }}>
              {emo ? <Emoji n={emo} size={150} style={{ filter: "none" }} /> :
                <div style={{ width: 150, height: 150, borderRadius: 34, background: "linear-gradient(135deg,#1E3A8A,#2563EB)", color: "#fff",
                  fontFamily: INTER, fontSize: 100, lineHeight: "150px", fontStyle: "italic" }}>P</div>}
              <div style={{ fontFamily: INTER, fontSize: 32, color: "#111" }}>{name}</div>
              {lt > t0 + 0.35 && <div style={{ position: "absolute", right: -26, top: -26, transform: `scale(${0.3 + 0.7 * x}) rotate(${(1 - x) * 40}deg)` }}>
                <Emoji n="cross" size={110} /></div>}
            </div>
          );
        })}
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- Folgen-Karte (Profil mit Panda)
export const FollowCard: React.FC<{ lt: number; face: Face }> = ({ lt, face }) => {
  const k = spr(lt, 6, 0.45);
  const tap = lt > 1.0;
  const tk = spr(lt - 1.0, 8, 0.4);
  return (
    <div style={{ position: "relative", width: 640, transform: `scale(${0.5 + 0.5 * k})`, opacity: clamp(lt * 6), textAlign: "center" }}>
      <div style={{ margin: "0 auto", width: 250, height: 250, borderRadius: "50%", overflow: "hidden", background: "linear-gradient(160deg,#FFF3D6,#FFE2A8)",
        border: "8px solid #FFFFFF", boxShadow: "0 18px 34px rgba(30,30,40,0.22)", position: "relative" }}>
        <div style={{ position: "absolute", left: -55, top: -10, width: 360, height: 396 }}>{OPT.raster ? <Img src={staticFile("fox/3d/avatar.png")} style={{ position: "absolute", left: 75, top: 70, width: 220 }} /> : OPT.cute ? <PandaCute f={face} g="none" /> : <PandaBust f={face} g="none" />}</div>
      </div>
      <div style={{ fontFamily: INTER, fontSize: 46, color: "#111", marginTop: 18 }}>@panda_investiert</div>
      <div style={{ display: "inline-block", marginTop: 18, padding: "18px 60px", borderRadius: 999, fontFamily: ANTON, fontSize: 56, letterSpacing: 1,
        color: tap ? "#111" : "#fff", background: tap ? "#E5E7EB" : "linear-gradient(180deg,#FF3B5C,#E11D48)",
        transform: `scale(${tap ? 0.92 + 0.08 * tk : 1 + 0.04 * Math.sin(lt * 8)})`, boxShadow: "0 12px 24px rgba(225,29,72,0.3)" }}>
        {tap ? "✓ GEFOLGT" : "+ FOLGEN"}</div>
      {lt > 0.85 && lt < 1.6 && <div style={{ position: "absolute", left: "50%", top: 390, width: 90, height: 90, marginLeft: -45,
        borderRadius: "50%", background: "rgba(255,255,255,0.7)", border: "4px solid #111", transform: `scale(${0.6 + (lt - 0.85) * 1.6})`,
        opacity: clamp(1 - (lt - 0.85) * 1.4) }} />}
    </div>
  );
};

// ---------------------------------------------------------------- Stadt-Kulisse für den Einstieg (eigene Illustration)
export const CityBg: React.FC<{ t: number; w: number; h: number }> = ({ t, w, h }) => {
  const z = 1.06 + 0.03 * t;   // langsamer Push
  const rnd = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  const back = Array.from({ length: 14 }, (_, i) => ({ x: i * 82 - 20, w: 70 + rnd(i) * 50, hh: 520 + rnd(i + 9) * 380 }));
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{ position: "absolute", inset: 0, transform: `scale(${z})`, transformOrigin: "50% 60%" }}>
      <defs>
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#0E1B3D" /><stop offset="0.45" stopColor="#2D3F7C" /><stop offset="0.72" stopColor="#B4618A" /><stop offset="0.9" stopColor="#F4A261" />
        </linearGradient>
        <linearGradient id="tw1" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#2A3354" /><stop offset="1" stopColor="#3F4C78" /></linearGradient>
        <linearGradient id="tw2" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#6A4A3C" /><stop offset="0.5" stopColor="#A9714F" /><stop offset="1" stopColor="#5E3F33" /></linearGradient>
        <radialGradient id="sun" cx="50%" cy="50%" r="50%"><stop offset="0" stopColor="#FFE3A3" stopOpacity="0.9" /><stop offset="1" stopColor="#FFE3A3" stopOpacity="0" /></radialGradient>
      </defs>
      <rect width={w} height={h} fill="url(#sky)" />
      <circle cx={w * 0.5} cy={h * 0.62} r={360} fill="url(#sun)" />
      {Array.from({ length: 40 }, (_, i) => <circle key={i} cx={rnd(i + 50) * w} cy={rnd(i + 90) * h * 0.35} r={1.5 + rnd(i) * 2} fill="#FFFFFF" opacity={0.3 + 0.5 * rnd(i + 3)} />)}
      {back.map((b, i) => (
        <g key={i}>
          <rect x={b.x} y={h * 0.78 - b.hh} width={b.w} height={b.hh + 400} fill="#253154" opacity={0.85} />
          {Array.from({ length: Math.floor(b.hh / 46) }, (_, r) => Array.from({ length: 3 }, (_, c) => rnd(i * 100 + r * 7 + c) > 0.55 &&
            <rect key={`${r}-${c}`} x={b.x + 10 + c * (b.w - 20) / 3} y={h * 0.78 - b.hh + 20 + r * 46} width={(b.w - 30) / 3 - 4} height={18} fill="#FFD38A" opacity={0.75} />))}
        </g>
      ))}
      {/* Turm links mit Billboard */}
      <path d={`M40,${h} L40,560 L120,480 L250,480 L330,560 L330,${h} Z`} fill="url(#tw1)" />
      <rect x={176} y={330} width={18} height={150} fill="#3F4C78" />
      {Array.from({ length: 26 }, (_, r) => <rect key={r} x={60} y={600 + r * 50} width={250} height={8} fill="#7FA6FF" opacity={0.35} />)}
      <g transform="translate(55,700)">
        <rect width={260} height={170} rx={10} fill="#F8F4EA" stroke="#1F2333" strokeWidth={8} />
        <text x={130} y={78} textAnchor="middle" fontFamily={ANTON} fontSize={54} fill="#10B26C">SAVEBACK</text>
        <text x={130} y={140} textAnchor="middle" fontFamily={ANTON} fontSize={52} fill="#111">1 %</text>
      </g>
      {/* Turm rechts mit Karten-Billboard */}
      <path d={`M680,${h} L680,640 Q680,600 720,600 L1060,600 Q1100,600 1100,640 L1100,${h} Z`} fill="url(#tw2)" />
      {Array.from({ length: 22 }, (_, r) => Array.from({ length: 7 }, (_, c) => (
        <rect key={`${r}${c}`} x={706 + c * 52} y={900 + r * 46} width={36} height={26} fill={rnd(r * 9 + c) > 0.4 ? "#FFD9A0" : "#3B2A23"} opacity={0.85} />)))}
      <g transform="translate(720,650)">
        <rect width={340} height={220} rx={12} fill="#141519" stroke="#E7C27A" strokeWidth={8} />
        <rect x={30} y={40} width={64} height={48} rx={8} fill="#D9B45A" />
        <text x={30} y={170} fontFamily={ANTON} fontSize={46} fill="#F3F3F3" fontStyle="italic">DEBITKARTE</text>
      </g>
      <rect x={0} y={h * 0.86} width={w} height={h * 0.14} fill="#151B30" />
    </svg>
  );
};
