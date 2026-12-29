import React from "react";
import { Composition, registerRoot } from "remotion";
import { SCHNEE, SchneeShort } from "./SchneeShort";

registerRoot(() => <Composition id="SchneeShort" component={SchneeShort} width={1080} height={1920} fps={SCHNEE.fps} durationInFrames={SCHNEE.frames} />);
