import React from "react";
import { Composition, registerRoot } from "remotion";
import { ActorTest } from "./ActorTest";
registerRoot(() => <Composition id="ActorTest" component={ActorTest} width={2500} height={2900} fps={30} durationInFrames={1} />);
