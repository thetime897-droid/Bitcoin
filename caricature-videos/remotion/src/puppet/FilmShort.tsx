// Film auf der weißen Bühne: verbindet Bilder, Regiebuch und Schrift. Ein neues Video liefert nur NAMEFilm.tsx (Regiebuch + Grafik).
import React from "react";
import { Composition } from "remotion";
import { Key, Program, Spec, pose } from "./acting";
import { Untertitel } from "./filmText";
import { story } from "./StoryShort";

/** Regiebuch-Helfer: g = neue Pose mit Ausholen, neu = Pose ohne Ausholen (Szenenanfang), roh = kurze Zwischenpose, wob = Wippen, hop = Sprung, nah = kommt nach vorn */
export const buch = (D: any) => {
  const E: Record<string, number> = D.E, ST: Record<string, { t0: number; t1: number }> = Object.fromEntries(D.st.map((s: any) => [s.room, s]));
  const keys: Key[] = [], osc: Program["osc"] = [], hops: Program["hops"] = [], naehe: NonNullable<Program["nah"]> = []; let alt: Spec = { f: "neutral", x: 0 };
  const da = (t: number) => { if (!(t >= -0.5)) throw new Error("Zeit fehlt im Regiebuch"); return Math.max(0, t); };
  const tisch = (t: number) => !D.fluss || (D.st.find((s: any) => t < s.t1 - 0.05) ?? D.st[D.st.length - 1]).tisch;
  /** Fluss: Panda steht in der Mitte unter dem Motiv → Blicke und Zeigefinger gehen nach oben statt zur Seite */
  const hoch = (s: Spec): Spec => { const q: any = { ...s }; if (Math.abs(q.gx ?? 0) > 0.3 || (q.gy ?? 0) < -0.3) { q.gx = (q.gx ?? 0) * 0.55; q.gy = -0.9; if (q.turn) q.turn *= 0.6; } for (const h of ["r", "l"]) if (q[h]?.[0] === "zeig") q[h] = [q[h][0], q[h][1], Math.min(q[h][2] ?? 0, -26)]; return q; };
  const roh = (t: number, s: Spec) => { keys.push({ t: da(t), p: pose({ x: 0, gx: 0, ...(tisch(t) ? s : hoch(s)) }) }); };
  const g = (t: number, s: Spec) => { roh(t - 0.16, { ...alt, gx: s.gx ?? 0, gy: s.gy ?? 0, lean: -(s.lean ?? 0) * 0.45, tilt: (s.tilt ?? 0) * 0.5, x: ((s.x as number) ?? 0) - 5 }); roh(t, s); alt = s; };
  const neu = (t: number, s: Spec) => { roh(t, s); alt = s; };
  return { E, ST, keys, osc, hops, naehe, roh, g, neu, wob: (a: number, b: number, ch: any, amp: number, hz: number, ph = 0) => { osc.push({ a: da(a), b, ch, amp, hz, ph }); }, hop: (t: number, h: number, d = 0.42) => { hops.push({ t: da(t), h, d }); }, nah: (a: number, b: number, n = 2) => { naehe.push({ a, b, n }); }, H: ["huefte", "faust"] as [string, string], L: ["haeng", "locker"] as [string, string] };
};
export type Buch = ReturnType<typeof buch>;

export const film = (name: string, data: any, B: Buch, Grafik: React.FC<{ t: number; K: any }>, extra: Partial<Program> = {}) => {
  const st = data.st.slice(1), blick: [number, number][] = []; const K = [...B.keys].sort((a, b) => a.t - b.t);                     // Blick in die Kamera, wo die Pose keinen anderen Blick verlangt
  K.forEach((k, i) => { const p: any = k.p; if (!p.gx && !p.gy) { const b = K[i + 1]?.t ?? 1e9; if (b - k.t > 0.4) blick.push([k.t, b - 0.18]); } });
  const beats = data.words.filter((w: any) => w[1].length > 5 && w[3] - w[2] > 0.35).map((w: any) => w[2]);
  const program: Program = { keys: K, hops: B.hops, osc: B.osc, nah: B.naehe, beats, alive: true, lead: true, kontakt: blick, resets: data.fluss ? [] : st.map((s: any) => s.t0), ...extra };
  for (const [i, [a, , , gr, d]] of (data.fluss ?? []).entries()) if (i && Math.abs(gr - data.fluss[i - 1][3]) > 0.1) program.nah!.push({ a, b: a + d, n: 2 });                                 // Größe wechselt → echte Schritte
  const C = story({ name, data, program, show: [[0, 1e9]], Graphics: Grafik as any, Caption: Untertitel });
  return () => <Composition id={name} component={C} width={1080} height={1920} fps={data.fps} durationInFrames={data.frames} />;
};
