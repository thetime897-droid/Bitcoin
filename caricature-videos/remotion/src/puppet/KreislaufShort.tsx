// KI-Geldkreislauf: Stimmklon des Nutzers, 15 Orte (worlds4.py)
import data from "../generated/kreislauf.json";
import { story } from "./StoryShort";
import { PROGRAM, SHOW, Signs, base, props } from "./kreislaufActs";
import { KreislaufGraphics } from "./kreislaufGraphics";

export const KREISLAUF = { frames: (data as any).frames as number, fps: (data as any).fps as number };
export const KreislaufShort = story({ name: "kreislauf", data, program: PROGRAM, show: SHOW, base, props, Signs, Graphics: KreislaufGraphics });
