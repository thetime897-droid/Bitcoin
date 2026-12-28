// Panda investiert Talks, 28.12.2026: US-Angriff auf Kuba reine News (11 Orte aus worlds11.py)
import data from "../generated/kubanews.json";
import { story } from "./StoryShort";
import { PROGRAM, SHOW, Signs, base, props } from "./kubanewsActs";
import { KubanewsGraphics } from "./kubanewsGraphics";

export const KUBANEWS = { frames: (data as any).frames as number, fps: (data as any).fps as number };
export const KubanewsShort = story({ name: "kubanews", data, program: PROGRAM, show: SHOW, base, props, Signs, Graphics: KubanewsGraphics });
