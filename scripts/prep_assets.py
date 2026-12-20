#!/usr/bin/env python3
"""Phase 4 asset preparation for the fantom documentary pipeline.

Usage:
    python3 scripts/prep_assets.py --ep ep01_xseed4000

Reads raw assets from  episodes/<ep>/raw/{images,clips,audio/ja,audio/en,bgm,sfx}
Writes normalised assets to public/episodes/<ep>/assets/{...} and refreshes
src/data/timeline.json with ffprobe-measured durations + asset status.

Normalisation:
  - images : 1920x1080 PNG (scale to cover + centre crop)
  - clips  : 1920x1080, 30fps, silent MP4 (H.264), exactly the timeline
             duration (trimmed if longer; time-stretched if shorter by
             <=1.25x so no frozen tail shows; last-frame clone only as
             fallback). The bay-wind SE (bay_wind_sub.wav, exactly 12.0s)
             is extracted from scene_01a_tiltup's audio.
  - audio  : loudnorm to ja/en narration -14 LUFS (trimmed/padded with
             silence to exactly 90.0s), bgm -16 LUFS (loops in Remotion,
             length unchanged), sfx -22 LUFS, 48 kHz stereo WAV.
             Japanese narration may be supplied per scene as
             raw/audio/ja/scene_01.wav..scene_05.wav; prep assembles
             them onto a 90.0s track at NARRATION_JA_SCENE_OFFSETS_SEC
             before loudnorm. A single narration file in raw/audio/ja/
             is still accepted as fallback.
             (two-pass loudnorm). Real narration also gets speech
             segments [{startSec, endSec}] via silencedetect
             (noise=-35dB, d=0.35) written to timeline.json
             (audioDucking.segments / segmentsEn) for BGM ducking;
             placeholder narration gets segments: [] (ducking disabled).
             All other timeline schema fields (audioDucking gains,
             filmGrade, hud eyebrow/title/tone, scene structure) are
             preserved untouched on re-run.

Raw files may keep their generator filenames: ASSET_ALIASES maps them to
canonical stems (exact stem for images, filename prefix for clips, which
survives the ellipsis character in the uploaded names). A file already
named with the canonical stem takes precedence over any alias.

Missing raw assets get clearly labelled placeholders (gradient/label images,
moving-gradient clips, ambient placeholder audio) so Remotion Studio never
crashes. A report is written to episodes/<ep>/ASSET_REPORT.md.
Idempotent: an existing public asset is never overwritten by a placeholder;
dropping a real file into raw/ and re-running replaces the placeholder.

Stdlib + ffmpeg/ffprobe subprocess only.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIDTH, HEIGHT, FPS = 1920, 1080, 30

IMAGES = [
    "scene_01_base",
    "scene_02_before",
    "scene_02_after",
    "scene_03_compare",
    "scene_04_office",
    "scene_05_dusk",
    # Chapter 1 stills (1:30-5:00, uploaded 2026-12-20)
    "ch01_01_tokyo_density",
    "ch01_02_bay_reclamation",
    "ch01_03_design_blueprint",
    "ch01_04_skyscraper_lowangle",
    "ch01_05_empty_bay_horizon",
    "ch01_06_ch1_outro_mist",
    # Chapter 2 stills (5:00-10:00, uploaded 2026-12-20; numbering is
    # offset by one vs sections: ch02_01 image plays in section 02, etc.)
    "ch02_01_truss_closeup",
    "ch02_02_sea_base_caisson",
    "ch02_03_upper_clouds",
    "ch02_04_wind_truss_view",
    "ch02_05_blueprint_detail",
]
# clip stem -> target duration in seconds (matches timeline allocation)
CLIPS = {
    # 308f @30fps: scene_01 frame reconciliation (308+315+307-2*15=900f)
    "scene_01_reveal": 308 / FPS,
    "scene_01a_tiltup": 12.0,
    "scene_01b_summit": 12.5,
}

# canonical stem -> raw filename aliases (exact stem, or prefix if it ends
# with "_"). Canonical-stem files take precedence. Uploaded 2026-12-19.
ASSET_ALIASES = {
    # ferry-deck pyramid view
    "scene_01_base": ["Gemini_Generated_Image_9a83fef7acf28a2a"],
    # Tokyo Bay / Rainbow Bridge, no pyramid
    "scene_02_before": ["Gemini_Generated_Image_456120bf077f1a7f"],
    # same angle with pyramid
    "scene_02_after": ["Gemini_Generated_Image_5895fee7b91eb9f3"],
    # aerial pyramid + Mt Fuji
    "scene_03_compare": ["Gemini_Generated_Image_adec83c87b687466"],
    # 1990s office with pyramid model
    "scene_04_office": ["Gemini_Generated_Image_a50ea027770e8ebb"],
    # dusk pyramid over bay
    "scene_05_dusk": ["Gemini_Generated_Image_1a49925767f14b4c"],
    # prefixes: uploaded names contain an ellipsis character mid-name
    # aerial reveal of the pyramid (uploaded 2026-12-19, prefix match)
    "scene_01_reveal": ["Aerial_view_"],
    "scene_01a_tiltup": ["Ferry_"],
    "scene_01b_summit": ["Helicopter_"],
}

# distinct placeholder palettes per asset (c0, c1)
PALETTES = {
    "scene_01_base": ("0x10263f", "0x3d6e8f"),
    "scene_02_before": ("0x2b2f36", "0x6b7280"),
    "scene_02_after": ("0x123a5c", "0xd8a24a"),
    "scene_03_compare": ("0x1d3557", "0x8ecae6"),
    "scene_04_office": ("0x33261a", "0xb08968"),
    "scene_05_dusk": ("0x2b1055", "0xd86a3d"),
    "scene_01_reveal": ("0x14324f", "0x9fc6e8"),
    "scene_01a_tiltup": ("0x0d2b45", "0x5b8fb9"),
    "scene_01b_summit": ("0x1a3a5c", "0xe8c98a"),
    "ch01_01_tokyo_density": ("0x2b2f36", "0x8a94a6"),
    "ch01_02_bay_reclamation": ("0x24333d", "0x7d99a8"),
    "ch01_03_design_blueprint": ("0x33261a", "0xd8c9a3"),
    "ch01_04_skyscraper_lowangle": ("0x1c2733", "0x9db4c6"),
    "ch01_05_empty_bay_horizon": ("0x33424d", "0xb9c9d1"),
    "ch01_06_ch1_outro_mist": ("0x232d36", "0x93a7b4"),
    "ch02_01_truss_closeup": ("0x27313a", "0x8fa3b0"),
    "ch02_02_sea_base_caisson": ("0x2c383e", "0x9db0b4"),
    "ch02_03_upper_clouds": ("0x36434e", "0xc3d2da"),
    "ch02_04_wind_truss_view": ("0x232e36", "0x93a9b6"),
    "ch02_05_blueprint_detail": ("0x2e3d4d", "0xa9c2d4"),
}

# Japanese narration, per-scene WAVs (raw/audio/ja/scene_01.wav..scene_05.wav,
# VOICEVOX 青山龍星, supplied 2026-12-19). Start offsets (seconds) align each
# scene's narration to the 90s timeline: scene01 starts at 2.5s (after the
# reveal establishes), later scenes just after their visual transition;
# scene05 ends at ~89.24s. Scene durations 21.094/12.633/13.371/13.913/
# 12.239s, so no two scenes overlap at these offsets. (2026-12-20: 1.0s
# reallocated scene_01->scene_03, net scene starts 0/28.5/45.5/61.5/76.0;
# scene03 narration ends ~59.87s, ~1.1s before the 61.0s transition fade.)
NARRATION_JA_SCENE_OFFSETS_SEC = [2.5, 29.5, 46.5, 62.3, 77.0]
NARRATION_JA_SCENE_STEMS = [f"scene_0{i}" for i in range(1, 6)]

# Chapter 1 narration V4 (raw/audio/ja/ch01_01.wav..ch01_06.wav, VOICEVOX
# 青山龍星, 1,168 chars, speech 192.73s). Speech start offsets are
# chapter-relative seconds (chapter starts at 1:30 in the full video);
# scene slots are 15/35/40/45/45/30s. Assembled onto a 210.0s track,
# loudnorm -14 LUFS, segments -> timeline.chapter1.audioDucking.segments
# (intro audioDucking is untouched). BGM reuses the intro 90s asset,
# looped in the Chapter1 composition with the same ducking gains.
CH01_NARRATION_OFFSETS_SEC = [1.5, 17.981, 50.328, 90.0, 135.0, 180.0]
CH01_NARRATION_STEMS = [f"ch01_0{i}" for i in range(1, 7)]
CH01_SECONDS = 210.0

# Chapter 2 narration V2 (raw/audio/ja/ch02_01.wav..ch02_06.wav, VOICEVOX
# 青山龍星, 1,501 chars, speech 249.59s, silence ~50.4s in the 300s slot).
# Speech starts chapter-relative 1.5/40/95/150/210/265s (slots
# 40/55/55/60/55/35s), last speech ends 289.529s. Assembled onto a
# 300.0s track, loudnorm -14 LUFS, segments ->
# timeline.chapter2.audioDucking.segments. 外殻 is read がいかく in the
# synthesis text; no titanium-alloy / damping-device claims in script.
CH02_NARRATION_OFFSETS_SEC = [1.5, 40.0, 95.0, 150.0, 210.0, 265.0]
CH02_NARRATION_STEMS = [f"ch02_0{i}" for i in range(1, 7)]
CH02_SECONDS = 300.0

# Chapter 3 (10:00-15:00) scaffold only: no script/narration/stills
# yet. timeline.chapter3 is preserved as-is by prep; when ch03_01..06
# WAVs land, add assembly here mirroring chapter 2.
CH03_NARRATION_STEMS = [f"ch03_0{i}" for i in range(1, 7)]

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}
CLIP_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".avi"}
AUDIO_EXTS = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg", ".opus"}


def run(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if check and proc.returncode != 0:
        raise RuntimeError(
            f"command failed ({proc.returncode}): {' '.join(cmd)}\n{proc.stderr[-2000:]}"
        )
    return proc


def ffmpeg(args: list[str]) -> None:
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args])


def probe_duration(path: Path) -> float | None:
    proc = run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "json", str(path),
        ],
        check=False,
    )
    if proc.returncode != 0:
        return None
    try:
        return round(float(json.loads(proc.stdout)["format"]["duration"]), 3)
    except (KeyError, ValueError, json.JSONDecodeError):
        return None


def probe_has_audio(path: Path) -> bool:
    proc = run(
        [
            "ffprobe", "-v", "error", "-select_streams", "a",
            "-show_entries", "stream=index", "-of", "csv=p=0", str(path),
        ],
        check=False,
    )
    return bool(proc.stdout.strip())


def find_raw(directory: Path, stem: str, exts: set[str]) -> Path | None:
    """Canonical-stem file first, then ASSET_ALIASES (exact stem / prefix)."""
    if not directory.is_dir():
        return None
    files = [
        p for p in sorted(directory.iterdir())
        if p.is_file() and p.suffix.lower() in exts
    ]
    for p in files:
        if p.stem == stem:
            return p
    for alias in ASSET_ALIASES.get(stem, []):
        for p in files:
            if alias.endswith("_"):
                if p.name.startswith(alias):
                    return p
            elif p.stem == alias:
                return p
    return None


def probe_video(path: Path) -> dict:
    """First video stream's width/height/fps, for report notes."""
    proc = run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate",
            "-of", "json", str(path),
        ],
        check=False,
    )
    try:
        stream = json.loads(proc.stdout)["streams"][0]
        num, _, den = stream["r_frame_rate"].partition("/")
        fps = round(float(num) / float(den), 3) if den and float(den) else None
        return {"width": stream["width"], "height": stream["height"], "fps": fps}
    except (KeyError, IndexError, ValueError, ZeroDivisionError,
            json.JSONDecodeError):
        return {}


