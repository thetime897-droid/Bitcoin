// Info-Grafiken „Kuba-Angriff, echt“: ruhige Nachrichten-Typografie. Weiße Schrift mit weichem Schatten, ein Schlüsselwort im Farbfeld, Ortsschilder mit Flagge.
import React from "react";
import { cl, eo } from "./graphics";
import { ST } from "./kubarealActs";

const RED = "#D3222F", BLUE = "#1F5FD0", INK = "#12151B", SH = "0 2px 5px rgba(8,14,26,.45), 0 6px 30px rgba(8,14,26,.55)";
type G = { t: number; E: Record<string, number>; K: any };
const zeit = (t: number, a: number, b = 1e9) => t < a || t > b + 0.2 ? null : { o: cl((t - a) / 0.14) * (1 - cl((t - b) / 0.2)), k: eo((t - a) / 0.34), z: cl((t - b) / 0.2) };
/** Schlagzeile: weißer Text, das Schlüsselwort in <W> bekommt ein Farbfeld, das von links aufzieht */
const T: React.FC<{ t: number; a: number; b?: number; s: number; y?: number; children: React.ReactNode }> = ({ t, a, b, s, y = 346, children }) => { const q = zeit(t, a, b); if (!q) return null;
  return <foreignObject x={-60} y={y - 110} width={1120} height={220} style={{ overflow: "visible" }}><div style={{ height: 220, display: "flex", alignItems: "center", justifyContent: "center", gap: s * 0.2, fontFamily: "Inter", fontWeight: 800, fontSize: s, lineHeight: 1, letterSpacing: "-0.025em", color: "#fff", textShadow: SH, whiteSpace: "nowrap", opacity: q.o, transform: `translateY(${(1 - q.k) * 22 - q.z * 12}px)` }}>{children}</div></foreignObject>; };
const W: React.FC<{ t: number; a: number; c?: string; children: React.ReactNode }> = ({ t, a, c = RED, children }) => { const k = eo((t - a - 0.08) / 0.3); return <span style={{ position: "relative", padding: "0.11em 0.2em 0.13em", textShadow: "none" }}><span style={{ position: "absolute", inset: 0, background: c, borderRadius: "0.13em", transformOrigin: "0 50%", transform: `scaleX(${k})`, boxShadow: "0 8px 30px rgba(8,14,26,.35)" }} /><span style={{ position: "relative" }}>{children}</span></span>; };
/** Quelle/Zusatz: kleine helle Zeile unter der Schlagzeile */
const Q: React.FC<{ t: number; a: number; b?: number; y?: number; children: string }> = ({ t, a, b, y = 448, children }) => { const q = zeit(t, a, b); if (!q) return null; return <foreignObject x={0} y={y - 40} width={1000} height={80}><div style={{ height: 80, display: "flex", alignItems: "center", justifyContent: "center", opacity: q.o }}><span style={{ fontFamily: "Inter", fontWeight: 800, fontSize: 31, letterSpacing: "-0.01em", color: INK, background: "rgba(255,255,255,.93)", padding: "10px 22px 11px", borderRadius: 10, boxShadow: "0 6px 24px rgba(8,14,26,.22)" }}>{children}</span></div></foreignObject>; };
const st5 = (x: number, y: number, r: number) => Array.from({ length: 10 }, (_, i) => { const a = i * Math.PI / 5, q = i % 2 ? r * 0.382 : r; return `${x + q * Math.sin(a)},${y - q * Math.cos(a)}`; }).join(" ");
const Flagge: React.FC<{ n: "usa" | "kuba" }> = ({ n }) => n === "kuba"
  ? <svg width={57} height={36} viewBox="0 0 80 50" style={{ borderRadius: 4 }}><rect width={80} height={50} fill="#fff" />{[0, 20, 40].map((y) => <rect key={y} y={y} width={80} height={10} fill="#0A2F8C" />)}<path d="M0,0 L43,25 L0,50 Z" fill="#C41230" /><polygon points={st5(14.4, 25, 8.4)} fill="#fff" /></svg>
  : <svg width={57} height={36} viewBox="0 0 80 50" preserveAspectRatio="none" style={{ borderRadius: 4 }}><rect width={80} height={50} fill="#fff" />{Array.from({ length: 7 }, (_, i) => <rect key={i} y={i * 7.692} width={80} height={3.846} fill="#B22234" />)}<rect width={33} height={26.9} fill="#3C3B6E" />{Array.from({ length: 50 }, (_, i) => { const l = Math.floor(i / 11) * 2 + (i % 11 > 5 ? 1 : 0), c = i % 11 > 5 ? (i % 11) - 6 + 0.5 : i % 11; return <circle key={i} cx={2.8 + c * 5.5} cy={2.9 + l * 2.65} r={0.95} fill="#fff" />; })}</svg>;
