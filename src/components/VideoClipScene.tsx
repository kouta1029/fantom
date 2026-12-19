import React from "react";
import {AbsoluteFill, interpolate, staticFile, useCurrentFrame} from "remotion";
import {Video} from "@remotion/media";
import {TransitionSeries, linearTiming} from "@remotion/transitions";
import {fade} from "@remotion/transitions/fade";
import type {AssetRef, ClipRef, VideoClipSceneData} from "../types/timeline";
import {PlaceholderAsset} from "./PlaceholderAsset";

/**
 * One clip with optional crop. When the crop carries scaleFrom/scaleTo the
 * zoom is animated shallowly over the clip (heli clip: 1.08 -> 1.12,
 * origin centre-bottom so the pyramid base stays in frame, slight
 * rightward pan, Mt Fuji kept at left). Scale stays >= 1.08 and pan
 * within the overscan margin, so no black edges appear.
 * useCurrentFrame() is local to the enclosing TransitionSeries.Sequence.
 */
const ClipLayer: React.FC<{clip: ClipRef; asset: AssetRef | undefined}> = ({
  clip,
  asset,
}) => {
  const frame = useCurrentFrame();
  if (!asset || asset.status === "missing") {
    return <PlaceholderAsset label={clip.asset} />;
  }
  const crop = clip.crop;
  const last = Math.max(1, clip.durationInFrames - 1);
  const anim = (from: number, to: number) =>
    interpolate(frame, [0, last], [from, to], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  const scale = crop
    ? anim(crop.scaleFrom ?? crop.scale ?? 1, crop.scaleTo ?? crop.scale ?? 1)
    : 1;
  const tx = crop
    ? anim(
        crop.translateXFromPercent ?? crop.translateXPercent,
        crop.translateXToPercent ?? crop.translateXPercent,
      )
    : 0;
  const ty = crop
    ? anim(
        crop.translateYFromPercent ?? crop.translateYPercent,
        crop.translateYToPercent ?? crop.translateYPercent,
      )
    : 0;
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
          transformOrigin: crop?.transformOrigin ?? "center center",
          transform: crop
            ? `scale(${scale}) translate(${tx}%, ${ty}%)`
            : undefined,
        }}
      />
    </AbsoluteFill>
  );
};

/**
 * Scene 01: scene_01a_tiltup (360f) -> 15f fade -> scene_01b_summit (375f)
 * = 720f net. The summit/helicopter clip uses the shallow animated zoom
 * stored in timeline.json (base + Mt Fuji kept in frame; the full scale
 * comparison is scene_03's job).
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
