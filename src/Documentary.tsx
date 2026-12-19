import React from "react";
import {AbsoluteFill, Sequence, staticFile} from "remotion";
import {Audio} from "@remotion/media";
import {TransitionSeries, linearTiming} from "@remotion/transitions";
import {fade} from "@remotion/transitions/fade";
import timelineJson from "./data/timeline.json";
import type {Language, SceneData, Timeline} from "./types/timeline";
import {duckedBgmVolume, netFrames, sceneStartFrames} from "./utils/timing";
import {BeforeAfterWipe} from "./components/BeforeAfterWipe";
import {FilmGradeOverlay} from "./components/FilmGradeOverlay";
import {KenBurnsScene} from "./components/KenBurnsScene";
import {UniversalHUD} from "./components/UniversalHUD";
import {VideoClipScene} from "./components/VideoClipScene";

export const timeline = timelineJson as Timeline;

export type DocumentaryProps = {
  language: Language;
} & Record<string, unknown>;

const SceneLayer: React.FC<{scene: SceneData}> = ({scene}) => {
  switch (scene.kind) {
    case "videoClip":
      return <VideoClipScene scene={scene} assets={timeline.assets} />;
    case "beforeAfterWipe":
      return <BeforeAfterWipe scene={scene} assets={timeline.assets} />;
    case "kenBurns":
      return <KenBurnsScene scene={scene} assets={timeline.assets} />;
  }
};

/**
 * 『X-Seed 4000』intro: 5 scenes, gross 2760f, 4 x 15f fade overlaps,
 * net 2700f = 90.00s @ 30fps. All timing/HUD/audio data is JSON-driven
 * (src/data/timeline.json, refreshed by scripts/prep_assets.py).
 *
 * Layer order: colour-graded scenes -> film grade overlay -> HUD (ungraded).
 */
export const Documentary: React.FC<DocumentaryProps> = ({language}) => {
  const {scenes, transitionFrames, filmGrade, audio} = timeline;
  const starts = sceneStartFrames(scenes, transitionFrames);
  const total = netFrames(scenes, transitionFrames);
  const narration = language === "en" ? audio.narrationEn : audio.narrationJa;

  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      {/* Scene layer: overall colour grade applies here only. */}
      <AbsoluteFill
        style={{
          filter:
            `contrast(${filmGrade.contrast}) saturate(${filmGrade.saturate}) ` +
            `brightness(${filmGrade.brightness}) sepia(${filmGrade.sepia})`,
        }}
      >
        <TransitionSeries>
          {scenes.map((scene, i) => (
            <React.Fragment key={scene.id}>
              {i > 0 ? (
                <TransitionSeries.Transition
                  presentation={fade()}
                  timing={linearTiming({durationInFrames: transitionFrames})}
                />
              ) : null}
              <TransitionSeries.Sequence durationInFrames={scene.durationInFrames}>
                <SceneLayer scene={scene} />
              </TransitionSeries.Sequence>
            </React.Fragment>
          ))}
        </TransitionSeries>
      </AbsoluteFill>

      <FilmGradeOverlay
        vignetteStrength={filmGrade.vignetteStrength}
        grainOpacity={filmGrade.grainOpacity}
      />

      {/* HUD layer: separated from the grade, one Sequence per scene. */}
      {scenes.map((scene, i) => {
        const from = starts[i];
        const until = i + 1 < scenes.length ? starts[i + 1] : total;
        return (
          <Sequence
            key={`hud-${scene.id}`}
            from={from}
            durationInFrames={until - from}
            layout="none"
          >
            <UniversalHUD hud={scene.hud} durationInFrames={until - from} />
          </Sequence>
        );
      })}

      {/* Audio: narration (ja/en), ducked BGM, bay-wind SFX at the open. */}
      {narration.status !== "missing" ? (
        <Audio src={staticFile(narration.path)} />
      ) : null}
      {audio.bgm.status !== "missing" ? (
        <Audio
          src={staticFile(audio.bgm.path)}
          loop
          volume={(frame) =>
            duckedBgmVolume(
              frame,
              timeline.fps,
              narration.segments,
              audio.ducking.baseVolume,
              audio.ducking.duckedRatio,
              audio.ducking.rampSec,
            )
          }
        />
      ) : null}
      {audio.bayWind.status !== "missing" ? (
        <Sequence
          from={audio.bayWind.startFrame}
          durationInFrames={audio.bayWind.durationInFrames}
          layout="none"
        >
          <Audio src={staticFile(audio.bayWind.path)} />
        </Sequence>
      ) : null}
    </AbsoluteFill>
  );
};