/** Ortsschild mit Stiel, klebt am Punkt im Satellitenbild */
const Ort: React.FC<{ t: number; a: number; b: number; p: any; hoch?: number; n: "usa" | "kuba"; children: string }> = ({ t, a, b, p, hoch = 74, n, children }) => { const q = zeit(t, a, b); if (!q || !p) return null; const h = hoch * q.k;
  return <g opacity={q.o} transform={`translate(${p[0]},${p[1]})`}><ellipse rx={13} ry={6} fill="rgba(8,14,26,.35)" /><path d={`M0,0 V${-h}`} stroke="#fff" strokeWidth={5} /><circle r={7} fill="#fff" /><foreignObject x={-200} y={-h - 66} width={400} height={70} style={{ overflow: "visible" }}><div style={{ height: 66, display: "flex", justifyContent: "center", alignItems: "flex-end" }}><div style={{ display: "flex", alignItems: "center", gap: 12, background: "rgba(255,255,255,.96)", borderRadius: 11, padding: "9px 17px 10px 11px", boxShadow: "0 8px 26px rgba(8,14,26,.35)", fontFamily: "Inter", fontWeight: 800, fontSize: 36, letterSpacing: "-0.015em", color: INK }}><Flagge n={n} />{children}</div></div></foreignObject></g>; };

/** Untertitel: groß, klar, weiß; das gerade gesprochene Wort wird gelb */
export const Untertitel: React.FC<{ D: any; t: number; x: number; y: number; w: number }> = ({ D, t, x, y, w }) => { const c = D.caps.find((q: any) => t >= q.s - 0.04 && t < q.x); if (!c) return null;
  const L = D.words.filter((q: any) => q[2] >= c.s - 0.001 && q[2] < c.e - 0.001), n = L.reduce((s: number, q: any) => s + q[1].length + 1, 0), s = Math.min(74, w / (n * 0.565)), k = c.s < 0.05 ? 1 : eo((t - c.s + 0.05) / 0.16);
  return <foreignObject x={x - 500} y={y - 90} width={1000} height={130} style={{ overflow: "visible" }}><div style={{ height: 130, display: "flex", alignItems: "center", justifyContent: "center", gap: s * 0.25, fontFamily: "Inter", fontWeight: 800, fontSize: s, letterSpacing: "-0.02em", color: "#fff", whiteSpace: "nowrap", WebkitTextStroke: "9px rgba(12,16,24,.88)", paintOrder: "stroke fill", textShadow: "0 5px 20px rgba(8,14,26,.5)", transform: `scale(${0.93 + 0.07 * k})`, opacity: 0.35 + 0.65 * k } as any}>{L.map((q: any, i: number) => <span key={i} style={{ color: t >= q[2] - 0.04 && (i === L.length - 1 || t < L[i + 1][2] - 0.04) ? "#FFD91F" : "#fff" }}>{q[1].replace(/[.,!?:;]+$/, "")}</span>)}</div></foreignObject>; };

