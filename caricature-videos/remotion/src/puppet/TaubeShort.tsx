// Panda investiert Talks, 25.12.2026: Tauben als Biodrohnen (Aufnahme des Nutzers, 8 Orte aus worlds9.py)
import data from "../generated/taube.json";
import { story } from "./StoryShort";
import { PROGRAM, SHOW, Signs, base, props } from "./taubeActs";
import { TaubeGraphics } from "./taubeGraphics";

export const TAUBE = { frames: (data as any).frames as number, fps: (data as any).fps as number };
export const TaubeShort = story({ name: "taube", data, program: PROGRAM, show: SHOW, base, props, Signs, Graphics: TaubeGraphics });
