import React from "react";
import { Composition, registerRoot } from "remotion";
import { N, SchneeBoard } from "./SchneeBoard";

registerRoot(() => <Composition id="SchneeBoard" component={SchneeBoard} width={1080} height={1920} fps={30} durationInFrames={N} />);
