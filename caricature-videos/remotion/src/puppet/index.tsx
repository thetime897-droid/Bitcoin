// Eigener, schlanker Einstieg (nur Gelenk-Panda + Quanten-Short) – braucht keine Daten der anderen Videos
import React from "react";
import { Composition, registerRoot } from "remotion";
import { PuppetTest } from "./PandaPuppet";
import { KIPP, KippShort } from "./KippShort";
import { QUANT, QuantShort } from "./QuantShort";

registerRoot(() => (
  <>
    <Composition id="QuantShort" component={QuantShort} width={1080} height={1920} fps={QUANT.fps} durationInFrames={QUANT.frames} />
    <Composition id="KippShort" component={KippShort} width={1080} height={1920} fps={KIPP.fps} durationInFrames={KIPP.frames} />
    <Composition id="PuppetTest" component={PuppetTest} width={2400} height={2000} fps={30} durationInFrames={1} />
  </>
));
