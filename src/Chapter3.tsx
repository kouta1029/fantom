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
 * Chapter 3 (10:00-15:00 in the full video, 300s standalone) SCAFFOLD.
 * No script / narration / dedicated stills exist yet (2026-12-21):
 * scenes reuse existing stills (blueprint / truss / clouds / caisson /
 * dusk / mist) as clearly-documented placeholders, audio is the
 * seamless bgmLoop only (narrationJa status "placeholder", no track
 * rendered until status becomes "real"). Structure is final-shape:
 * 6 scenes, slots 45/50/60/55/50/40s, gross frames
 * 1365/1515/1815/1665/1515/1200, 5 x 15f fades, net 9000f.
 * Hybrid diagram windows (chapter-relative seconds): VerticalFlowHud
 * full 2.5-15s (after the title card), overlay 60-72s; LifeSupportHud
 * full 160-175s, overlay 210-225s; none 265-300s into Chapter 4.
 * Missing assets to supply: chapter 3 script, narration WAVs
 * (ch03_01..06), dedicated stills, then prep offsets/segments.
 */
export const Chapter3: React.FC = () => {
  const {chapter3, transitionFrames, filmGrade, audio} = timeline;
  const scenes = chapter3.scenes;
  const starts = sceneStartFrames(scenes, transitionFrames);
  const total = netFrames(scenes, transitionFrames);
  const frame = useCurrentFrame();

  const titleOpacity = interpolate(frame, [0, 15, 45, 75], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const endFade = interpolate(frame, [total - 150, total], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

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

      <DiagramWindows scenes={scenes} fps={timeline.fps} />

      {/* Chapter title card over the head silence. */}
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
            {chapter3.title}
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
            {chapter3.subtitle}
          </div>
        </div>
      </AbsoluteFill>

      {/* Fade to black over the last 5s into Chapter 4. */}
      <AbsoluteFill
        style={{backgroundColor: "#000", opacity: endFade, pointerEvents: "none"}}
      />

      {chapter3.audio.narrationJa.status === "real" ? (
        <Audio src={staticFile(chapter3.audio.narrationJa.path)} />
      ) : null}
      {audio.bgmLoop.status !== "missing" ? (
        <Audio
          src={staticFile(audio.bgmLoop.path)}
          loop
          volume={(f) =>
            duckedBgmVolume(f, timeline.fps, chapter3.audioDucking, "ja")
          }
        />
      ) : null}
    </AbsoluteFill>
  );
};
