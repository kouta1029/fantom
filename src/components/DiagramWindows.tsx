import React from "react";
import {
  AbsoluteFill,
  Sequence,
  interpolate,
  useCurrentFrame,
} from "remotion";
import type {ChapterSceneData, HudWindow} from "../types/timeline";
import {ConicalSectionHud} from "./ConicalSectionHud";
import {ZoningHud} from "./ZoningHud";
import {VerticalFlowHud} from "./VerticalFlowHud";
import {LifeSupportHud} from "./LifeSupportHud";

/**
 * Hybrid diagram scheduling (2026-12-21): scenes carry hudWindows
 * (chapter-relative seconds); outside every window the mode is "none"
 * (picture only). "full" windows darken the background photo to
 * roughly brightness 0.35 and centre a large staged SVG; "overlay"
 * windows are short side HUDs that exit with opacity + 10px slide
 * (handled inside each HUD component).
 */

export const collectHudWindows = (scenes: ChapterSceneData[]): HudWindow[] =>
  scenes.flatMap((scene) => scene.hudWindows ?? []);

/** True while a "full" diagram window is on screen (used to suppress
 * the top-left scene HUD plate so the diagram owns the frame). */
export const isFullDiagramActive = (
  scenes: ChapterSceneData[],
  frame: number,
  fps: number,
): boolean =>
  collectHudWindows(scenes).some(
    (w) =>
      w.mode === "full" &&
      frame >= Math.round(w.fromSec * fps) &&
      frame < Math.round(w.toSec * fps),
  );

/** Dark backdrop for full mode: fades in/out over 24f, peak alpha
 * 0.68 over the graded picture (~brightness 0.35 equivalent). */
const FullDiagramBackdrop: React.FC<{durationInFrames: number}> = ({
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(
    frame,
    [0, 24, Math.max(25, durationInFrames - 24), durationInFrames],
    [0, 0.68, 0.68, 0],
    {extrapolateLeft: "clamp", extrapolateRight: "clamp"},
  );
  return (
    <AbsoluteFill
      style={{backgroundColor: "#04080e", opacity, pointerEvents: "none"}}
    />
  );
};

const DiagramForWindow: React.FC<{window: HudWindow; durationInFrames: number}> = ({
  window: w,
  durationInFrames,
}) => {
  switch (w.component) {
    case "section":
      return (
        <ConicalSectionHud
          durationInFrames={durationInFrames}
          phase={w.phase ?? 1}
          mode={w.mode}
        />
      );
    case "zoning":
      return <ZoningHud durationInFrames={durationInFrames} mode={w.mode} />;
    case "flow":
      return (
        <VerticalFlowHud durationInFrames={durationInFrames} mode={w.mode} />
      );
    case "life":
      return (
        <LifeSupportHud durationInFrames={durationInFrames} mode={w.mode} />
      );
  }
};

/** Renders every scheduled hudWindow of a chapter as its own Sequence. */
export const DiagramWindows: React.FC<{
  scenes: ChapterSceneData[];
  fps: number;
}> = ({scenes, fps}) => (
  <>
    {collectHudWindows(scenes).map((w, i) => {
      const from = Math.round(w.fromSec * fps);
      const dur = Math.max(1, Math.round(w.toSec * fps) - from);
      return (
        <Sequence
          key={`diagram-${i}-${w.component}-${w.fromSec}`}
          from={from}
          durationInFrames={dur}
          layout="none"
        >
          {w.mode === "full" ? (
            <FullDiagramBackdrop durationInFrames={dur} />
          ) : null}
          <DiagramForWindow window={w} durationInFrames={dur} />
        </Sequence>
      );
    })}
  </>
);