def find_any_raw(directory: Path, exts: set[str]) -> Path | None:
    if not directory.is_dir():
        return None
    for p in sorted(directory.iterdir()):
        if p.is_file() and p.suffix.lower() in exts:
            return p
    return None


def find_font() -> str | None:
    for cand in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    ):
        if Path(cand).exists():
            return cand
    return None


FONT = find_font()


def drawtext(text: str, size: int, y: str) -> str:
    esc = text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
    font = f"fontfile={FONT}:" if FONT else ""
    return (
        f"drawtext={font}text='{esc}':fontsize={size}:fontcolor=white:"
        f"x=(w-text_w)/2:y={y}:shadowcolor=black@0.7:shadowx=3:shadowy=3"
    )


def placeholder_image(stem: str, dest: Path) -> None:
    c0, c1 = PALETTES.get(stem, ("0x16283f", "0x7d5a2e"))
    vf = ",".join(
        [
            drawtext("PLACEHOLDER", 92, "(h/2)-110"),
            drawtext(stem, 56, "(h/2)+10"),
            drawtext("X-SEED 4000 / EP01 INTRO", 36, "(h/2)+110"),
        ]
    )
    ffmpeg(
        [
            "-f", "lavfi",
            "-i", f"gradients=s={WIDTH}x{HEIGHT}:c0={c0}:c1={c1}:d=1:r=1",
            "-vf", vf, "-frames:v", "1", str(dest),
        ]
    )


