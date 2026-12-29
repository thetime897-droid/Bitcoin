import React from "react";
import { Composition, registerRoot } from "remotion";
import { TANKEN, TankenShort } from "./TankenShort";

registerRoot(() => <Composition id="TankenShort" component={TankenShort} width={1080} height={1920} fps={TANKEN.fps} durationInFrames={TANKEN.frames} />);
