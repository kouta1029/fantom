import React from "react";
import {interpolate, useCurrentFrame} from "remotion";
import type {HudText} from "../types/timeline";

/**
 * Top-left HUD: English line + numeric line.
 * Position left:112px / top:64px keeps text inside the EBU R95 title-safe
 * area for 1920x1080. Rendered above the film grade (never colour-graded).
 * Expects to be mounted inside a <Sequence> spanning its scene, so
 * useCurrentFrame() is scene-local.
 */
export const UniversalHUD: React.FC<{
  hud: HudText;
  durationInFrames: number;
}> = ({hud, durationInFrames}) => {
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
          fontSize: 44,
          fontWeight: 700,
          letterSpacing: 7,
          textShadow: "0 2px 16px rgba(0,0,0,0.8)",
        }}
      >
        {hud.line1}
      </div>
      <div
        style={{
          fontSize: 32,
          fontWeight: 500,
          letterSpacing: 4,
          marginTop: 10,
          opacity: 0.92,
          textShadow: "0 2px 16px rgba(0,0,0,0.8)",
        }}
      >
        {hud.line2}
      </div>
    </div>
  );
};
