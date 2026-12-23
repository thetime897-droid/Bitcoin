// Tagesnews 23.12.2026: Aufnahme des Nutzers, 5 Themen, 12 Orte (worlds5.py)
import data from "../generated/news2312.json";
import { story } from "./StoryShort";
import { PROGRAM, SHOW, Signs, base, props } from "./news2312Acts";
import { NewsGraphics } from "./news2312Graphics";

export const NEWS2312 = { frames: (data as any).frames as number, fps: (data as any).fps as number };
export const News2312Short = story({ name: "news2312", data, program: PROGRAM, show: SHOW, base, props, Signs, Graphics: NewsGraphics });
