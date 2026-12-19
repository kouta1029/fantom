import React from "react";
import {AbsoluteFill, interpolate, staticFile, useCurrentFrame} from "remotion";
import {Video} from "@remotion/media";
import {TransitionSeries, linearTiming} from "@remotion/transitions";
import {fade} from "@remotion/transitions/fade";
import type {
  AssetRef,
  ClipRef,
  VideoSequenceSceneData,
} from "../types/timeline";
import {PlaceholderAsset} from "./PlaceholderAsset";

/**
 * One clip with an animated shallow zoom (scaleFrom -> scaleTo around
 * `origin`). Summit clip: 1.05 -> 1.09, origin "50% 85%" so the pyramid
 * base stays in frame. useCurrentFrame() is local to the enclosing
 * TransitionSeries.Sequence.
 */
const ClipLayer: React.FC<{
  clip: ClipRef;
  asset: AssetRef | undefined;
  fps: number;
}> = ({clip, asset, fps}) => {
  const frame = useCurrentFrame();
  if (!asset || asset.status === "missing") {
    return <PlaceholderAsset label={clip.asset} />;
  }
  const last = Math.max(1, clip.durationInFrames - 1);
  const scale = interpolate(frame, [0, last], [clip.scaleFrom, clip.scaleTo], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill style={{backgroundColor: "#000", overflow: "hidden"}}>
      <Video
        src={staticFile(clip.src)}
        muted
        objectFit="cover"
        trimBefore={Math.round(clip.startFromSec * fps)}
        playbackRate={clip.playbackRate}
        style={{
          width: "100%",
          height: "100%",
          objectPosition: "50% 50%",
          transformOrigin: clip.origin,
          transform: scale !== 1 ? `scale(${scale})` : undefined,
        }}
      />
    </AbsoluteFill>
  );
};

/**
 * Scene 01 (900f): reveal 308f -> 15f fade -> tiltup 315f -> 15f fade ->
 * summit 307f. Gross 930f - 2x15f crossfades = 900f (30.0s). The public
 * tiltup/summit files are longer (12.0s/12.5s); durationInFrames trims
 * playback, so no frozen tail is exposed.
 */
export const VideoClipScene: React.FC<{
  scene: VideoSequenceSceneData;
  assets: Record<string, AssetRef>;
  fps: number;
}> = ({scene, assets, fps}) => (
  <AbsoluteFill style={{backgroundColor: "#000"}}>
    <TransitionSeries>
      {scene.clips.map((clip, i) => (
        <React.Fragment key={clip.asset}>
          {i > 0 ? (
            <TransitionSeries.Transition
              presentation={fade()}
              timing={linearTiming({
                durationInFrames: scene.clipCrossfadeFrames,
              })}
            />
          ) : null}
          <TransitionSeries.Sequence durationInFrames={clip.durationInFrames}>
            <ClipLayer clip={clip} asset={assets[clip.asset]} fps={fps} />
          </TransitionSeries.Sequence>
        </React.Fragment>
      ))}
    </TransitionSeries>
  </AbsoluteFill>
);
