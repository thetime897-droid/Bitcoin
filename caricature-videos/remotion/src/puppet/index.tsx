// Eigener, schlanker Einstieg (nur Gelenk-Panda + Quanten-Short) – braucht keine Daten der anderen Videos
import React from "react";
import { Composition, registerRoot } from "remotion";
import { PuppetTest } from "./PandaPuppet";
import { KIPP, KippShort } from "./KippShort";
import { TUERKEI, TuerkeiShort } from "./TuerkeiShort";
import { KREISLAUF, KreislaufShort } from "./KreislaufShort";
import { NEWS2312, News2312Short } from "./News2312Short";
import { BARGELD, BargeldShort } from "./BargeldShort";
import { MWST, MwstShort } from "./MwstShort";
import { SUPER, SuperShort } from "./SuperShort";
import { QUANT, QuantShort } from "./QuantShort";
import { TAUBE, TaubeShort } from "./TaubeShort";

registerRoot(() => (
  <>
    <Composition id="QuantShort" component={QuantShort} width={1080} height={1920} fps={QUANT.fps} durationInFrames={QUANT.frames} />
    <Composition id="KippShort" component={KippShort} width={1080} height={1920} fps={KIPP.fps} durationInFrames={KIPP.frames} />
    <Composition id="TuerkeiShort" component={TuerkeiShort} width={1080} height={1920} fps={TUERKEI.fps} durationInFrames={TUERKEI.frames} />
    <Composition id="KreislaufShort" component={KreislaufShort} width={1080} height={1920} fps={KREISLAUF.fps} durationInFrames={KREISLAUF.frames} />
    <Composition id="News2312Short" component={News2312Short} width={1080} height={1920} fps={NEWS2312.fps} durationInFrames={NEWS2312.frames} />
    <Composition id="BargeldShort" component={BargeldShort} width={1080} height={1920} fps={BARGELD.fps} durationInFrames={BARGELD.frames} />
    <Composition id="SuperShort" component={SuperShort} width={1080} height={1920} fps={SUPER.fps} durationInFrames={SUPER.frames} />
    <Composition id="TaubeShort" component={TaubeShort} width={1080} height={1920} fps={TAUBE.fps} durationInFrames={TAUBE.frames} />
    <Composition id="MwstShort" component={MwstShort} width={1080} height={1920} fps={MWST.fps} durationInFrames={MWST.frames} />
    <Composition id="PuppetTest" component={PuppetTest} width={2400} height={2000} fps={30} durationInFrames={1} />
  </>
));
