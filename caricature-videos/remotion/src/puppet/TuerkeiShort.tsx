// Türkei-Skandal: Originalton des Nutzers, 13 Orte (worlds3.py)
import data from "../generated/tuerkei.json";
import { story } from "./StoryShort";
import { PROGRAM, SHOW, Signs, base, props } from "./tuerkeiActs";
import { TuerkeiGraphics } from "./tuerkeiGraphics";

export const TUERKEI = { frames: (data as any).frames as number, fps: (data as any).fps as number };
export const TuerkeiShort = story({ name: "tuerkei", data, program: PROGRAM, show: SHOW, base, props, Signs, Graphics: TuerkeiGraphics });
