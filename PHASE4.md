# Phase 4 — Remotion + FFmpeg 基盤

YouTubeドキュメンタリー「未完の巨大計画 AI復元」第1作『X-Seed 4000』冒頭90秒の
JSON駆動パイプライン。1920x1080 / 30fps / 総和92.00s（2,760f）− 15fフェード×4
＝正味90.00s（2,700f）。

## 構成

```
episodes/ep01_xseed4000/raw/{images,clips,audio/ja,audio/en,bgm,sfx}/   ← 原素材を置く
public/episodes/ep01_xseed4000/assets/{images,clips,audio/ja,audio/en,bgm,sfx}/  ← 正規化済み（生成物）
scripts/prep_assets.py        ← 正規化＋timeline.json更新＋欠損レポート
src/
  index.ts                    ← registerRoot(RemotionRoot)
  Root.tsx                    ← Composition: Ep01XSeed4000Intro
  Documentary.tsx             ← 全体（色調補正／HUD分離／BGMダッキング）
  components/
    VideoClipScene.tsx        ← 01a(360f)→15fフェード→01b(375f)、山頂側クロップ
    BeforeAfterWipe.tsx       ← 進捗0.25〜0.55で白線ワイプ
    KenBurnsScene.tsx         ← 比較／オフィス／夕景（最小スケール1.08で黒抜け防止）
    UniversalHUD.tsx          ← 左上 left:112px top:64px（EBU R95タイトルセーフ）、英語＋数値2段
    FilmGradeOverlay.tsx      ← ビネット＋フレームseedの微細グレイン
    PlaceholderAsset.tsx      ← 欠損時の安全ガード表示
  types/timeline.ts
  utils/timing.ts             ← 総和/正味/シーン開始フレーム/ダッキング計算
  data/timeline.json          ← シーン尺・HUD・音声区間・素材状態（JSON駆動の正本）
```

シーン配分（総和2,760f）: S1 動画720f / S2 ワイプ540f / S3 比較540f /
S4 オフィス480f / S5 夕景480f。遷移は各15fフェード重複で正味2,700f。

## セットアップ（clone直後）

```bash
npm install
npm run prep   # public/ 配下の素材（プレースホルダー含む）を生成。Git管理外の生成物
```

## 素材準備

```bash
python3 scripts/prep_assets.py --ep ep01_xseed4000   # または npm run prep
```

- 画像 → 1920x1080 PNG（cover scale＋crop）
- 動画 → 1920x1080・30fps・無音MP4、尺はタイムライン配分どおり厳密に
  合わせる（01a=12.0s / 01b=12.5s）。長い素材はトリム、短い素材は
  最終フレームを複製してパッド（tpad）。現行クリップは1280x720・24fps・
  11.029sのため、720pからのアップスケール＋約1〜1.5sの静止パッドになる
- 海風SE `bay_wind_sub.wav` は `scene_01a_tiltup` の音声から抽出し、
  12.0sちょうどにトリム／無音パッドして −22 LUFS に正規化
- 音声 → loudnorm 2パス正規化・48kHz：ナレーション ja/en −14 LUFS
  （90.0sちょうどにトリム／無音パッド）、BGM −16 LUFS（Remotion側で
  ループするため尺は変更しない）、SFX −22 LUFS
- `ffprobe` 実測秒数と素材状態（real / placeholder）を
  `src/data/timeline.json` に反映し、`episodes/ep01_xseed4000/ASSET_REPORT.md`
  に欠損一覧を書く
- 原素材が無いものはラベル付きプレースホルダーを生成するので Studio は落ちない。
  冪等：既存の public 素材をプレースホルダーで上書きしない

### 素材の差し替え

| 種別 | 置き場所 | ファイル名 |
|---|---|---|
| 画像 | `episodes/ep01_xseed4000/raw/images/` | `scene_01_base` / `scene_02_before` / `scene_02_after` / `scene_03_compare` / `scene_04_office` / `scene_05_dusk`（拡張子任意） |
| 動画 | `episodes/ep01_xseed4000/raw/clips/` | `scene_01a_tiltup.mp4` / `scene_01b_summit.mp4` |
| ナレーション | `raw/audio/ja/` `raw/audio/en/` | 任意（先頭の音声ファイルを使用） |
| BGM | `raw/bgm/` | 任意 |
| SE | `raw/sfx/` | `bay_wind_sub.*`（無ければ tiltup 音声から抽出） |

置いたら `npm run prep` を再実行するだけ。`timeline.json` の status が
`real` に変わる。

生成AI素材のファイル名のまま置いてもよい。`scripts/prep_assets.py` の
`ASSET_ALIASES` が正規名へ解決する（正規名のファイルがあればそちら優先）。
2026-12-19投入分の対応:

| rawファイル | 正規名 |
|---|---|
| `Gemini_Generated_Image_9a83fef7acf28a2a.jpeg`（フェリー甲板） | `scene_01_base` |
| `Gemini_Generated_Image_456120bf077f1a7f.jpeg`（東京湾・ピラミッドなし） | `scene_02_before` |
| `Gemini_Generated_Image_5895fee7b91eb9f3.jpeg`（同アングル・ピラミッドあり） | `scene_02_after` |
| `Gemini_Generated_Image_adec83c87b687466.jpeg`（空撮＋富士山） | `scene_03_compare` |
| `Gemini_Generated_Image_a50ea027770e8ebb.jpeg`（1990年代オフィス＋模型） | `scene_04_office` |
| `Gemini_Generated_Image_1a49925767f14b4c.jpeg`（夕景） | `scene_05_dusk` |
| `Ferry_…mp4`（接頭辞で判定） | `scene_01a_tiltup` |
| `Helicopter_…mp4`（接頭辞で判定） | `scene_01b_summit` |

### 現在の素材状態（2026-12-19）

画像6点＋クリップ2点＝8/12点が実素材、海風SEもフェリークリップ音声から
抽出した実素材。残るプレースホルダーはナレーションja/enとBGMの3点のみ。
詳細は `episodes/ep01_xseed4000/ASSET_REPORT.md`。

## プレビュー／書き出し

```bash
npm run dev -- --port 3000 --host 127.0.0.1     # Remotion Studio
npx tsc --noEmit                                 # 型チェック（npm run typecheck）
npx remotion render src/index.ts Ep01XSeed4000Intro out/ep01_intro_90s.mp4
```

英語ナレーション版は `--props='{"language":"en"}'` を付ける。
静止画確認: `npx remotion still src/index.ts Ep01XSeed4000Intro out/frame-150.png --frame=150`

## 既定値・注意

- HUD文言・ナレーション区間（ダッキング用）・山頂クロップ量は
  `src/data/timeline.json` の初期値。実素材・実ナレーションに合わせて調整する
- BGMダッキング: 通常0.85 → ナレーション中0.32、ランプ18f
- 全体色調補正はシーンレイヤーのみに適用し、HUDはグレード外（分離）
- Remotion のライセンス条件（チーム規模等）は公式ドキュメントを確認すること
