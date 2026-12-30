import React from "react";
import { Composition, registerRoot } from "remotion";
import { BurgerBoard, N as NB } from "./BurgerBoard";
import { N as NS, SteuerBoard } from "./SteuerBoard";
import { N as NW, WetteBoard } from "./WetteBoard";

registerRoot(() => <><Composition id="BurgerBoard" component={BurgerBoard} width={1080} height={1920} fps={30} durationInFrames={NB} /><Composition id="SteuerBoard" component={SteuerBoard} width={1080} height={1920} fps={30} durationInFrames={NS} /><Composition id="WetteBoard" component={WetteBoard} width={1080} height={1920} fps={30} durationInFrames={NW} /></>);
