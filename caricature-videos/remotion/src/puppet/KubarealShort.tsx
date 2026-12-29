// Panda investiert Talks, 28.12.2026: US-Angriff auf Kuba reine News , fotorealistisch (Platten aus real_kuba.py)
import data from "../generated/kubareal.json";
import { story } from "./StoryShort";
import { PROGRAM, SHOW, Signs, base, props } from "./kubarealActs";
import { KubarealGraphics, Untertitel } from "./kubarealGraphics";

export const KUBAREAL = { frames: (data as any).frames as number, fps: (data as any).fps as number };
export const KubarealShort = story({ name: "kubareal", data, program: PROGRAM, show: SHOW, base, props, Signs, Graphics: KubarealGraphics, Caption: Untertitel });
