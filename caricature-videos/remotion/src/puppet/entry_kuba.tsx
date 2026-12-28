// Eigener Einstieg nur für dieses Video: braucht keine erzeugten Daten der anderen Videos (tools/story.sh nimmt entry_NAME.tsx, wenn vorhanden)
import React from "react";
import { Composition, registerRoot } from "remotion";
import { KUBA, KubaShort } from "./KubaShort";

registerRoot(() => <Composition id="KubaShort" component={KubaShort} width={1080} height={1920} fps={KUBA.fps} durationInFrames={KUBA.frames} />);