def placeholder_clip(stem: str, seconds: float, dest: Path) -> None:
    c0, c1 = PALETTES.get(stem, ("0x16283f", "0x7d5a2e"))
    vf = ",".join(
        [
            drawtext("PLACEHOLDER CLIP", 84, "(h/2)-100"),
            drawtext(stem, 52, "(h/2)+10"),
        ]
    )
    ffmpeg(
        [
            "-f", "lavfi",
            "-i",
            f"gradients=s={WIDTH}x{HEIGHT}:c0={c0}:c1={c1}:d={seconds}:r={FPS}:speed=0.012",
            "-vf", vf, "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", "20", "-preset", "medium", str(dest),
        ]
    )


def convert_image(src: Path, dest: Path) -> None:
    ffmpeg(
        [
            "-i", str(src),
            "-vf",
            f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
            f"crop={WIDTH}:{HEIGHT}",
            "-frames:v", "1", str(dest),
        ]
    )


MAX_STRETCH = 1.25


def clip_fit(src_dur: float | None, seconds: float) -> tuple[str, float]:
    """How a source clip is fitted to `seconds`: (mode, stretch ratio).

    Shorter sources are time-stretched (slow motion) when the ratio is
    <= MAX_STRETCH, so no frozen tail is exposed; beyond that, or when
    the duration is unknown, the last frame is cloned (tpad) instead.
    Longer sources are trimmed.
    """
    if not src_dur:
        return "last-frame padded", 1.0
    if src_dur > seconds:
        return "trimmed", 1.0
    ratio = seconds / src_dur
    if ratio <= 1.001:
        return "exact length", 1.0
    if ratio <= MAX_STRETCH:
        return f"time-stretched x{ratio:.3f}", ratio
    return "last-frame padded", 1.0


def convert_clip(src: Path, dest: Path, seconds: float) -> None:
    """1920x1080/30fps/silent, exactly `seconds` long.

    Fit per clip_fit(): trim if longer, time-stretch if slightly shorter
    (setpts, so motion continues to the last frame), tpad clone only as
    fallback. Frame count is pinned so duration is exact.
    """
    mode, ratio = clip_fit(probe_duration(src), seconds)
    stretch = f"setpts=PTS*{ratio:.6f}," if mode.startswith("time-stretched") else ""
    ffmpeg(
        [
            "-i", str(src),
            "-vf",
            f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
            f"crop={WIDTH}:{HEIGHT},{stretch}fps={FPS},"
            f"tpad=stop_mode=clone:stop_duration={seconds},"
            f"trim=duration={seconds},setpts=PTS-STARTPTS",
            "-frames:v", str(round(seconds * FPS)),
            "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", "18", "-preset", "medium", str(dest),
        ]
    )


