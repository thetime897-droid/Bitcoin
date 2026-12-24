// Panda investiert Talks, 24.12.2026: Super-KI (Aufnahme des Nutzers, 7 Orte aus worlds8.py)
import data from "../generated/super.json";
import { story } from "./StoryShort";
import { PROGRAM, SHOW, Signs, base, props } from "./superActs";
import { SuperGraphics } from "./superGraphics";

export const SUPER = { frames: (data as any).frames as number, fps: (data as any).fps as number };
export const SuperShort = story({ name: "super", data, program: PROGRAM, show: SHOW, base, props, Signs, Graphics: SuperGraphics });
