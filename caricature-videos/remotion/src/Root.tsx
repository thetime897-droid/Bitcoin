import React from "react";
import { Composition } from "remotion";
import { DeskShort, DeskData } from "./DeskShort";
import { RigTest } from "./fox/RigTest";
import { FoxShort, FoxData } from "./fox/FoxShort";
import foxtr from "./generated/foxtr.json";
import foxtr2 from "./generated/foxtr2.json";
import foxtr2p from "./generated/foxtr2p.json";
import citytr from "./generated/citytr.json";
import { CityShort, CityData } from "./city/CityShort";
import saveback from "./generated/saveback.json";
import frauenhaus from "./generated/frauenhaus.json";
import frauenhaus2 from "./generated/frauenhaus2.json";
import frauenhaus3 from "./generated/frauenhaus3.json";

// Daten kommen aus tools/prep_remotion.py (src/generated/<name>.json)
const DATA: Record<string, DeskData> = {
  saveback: saveback as unknown as DeskData,
  frauenhaus: frauenhaus as unknown as DeskData,
  frauenhaus2: frauenhaus2 as unknown as DeskData,
  frauenhaus3: frauenhaus3 as unknown as DeskData,
};

export const Root: React.FC = () => (
  <>
    {Object.entries(DATA).map(([name, d]) => (
      <Composition
        key={name}
        id={name === "saveback" ? "DeskShort" : `DeskShort-${name}`}
        component={DeskShort}
        width={d.w}
        height={d.h}
        fps={d.fps}
        durationInFrames={d.frames}
        defaultProps={{ data: d }}
      />
    ))}
    <Composition id="FoxShort-foxtr" component={FoxShort} width={1080} height={1920} fps={30}
      durationInFrames={(foxtr as unknown as FoxData).frames} defaultProps={{ data: foxtr as unknown as FoxData }} />
    <Composition id="FoxShort-foxtr2" component={FoxShort} width={1080} height={1920} fps={30}
      durationInFrames={(foxtr2 as unknown as FoxData).frames} defaultProps={{ data: foxtr2 as unknown as FoxData, panda: foxtr2p as unknown as DeskData }} />
    <Composition id="FoxShort-foxtr2-info" component={FoxShort} width={1080} height={1920} fps={30}
      durationInFrames={(foxtr2 as unknown as FoxData).frames}
      defaultProps={{ data: { ...(foxtr2 as unknown as FoxData), style: { ...(foxtr2 as unknown as FoxData).style, info: true } } }} />
    <Composition id="CityShort-citytr" component={CityShort} width={1080} height={1920} fps={30}
      durationInFrames={(citytr as unknown as CityData).frames}
      defaultProps={{ data: citytr as unknown as CityData, panda: foxtr2p as unknown as DeskData }} />
    <Composition id="RigTest" component={RigTest} width={1920} height={1584} fps={30} durationInFrames={1} />
    <Composition id="RigTestCute" component={RigTest} width={1920} height={1584} fps={30} durationInFrames={1} defaultProps={{ cute: true }} />
  </>
);