def loudnorm(
    src: Path, dest: Path, target_lufs: float,
    exact_seconds: float | None = None,
) -> dict:
    """Two-pass loudnorm to target LUFS, 48 kHz stereo WAV. Returns measured.

    With exact_seconds, the source is first trimmed / padded with silence
    to that length, so the measurement (and final loudness) covers the
    exact output duration.
    """
    pre = (
        f"apad,atrim=0:{exact_seconds},asetpts=PTS-STARTPTS,"
        if exact_seconds
        else ""
    )
    base = f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11"
    first = run(
        [
            "ffmpeg", "-hide_banner", "-i", str(src),
            "-af", f"{pre}{base}:print_format=json", "-f", "null", "-",
        ],
        check=False,
    )
    measured: dict = {}
    m = re.search(r"\{\s*\"input_i\".*?\}", first.stderr, re.S)
    if m:
        try:
            measured = json.loads(m.group(0))
        except json.JSONDecodeError:
            measured = {}
    if measured and float(measured.get("input_i", "-inf")) > -70:
        filt = (
            f"{base}:measured_I={measured['input_i']}"
            f":measured_TP={measured['input_tp']}"
            f":measured_LRA={measured['input_lra']}"
            f":measured_thresh={measured['input_thresh']}"
            f":offset={measured['target_offset']}:linear=true"
        )
    else:
        filt = base  # silent/near-silent source: single pass
    ffmpeg(
        [
            "-i", str(src), "-af", f"{pre}{filt}", "-ar", "48000", "-ac", "2",
            "-c:a", "pcm_s16le", str(dest),
        ]
    )
    return measured


def assemble_scene_narration(
    sources: list[Path],
    dest: Path,
    offsets: list[float] = NARRATION_JA_SCENE_OFFSETS_SEC,
    total_seconds: float = 90.0,
) -> None:
    """Place per-scene narration WAVs at their timeline offsets on a
    48 kHz stereo track of total_seconds (adelay + amix, silence
    elsewhere). Loudnorm is applied afterwards by the caller."""
    inputs: list[str] = []
    chains: list[str] = []
    for i, (src, offset) in enumerate(zip(sources, offsets)):
        inputs += ["-i", str(src)]
        delay_ms = round(offset * 1000)
        chains.append(
            f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"adelay={delay_ms}|{delay_ms}[s{i}]"
        )
    mix = "".join(f"[s{i}]" for i in range(len(sources)))
    chains.append(
        f"{mix}amix=inputs={len(sources)}:normalize=0,"
        f"apad,atrim=0:{total_seconds},asetpts=PTS-STARTPTS[out]"
    )
    ffmpeg(
        [
            *inputs, "-filter_complex", ";".join(chains),
            "-map", "[out]", "-ar", "48000", "-ac", "2",
            "-c:a", "pcm_s16le", str(dest),
        ]
    )


# Seamless BGM loop for chapters 1-3 (2026-12-21): the 90s intro BGM
# is an arc (quiet head, peak ~55-75s, fade-out tail), so looping it
# directly drops ~20 dB at every 90s seam (exposed in chapter 2 at
# 89-91s during a speech gap). The loop asset is built from the
# steady section 25-75s with a 10s wrap crossfade (tail 65-75s faded
# into head 25-35s), giving a 40.0s seamless loop. The intro keeps
# the original 90s asset (its end fade is intended there).
BGM_LOOP_START_SEC = 25.0
BGM_LOOP_END_SEC = 75.0
BGM_LOOP_XFADE_SEC = 10.0
BGM_LOOP_SECONDS = (BGM_LOOP_END_SEC - BGM_LOOP_START_SEC) - BGM_LOOP_XFADE_SEC


def make_bgm_loop(src: Path, dest: Path) -> None:
    """40s seamless loop from src's steady section (see above)."""
    seg = BGM_LOOP_END_SEC - BGM_LOOP_START_SEC  # 50s
    x = BGM_LOOP_XFADE_SEC
    filt = (
        f"[0:a]atrim={BGM_LOOP_START_SEC}:{BGM_LOOP_END_SEC},"
        f"asetpts=PTS-STARTPTS,asplit=3[a][b][c];"
        f"[a]atrim={seg - x}:{seg},asetpts=PTS-STARTPTS[tail];"
        f"[b]atrim=0:{x},asetpts=PTS-STARTPTS[head];"
        f"[tail][head]acrossfade=d={x}:c1=tri:c2=tri[xf];"
        f"[c]atrim={x}:{seg - x},asetpts=PTS-STARTPTS[body];"
        f"[xf][body]concat=n=2:v=0:a=1[out]"
    )
    ffmpeg(
        [
            "-i", str(src), "-filter_complex", filt, "-map", "[out]",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(dest),
        ]
    )


