// 3D-Stadt-News: Blender-Kamerafahrt durch eine cleane Stadt (Hintergrund-Frames), die News schweben als Karte über
// dem Panda und sind an die Kamerafahrten gekoppelt (Abgang in Flugrichtung, Ankunft mit der Kamera, Mitdriften beim
// Halten). Panda = Original-Posen (eigener gezeichneter Mund, Originalfarben), Bewegung nur über die ganze Figur.
import React, { useEffect, useMemo, useState } from "react";
import { AbsoluteFill, Audio, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { OPT, Card3D, ANTON, INTER, spr, BigNumber, BigEmoji, Payment, CapBar, RuleCard, NoTiles, FollowCard, Emoji } from "../fox/FoxGraphics";
import { Face } from "../fox/PandaBust";

type G = { type: string; p: any; st: number; ts: number; t1: number };
type Cap = { s: number; e: number; words: { w: string; c?: string }[] };
type PoseImg = { src: string; w: number; h: number; nx: number; ny: number; top: number };
export type CityData = {
  name: string; fps: number; frames: number; have: number[]; stations: { t0: number; fly: number; side?: number }[];
  gfx: G[]; caps: Cap[]; audio: string; chapters: { t: number; label: string }[];
  intro: [number, number]; disclaimer: string;
  brand?: { name: string; show: string }; lower_third?: { t0: number; t1: number; title: string; sub: string };
  ticker?: string[]; ticker_from?: number; push?: [number, number, number][];
  panda: { poses: Record<string, PoseImg>; track: [number, string][]; neck_y: number; lev: number[] };
};

const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const ease = (u: number) => { const x = clamp(u); return x * x * (3 - 2 * x); };
const easeOut = (u: number) => 1 - Math.pow(1 - clamp(u), 3);
const easeIn = (u: number) => Math.pow(clamp(u), 3);
const BASE: Face = { eyes: "happy", gaze: [0, 0], lid: 0, brow: 0, browTilt: 0, vis: "X", open: 0, smile: 1, shock: 0, blush: 0 };
const GREEN = "#17B26A";
const PW = 820, PH = 640;                 // News-Karte
const PCX = 520, PCY = 600;               // Mitte der Karte (rechte TikTok-Spalte bleibt frei)

const useFonts = () => {
  const [h] = useState(() => delayRender("fonts"));
  useEffect(() => {
    Promise.all([new FontFace(ANTON, `url(${staticFile("fox/anton.woff2")})`).load(), new FontFace(INTER, `url(${staticFile("fox/inter.otf")})`).load()])
      .then((fs) => { fs.forEach((f) => (document.fonts as any).add(f)); continueRender(h); }).catch(() => continueRender(h));
  }, [h]);
};

const gfxEl = (g: G, lt: number) => {
  const p = g.p || {};
  switch (g.type) {
    case "card": return <Card3D lt={lt} coins={p.coins} label={p.label} w={(p.w ?? 600) * 1.05} />;
    case "number": return <BigNumber lt={lt} value={p.value} suffix={p.suffix} prefix={p.prefix} label={p.label} emoji={p.emoji} color={p.color} />;
    case "emoji": return <BigEmoji lt={lt} n={p.n} label={p.label} ring={p.ring} size={(p.size ?? 330) * 0.9} labelColor={p.labelColor} />;
    case "payment": return <Payment lt={lt} />;
    case "cap": return <CapBar lt={lt} />;
    case "rule": return <RuleCard lt={lt} fail={p.fail} />;
    case "no": return <NoTiles lt={lt} at={p.at} />;
    case "follow": return <FollowCard lt={lt} face={BASE} />;
    case "outro": return <OutroCard lt={lt} title={p.title} sub={p.sub} />;
  }
  return null;
};
// Pflicht-Karte am Ende: Herz poppt, Titel + Unterzeile steigen ein
const OutroCard: React.FC<{ lt: number; title: string; sub: string }> = ({ lt, title, sub }) => {
  const k = spr(lt, 6, 0.4);
  const beat = Math.max(0, Math.sin(lt * 5.2)) ** 6;
  const t1 = easeOut((lt - 0.18) / 0.35), t2 = easeOut((lt - 0.34) / 0.35);
  return (
    <div style={{ width: 720, display: "flex", flexDirection: "column", alignItems: "center" }}>
      <div style={{ transform: `scale(${(0.3 + 0.7 * k) * (1 + 0.06 * beat)}) rotate(${(1 - k) * -14}deg)` }}><Emoji n="heart" size={210} /></div>
      <div style={{ marginTop: 18, fontFamily: ANTON, fontSize: 74, lineHeight: 1.02, color: "#111", textAlign: "center",
        opacity: clamp(t1 * 2), transform: `translateY(${(1 - t1) * 40}px)` }}>{title}</div>
      <div style={{ marginTop: 14, fontFamily: INTER, fontWeight: 700, fontSize: 38, color: "#3A3F48", textAlign: "center",
        opacity: clamp(t2 * 2), transform: `translateY(${(1 - t2) * 30}px)` }}>{sub}</div>
    </div>
  );
};

// Kapitel-Stinger beim Themenwechsel: diagonales Band fegt während des Kameraflugs durchs Bild
const Stinger: React.FC<{ u: number; num: number; label: string }> = ({ u, num, label }) => {
  const inn = easeOut(u / 0.3), out = easeIn((u - 0.72) / 0.28);
  const x = (1 - inn) * 1350 - out * 1350;
  const x2 = (1 - easeOut((u - 0.06) / 0.3)) * 1350 - easeIn((u - 0.66) / 0.28) * 1350;
  return (
    <div style={{ position: "absolute", left: -120, right: -120, top: 520, height: 260, transform: "skewY(-5deg)" }}>
      <div style={{ position: "absolute", inset: "-26px 0", background: "rgba(255,255,255,0.92)", transform: `translateX(${x2}px)`,
        boxShadow: "0 20px 50px rgba(20,35,55,0.25)" }} />
      <div style={{ position: "absolute", inset: 0, background: `linear-gradient(90deg, #0E9F5A, ${GREEN} 55%, #2BD487)`, transform: `translateX(${x}px)`,
        display: "flex", flexDirection: "column", justifyContent: "center", paddingLeft: 210 }}>
        <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 30, letterSpacing: 4, color: "rgba(255,255,255,0.85)", transform: "skewY(5deg)" }}>KAPITEL {num}</div>
        <div style={{ fontFamily: ANTON, fontSize: 132, lineHeight: 1, color: "#FFFFFF", transform: "skewY(5deg)", textShadow: "0 6px 14px rgba(0,0,0,0.18)" }}>{label.toUpperCase()}</div>
      </div>
    </div>
  );
};

