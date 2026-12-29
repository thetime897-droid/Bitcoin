import React from "react";
import { Composition, registerRoot } from "remotion";
import { N, TankBoard } from "./TankBoard";

registerRoot(() => <Composition id="TankBoard" component={TankBoard} width={1080} height={1920} fps={30} durationInFrames={N} />);