def speech_segments(path: Path, duration: float | None) -> list[dict]:
    """Speech intervals [{startSec, endSec}] via ffmpeg silencedetect.

    Inverts detected silences (noise=-35dB, min duration 0.35s) over the
    file duration; drops blips shorter than 0.15s and merges gaps under
    0.35s. Used for narration-linked BGM ducking in Documentary.tsx.
    """
    if not duration:
        return []
    proc = run(
        [
            "ffmpeg", "-hide_banner", "-i", str(path),
            "-af", "silencedetect=noise=-35dB:d=0.35",
            "-f", "null", "-",
        ],
        check=False,
    )
    silences: list[tuple[float, float]] = []
    start: float | None = None
    for line in proc.stderr.splitlines():
        m = re.search(r"silence_start:\s*([0-9.]+)", line)
        if m:
            start = float(m.group(1))
            continue
        m = re.search(r"silence_end:\s*([0-9.]+)", line)
        if m and start is not None:
            silences.append((start, float(m.group(1))))
            start = None
    if start is not None:
        silences.append((start, duration))
    segments: list[list[float]] = []
    cursor = 0.0
    for sil_start, sil_end in silences:
        if sil_start > cursor:
            segments.append([cursor, min(sil_start, duration)])
        cursor = max(cursor, sil_end)
    if cursor < duration:
        segments.append([cursor, duration])
    merged: list[list[float]] = []
    for seg in segments:
        if seg[1] - seg[0] < 0.15:
            continue
        if merged and seg[0] - merged[-1][1] < 0.35:
            merged[-1][1] = seg[1]
        else:
            merged.append(seg)
    return [
        {"startSec": round(a, 3), "endSec": round(b, 3)} for a, b in merged
    ]


