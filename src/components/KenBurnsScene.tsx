import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import type {AssetRef, KenBurnsSceneData} from "../types/timeline";
import {PlaceholderAsset} from "./PlaceholderAsset";

const stemOf = (src: string): string =>
  src.split("/").pop()?.replace(/\.[^.]+$/, "") ?? src;

/**
 * Slow zoom/pan still scene (compare / office / dusk).
 * scaleFrom -> scaleTo (scene_04 zooms out 1.06 -> 1.01); panX/panY are
 * the total displacement in px, centred (-pan/2 -> +pan/2) and clamped
 * to the overscan margin of the current scale, so a scale of 1.0 with a
 * pan never exposes a black edge.
 */
export const KenBurnsScene: React.FC<{
  scene: KenBurnsSceneData;
  assets: Record<string, AssetRef>;
}> = ({scene, assets}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const last = Math.max(1, scene.durationInFrames - 1);
  const anim = (from: number, to: number) =>
    interpolate(frame, [0, last], [from, to], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  const scale = anim(scene.scaleFrom, scene.scaleTo);
  // CSS transform scale(s) translate(x,y): effective shift is s*x, and the
  // overscan margin is (s-1)*dim/2, so |x| <= (s-1)*dim/(2s).
  const marginX = Math.max(0, ((scale - 1) / scale) * (width / 2));
  const marginY = Math.max(0, ((scale - 1) / scale) * (height / 2));
  const clamp = (v: number, m: number) => Math.min(m, Math.max(-m, v));
  const x = clamp(anim(-scene.panX / 2, scene.panX / 2), marginX);
  const y = clamp(anim(-scene.panY / 2, scene.panY / 2), marginY);
  const asset = assets[stemOf(scene.src)];

  if (!asset || asset.status === "missing") {
    return <PlaceholderAsset label={stemOf(scene.src)} />;
  }

  return (
    <AbsoluteFill style={{backgroundColor: "#000", overflow: "hidden"}}>
      <Img
        src={staticFile(scene.src)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${scale}) translate(${x}px, ${y}px)`,
        }}
      />
    </AbsoluteFill>
  );
};
