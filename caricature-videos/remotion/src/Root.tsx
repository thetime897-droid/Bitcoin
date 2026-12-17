import React from "react";
import { Composition } from "remotion";
import { DeskShort, DeskData } from "./DeskShort";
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
  </>
);
