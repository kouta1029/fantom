import type {SceneData, SpeechSegment} from "../types/timeline";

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
 * BGM volume at a given composition frame, ducked under the selected
 * narration's speech segments (seconds, from silencedetect in prep).
 * `baseVolume` outside speech, `baseVolume * duckedRatio` while speaking,
 * linear ramps of `rampSec` on both sides. Empty segments (placeholder
 * narration) -> constant baseVolume, ducking disabled.
 */
export const duckedBgmVolume = (
  frame: number,
  fps: number,
  segments: SpeechSegment[],
  baseVolume: number,
  duckedRatio: number,
  rampSec: number,
): number => {
  if (segments.length === 0) {
    return baseVolume;
  }
  const t = frame / fps;
  const ramp = Math.max(0.01, rampSec);
  let duckAmount = 0;
  for (const seg of segments) {
    const fadeIn = clamp01((t - (seg.startSec - ramp)) / ramp);
    const fadeOut = clamp01((seg.endSec + ramp - t) / ramp);
    duckAmount = Math.max(duckAmount, Math.min(fadeIn, fadeOut));
  }
  return baseVolume * (1 - (1 - duckedRatio) * duckAmount);
};
