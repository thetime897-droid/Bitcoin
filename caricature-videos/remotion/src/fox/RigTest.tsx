import React from "react";
import { AbsoluteFill } from "remotion";
import { PandaBust, Face, Gesture } from "./PandaBust";
import { PandaCute } from "./PandaCute";

const base: Face = { eyes: "open", gaze: [0, 0], lid: 0, brow: 0, browTilt: 0, vis: "X", open: 0, smile: 0.6, shock: 0, blush: 0 };
const CASES: [Partial<Face>, Gesture, string, any?][] = [
  [{}, "none", "neutral"],
  [{ vis: "A", open: 1 }, "none", "A"],
  [{ vis: "O", open: 1 }, "none", "O"],
  [{ vis: "E", open: 1 }, "none", "E"],
  [{ eyes: "happy", smile: 1, vis: "I", open: 1, blush: 1 }, "none", "happy"],
  [{ eyes: "wide", brow: 1, browTilt: 1, shock: 1, open: 1, smile: -0.5 }, "cheeks", "shock", { sweat: 1 }],
  [{ eyes: "half", brow: -0.4, smile: 0.9 }, "none", "smug"],
  [{ brow: 0.6, vis: "A", open: 0.8 }, "finger", "finger"],
  [{ gaze: [-0.6, -0.8], brow: 0.3 }, "pointUp", "pointUp"],
  [{ brow: -0.6, browTilt: -1, vis: "E", open: 0.7 }, "point", "point"],
  [{ gaze: [0.5, -0.7], brow: 0.5, browTilt: 0.6, smile: 0 }, "chin", "think", { question: 1 }],
  [{ eyes: "wide", brow: 1, vis: "O", open: 1 }, "none", "surprise", { marks: 1 }],
];
export const RigTest: React.FC<{ cute?: boolean }> = ({ cute }) => (
  <AbsoluteFill style={{ background: "#F7F1E6", display: "grid", gridTemplateColumns: "repeat(4, 1fr)" }}>
    {CASES.map(([f, g, n, ex], i) => (
      <div key={i} style={{ position: "relative", width: 480, height: 528 }}>
        {cute ? <PandaCute f={{ ...base, ...f }} g={g} ex={ex} /> : <PandaBust f={{ ...base, ...f }} g={g} ex={ex} />}
        <div style={{ position: "absolute", left: 10, top: 6, fontSize: 28, fontFamily: "sans-serif" }}>{n}</div>
      </div>
    ))}
  </AbsoluteFill>
);
