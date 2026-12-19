import React from "react";
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame} from "remotion";
import type {AssetRef, KenBurnsSceneData} from "../types/timeline";
import {PlaceholderAsset} from "./PlaceholderAsset";

/**
 * Slow zoom/pan still scene (compare / office / dusk).
 * Base scale is always >= 1.08 so panning never exposes black edges.
 */
export const KenBurnsScene: React.FC<{
  scene: KenBurnsSceneData;
  assets: Record<string, AssetRef>;
}> = ({scene, assets}) => {
  const frame = useCurrentFrame();
  const last = Math.max(1, scene.durationInFrames - 1);
  const kb = scene.kenBurns;
  const scale = interpolate(frame, [0, last], [kb.fromScale, kb.toScale], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const x = interpolate(frame, [0, last], [kb.fromX, kb.toX], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const y = interpolate(frame, [0, last], [kb.fromY, kb.toY], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const asset = assets[scene.asset];

  if (!asset || asset.status === "missing") {
    return <PlaceholderAsset label={scene.asset} />;
  }

  return (
    <AbsoluteFill style={{backgroundColor: "#000", overflow: "hidden"}}>
      <Img
        src={staticFile(asset.path)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${Math.max(1.08, scale)}) translate(${x}px, ${y}px)`,
        }}
      />
    </AbsoluteFill>
  );
};
