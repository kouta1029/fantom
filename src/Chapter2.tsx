import React from "react";
import {
  AbsoluteFill,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import {Audio} from "@remotion/media";
import {TransitionSeries, linearTiming} from "@remotion/transitions";
import {fade} from "@remotion/transitions/fade";
import {timeline} from "./Documentary";
import {duckedBgmVolume, netFrames, sceneStartFrames} from "./utils/timing";
import {FilmGradeOverlay} from "./components/FilmGradeOverlay";
import {KenBurnsScene} from "./components/KenBurnsScene";
import {
  DiagramWindows,
  isFullDiagramActive,
} from "./components/DiagramWindows";
import {UniversalHUD} from "./components/UniversalHUD";

/**
 * Chapter 2 (5:00-10:00 in the full video, 300s standalone): 6 kenburns
 * scenes with 10-15s sub-cuts, gross frames
 * 1215/1665/1665/1815/1665/1050 = 9075 (slots 40/55/55/60/55/35s +
 * 15f transition headroom on all but the last), 5 x 15f fade overlaps,
 * net 9000f = 300.00s @ 30fps. Narration V2 (1,501 chars, speech
 * 249.59s) assembled by prep at chapter offsets 1.5/40/95/150/210/265s;
 * BGM is the intro 90s asset looped, ducked by
 * chapter2.audioDucking.segments. Section 01 has no dedicated still:
 * the blueprint detail image (ch02_05) is reused darkened by the title
 * card background. Diagrams use the hybrid 3-mode schedule
 * (scene.hudWindows, chapter-relative seconds): section full 8-20s,
 * section overlay 55-67s / 110-122s, zoning overlay 168-186s
 * (clouds peak only); none after 210s (wind/material + blueprint
 * tail are picture-only). BGM is the seamless bgmLoop asset.
 * Speech ends 289.529s (verified: last segment ends 289.477s, tail
 * decays, no truncation); picture fades to black over 295-300s into
 * Chapter 3 (BGM keeps playing).
 */
export const Chapter2: React.FC = () => {
  const {chapter2, transitionFrames, filmGrade, audio} = timeline;
  const scenes = chapter2.scenes;
  const starts = sceneStartFrames(scenes, transitionFrames);
  const total = netFrames(scenes, transitionFrames);
  const frame = useCurrentFrame();

  const titleOpacity = interpolate(frame, [0, 15, 45, 75], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const endFade = interpolate(
    frame,
    [total - 150, total],
    [0, 1],
    {extrapolateLeft: "clamp", extrapolateRight: "clamp"},
  );

  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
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
                <KenBurnsScene scene={scene} assets={timeline.assets} />
              </TransitionSeries.Sequence>
            </React.Fragment>
          ))}
        </TransitionSeries>
      </AbsoluteFill>

      <FilmGradeOverlay
        vignetteStrength={filmGrade.vignetteStrength}
        grainOpacity={filmGrade.grainOpacity}
      />

      {!isFullDiagramActive(scenes, frame, timeline.fps)
        ? scenes.map((scene, i) => {
            // Scene 1 HUD waits for the title card to clear (75f).
        const from = starts[i] + (i === 0 ? 75 : 0);
        const until = i + 1 < scenes.length ? starts[i + 1] : total;
        const dur = until - from;
        return (
          <Sequence
            key={`hud-${scene.id}`}
            from={from}
            durationInFrames={dur}
            layout="none"
          >
            <UniversalHUD
              hud={scene.hud}
              durationInFrames={dur}
              plateOpacityBright={filmGrade.hudPlateOpacityBright}
              plateOpacityDark={filmGrade.hudPlateOpacityDark}
            />
          </Sequence>
            );
          })
        : null}

      {/* Hybrid diagram windows; full mode covers the scene HUD plate
          via the dark backdrop + centred diagram. */}
      <DiagramWindows scenes={scenes} fps={timeline.fps} />

      {/* Chapter title card over the 1.5s head silence. */}
      <AbsoluteFill
        style={{
          opacity: titleOpacity,
          alignItems: "center",
          justifyContent: "center",
          pointerEvents: "none",
        }}
      >
        <div
          style={{
            backgroundColor: "rgba(8, 12, 18, 0.76)",
            backdropFilter: "blur(8px)",
            WebkitBackdropFilter: "blur(8px)",
            borderRadius: 6,
            padding: "44px 72px 50px",
            textAlign: "center",
            color: "#F1F5F9",
            fontFamily:
              '"Hiragino Kaku Gothic ProN", "Noto Sans JP", Helvetica, Arial, sans-serif',
          }}
        >
          <div
            style={{
              fontSize: 34,
              fontWeight: 600,
              letterSpacing: 14,
              color: "#e8c98a",
              textShadow: "0 1px 10px rgba(0, 0, 0, 0.85)",
            }}
          >
            {chapter2.title}
          </div>
          <div
            style={{
              fontSize: 52,
              fontWeight: 700,
              letterSpacing: 6,
              marginTop: 18,
              textShadow: "0 1px 10px rgba(0, 0, 0, 0.85)",
              whiteSpace: "nowrap",
            }}
          >
            {chapter2.subtitle}
          </div>
        </div>
      </AbsoluteFill>

      {/* Fade to black over 295-300s into Chapter 3. */}
      <AbsoluteFill
        style={{backgroundColor: "#000", opacity: endFade, pointerEvents: "none"}}
      />

      {chapter2.audio.narrationJa.status !== "missing" ? (
        <Audio src={staticFile(chapter2.audio.narrationJa.path)} />
      ) : null}
      {audio.bgmLoop.status !== "missing" ? (
        <Audio
          src={staticFile(audio.bgmLoop.path)}
          loop
          volume={(f) =>
            duckedBgmVolume(f, timeline.fps, chapter2.audioDucking, "ja")
          }
        />
      ) : null}
    </AbsoluteFill>
  );
};
