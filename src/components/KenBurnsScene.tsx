import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import {TransitionSeries, linearTiming} from "@remotion/transitions";
import {fade} from "@remotion/transitions/fade";
import type {
  AssetRef,
  ChapterSceneData,
  KenBurnsSceneData,
  SubCutData,
} from "../types/timeline";
import {PlaceholderAsset} from "./PlaceholderAsset";

const stemOf = (src: string): string =>
  src.split("/").pop()?.replace(/\.[^.]+$/, "") ?? src;

interface Move {
  durationInFrames: number;
  scaleFrom: number;
  scaleTo: number;
  panX: number;
  panY: number;
  origin?: string;
}

/** One kenburns move over a still. Pan is centred (-pan/2 -> +pan/2)
 * and clamped to the overscan margin of the current scale, so a scale
 * of 1.0 with a pan never exposes a black edge. */
const KenBurnsMove: React.FC<{src: string; move: Move}> = ({src, move}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const last = Math.max(1, move.durationInFrames - 1);
  const anim = (from: number, to: number) =>
    interpolate(frame, [0, last], [from, to], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  const scale = anim(move.scaleFrom, move.scaleTo);
  // CSS transform scale(s) translate(x,y): effective shift is s*x, and the
  // overscan margin is (s-1)*dim/2, so |x| <= (s-1)*dim/(2s).
  const marginX = Math.max(0, ((scale - 1) / scale) * (width / 2));
  const marginY = Math.max(0, ((scale - 1) / scale) * (height / 2));
  const clamp = (v: number, m: number) => Math.min(m, Math.max(-m, v));
  const x = clamp(anim(-move.panX / 2, move.panX / 2), marginX);
  const y = clamp(anim(-move.panY / 2, move.panY / 2), marginY);

  return (
    <AbsoluteFill style={{backgroundColor: "#000", overflow: "hidden"}}>
      <Img
        src={staticFile(src)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${scale}) translate(${x}px, ${y}px)`,
          transformOrigin: move.origin ?? "50% 50%",
        }}
      />
    </AbsoluteFill>
  );
};

/**
 * Slow zoom/pan still scene (compare / office / dusk).
 * scaleFrom -> scaleTo (scene_04 zooms out 1.06 -> 1.01).
 * Chapter scenes may instead carry subCuts (10-15s moves on the same
 * still, 15f crossfades, gross durations pre-compensated in
 * timeline.json so the net scene duration is unchanged).
 */
export const KenBurnsScene: React.FC<{
  scene: KenBurnsSceneData | ChapterSceneData;
  assets: Record<string, AssetRef>;
}> = ({scene, assets}) => {
  const asset = assets[stemOf(scene.src)];
  if (!asset || asset.status === "missing") {
    return <PlaceholderAsset label={stemOf(scene.src)} />;
  }

  const subCuts: SubCutData[] | undefined =
    "subCuts" in scene ? scene.subCuts : undefined;
  if (subCuts && subCuts.length > 1) {
    return (
      <TransitionSeries>
        {subCuts.map((cut, i) => (
          <React.Fragment key={i}>
            {i > 0 ? (
              <TransitionSeries.Transition
                presentation={fade()}
                timing={linearTiming({durationInFrames: 15})}
              />
            ) : null}
            <TransitionSeries.Sequence durationInFrames={cut.durationInFrames}>
              <KenBurnsMove src={scene.src} move={cut} />
            </TransitionSeries.Sequence>
          </React.Fragment>
        ))}
      </TransitionSeries>
    );
  }

  return <KenBurnsMove src={scene.src} move={scene} />;
};
