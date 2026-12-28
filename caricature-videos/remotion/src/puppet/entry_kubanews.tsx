// Eigener Einstieg nur für dieses Video: braucht keine erzeugten Daten der anderen Videos (tools/story.sh nimmt entry_NAME.tsx, wenn vorhanden)
import React from "react";
import { Composition, registerRoot } from "remotion";
import { KUBANEWS, KubanewsShort } from "./KubanewsShort";

registerRoot(() => <Composition id="KubanewsShort" component={KubanewsShort} width={1080} height={1920} fps={KUBANEWS.fps} durationInFrames={KUBANEWS.frames} />);
