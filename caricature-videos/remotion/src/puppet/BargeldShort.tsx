// Panda investiert Talks, 24.12.2026: Bargeld zu Hause (Aufnahme des Nutzers, 9 Orte aus worlds6.py)
import data from "../generated/bargeld.json";
import { story } from "./StoryShort";
import { PROGRAM, SHOW, Signs, base, props } from "./bargeldActs";
import { BargeldGraphics } from "./bargeldGraphics";

export const BARGELD = { frames: (data as any).frames as number, fps: (data as any).fps as number };
export const BargeldShort = story({ name: "bargeld", data, program: PROGRAM, show: SHOW, base, props, Signs, Graphics: BargeldGraphics });