def placeholder_audio(kind: str, dest_wav: Path, tmp: Path) -> None:
    """Generate an ambient placeholder source wav (pre-normalisation)."""
    src = tmp / f"ph_{kind}.wav"
    if kind == "narration":
        # soft speech-band tone with slow tremolo, 90s — clearly a stand-in
        ffmpeg(
            [
                "-f", "lavfi", "-i", "sine=frequency=180:sample_rate=48000",
                "-f", "lavfi", "-i", "sine=frequency=270:sample_rate=48000",
                "-filter_complex",
                "[0][1]amix=inputs=2,tremolo=f=2.2:d=0.7,volume=0.25",
                "-t", "90", "-ar", "48000", "-ac", "2", str(src),
            ]
        )
    elif kind == "bgm":
        # low pad chord (A2/E3/A3), 90s
        ffmpeg(
            [
                "-f", "lavfi", "-i", "sine=frequency=110:sample_rate=48000",
                "-f", "lavfi", "-i", "sine=frequency=164.81:sample_rate=48000",
                "-f", "lavfi", "-i", "sine=frequency=220:sample_rate=48000",
                "-filter_complex",
                "[0][1][2]amix=inputs=3,tremolo=f=0.15:d=0.4,volume=0.3",
                "-t", "90", "-ar", "48000", "-ac", "2", str(src),
            ]
        )
    elif kind == "wind":
        # filtered pink noise = bay wind stand-in, 12s with fades
        ffmpeg(
            [
                "-f", "lavfi",
                "-i", "anoisesrc=color=pink:sample_rate=48000:amplitude=0.5",
                "-af",
                "lowpass=f=600,afade=t=in:st=0:d=1.5,afade=t=out:st=10:d=2",
                "-t", "12", "-ar", "48000", "-ac", "2", str(src),
            ]
        )
    else:  # pragma: no cover
        raise ValueError(kind)
    shutil.copyfile(src, dest_wav)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ep", default="ep01_xseed4000")
    args = ap.parse_args()
    ep = args.ep

    raw = ROOT / "episodes" / ep / "raw"
    pub = ROOT / "public" / "episodes" / ep / "assets"
    timeline_path = ROOT / "src" / "data" / "timeline.json"

    for sub in ("images", "clips", "audio/ja", "audio/en", "bgm", "sfx"):
        (raw / sub).mkdir(parents=True, exist_ok=True)
        (pub / sub).mkdir(parents=True, exist_ok=True)
        keep = raw / sub / ".gitkeep"
        if not keep.exists() and not any((raw / sub).iterdir()):
            keep.touch()

    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    report: list[dict] = []

    def record(name: str, status: str, note: str, dest: Path) -> None:
        report.append(
            {
                "asset": name,
                "status": status,
                "note": note,
                "output": str(dest.relative_to(ROOT)),
                "durationSeconds": probe_duration(dest) if dest.exists() else None,
            }
        )

    # ---- images ---------------------------------------------------------
    for stem in IMAGES:
        dest = pub / "images" / f"{stem}.png"
        src = find_raw(raw / "images", stem, IMAGE_EXTS)
        if src:
            convert_image(src, dest)
            status, note = "real", f"converted from raw/images/{src.name}"
        elif dest.exists():
            status, note = "placeholder", "raw missing; existing placeholder kept"
        else:
            placeholder_image(stem, dest)
            status, note = "placeholder", "raw missing; placeholder generated"
        timeline["assets"].setdefault(
            stem,
            {
                "path": f"episodes/{ep}/assets/images/{stem}.png",
                "kind": "image",
                "status": status,
                "durationSeconds": None,
            },
        ).update(status=status, durationSeconds=probe_duration(dest))
        record(stem, status, note, dest)

    # ---- clips ----------------------------------------------------------
    tiltup_raw: Path | None = None
    for stem, seconds in CLIPS.items():
        dest = pub / "clips" / f"{stem}.mp4"
        src = find_raw(raw / "clips", stem, CLIP_EXTS)
        if stem == "scene_01a_tiltup":
            tiltup_raw = src
        if src:
            convert_clip(src, dest, seconds)
            info = probe_video(src)
            src_dur = probe_duration(src)
            fit = clip_fit(src_dur, seconds)[0]
            upscale = (
                f"; upscaled from {info['height']}p"
                if info.get("height") and info["height"] < HEIGHT
                else ""
            )
            status, note = "real", (
                f"converted from raw/clips/{src.name} "
                f"({info.get('width')}x{info.get('height')} "
                f"{info.get('fps')}fps {src_dur}s -> {WIDTH}x{HEIGHT} "
                f"{FPS}fps silent, {fit} to {seconds:.3f}s{upscale})"
            )
        elif dest.exists():
            status, note = "placeholder", "raw missing; existing placeholder kept"
        else:
            placeholder_clip(stem, seconds, dest)
            status, note = "placeholder", "raw missing; placeholder generated"
        timeline["assets"].setdefault(
            stem,
            {
                "path": f"episodes/{ep}/assets/clips/{stem}.mp4",
                "kind": "clip",
                "status": status,
                "durationSeconds": None,
            },
        ).update(status=status, durationSeconds=probe_duration(dest))
        record(stem, status, note, dest)

    # ---- audio ----------------------------------------------------------
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def do_audio(
            key: str,
            raw_dir: Path,
            raw_stem: str | None,
            dest: Path,
            target: float,
            placeholder_kind: str,
            label: str,
            exact_seconds: float | None = None,
            speech: bool = False,
            src_override: Path | None = None,
            note_override: str | None = None,
            exclude_stems: set[str] | None = None,
        ) -> None:
            if src_override is not None:
                src: Path | None = src_override
            elif raw_stem:
                src = find_raw(raw_dir, raw_stem, AUDIO_EXTS)
            elif exclude_stems:
                src = next(
                    (
                        p for p in sorted(raw_dir.iterdir())
                        if p.is_file() and p.suffix.lower() in AUDIO_EXTS
                        and p.stem not in exclude_stems
                    ),
                    None,
                ) if raw_dir.is_dir() else None
            else:
                src = find_any_raw(raw_dir, AUDIO_EXTS)
            if src:
                measured = loudnorm(src, dest, target, exact_seconds)
                status = "real"
                note = note_override or (
                    f"loudnorm {target} LUFS from {src.relative_to(ROOT)} "
                    f"(measured input_i={measured.get('input_i', 'n/a')})"
                )
            elif dest.exists():
                status, note = "placeholder", "raw missing; existing placeholder kept"
            else:
                ph = tmp / f"{key}_src.wav"
                placeholder_audio(placeholder_kind, ph, tmp)
                loudnorm(ph, dest, target, exact_seconds)
                status, note = "placeholder", (
                    f"raw missing; placeholder generated + loudnorm {target} LUFS"
                )
            dur = probe_duration(dest)
            update: dict = {"status": status, "durationSeconds": dur}
            if speech:
                segs = speech_segments(dest, dur) if status == "real" else []
                update["segments"] = segs
                note += f"; {len(segs)} speech segments"
            timeline["audio"][key].update(**update)
            record(label, status, note, dest)

        # Japanese narration: per-scene WAVs assembled at timeline
        # offsets take precedence; a single file is the fallback
        # (scene stems excluded so a partial set is never misread).
        ja_scene_srcs = [
            find_raw(raw / "audio" / "ja", stem, AUDIO_EXTS)
            for stem in NARRATION_JA_SCENE_STEMS
        ]
        if all(ja_scene_srcs):
            assembled = tmp / "narration_ja_assembled.wav"
            assemble_scene_narration(
                [p for p in ja_scene_srcs if p is not None], assembled
            )
            offsets = "/".join(
                str(o) for o in NARRATION_JA_SCENE_OFFSETS_SEC
            )
            do_audio(
                "narrationJa", raw / "audio" / "ja", None,
                pub / "audio" / "ja" / "narration_ja.wav", -14, "narration",
                "narration_ja", exact_seconds=90.0, speech=True,
                src_override=assembled,
                note_override=(
                    "assembled from raw/audio/ja/scene_01..05.wav at "
                    f"offsets {offsets}s + loudnorm -14 LUFS"
                ),
            )
        else:
            do_audio(
                "narrationJa", raw / "audio" / "ja", None,
                pub / "audio" / "ja" / "narration_ja.wav", -14, "narration",
                "narration_ja", exact_seconds=90.0, speech=True,
                exclude_stems=set(NARRATION_JA_SCENE_STEMS) | set(CH01_NARRATION_STEMS) | set(CH02_NARRATION_STEMS) | set(CH03_NARRATION_STEMS),
            )
        do_audio(
            "narrationEn", raw / "audio" / "en", None,
            pub / "audio" / "en" / "narration_en.wav", -14, "narration",
            "narration_en", exact_seconds=90.0, speech=True,
        )
        do_audio(
            "bgm", raw / "bgm", None,
            pub / "bgm" / "bgm.wav", -16, "bgm", "bgm",
        )

        # Seamless 40s BGM loop for chapters 1-3, derived from the
        # normalised intro BGM steady section; intro asset unchanged.
        loop_raw = tmp / "bgm_loop_raw.wav"
        loop_dest = pub / "bgm" / "bgm_loop.wav"
        make_bgm_loop(pub / "bgm" / "bgm.wav", loop_raw)
        loudnorm(loop_raw, loop_dest, -16, exact_seconds=BGM_LOOP_SECONDS)
        loop_status = timeline["audio"]["bgm"].get("status", "placeholder")
        timeline["audio"].setdefault(
            "bgmLoop",
            {
                "path": f"episodes/{ep}/assets/bgm/bgm_loop.wav",
                "targetLufs": -16,
                "status": loop_status,
                "durationSeconds": None,
            },
        ).update(
            status=loop_status, durationSeconds=probe_duration(loop_dest)
        )
        record(
            "bgm_loop", loop_status,
            f"seamless loop from bgm steady section "
            f"{BGM_LOOP_START_SEC:.0f}-{BGM_LOOP_END_SEC:.0f}s, "
            f"{BGM_LOOP_XFADE_SEC:.0f}s wrap crossfade, "
            f"loudnorm -16 LUFS (chapters 1-3; intro keeps 90s arc)",
            loop_dest,
        )

        # Chapter 1 narration: ch01_01..06.wav assembled at chapter
        # offsets -> narration_ch01_ja.wav (210.0s, -14 LUFS). Segments
        # go to timeline.chapter1.audioDucking, intro untouched.
        ch01_srcs = [
            find_raw(raw / "audio" / "ja", stem, AUDIO_EXTS)
            for stem in CH01_NARRATION_STEMS
        ]
        ch01_dest = pub / "audio" / "ja" / "narration_ch01_ja.wav"
        chapter1 = timeline.setdefault("chapter1", {})
        ch01_audio = chapter1.setdefault("audio", {}).setdefault(
            "narrationJa",
            {
                "path": f"episodes/{ep}/assets/audio/ja/narration_ch01_ja.wav",
                "targetLufs": -14,
                "status": "placeholder",
                "durationSeconds": None,
                "segments": [],
            },
        )
        if all(ch01_srcs):
            assembled = tmp / "narration_ch01_assembled.wav"
            assemble_scene_narration(
                [p for p in ch01_srcs if p is not None],
                assembled,
                offsets=CH01_NARRATION_OFFSETS_SEC,
                total_seconds=CH01_SECONDS,
            )
            loudnorm(assembled, ch01_dest, -14, exact_seconds=CH01_SECONDS)
            ch01_status = "real"
            ch01_note = (
                "assembled from raw/audio/ja/ch01_01..06.wav at offsets "
                + "/".join(str(o) for o in CH01_NARRATION_OFFSETS_SEC)
                + "s + loudnorm -14 LUFS"
            )
        elif ch01_dest.exists():
            ch01_status, ch01_note = (
                "placeholder", "raw missing; existing placeholder kept"
            )
        else:
            ph = tmp / "ch01_narration_src.wav"
            placeholder_audio("narration", ph, tmp)
            loudnorm(ph, ch01_dest, -14, exact_seconds=CH01_SECONDS)
            ch01_status, ch01_note = (
                "placeholder",
                "raw missing; placeholder generated + loudnorm -14 LUFS",
            )
        ch01_dur = probe_duration(ch01_dest)
        ch01_segs = (
            speech_segments(ch01_dest, ch01_dur)
            if ch01_status == "real" else []
        )
        ch01_audio.update(
            status=ch01_status, durationSeconds=ch01_dur, segments=ch01_segs
        )
        chapter1.setdefault("audioDucking", {}).update(
            segments=ch01_segs, segmentsEn=[]
        )
        record(
            "narration_ch01_ja", ch01_status,
            ch01_note + f"; {len(ch01_segs)} speech segments", ch01_dest,
        )

        # Chapter 2 narration: ch02_01..06.wav at chapter offsets ->
        # narration_ch02_ja.wav (300.0s, -14 LUFS), segments to
        # timeline.chapter2.audioDucking (intro/chapter1 untouched).
        ch02_srcs = [
            find_raw(raw / "audio" / "ja", stem, AUDIO_EXTS)
            for stem in CH02_NARRATION_STEMS
        ]
        ch02_dest = pub / "audio" / "ja" / "narration_ch02_ja.wav"
        chapter2 = timeline.setdefault("chapter2", {})
        ch02_audio = chapter2.setdefault("audio", {}).setdefault(
            "narrationJa",
            {
                "path": f"episodes/{ep}/assets/audio/ja/narration_ch02_ja.wav",
                "targetLufs": -14,
                "status": "placeholder",
                "durationSeconds": None,
                "segments": [],
            },
        )
        if all(ch02_srcs):
            assembled = tmp / "narration_ch02_assembled.wav"
            assemble_scene_narration(
                [p for p in ch02_srcs if p is not None],
                assembled,
                offsets=CH02_NARRATION_OFFSETS_SEC,
                total_seconds=CH02_SECONDS,
            )
            loudnorm(assembled, ch02_dest, -14, exact_seconds=CH02_SECONDS)
            ch02_status = "real"
            ch02_note = (
                "assembled from raw/audio/ja/ch02_01..06.wav at offsets "
                + "/".join(str(o) for o in CH02_NARRATION_OFFSETS_SEC)
                + "s + loudnorm -14 LUFS"
            )
        elif ch02_dest.exists():
            ch02_status, ch02_note = (
                "placeholder", "raw missing; existing placeholder kept"
            )
        else:
            ph = tmp / "ch02_narration_src.wav"
            placeholder_audio("narration", ph, tmp)
            loudnorm(ph, ch02_dest, -14, exact_seconds=CH02_SECONDS)
            ch02_status, ch02_note = (
                "placeholder",
                "raw missing; placeholder generated + loudnorm -14 LUFS",
            )
        ch02_dur = probe_duration(ch02_dest)
        ch02_segs = (
            speech_segments(ch02_dest, ch02_dur)
            if ch02_status == "real" else []
        )
        ch02_audio.update(
            status=ch02_status, durationSeconds=ch02_dur, segments=ch02_segs
        )
        chapter2.setdefault("audioDucking", {}).update(
            segments=ch02_segs, segmentsEn=[]
        )
        record(
            "narration_ch02_ja", ch02_status,
            ch02_note + f"; {len(ch02_segs)} speech segments", ch02_dest,
        )

        # bay wind SE: prefer extraction from scene_01a_tiltup raw audio,
        # then a raw sfx file, then placeholder.
        wind_dest = pub / "sfx" / "bay_wind_sub.wav"
        wind_raw = find_raw(raw / "sfx", "bay_wind_sub", AUDIO_EXTS)
        if tiltup_raw and probe_has_audio(tiltup_raw):
            extracted = tmp / "bay_wind_extracted.wav"
            ffmpeg(
                [
                    "-i", str(tiltup_raw), "-vn", "-t", "12",
                    "-af", "afade=t=out:st=10:d=2",
                    "-ar", "48000", "-ac", "2", str(extracted),
                ]
            )
            loudnorm(extracted, wind_dest, -22, exact_seconds=12.0)
            status, note = "real", (
                f"extracted from scene_01a_tiltup audio "
                f"({probe_duration(tiltup_raw)}s source, padded/trimmed "
                f"to 12.0s) + loudnorm -22 LUFS"
            )
        elif wind_raw:
            loudnorm(wind_raw, wind_dest, -22, exact_seconds=12.0)
            status, note = "real", f"loudnorm -22 LUFS from raw/sfx/{wind_raw.name}"
        elif wind_dest.exists():
            status, note = "placeholder", (
                "no tiltup audio / raw sfx; existing placeholder kept"
            )
        else:
            ph = tmp / "wind_src.wav"
            placeholder_audio("wind", ph, tmp)
            loudnorm(ph, wind_dest, -22, exact_seconds=12.0)
            status, note = "placeholder", (
                "no tiltup audio / raw sfx; placeholder generated + loudnorm -22 LUFS"
            )
        timeline["audio"]["bayWind"].update(
            status=status, durationSeconds=probe_duration(wind_dest)
        )
        record("bay_wind_sub", status, note, wind_dest)

    # Ducking segments live at top level (audioDucking) in the current
    # schema; ja is the default, en kept alongside. Placeholder
    # narration -> [] -> ducking disabled in Documentary.tsx.
    ducking = timeline.setdefault("audioDucking", {})
    ducking["segments"] = timeline["audio"]["narrationJa"].get("segments", [])
    ducking["segmentsEn"] = timeline["audio"]["narrationEn"].get("segments", [])

    # ---- write timeline + report ---------------------------------------
    timeline_path.write_text(
        json.dumps(timeline, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    missing = [r for r in report if r["status"] == "placeholder"]
    lines = [
        f"# Asset report — {ep}",
        "",
        "Generated by `scripts/prep_assets.py`. "
        "`placeholder` = original raw asset not yet supplied; a labelled "
        "stand-in is in `public/` so Studio/render never crash.",
        "",
        "| Asset | Status | Duration (s) | Output | Note |",
        "|---|---|---|---|---|",
    ]
    for r in report:
        dur = r["durationSeconds"]
        lines.append(
            f"| {r['asset']} | {r['status']} | "
            f"{dur if dur is not None else '—'} | `{r['output']}` | {r['note']} |"
        )
    lines += [
        "",
        f"**Missing originals: {len(missing)} / {len(report)}**"
        + (": " + ", ".join(r["asset"] for r in missing) if missing else ""),
        "",
        "To replace a placeholder: drop the real file into the matching "
        "`episodes/" + ep + "/raw/...` folder (canonical stem, or a "
        "filename listed in ASSET_ALIASES in scripts/prep_assets.py) "
        "and re-run `python3 scripts/prep_assets.py --ep " + ep + "`.",
        "",
    ]
    report_path = ROOT / "episodes" / ep / "ASSET_REPORT.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")

    for r in report:
        print(f"[{r['status']:>11}] {r['asset']:<18} {r['note']}")
    print(f"\ntimeline.json updated; report: {report_path.relative_to(ROOT)}")
    print(f"missing originals: {len(missing)}/{len(report)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
