import type {NarrationSegment, SceneData} from "../types/timeline";

/** Sum of scene durations before transition overlaps are subtracted. */
export const grossFrames = (scenes: SceneData[]): number =>
  scenes.reduce((sum, s) => sum + s.durationInFrames, 0);

/**
 * Net composition length: each of the (scenes.length - 1) transitions
 * overlaps the neighbouring scenes by `transitionFrames`.
 * ep01: 2760 gross - 4 * 15 = 2700 net (90.00s @ 30fps).
 */
export const netFrames = (
  scenes: SceneData[],
  transitionFrames: number,
): number =>
  grossFrames(scenes) - Math.max(0, scenes.length - 1) * transitionFrames;

/** Net start frame of each scene, accounting for transition overlaps. */
export const sceneStartFrames = (
  scenes: SceneData[],
  transitionFrames: number,
): number[] => {
  const starts: number[] = [];
  let cursor = 0;
  scenes.forEach((scene, i) => {
    starts.push(cursor);
    cursor += scene.durationInFrames;
    if (i < scenes.length - 1) {
      cursor -= transitionFrames;
    }
  });
  return starts;
};

export const framesToSeconds = (frames: number, fps: number): number =>
  frames / fps;

export const secondsToFrames = (seconds: number, fps: number): number =>
  Math.round(seconds * fps);

const clamp01 = (v: number): number => Math.min(1, Math.max(0, v));

/**
 * BGM volume at a given composition frame: `fullVolume` outside narration,
 * `duckedVolume` while a narration segment is active, with linear ramps of
 * `rampFrames` on both sides of every segment.
 */
export const duckedBgmVolume = (
  frame: number,
  segments: NarrationSegment[],
  fullVolume: number,
  duckedVolume: number,
  rampFrames: number,
): number => {
  let duckAmount = 0;
  for (const seg of segments) {
    const fadeIn = clamp01((frame - (seg.startFrame - rampFrames)) / rampFrames);
    const fadeOut = clamp01(((seg.endFrame + rampFrames) - frame) / rampFrames);
    duckAmount = Math.max(duckAmount, Math.min(fadeIn, fadeOut));
  }
  return fullVolume + (duckedVolume - fullVolume) * duckAmount;
};
