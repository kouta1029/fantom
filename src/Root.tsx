import React from "react";
import {Composition} from "remotion";
import {Documentary, timeline} from "./Documentary";
import {Chapter1} from "./Chapter1";
import {Chapter2} from "./Chapter2";
import {Chapter3} from "./Chapter3";
import {netFrames} from "./utils/timing";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="Ep01XSeed4000Intro"
        component={Documentary}
        durationInFrames={netFrames(timeline.scenes, timeline.transitionFrames)}
        fps={timeline.fps}
        width={timeline.width}
        height={timeline.height}
        defaultProps={{language: "ja" as const}}
      />
      <Composition
        id="Ep01XSeed4000Chapter1"
        component={Chapter1}
        durationInFrames={netFrames(
          timeline.chapter1.scenes,
          timeline.transitionFrames,
        )}
        fps={timeline.fps}
        width={timeline.width}
        height={timeline.height}
      />
      <Composition
        id="Ep01XSeed4000Chapter2"
        component={Chapter2}
        durationInFrames={netFrames(
          timeline.chapter2.scenes,
          timeline.transitionFrames,
        )}
        fps={timeline.fps}
        width={timeline.width}
        height={timeline.height}
      />
      <Composition
        id="Ep01XSeed4000Chapter3"
        component={Chapter3}
        durationInFrames={netFrames(
          timeline.chapter3.scenes,
          timeline.transitionFrames,
        )}
        fps={timeline.fps}
        width={timeline.width}
        height={timeline.height}
      />
    </>
  );
};
