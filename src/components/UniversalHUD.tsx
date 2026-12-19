import React from "react";
import {interpolate, useCurrentFrame} from "remotion";
import type {HudText} from "../types/timeline";

/**
 * Top-left HUD: small eyebrow line + large title line on a dark plate.
 * Position left:112px / top:64px keeps text inside the EBU R95 title-safe
 * area for 1920x1080. Rendered above the film grade (never colour-graded).
 * Expects to be mounted inside a <Sequence> spanning its scene, so
 * useCurrentFrame() is scene-local.
 *
 * Plate opacity comes from hud.tone: bright-sky scenes use
 * filmGrade.hudPlateOpacityBright (0.76), dark scenes
 * hudPlateOpacityDark (0.55), over rgba(8,12,18) + backdrop blur(8px).
 */
export const UniversalHUD: React.FC<{
  hud: HudText;
  durationInFrames: number;
  plateOpacityBright: number;
  plateOpacityDark: number;
}> = ({hud, durationInFrames, plateOpacityBright, plateOpacityDark}) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(
    frame,
    [0, 18, Math.max(19, durationInFrames - 18), durationInFrames],
    [0, 1, 1, 0],
    {extrapolateLeft: "clamp", extrapolateRight: "clamp"},
  );
  const rise = interpolate(frame, [0, 18], [14, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const plateOpacity =
    hud.tone === "bright" ? plateOpacityBright : plateOpacityDark;

  return (
    <div
      style={{
        position: "absolute",
        left: 112,
        top: 64,
        opacity,
        transform: `translateY(${rise}px)`,
        color: "#f5f1e6",
        fontFamily: "Helvetica, Arial, sans-serif",
        pointerEvents: "none",
        backgroundColor: `rgba(8, 12, 18, ${plateOpacity})`,
        backdropFilter: "blur(8px)",
        WebkitBackdropFilter: "blur(8px)",
        padding: "26px 34px 30px 30px",
        borderRadius: 6,
      }}
    >
      <div
        style={{
          width: 56,
          height: 4,
          backgroundColor: "#d8a24a",
          marginBottom: 18,
          boxShadow: "0 2px 10px rgba(0,0,0,0.6)",
        }}
      />
      <div
        style={{
          fontSize: 28,
          fontWeight: 600,
          letterSpacing: 5,
          whiteSpace: "nowrap",
          color: "#e8c98a",
          textShadow: "0 1px 10px rgba(0, 0, 0, 0.85)",
        }}
      >
        {hud.eyebrow}
      </div>
      <div
        style={{
          fontSize: 44,
          fontWeight: 700,
          letterSpacing: 7,
          marginTop: 10,
          whiteSpace: "nowrap",
          textShadow: "0 1px 10px rgba(0, 0, 0, 0.85)",
        }}
      >
        {hud.title}
      </div>
    </div>
  );
};
