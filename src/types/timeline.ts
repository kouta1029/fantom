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

export interface BgmTrack extends AudioTrack {
  duckedVolume: number;
  fullVolume: number;
  duckRampFrames: number;
}

export interface SfxTrack extends AudioTrack {
  startFrame: number;
  durationInFrames: number;
}

export interface HudText {
  line1: string;
  line2: string;
}

export interface CropParams {
  scale: number;
  objectPosition: string;
  translateXPercent: number;
  translateYPercent: number;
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

export interface NarrationSegment {
  id: string;
  startFrame: number;
  endFrame: number;
}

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
  narrationSegments: NarrationSegment[];
  audio: {
    narrationJa: AudioTrack;
    narrationEn: AudioTrack;
    bgm: BgmTrack;
    bayWind: SfxTrack;
  };
  assets: Record<string, AssetRef>;
}

export type Language = "ja" | "en";
