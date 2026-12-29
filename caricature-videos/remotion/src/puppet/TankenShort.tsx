// Panda investiert Talks, 29.12.2026: 3 Dinge zum Tanken, Echt-Look (Platten aus real_tankfilm.py)
import data from "../generated/tanken.json";
import { story } from "./StoryShort";
import { PROGRAM, SHOW, base, props } from "./tankenActs";
import { TankenGraphics } from "./tankenGraphics";
import { Untertitel } from "./textNews";

export const TANKEN = { frames: (data as any).frames as number, fps: (data as any).fps as number };
export const TankenShort = story({ name: "tanken", data, program: PROGRAM, show: SHOW, base, props, Graphics: TankenGraphics, Caption: Untertitel });