const e = (r: string) => ST[r].t1 - 0.18;
export const KubarealGraphics: React.FC<G> = ({ t, E, K }) => { const n = Math.round(140 * eo((t - E.florida - 0.1) / (E.hundert + 0.2 - E.florida))), sat = ["karte", "hafen", "naehe"].some((r) => t >= ST[r].t0 && t < ST[r].t1);
  const S = (a: number, b: number, s: number, vor: string, wort: string, c?: string, nach = "") => <T t={t} a={a} b={b} s={s}>{vor && <span>{vor}</span>}<W t={t} a={a} c={c}>{wort}</W>{nach && <span>{nach}</span>}</T>;
  return <g>
  <Ort t={t} a={E.usa + 0.55} b={e("karte")} p={K.usaort} n="usa" hoch={60}>USA</Ort><Ort t={t} a={E.kuba0 + 0.1} b={e("karte")} p={K.kubaort} n="kuba" hoch={60}>Kuba</Ort>
  <Ort t={t} a={ST.hafen.t0 + 0.5} b={e("hafen")} p={K.havanna} n="kuba" hoch={50}>Havanna</Ort>
  <Ort t={t} a={E.florida} b={e("naehe")} p={K.floridaort} n="usa" hoch={50}>Florida</Ort><Ort t={t} a={E.kuba5} b={e("naehe")} p={K.kubanah} n="kuba" hoch={50}>Kuba</Ort>
  <g transform="translate(540,-36) scale(0.93) translate(-500,0)">
  {S(E.kuba0 - 0.02, E.ersten - 0.12, 128, "", "Kuba-Angriff")}
  {S(E.ersten + 0.12, e("karte"), 84, "Zum 1. Mal seit", "1961")}
  {S(E.verk, E.praez - 0.25, 100, "Trump", "postet", RED, "es")}
  {S(E.praez - 0.02, e("post"), 108, "", "Präzisionsschlag")}<Q t={t} a={E.gegen} b={e("post")}>Aussage von Trump, sinngemäß übersetzt</Q>
  {S(E.getroffen - 0.05, e("hafen"), 92, "Hafen von", "Havanna")}
  {S(E.dort + 0.1, E.unabh - 0.15, 112, "", "Drohnenwerft?")}<Q t={t} a={E.laut} b={E.unabh - 0.15}>sagt Trump</Q>
  {S(E.bestaetigt - 0.05, e("beweis"), 104, "Nicht", "bestätigt")}
  {S(E.washington - 0.05, E.florida - 0.15, 98, "Warum so", "nervös?")}
  {S(E.florida + 0.02, e("naehe"), 112, "Nur rund", `${n} km`)}
  {S(E.monaten - 0.05, E.blockade - 0.2, 98, "Druck seit", "Monaten")}
  {S(E.blockade - 0.02, E.schiff - 0.25, 116, "1.", "Ölblockade")}
  {S(E.schiff - 0.02, E.jetzt - 0.15, 116, "2.", "Kriegsschiff")}
  {S(E.jetzt + 0.05, e("schiffe"), 124, "3.", "Angriff")}
  {S(E.bruch - 0.05, E.kontert - 0.18, 74, "„Bruch des", "Völkerrechts“", BLUE)}<Q t={t} a={E.bruch} b={E.kontert - 0.18}>sagt die Regierung Kubas</Q>
  {S(E.kontert, e("kontert"), 116, "Kuba", "kontert")}<Q t={t} a={E.vaterland} b={e("kontert")}>Vize-Außenminister Fernández de Cossío</Q>
  {S(E.kreml - 0.05, e("kreml"), 104, "Kreml", "verurteilt")}
  {S(E.droht - 0.05, E.viel - 0.2, 116, "Trump", "droht")}
  {S(E.viel, E.weitere - 0.12, 92, "", "Viel stärkerer", RED, "Schlag")}
  {S(E.erwartet - 0.05, e("drohung"), 84, "Aktuell", "nichts geplant", BLUE)}<Q t={t} a={E.erwartet + 0.1} b={e("drohung")}>sagt Trump</Q>
  {S(E.zwei - 0.05, E.schlaegt2 - 0.12, 104, "", "2", RED, "offene Fragen")}
  {S(E.schlaegt2 + 0.04, E.verhandelt - 0.25, 116, "", "Gegenschlag?")}
  {S(E.verhandelt - 0.05, e("waage"), 116, "Oder", "reden?", BLUE)}<Q t={t} a={E.laut12} b={e("waage")}>Trump: Havanna will reden</Q>
  {S(E.verrueckt - 0.05, E.dass - 0.2, 112, "Einfach", "verrückt")}
  {S(E.dass, 1e9, 98, "Er postet es", "selbst")}<Q t={t} a={E.dass + 0.15}>Was denkst du?</Q>
  </g>
  {sat && <text x={74} y={207} fontFamily="Inter" fontWeight={600} fontSize={15} fill="#fff" opacity={0.8} style={{ textShadow: "0 1px 4px rgba(0,0,0,.6)" }}>Satellitenbild: ESA WorldCover / Copernicus 2021, bearbeitet</text>}
</g>; };
