export type AssetStatus = "real" | "placeholder" | "missing";

export interface AssetRef {
  path: string;
  kind: "image" | "clip";
  status: AssetStatus;
  durationSeconds: number | null;
}

export interface AudioTrack {
  path: string;
  targetLufs: number;
  status: AssetStatus;
  durationSeconds: number | null;
}

export interface BgmTrack extends AudioTrack {}

/** Speech interval in seconds, from silencedetect in prep_assets.py. */
export interface SpeechSegment {
  startSec: number;
  endSec: number;
}

export interface NarrationTrack extends AudioTrack {
  /** Empty while narration is a placeholder -> ducking disabled. */
  segments: SpeechSegment[];
}

export interface Ducking {
  baseVolume: number;
  /** Volume multiplier while narration speaks (0.38 ~= -8.5 dB). */
  duckedRatio: number;
  rampSec: number;
}

export interface FilmGrade {
  contrast: number;
  saturate: number;
  brightness: number;
  sepia: number;
  vignetteStrength: number;
  grainOpacity: number;
}

export interface SfxTrack extends AudioTrack {
  startFrame: number;
  durationInFrames: number;
}

export interface HudText {
  line1: string;
  line2: string;
  /** HUD plate background opacity (0-1). Bright-sky scenes use ~0.78,
   * dark scenes ~0.55. Defaults to 0.75 in UniversalHUD. */
  plateOpacity?: number;
}

export interface CropParams {
  /** Static scale (legacy). Ignored when scaleFrom/scaleTo are set. */
  scale?: number;
  /** Animated shallow zoom over the clip duration. */
  scaleFrom?: number;
  scaleTo?: number;
  transformOrigin?: string;
  objectPosition: string;
  translateXPercent: number;
  translateYPercent: number;
  /** Pan endpoints (percent); fall back to translateX/YPercent. */
  translateXFromPercent?: number;
  translateXToPercent?: number;
  translateYFromPercent?: number;
  translateYToPercent?: number;
  note?: string;
}

export interface ClipRef {
  asset: string;
  durationInFrames: number;
  crop?: CropParams;
}

export interface KenBurnsParams {
  fromScale: number;
  toScale: number;
  fromX: number;
  toX: number;
  fromY: number;
  toY: number;
}

interface SceneBase {
  id: string;
  durationInFrames: number;
  hud: HudText;
}

export interface VideoClipSceneData extends SceneBase {
  kind: "videoClip";
  clips: ClipRef[];
  innerTransitionFrames: number;
}

export interface BeforeAfterSceneData extends SceneBase {
  kind: "beforeAfterWipe";
  beforeAsset: string;
  afterAsset: string;
  wipeStart: number;
  wipeEnd: number;
}

export interface KenBurnsSceneData extends SceneBase {
  kind: "kenBurns";
  asset: string;
  kenBurns: KenBurnsParams;
}

export type SceneData =
  | VideoClipSceneData
  | BeforeAfterSceneData
  | KenBurnsSceneData;

export interface Timeline {
  episode: string;
  title: string;
  series: string;
  width: number;
  height: number;
  fps: number;
  transitionFrames: number;
  grossFrames: number;
  netFrames: number;
  grossSeconds: number;
  netSeconds: number;
  scenes: SceneData[];
  filmGrade: FilmGrade;
  audio: {
    narrationJa: NarrationTrack;
    narrationEn: NarrationTrack;
    bgm: BgmTrack;
    bayWind: SfxTrack;
    ducking: Ducking;
  };
  assets: Record<string, AssetRef>;
}

export type Language = "ja" | "en";
