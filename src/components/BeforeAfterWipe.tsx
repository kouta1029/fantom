import React from "react";
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame} from "remotion";
import type {AssetRef, BeforeAfterSceneData} from "../types/timeline";
import {PlaceholderAsset} from "./PlaceholderAsset";

const fullBleed: React.CSSProperties = {
  width: "100%",
  height: "100%",
  objectFit: "cover",
};

const Tag: React.FC<{text: string; side: "left" | "right"}> = ({text, side}) => (
  <div
    style={{
      position: "absolute",
      bottom: 64,
      [side]: 112,
      color: "#f5f1e6",
      fontFamily: "Helvetica, Arial, sans-serif",
      fontSize: 30,
      fontWeight: 700,
      letterSpacing: 6,
      textShadow: "0 2px 14px rgba(0,0,0,0.75)",
    }}
  >
    {text}
  </div>
);

/**
 * Scene 02: scene_02_before -> scene_02_after revealed by a white-line wipe
 * while scene progress runs from wipeStart (0.25) to wipeEnd (0.55).
 */
export const BeforeAfterWipe: React.FC<{
  scene: BeforeAfterSceneData;
  assets: Record<string, AssetRef>;
}> = ({scene, assets}) => {
  const frame = useCurrentFrame();
  const progress = frame / Math.max(1, scene.durationInFrames - 1);
  const wipe = interpolate(progress, [scene.wipeStart, scene.wipeEnd], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const lineOpacity = interpolate(
    progress,
    [scene.wipeStart - 0.03, scene.wipeStart, scene.wipeEnd, scene.wipeEnd + 0.04],
    [0, 1, 1, 0],
    {extrapolateLeft: "clamp", extrapolateRight: "clamp"},
  );
  const before = assets[scene.beforeAsset];
  const after = assets[scene.afterAsset];

  return (
    <AbsoluteFill style={{backgroundColor: "#000", overflow: "hidden"}}>
      {before && before.status !== "missing" ? (
        <Img src={staticFile(before.path)} style={fullBleed} />
      ) : (
        <PlaceholderAsset label={scene.beforeAsset} />
      )}
      <AbsoluteFill
        style={{clipPath: `inset(0 ${(1 - wipe) * 100}% 0 0)`}}
      >
        {after && after.status !== "missing" ? (
          <Img src={staticFile(after.path)} style={fullBleed} />
        ) : (
          <PlaceholderAsset label={scene.afterAsset} />
        )}
      </AbsoluteFill>
      <div
        style={{
          position: "absolute",
          top: 0,
          bottom: 0,
          left: `${wipe * 100}%`,
          width: 4,
          marginLeft: -2,
          backgroundColor: "#ffffff",
          boxShadow: "0 0 24px rgba(255,255,255,0.9)",
          opacity: lineOpacity,
        }}
      />
      <Tag text="BEFORE" side="right" />
      <Tag text="AFTER" side="left" />
    </AbsoluteFill>
  );
};
