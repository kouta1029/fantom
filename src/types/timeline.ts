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

/**
 * BGM ducking under narration speech segments (prep silencedetect).
 * `segments` = ja (default), `segmentsEn` = en. Empty segments or
 * enabled=false -> constant bgmBaseGain.
 */
export interface AudioDucking {
  enabled: boolean;
  bgmBaseGain: number;
  bgmDuckGain: number;
  attackFrames: number;
  releaseFrames: number;
  segments: SpeechSegment[];
  segmentsEn: SpeechSegment[];
}

export interface FilmGrade {
  contrast: number;
  saturate: number;
  vignetteStrength: number;
  grainOpacity: number;
  /** HUD plate opacity for tone:"bright" scenes. */
  hudPlateOpacityBright: number;
  /** HUD plate opacity for tone:"dark" scenes. */
  hudPlateOpacityDark: number;
  brightness: number;
  sepia: number;
}

export interface SfxTrack extends AudioTrack {
  startFrame: number;
  durationInFrames: number;
}

export interface HudText {
  /** Small upper line, e.g. "HEIGHT / 4,000 m". */
  eyebrow: string;
  /** Large lower line, e.g. "TOKYO BAY CONCEPT". */
  title: string;
  /** Selects HUD plate opacity (bright sky vs dark scene). */
  tone: "bright" | "dark";
}

export interface ClipRef {
  /** Canonical asset stem, for status lookup in timeline.assets. */
  asset: string;
  /** staticFile path under public/. */
  src: string;
  startFromSec: number;
  durationSec: number;
  durationInFrames: number;
  playbackRate: number;
  scaleFrom: number;
  scaleTo: number;
  /** CSS transform-origin, e.g. "50% 85%" keeps the pyramid base in frame. */
  origin: string;
}

interface SceneBase {
  id: string;
  durationSec: number;
  durationInFrames: number;
  hud: HudText;
}

export interface VideoSequenceSceneData extends SceneBase {
  type: "video_sequence";
  clips: ClipRef[];
  clipCrossfadeFrames: number;
  ambientSfx?: string;
}

export interface WipeSceneData extends SceneBase {
  type: "wipe";
  beforeSrc: string;
  afterSrc: string;
  wipeStart: number;
  wipeEnd: number;
}

export interface KenBurnsSceneData extends SceneBase {
  type: "kenburns";
  src: string;
  scaleFrom: number;
  scaleTo: number;
  /** Total pan displacement in px over the scene (centred: -pan/2 -> +pan/2,
   * clamped to the overscan margin so no black edges appear). */
  panX: number;
  panY: number;
}

export type SceneData =
  | VideoSequenceSceneData
  | WipeSceneData
  | KenBurnsSceneData;

/** One sub-cut inside a chapter scene (same still, different crop/move).
 * Gross durations sum to scene.durationInFrames + 15f x (n-1) so the
 * 15f crossfades between sub-cuts keep the net scene duration exact. */
export interface SubCutData {
  durationInFrames: number;
  scaleFrom: number;
  scaleTo: number;
  panX: number;
  panY: number;
  /** CSS transform-origin, e.g. "50% 35%" biases the crop upward. */
  origin?: string;
}

/** Diagram display modes (hybrid redesign, 2026-12-21):
 * - "full": full-screen diagram 10-15s, background darkened, large
 *   centred SVG staged draw.
 * - "overlay": short side HUD tied to the live image scale; exits with
 *   opacity + ~10px slide.
 * - (no window) "none": picture only, sub-cuts carry the scene. */
export type HudMode = "full" | "overlay";

export type DiagramKind = "section" | "zoning" | "flow" | "life";

/** One scheduled diagram window. Times are chapter-relative seconds
 * (not scene-relative), so windows can be read against the chapter
 * narration offsets directly. Default outside windows is "none". */
export interface HudWindow {
  component: DiagramKind;
  mode: HudMode;
  fromSec: number;
  toSec: number;
  /** ConicalSectionHud emphasis phase, when component === "section". */
  phase?: 1 | 2 | 3;
}

export interface ChapterSceneData extends KenBurnsSceneData {
  /** Extra HUD overlay for this scene, if any (chapter 1 legacy). */
  hudOverlay?: "bay" | "timeline" | "section" | "zoning";
  /** Scheduled diagram windows (chapter-relative seconds). */
  hudWindows?: HudWindow[];
  /** Optional 10-15s sub-cuts (ch01_04 / ch01_06) replacing the single
   * slow kenburns move; crossfaded at 15f inside the scene. */
  subCuts?: SubCutData[];
}

export interface Chapter1Data {
  title: string;
  subtitle: string;
  durationSec: number;
  durationInFrames: number;
  audioDucking: AudioDucking;
  audio: {
    narrationJa: NarrationTrack;
  };
  scenes: ChapterSceneData[];
}

/** Chapter 2 (5:00-10:00, 300s) shares the Chapter 1 schema. */
export type Chapter2Data = Chapter1Data;

/** Chapter 3 (10:00-15:00, 300s) scaffold: same schema; narration is
 * a placeholder entry (no script/audio yet, status "placeholder",
 * segments []) and scenes reuse existing stills until real assets land. */
export type Chapter3Data = Chapter1Data;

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
  audioDucking: AudioDucking;
  filmGrade: FilmGrade;
  scenes: SceneData[];
  audio: {
    narrationJa: NarrationTrack;
    narrationEn: NarrationTrack;
    bgm: BgmTrack;
    /** Seamless loop derived by prep from the BGM steady section
     * (25-75s, 10s wrap crossfade -> 40s). Chapters 1-3 loop this;
     * the intro keeps the original 90s arc asset with its end fade. */
    bgmLoop: BgmTrack;
    bayWind: SfxTrack;
  };
  assets: Record<string, AssetRef>;
  chapter1: Chapter1Data;
  chapter2: Chapter2Data;
  chapter3: Chapter3Data;
}

export type Language = "ja" | "en";