const FIT: Record<string, number> = { card: 1.06, number: 1.0, emoji: 0.9, payment: 0.82, cap: 0.95, rule: 0.92, no: 0.84, follow: 0.92, outro: 1.0 };

// Eine News-Karte: Milchglas-Fläche, Kopfzeile (Live-Punkt, Marke, Kapitel), Inhalt
const Panel: React.FC<{ g: G; t: number; chapter: string }> = ({ g, t, chapter }) => {
  const lt = t - g.ts;
  const live = 0.55 + 0.45 * Math.sin(t * 5);
  return (
    <div style={{ width: PW, height: PH, borderRadius: 44, position: "relative", overflow: "hidden",
      background: "linear-gradient(165deg, rgba(255,255,255,0.97) 0%, rgba(247,250,249,0.95) 100%)",
      backdropFilter: "blur(16px)", boxShadow: "0 30px 70px rgba(20,35,55,0.28), 0 2px 0 rgba(255,255,255,0.9) inset",
      border: "1.5px solid rgba(255,255,255,0.9)" }}>
      <div style={{ position: "absolute", left: 34, right: 34, top: 26, height: 40, display: "flex", alignItems: "center", gap: 12,
        fontFamily: INTER, fontWeight: 800, fontSize: 24, letterSpacing: 0.4, color: "#111" }}>
        <div style={{ width: 14, height: 14, borderRadius: 7, background: "#E5484D", opacity: live, boxShadow: "0 0 10px rgba(229,72,77,0.6)" }} />
        <span>Panda News</span>
        <span style={{ marginLeft: "auto", color: GREEN }}>{chapter}</span>
      </div>
      <div style={{ position: "absolute", left: 34, right: 34, top: 78, height: 1.5, background: "rgba(17,17,17,0.08)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 96, bottom: 0, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div style={{ transform: `scale(${(g.p?.scale ?? 1.0) * (FIT[g.type] ?? 1)})` }}>{gfxEl(g, lt)}</div>
      </div>
    </div>
  );
};

export const CityShort: React.FC<{ data: CityData }> = ({ data: D }) => {
  useFonts();
  OPT.card3d = true; OPT.coin3d = true; OPT.raster = true;
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const have = useMemo(() => new Set(D.have), [D.have]);

  // ---------- Hintergrund: gerendertes Frame oder Mischung der Nachbarn (Halte-Phasen nur jedes 3. Bild) ----------
  const f1 = frame + 1;
  const bg = (f: number) => staticFile(`${D.name}/bg/f_${String(f).padStart(4, "0")}.jpg`);
  const imgSt: React.CSSProperties = { position: "absolute", inset: 0, width: "100%", height: "100%" };
  let back: React.ReactNode;
  if (have.has(f1)) back = <Img src={bg(f1)} style={imgSt} />;
  else {
    let a = f1 - 1; while (a > 1 && !have.has(a)) a--;
    let b = f1 + 1; while (b < D.frames && !have.has(b)) b++;
    back = <>
      {have.has(a) && <Img src={bg(a)} style={imgSt} />}
      {have.has(b) && <Img src={bg(b)} style={{ ...imgSt, opacity: (f1 - a) / (b - a) }} />}
    </>;
  }

  // ---------- Kamera-Phase: welche Station, fliegt die Kamera gerade? ----------
  const S = D.stations;
  let k = 0;
  S.forEach((s, i) => { if (t >= s.t0 - s.fly) k = i; });
  const flying = k > 0 && t < S[k].t0;
  const fu = flying ? (t - (S[k].t0 - S[k].fly)) / S[k].fly : 1;
  const dir = (S[k].side ?? (k % 2 ? 1 : -1)) > 0 ? -1 : 1;     // Bildrichtung des Flugs (Inhalt zieht entgegen)

  // ---------- News-Karte ----------
  const shown = D.gfx.filter((g) => g.ts <= t);
  const cur = shown[shown.length - 1];
  const prevG = shown.length > 1 ? shown[shown.length - 2] : null;
  let chapter = D.chapters[0].label;
  for (const c of D.chapters) if (t >= c.t) chapter = c.label;
  let panels: React.ReactNode = null;
  if (cur) {
    const lt = t - cur.ts;
    const sameSt = prevG && prevG.st === cur.st;
    const place = (g: G, x: number, y: number, s: number, rotY: number, blur: number, op: number, key: string) => {
      const drift = 1 - Math.exp(-Math.max(0, t - g.ts) / 6);                 // langsames Mitdriften wie die Kamera
      return (
        <div key={key} style={{ position: "absolute", left: PCX - PW / 2, top: PCY - PH / 2, width: PW, height: PH,
          transform: `perspective(1600px) translate(${x - 18 * drift}px, ${y}px) rotateY(${rotY}deg) scale(${s * (1 + 0.025 * drift)})`,
          filter: blur > 0.3 ? `blur(${blur}px)` : undefined, opacity: op }}>
          <Panel g={g} t={t} chapter={chapter} />
        </div>
      );
    };
    // Abgang beim Abflug: die Karte zieht mit der Kamerabewegung aus dem Bild (Bewegungsunschärfe, leichte Drehung)
    if (flying && cur.st === k - 1) {
      const e = easeIn(fu / 0.75);
      panels = place(cur, dir * 1300 * e, -40 * e, 1 - 0.12 * e, dir * 18 * e, 14 * e, 1, "out");
    } else {
      const a = spr(lt, 6.5, 0.62);                                             // Ankunft mit der Kamera: federt ein
      const inX = (1 - easeOut(lt / 0.42)) * -dir * 900;
      const blurIn = (1 - easeOut(lt / 0.3)) * 12;
      if (sameSt && lt < 0.4) {                                                  // Wechsel an derselben Station: Wisch
        const e = easeOut(lt / 0.36);
        panels = <>
          {place(prevG!, -1150 * e, 0, 1 - 0.08 * e, 14 * e, 10 * e, 1 - e * 0.3, "p")}
          {place(cur, 1150 * (1 - e), 0, 0.92 + 0.08 * e, -14 * (1 - e), 10 * (1 - e), 1, "c")}
        </>;
      } else if (!sameSt) {
        panels = place(cur, inX, 30 * (1 - a), 0.86 + 0.14 * a, -dir * 14 * (1 - easeOut(lt / 0.5)), blurIn, clamp(lt / 0.12), "c");
      } else {
        panels = place(cur, 0, 0, 1, 0, 0, 1, "c");
      }
    }
  }

  // ---------- Panda: Original-Posen, ganze Figur bewegt sich (Atmen, Wiegen, Sprech-Wippen, Posenwechsel mit Hüpfer) ----------
  const PD = D.panda;
  let pi = 0;
  PD.track.forEach(([ts], i) => { if (t >= ts) pi = i; });
  const [pt, pname] = PD.track[pi];
  const P = PD.poses[pname];
  const u = t - pt;
  const lev = PD.lev[Math.min(frame, PD.lev.length - 1)] ?? 0;
  const pin = ease((t - D.intro[1] + 0.35) / 0.45);                          // Einstieg: von unten rein
  const squash = pi > 0 && u < 0.1 ? Math.sin((Math.PI * u) / 0.1) * 0.035 : 0;
  const hopY = pi > 0 && u >= 0.1 && u < 0.45 ? -Math.sin((Math.PI * (u - 0.1)) / 0.35) * 22 : 0;
  const settle = pi > 0 && u < 1.0 ? Math.exp(-6 * u) * Math.sin(u * 16) * 1.4 : 0;
  const breath = Math.sin((2 * Math.PI * t) / 3.4);
  const sway = Math.sin(t * 0.9) * 0.7 + Math.sin(t * 2.1 + 1) * 0.25;
  const bob = lev * 6 * (0.6 + 0.4 * Math.sin(t * 9));
  // langsamer Push-in auf den Panda bei wichtigen Aussagen (Skalierung um die Bildmitte unten)
  let push = 1;
  for (const [a, b, sc] of D.push ?? []) {
    if (t >= a - 0.1 && t < b + 0.6) push = 1 + (sc - 1) * ease((t - a) / Math.max(0.5, b - a)) * (1 - ease((t - b) / 0.5));
  }
  const px = 540 - P.nx, py = PD.neck_y - P.ny + (1 - pin) * 800 + hopY + bob;
  const headTop = 1920 - (1920 - (PD.neck_y + (P.top - P.ny) + hopY + (1 - pin) * 800)) * push;
  const capY = Math.min(1080, headTop - 6) - 58;
  const cap = D.caps.find((c) => c.s - 0.03 <= t && t < c.e + 0.12);
  const ck = cap ? spr(t - cap.s, 9, 0.5) : 0;

  const chs = D.chapters;
  const total = D.frames / fps;
  const brand = D.brand ?? { name: "Panda_investiert", show: "PANDA NEWS" };

  // ---------- Opener (Drohnenflug): Marke baut sich auf und fliegt nach oben weg, danach kommt die Kopfzeile ----------
  const I1 = D.intro[1];
  const oin = easeOut(t / 0.28), oout = easeIn((t - (I1 - 0.2)) / 0.32);
  const opener = t < I1 + 0.2 ? (
    <div style={{ position: "absolute", left: 0, right: 0, top: 700, textAlign: "center", opacity: clamp(oin * 1.5) * (1 - oout),
      transform: `translateY(${-oout * 520}px) scale(${1.18 - 0.18 * oin - 0.25 * oout})`, filter: `blur(${(1 - oin) * 10 + oout * 12}px)` }}>
      <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 34, letterSpacing: 6, color: "#111", textShadow: "0 0 16px rgba(255,255,255,1)" }}>{brand.name.toUpperCase()}</div>
      <div style={{ fontFamily: ANTON, fontSize: 190, lineHeight: 1, color: "#111", textShadow: "0 0 30px rgba(255,255,255,0.95)" }}>{brand.show}</div>
      <div style={{ margin: "8px auto 0", width: 520 * easeOut((t - 0.12) / 0.3), height: 14, borderRadius: 7, background: GREEN }} />
    </div>
  ) : null;
  const topIn = easeOut((t - (I1 - 0.1)) / 0.4);

  // ---------- Bauchbinde (Lower Third) über dem Panda-Oberkörper ----------
  let lower: React.ReactNode = null;
  const LT = D.lower_third;
  if (LT && t >= LT.t0 && t < LT.t1 + 0.4) {
    const l = t - LT.t0;
    const bar = easeOut(l / 0.25), plate = easeOut((l - 0.1) / 0.35), txt = easeOut((l - 0.22) / 0.35);
    const ex = easeIn((t - LT.t1) / 0.35);
    lower = (
      <div style={{ position: "absolute", left: 60, top: 1600, height: 130, transform: `translateX(${-ex * 900}px)` }}>
        <div style={{ position: "absolute", left: 0, top: 0, width: 16, height: 130 * bar, background: GREEN, borderRadius: 4 }} />
        <div style={{ position: "absolute", left: 16, top: 0, height: 80, width: 640 * plate, overflow: "hidden", background: "rgba(255,255,255,0.97)",
          boxShadow: "0 14px 34px rgba(20,35,55,0.25)" }}>
          <div style={{ position: "absolute", left: 24, top: 10, whiteSpace: "nowrap", fontFamily: ANTON, fontSize: 52, lineHeight: 1.1, color: "#111",
            transform: `translateX(${(1 - txt) * -60}px)`, opacity: txt }}>{LT.title}</div>
        </div>
        <div style={{ position: "absolute", left: 16, top: 80, height: 50, width: 590 * easeOut((l - 0.2) / 0.35), overflow: "hidden", background: GREEN }}>
          <div style={{ position: "absolute", left: 24, top: 8, whiteSpace: "nowrap", fontFamily: INTER, fontWeight: 800, fontSize: 28, color: "#FFFFFF",
            transform: `translateX(${(1 - easeOut((l - 0.32) / 0.35)) * -50}px)` }}>{LT.sub}</div>
        </div>
      </div>
    );
  }

  // ---------- Ticker-Band unten (Kennzahlen aus dem Skript) ----------
  let ticker: React.ReactNode = null;
  if (D.ticker && t >= (D.ticker_from ?? 1.2)) {
    const tin = easeOut((t - (D.ticker_from ?? 1.2)) / 0.4);
    const text = D.ticker.join("     •     ") + "     •     ";
    const off = ((t - (D.ticker_from ?? 1.2)) * 120) % (text.length * 15.6);
    ticker = (
      <div style={{ position: "absolute", left: 0, right: 0, top: 1736, height: 56, transform: `translateY(${(1 - tin) * 90}px)`,
        background: "rgba(255,255,255,0.96)", boxShadow: "0 -6px 22px rgba(20,35,55,0.18)", overflow: "hidden" }}>
        <div style={{ position: "absolute", left: 196, top: 11, whiteSpace: "nowrap", fontFamily: INTER, fontWeight: 800, fontSize: 27, letterSpacing: 0.6,
          color: "#16202B", transform: `translateX(${-off}px)` }}>{text + text + text}</div>
        <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: 180, background: GREEN, display: "flex", alignItems: "center", justifyContent: "center",
          fontFamily: INTER, fontWeight: 900, fontSize: 24, letterSpacing: 2, color: "#FFFFFF", boxShadow: "6px 0 14px rgba(0,0,0,0.12)" }}>TICKER</div>
      </div>
    );
  }

  // ---------- Kapitel-Stinger während des Flugs zum neuen Kapitel ----------
  let stinger: React.ReactNode = null;
  chs.forEach((c, i) => {
    if (i === 0) return;
    const st = S.find((x) => Math.abs(x.t0 - c.t) < 0.05);
    const a = c.t - (st?.fly ?? 0.9) - 0.05, b = c.t + 0.1;
    if (t >= a && t < b) stinger = <Stinger u={(t - a) / (b - a)} num={i + 1} label={c.label} />;
  });
  return (
    <AbsoluteFill style={{ background: "#DCE8F2", overflow: "hidden" }}>
      <Audio src={staticFile(D.audio)} />
      {back}
      {/* leichter Schleier oben: Karte und Kapitel stehen ruhiger vor der Stadt */}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(240,246,252,0.35) 0%, rgba(240,246,252,0.12) 45%, rgba(255,255,255,0) 60%, rgba(255,255,255,0.25) 100%)" }} />
      {panels}
      <AbsoluteFill style={{ transformOrigin: "540px 1920px", transform: `scale(${push})` }}>
      <div style={{ position: "absolute", left: px, top: py, width: P.w, height: P.h,
        transformOrigin: `${P.nx}px ${P.h}px`,
        transform: `rotate(${sway + settle}deg) scale(${1 + squash * 0.6}, ${(1 - squash) * (1 + 0.006 * breath)})`,
        filter: "drop-shadow(0 22px 34px rgba(20,30,45,0.32))" }}>
        <Img src={staticFile(P.src)} style={{ width: P.w, height: P.h, display: "block" }} />
      </div>
      </AbsoluteFill>
      {cap && pin > 0.6 && (
        <div style={{ position: "absolute", left: 40, right: 40, top: capY - 60, textAlign: "center", transform: `scale(${0.85 + 0.15 * ck})`, opacity: clamp(ck * 3) }}>
          {cap.words.map((w, i) => (
            <span key={i} style={{ display: "inline-block", margin: "0 12px", fontFamily: ANTON, fontSize: 96, lineHeight: 1, letterSpacing: 1,
              color: w.c ?? "#111111", WebkitTextStroke: "14px #FFFFFF", paintOrder: "stroke fill", transform: "skewX(-9deg)",
              filter: "drop-shadow(0 6px 8px rgba(0,0,0,0.25))" }}>{w.w}</span>
          ))}
        </div>
      )}
      {lower}
      {ticker}
      {stinger}
      <div style={{ position: "absolute", left: 0, right: 0, top: 0, transform: `translateY(${(1 - topIn) * -200}px)`, opacity: topIn }}>
        <div style={{ position: "absolute", left: 60, top: 48, display: "flex", alignItems: "center", gap: 18 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 10, background: "#E5484D", borderRadius: 12, padding: "8px 16px 8px 14px",
            boxShadow: "0 6px 16px rgba(229,72,77,0.35)" }}>
            <div style={{ width: 14, height: 14, borderRadius: 7, background: "#FFFFFF", opacity: 0.45 + 0.55 * Math.abs(Math.sin(t * 3)) }} />
            <span style={{ fontFamily: INTER, fontWeight: 900, fontSize: 26, letterSpacing: 2, color: "#FFFFFF" }}>LIVE</span>
          </div>
          <span style={{ fontFamily: ANTON, fontSize: 44, letterSpacing: 1, color: "#111", textShadow: "0 0 14px rgba(255,255,255,0.95)" }}>{brand.show}</span>
        </div>
        <div style={{ position: "absolute", left: 60, right: 150, top: 120, display: "flex", gap: 10 }}>
          {chs.map((c, i) => {
            const end = i + 1 < chs.length ? chs[i + 1].t : total;
            const kk = clamp((t - c.t) / (end - c.t));
            const act = t >= c.t && t < end;
            return (
              <div key={i} style={{ flex: 1 }}>
                <div style={{ height: 8, borderRadius: 4, background: "rgba(255,255,255,0.65)", overflow: "hidden", boxShadow: "0 2px 8px rgba(0,0,0,0.12)" }}>
                  <div style={{ width: `${kk * 100}%`, height: "100%", background: GREEN }} />
                </div>
                <div style={{ marginTop: 10, fontFamily: INTER, fontWeight: 800, fontSize: 24, letterSpacing: 0.3, color: act ? "#111" : "rgba(17,17,17,0.5)",
                  textShadow: "0 0 10px rgba(255,255,255,0.95), 0 0 3px rgba(255,255,255,0.95)" }}>{c.label}</div>
              </div>
            );
          })}
        </div>
        <div style={{ position: "absolute", left: 60, top: 196, fontFamily: INTER, fontWeight: 600, fontSize: 19, color: "rgba(17,17,17,0.62)", letterSpacing: 1,
          textShadow: "0 0 8px rgba(255,255,255,0.95)" }}>{D.disclaimer.toUpperCase()}</div>
      </div>
      {opener}
    </AbsoluteFill>
  );
};
