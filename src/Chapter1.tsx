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
import {TimelineHud} from "./components/TimelineHud";
import {TokyoBayOverlayHud} from "./components/TokyoBayOverlayHud";
import {UniversalHUD} from "./components/UniversalHUD";

/**
 * Chapter 1 (1:30-5:00 in the full video, 210s standalone): 6 kenburns
 * scenes, gross frames 465/1065/1215/1365/1365/900 = 6375 (slot
 * durations 15/35/40/45/45/30s + 15f transition headroom on all but
 * the last), 5 x 15f fade overlaps, net 6300f = 210.00s @ 30fps.
 * Narration V4 assembled by prep at chapter offsets
 * 1.5/17.981/50.328/90/135/180s; BGM is the seamless bgmLoop asset
 * (prep-derived steady-section loop; intro keeps the 90s arc asset),
 * ducked by chapter1.audioDucking.segments. Chapter title card over
 * the 1.5s head silence; fade to black over the last 0.9s tail
 * (speech ends 209.087s) into Chapter 2.
 */
export const Chapter1: React.FC = () => {
  const {chapter1, transitionFrames, filmGrade, audio} = timeline;
  const scenes = chapter1.scenes;
  const starts = sceneStartFrames(scenes, transitionFrames);
  const total = netFrames(scenes, transitionFrames);
  const frame = useCurrentFrame();

  const titleOpacity = interpolate(frame, [0, 15, 45, 75], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const endFade = interpolate(
    frame,
    [total - 27, total],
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

      {scenes.map((scene, i) => {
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
            {scene.hudOverlay === "timeline" ? (
              <TimelineHud durationInFrames={dur} />
            ) : null}
            {scene.hudOverlay === "bay" ? (
              <TokyoBayOverlayHud
                durationInFrames={dur}
                variant={scene.id === "ch01_05" ? "second" : "first"}
              />
            ) : null}
          </Sequence>
        );
      })}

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
            {chapter1.title}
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
            {chapter1.subtitle}
          </div>
        </div>
      </AbsoluteFill>

      {/* Fade to black over the 0.9s tail into Chapter 2. */}
      <AbsoluteFill
        style={{backgroundColor: "#000", opacity: endFade, pointerEvents: "none"}}
      />

      {chapter1.audio.narrationJa.status !== "missing" ? (
        <Audio src={staticFile(chapter1.audio.narrationJa.path)} />
      ) : null}
      {audio.bgmLoop.status !== "missing" ? (
        <Audio
          src={staticFile(audio.bgmLoop.path)}
          loop
          volume={(f) =>
            duckedBgmVolume(f, timeline.fps, chapter1.audioDucking, "ja")
          }
        />
      ) : null}
    </AbsoluteFill>
  );
};
