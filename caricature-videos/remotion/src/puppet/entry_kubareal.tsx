// Eigener Einstieg nur für dieses Video: braucht keine erzeugten Daten der anderen Videos (tools/story.sh nimmt entry_NAME.tsx, wenn vorhanden)
import React from "react";
import { Composition, registerRoot } from "remotion";
import { KUBAREAL, KubarealShort } from "./KubarealShort";

registerRoot(() => <Composition id="KubarealShort" component={KubarealShort} width={1080} height={1920} fps={KUBAREAL.fps} durationInFrames={KUBAREAL.frames} />);
