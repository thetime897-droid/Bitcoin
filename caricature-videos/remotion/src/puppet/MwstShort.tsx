// Panda investiert Talks, 24.12.2026: Mehrwertsteuer (Aufnahme des Nutzers, 6 Orte aus worlds7.py)
import data from "../generated/mwst.json";
import { story } from "./StoryShort";
import { PROGRAM, SHOW, Signs, base, props } from "./mwstActs";
import { MwstGraphics } from "./mwstGraphics";

export const MWST = { frames: (data as any).frames as number, fps: (data as any).fps as number };
export const MwstShort = story({ name: "mwst", data, program: PROGRAM, show: SHOW, base, props, Signs, Graphics: MwstGraphics });
