// Panda investiert Talks, 28.12.2026: US-Angriff auf Kuba (9 Orte aus worlds10.py)
import data from "../generated/kuba.json";
import { story } from "./StoryShort";
import { PROGRAM, SHOW, Signs, base, props } from "./kubaActs";
import { KubaGraphics } from "./kubaGraphics";

export const KUBA = { frames: (data as any).frames as number, fps: (data as any).fps as number };
export const KubaShort = story({ name: "kuba", data, program: PROGRAM, show: SHOW, base, props, Signs, Graphics: KubaGraphics });
