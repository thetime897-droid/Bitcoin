// Panda investiert Talks, 29.12.2026: Schnee in NRW, 3 Dinge, Echt-Look (Platten aus real_schneefilm.py)
import data from "../generated/schnee.json";
import { story } from "./StoryShort";
import { PROGRAM, SHOW, base, kopf, maske, props } from "./schneeActs";
import { SchneeGraphics } from "./schneeGraphics";
import { Untertitel } from "./textNews";

export const SCHNEE = { frames: (data as any).frames as number, fps: (data as any).fps as number };
export const SchneeShort = story({ name: "schnee", data, program: PROGRAM, show: SHOW, base, props, maske, kopf, Graphics: SchneeGraphics, Caption: Untertitel });
