import React from "react";
import {AbsoluteFill, staticFile} from "remotion";
import {Video} from "@remotion/media";
import {TransitionSeries, linearTiming} from "@remotion/transitions";
import {fade} from "@remotion/transitions/fade";
import type {AssetRef, ClipRef, VideoClipSceneData} from "../types/timeline";
import {PlaceholderAsset} from "./PlaceholderAsset";

const ClipLayer: React.FC<{clip: ClipRef; asset: AssetRef | undefined}> = ({
  clip,
  asset,
}) => {
  if (!asset || asset.status === "missing") {
    return <PlaceholderAsset label={clip.asset} />;
  }
  const crop = clip.crop;
  return (
    <AbsoluteFill style={{backgroundColor: "#000", overflow: "hidden"}}>
      <Video
        src={staticFile(asset.path)}
        muted
        objectFit="cover"
        style={{
          width: "100%",
          height: "100%",
          objectPosition: crop?.objectPosition ?? "50% 50%",
          transform: crop
            ? `scale(${crop.scale}) translate(${crop.translateXPercent}%, ${crop.translateYPercent}%)`
            : undefined,
        }}
      />
    </AbsoluteFill>
  );
};

/**
 * Scene 01: scene_01a_tiltup (360f) -> 15f fade -> scene_01b_summit (375f)
 * = 720f net. The summit/helicopter clip is cropped toward the X-Seed 4000
 * subject via the crop params stored in timeline.json.
 */
export const VideoClipScene: React.FC<{
  scene: VideoClipSceneData;
  assets: Record<string, AssetRef>;
}> = ({scene, assets}) => (
  <AbsoluteFill style={{backgroundColor: "#000"}}>
    <TransitionSeries>
      {scene.clips.map((clip, i) => (
        <React.Fragment key={clip.asset}>
          {i > 0 ? (
            <TransitionSeries.Transition
              presentation={fade()}
              timing={linearTiming({
                durationInFrames: scene.innerTransitionFrames,
              })}
            />
          ) : null}
          <TransitionSeries.Sequence durationInFrames={clip.durationInFrames}>
            <ClipLayer clip={clip} asset={assets[clip.asset]} />
          </TransitionSeries.Sequence>
        </React.Fragment>
      ))}
    </TransitionSeries>
  </AbsoluteFill>
);
