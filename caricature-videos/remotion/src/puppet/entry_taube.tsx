// Eigener Einstieg nur für dieses Video: braucht keine erzeugten Daten der anderen Videos (tools/story.sh nimmt entry_NAME.tsx, wenn vorhanden)
import React from "react";
import { Composition, registerRoot } from "remotion";
import { TAUBE, TaubeShort } from "./TaubeShort";

registerRoot(() => <Composition id="TaubeShort" component={TaubeShort} width={1080} height={1920} fps={TAUBE.fps} durationInFrames={TAUBE.frames} />);
