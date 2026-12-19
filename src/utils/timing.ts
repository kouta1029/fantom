import type {AudioDucking, SceneData} from "../types/timeline";

/** Sum of scene durations before transition overlaps are subtracted. */
export const grossFrames = (scenes: SceneData[]): number =>
  scenes.reduce((sum, s) => sum + s.durationInFrames, 0);

/**
 * Net composition length: each of the (scenes.length - 1) transitions
 * overlaps the neighbouring scenes by `transitionFrames`.
 * ep01: 900+525+465+450+420 = 2760 gross - 4 * 15 = 2700 net (90.00s @ 30fps).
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
 * BGM volume at a given composition frame, ducked under narration speech
 * segments (seconds, from silencedetect in prep). bgmBaseGain outside
 * speech, bgmDuckGain while speaking, linear attack/release ramps in
 * frames. Disabled or empty segments (placeholder narration) -> constant
 * bgmBaseGain.
 */
export const duckedBgmVolume = (
  frame: number,
  fps: number,
  ducking: AudioDucking,
  language: "ja" | "en",
): number => {
  const segments = language === "en" ? ducking.segmentsEn : ducking.segments;
  if (!ducking.enabled || segments.length === 0) {
    return ducking.bgmBaseGain;
  }
  const t = frame / fps;
  const attack = Math.max(1, ducking.attackFrames) / fps;
  const release = Math.max(1, ducking.releaseFrames) / fps;
  let duckAmount = 0;
  for (const seg of segments) {
    const fadeIn = clamp01((t - (seg.startSec - attack)) / attack);
    const fadeOut = clamp01((seg.endSec + release - t) / release);
    duckAmount = Math.max(duckAmount, Math.min(fadeIn, fadeOut));
  }
  return (
    ducking.bgmBaseGain +
    (ducking.bgmDuckGain - ducking.bgmBaseGain) * duckAmount
  );
};
