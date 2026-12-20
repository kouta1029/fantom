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
    VideoClipScene.tsx        ← reveal(308f)→15f→tiltup(315f)→15f→summit(307f)、summitは1.05→1.09・origin 50% 85%
    BeforeAfterWipe.tsx       ← 進捗0.18〜0.48で白線ワイプ（scale 1.00固定）
    KenBurnsScene.tsx         ← 比較／オフィス／夕景（scene別scale/pan、黒縁防止クランプ付き）
    UniversalHUD.tsx          ← 左上 left:112px top:64px（EBU R95）、暗色プレート＋eyebrow/title 2段、toneでプレート濃度切替
    FilmGradeOverlay.tsx      ← ビネット＋フレームseedの微細グレイン
    PlaceholderAsset.tsx      ← 欠損時の安全ガード表示
  types/timeline.ts
  utils/timing.ts             ← 総和/正味/シーン開始フレーム/ダッキング計算
  data/timeline.json          ← シーン尺・HUD・音声区間・素材状態（JSON駆動の正本）
```

シーン配分（総和2,760f）: S1 動画30.0s=900f / S2 ワイプ17.5s=525f /
S3 比較15.5s=465f / S4 オフィス15.0s=450f / S5 夕景14.0s=420f。
遷移は各15fフェード重複で正味2,700f。

S1のクリップ尺はフレーム単位で調整済み：指定の10.0+10.5+10.25=30.75sは
15fフェード×2を引くと29.75sで30.0sに0.25s不足し、10.25s=307.5fも非整数の
ため、reveal 308f（10.267s）/ tiltup 315f（10.5s）/ summit 307f（10.233s）
＝総和930f−30f＝900fちょうどに配分した。public側のtiltup（12.0s）/
summit（12.5s）は配分より長いが、RemotionがdurationInFramesで再生を
トリムするためフリーズ末尾は露出しない。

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
- 動画 → 1920x1080・30fps・無音MP4、尺は厳密に合わせる
  （reveal=308f=10.267s / 01a=12.0s / 01b=12.5s）。長い素材はトリム、
  短い素材は1.25倍以内なら時間ストレッチ（スロー再生）で伸ばし、
  フリーズした末尾を見せない（それ以上短い場合のみ最終フレーム複製 tpad）。
  現行クリップは1280x720・24fpsのため720pアップスケール＋ストレッチ
  （reveal 10.027s→x1.024 / 01a x1.088 / 01b x1.133）になる
- 海風SE `bay_wind_sub.wav` は `scene_01a_tiltup` の音声から抽出し、
  12.0sちょうどにトリム／無音パッドして −22 LUFS に正規化
- 音声 → loudnorm 2パス正規化・48kHz：ナレーション ja/en −14 LUFS
  （90.0sちょうどにトリム／無音パッド）、BGM −16 LUFS（Remotion側で
  ループするため尺は変更しない）、SFX −22 LUFS
- 実ナレーションからは silencedetect（noise=-35dB, d=0.35）で発話区間
  `segments: [{startSec, endSec}]` を生成し `timeline.json` の
  `audioDucking.segments`（ja）/ `segmentsEn`（en）へ書き出す。
  プレースホルダーの間は `segments: []` でダッキング無効（BGM一定音量）。
  prepは素材状態・実測尺・segments以外（audioDuckingのゲイン、filmGrade、
  hud eyebrow/title/tone、シーン構成）を上書きしない
- `ffprobe` 実測秒数と素材状態（real / placeholder）を
  `src/data/timeline.json` に反映し、`episodes/ep01_xseed4000/ASSET_REPORT.md`
  に欠損一覧を書く
- 原素材が無いものはラベル付きプレースホルダーを生成するので Studio は落ちない。
  冪等：既存の public 素材をプレースホルダーで上書きしない

### 素材の差し替え

| 種別 | 置き場所 | ファイル名 |
|---|---|---|
| 画像 | `episodes/ep01_xseed4000/raw/images/` | `scene_01_base` / `scene_02_before` / `scene_02_after` / `scene_03_compare` / `scene_04_office` / `scene_05_dusk`（拡張子任意） |
| 動画 | `episodes/ep01_xseed4000/raw/clips/` | `scene_01_reveal.mp4` / `scene_01a_tiltup.mp4` / `scene_01b_summit.mp4` |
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
| `Aerial_view_of_X-Seed_4000_af485f24.mp4`（接頭辞 `Aerial_view_` で判定、改名せず別名解決） | `scene_01_reveal` |
| `Ferry_…mp4`（接頭辞で判定） | `scene_01a_tiltup` |
| `Helicopter_…mp4`（接頭辞で判定） | `scene_01b_summit` |

### 現在の素材状態（2026-12-19 夜・音声配置後）

画像6点＋クリップ3点＋海風SE＋日本語ナレーション＋BGM＝12/13点が実素材。
残るプレースホルダーは英語ナレーションのみ（`segmentsEn: []`）。
海風SEはscene_01（30s）の間ループ再生し、冒頭30fフェードイン・
末尾75fフェードアウト、音量0.85。
詳細は `episodes/ep01_xseed4000/ASSET_REPORT.md`。

### 音声の配置と前処理（2026-12-19）

- 日本語ナレーション: シーン別WAV `raw/audio/ja/scene_01.wav`〜`scene_05.wav`
  （VOICEVOX 青山龍星、21.094/12.441/13.371/13.913/12.121s）。prepが
  開始オフセット 2.5 / 30.5 / 47.5 / 62.3 / 77.0s（最終文は約89.12s終了、
  `scripts/prep_assets.py` の `NARRATION_JA_SCENE_OFFSETS_SEC`）で90.0s
  トラックへ合成し、-14 LUFS・48kHzへ正規化する。単一ファイル配置も
  フォールバックとして可（シーン別が優先）。
- BGM: `raw/bgm/dark_ambient_documentary_bgm_90s.mp3`（90.0s）を
  -16 LUFS・48kHzへ正規化。海風SEは-22 LUFS。
- ダッキング区間: prepのsilencedetect（-35dB / 0.35s）で実ナレーション
  から `audioDucking.segments` を自動生成（2026-12-19実測33区間、
  2.569〜89.042s）。発話中はBGMゲイン0.85→0.32
  （attack 8f / release 18f）。
- raw/配下のバイナリは `.gitignore` 対象でローカルのみ（GitHubへは
  テキスト変更だけがpushされる）。clone後は音声・映像の原素材を
  raw/へ再配置して `npm run prep` が必要。
- リビール映像は `raw/clips/scene_01_reveal.mp4`（正規名）も配置済み。
  元の `Aerial_view_of_X-Seed_4000_af485f24.mp4` も残しており、
  prepは正規名を優先する（二重処理なし）。
- 音付き90秒テストレンダー済み（2026-12-19夜、`out/ep01_intro_90s.mp4`、
  69.7MB、レンダー19分50秒・concurrency=2）: 1920x1080/30fps/2,700f/
  90.005s、AAC 48kHz、最終ミックス -14.57 LUFS integrated /
  TP -0.22 dBTP（ピークは高め。公開前にリミッター等の最終マスタリング
  検討）、blackdetect黒区間0件。ナレーション無音区間（43.5〜47.0s）の
  BGMレベルは素材比-1.4dB＝ゲイン0.85ちょうどで、ダッキングの
  ベースゲイン適用を確認。

## プレビュー／書き出し

```bash
npm run dev -- --port 3000 --host 127.0.0.1     # Remotion Studio
npx tsc --noEmit                                 # 型チェック（npm run typecheck）
npx remotion render src/index.ts Ep01XSeed4000Intro out/ep01_intro_90s.mp4
```

英語ナレーション版は `--props='{"language":"en"}'` を付ける。
静止画確認: `npx remotion still src/index.ts Ep01XSeed4000Intro out/frame-150.png --frame=150`

## HUD文言と根拠

| シーン | eyebrow | title | 根拠 |
|---|---|---|---|
| 01 | HEIGHT / 4,000 m | TOKYO BAY CONCEPT | 計画高さ4,000m |
| 02 | SEA BASE / 6 km | MARITIME FOUNDATION | 海上基部の直径約6km |
| 03 | VS MT. FUJI / +224 m | SCALE COMPARISON | 富士山3,776mとの差（4,000−3,776=224m） |
| 04 | 800 FLOORS | CONCEPT c.1989–1995 | 800階。提案年は1989（日本語資料）／1995（英語資料）の揺れがあるためレンジ表記 |
| 05 | 500K–1M POP. | EP. 01 — X-SEED 4000 | 想定人口50万〜100万（旧「6,000,000 RESIDENTS」は過大のため廃止） |

HUDプレートは `rgba(8,12,18,opacity)`＋backdrop blur(8px)。濃度は
`hud.tone` で切替：bright（シーン01〜03）は
`filmGrade.hudPlateOpacityBright` 0.76、dark（04/05）は
`hudPlateOpacityDark` 0.55。eyebrow/titleとも文字影
`0 1px 10px rgba(0,0,0,0.85)`。

## 既定値・注意

- 調整値はすべて `src/data/timeline.json`：HUD eyebrow/title/tone、
  クリップ別 scaleFrom/scaleTo/origin（summit 1.05→1.13・origin 50% 85%
  で基部を画内に残す）、Ken Burns（S3 1.0→1.06 pan -12/-6、S4 1.06→1.01
  ズームアウト pan 10/4、S5 1.0→1.05 pan 0/-10。panは総移動量で
  -pan/2→+pan/2、scale 1.0付近では黒縁防止のためオーバースキャン余白へ
  クランプされる。ワイプのシーン02はscale 1.00固定）、
  filmGrade（contrast 1.05 / saturate 0.86 / vignetteStrength 0.30 /
  grainOpacity 0.04 / hudPlateOpacityBright 0.76 / Dark 0.55）
- BGMダッキング: `audioDucking`（enabled、bgmBaseGain 0.85、
  bgmDuckGain 0.32、attackFrames 8 / releaseFrames 18）。
  選択言語の segments（ja=`segments`、en=`segmentsEn`）を走査する。
  segments が空ならダッキング無効
- 全体色調補正はシーンレイヤーのみに適用し、HUDはグレード外（分離）
- Remotion のライセンス条件（チーム規模等）は公式ドキュメントを確認すること

## 2026-12-20 耳チェック修正

- 尺再配分: scene_01 900f→870f（29.0s、summit 307f→277f）、
  scene_03 465f→495f（16.5s）。総和2,760f・正味2,700fは不変。
  ネット開始 0/28.5/45.5/61.5/76.0s。ナレーションオフセットは
  2.5/29.5/46.5/62.3/77.0sで、scene_03末文は約59.8sに終わり、
  61.0sの遷移フェードまで約1.2sの無音が入る。
- 「海上」の聞こえ方: 読み自体は「カイジョオ」で正しく、ひらがな
  表記でもaudio_queryが同一のため、scene_02冒頭を「海の上の基部」、
  scene_05冒頭を「うみのうえに抱く」に言い換えてVOICEVOX再生成
  （青山龍星 style13、話速0.95等は従来どおり。旧wavは
  your_files/fantom_narration/v2/*.wav.bak に保管）。
- scene_01後半（ナレーション終了後の見せ場）: summitズーム
  1.05→1.13に強化、海風SEは19〜28.5sで音量0.85→1.15へ
  緩やかに上昇（Documentary.tsx）。

## 第1章（1:30〜5:00 / 210秒）2026-12-20

- コンポジション `Ep01XSeed4000Chapter1`（1920x1080・30fps・
  正味6,300f=210.00s）。第0章 `Ep01XSeed4000Intro`（2,700f）は不変。
- シーン尺: スロット15/35/40/45/45/30s。総フレームは遷移15f×5の
  重複を差し引いて正味6,300fになるよう、最終シーン以外に+15fした
  465/1065/1215/1365/1365/900f（総和6,375f）。ネット開始
  0/450/1500/2700/4050/5400f。設定は `timeline.json` の `chapter1`。
- 静止画（raw/images、2048x1152→1920x1080 PNG）:
  ch01_01_tokyo_density / ch01_02_bay_reclamation /
  ch01_03_design_blueprint / ch01_04_skyscraper_lowangle /
  ch01_05_empty_bay_horizon / ch01_06_ch1_outro_mist。
  アップロード原本との対応はASSET_REPORT参照。raw/publicバイナリは
  gitignore対象（ローカルのみ、clone後は再配置+prep）。
- ナレーションV4（青山龍星、1,168文字・発話192.73s）:
  raw/audio/ja/ch01_01..06.wav を prep が章内オフセット
  1.5/17.981/50.328/90/135/180s で210.0sトラックへ整列し
  -14 LUFS正規化（実測-14.03）。silencedetect区間67件を
  `chapter1.audioDucking.segments` へ記録（第0章のsegmentsは不変）。
  BGMは第0章の90s素材をループし、同じゲイン
  （0.85→0.32、attack 8f / release 18f）でダッキング。
- 章タイトルカード「第1章 膨張する東京と、垂直の発想」は頭1.5sの
  無音に重ね、75fで消える（scene1 HUDは75fから）。章末は最終発話
  209.087s後の0.9sで黒へフェードし第2章へ接続。
- `TimelineHud`（ch01_03、ネット1500〜2700f）: 下部中央
  bottom:120px・幅1440pxの年表バー。3ノード
  （1980s後半 / 1989–1995頃 / X-Seed 4000）、アクティブ点
  #38BDF8がシーン3分割で進行。プレートrgba(8,12,18,0.76)。
- `TokyoBayOverlayHud`（ch01_02 ネット450〜1500f、ch01_05
  4050〜5400f）: 同心円グリッド中心(1330,560)・外円r330
  （直径約6km相当、約8秒周期の微パルス）、ラベル+スケールバー
  （0—3km—6km、480px）プレートは左下 left:112 / bottom:96。
- filmGradeは第0章と同一値。フルレンダーは未実施（静止画確認のみ）。

### 第1章修正（2026-12-20、レンダー確認後）

- 誤読修正: ch01_03「高さ1,000メートル」が「こうさ」と読まれていた
  （queryかな コオサセンメエトル）。合成テキストを「たかさせんメートル」
  に差し替えて再生成（タカサセンメエトル確認、36.189s→36.275s）。
  ch01_04 / ch01_06 / ch02_01 / ch02_04 の「高さ」はすべてタカサで
  正常（再生成不要）。旧wavは your_files/fantom_narration/ch01/ と
  raw/audio/ja/ の ch01_03.wav.bak。オフセット不変、prep再実行で
  segments 67件（第0章33件不変）。
- TimelineHud: 3項目目を「高さ4,000m / 800階層 / 50万〜100万人」に
  短縮し説明文22px・nowrapで1行化（「規模」の1語改行解消）。
- サブカット化（timeline.json chapter1 scenes[].subCuts、15f
  クロスフェード、総尺は正味不変）: ch01_04は465/470/460fの3カット
  （ワイド・ズームイン→チルトアップ+ズーム→寄りからズームアウト+パン、
  ネット境界3150/3605f）、ch01_06は315/315/300fの3カット
  （引き→遠景の船へ寄り origin 55% 68%→保持、境界5700/6000f）。
  実装は KenBurnsScene の subCuts 分岐（第0章は従来動作）。
- TokyoBayOverlayHud variant: ch01_05は variant="second"（外円r390・
  中心(1260,500)、ラベルプレート右下 right:112/bottom:72、スケール
  バー560px）。ch01_02は従来どおり。
- 検証: tsc/eslint 0件、Intro 2700f / Chapter1 6300f、要所フレーム
  out/ch01fix-frame-*.png 目視済み。フル再レンダーは未実施。

### 第2章（5:00–10:00、300秒）実装（2026-12-20）

- ナレーションv2確定値: 1,501字・発話249.59秒・無音約50.4秒
  （当初目安の約1,700字/280秒ではない）。開始オフセット
  1.5/40/95/150/210/265s、最終発話289.529s終了。prepで300.0s
  トラックへ整列し-14 LUFS、segments 87件を
  `chapter2.audioDucking.segments` へ（第0章33件・第1章67件不変）。
  BGMループ+ダッキング0.85→0.32。外殻=がいかく、チタン合金・
  制振装置の記述は台本・HUDともになし。
- 画像5点（番号はセクションと1つずれる）: ch02_01_truss_closeup
  （霧のトラス接写、section02）、ch02_02_sea_base_caisson
  （ケーソン工事空撮、03）、ch02_03_upper_clouds（雲海上の頂部
  フラット、04）、ch02_04_wind_truss_view（見上げトラス、05）、
  ch02_05_blueprint_detail（断面図面俯瞰、06）。section01は専用
  画像なしのためblueprint_detailを流用し、章タイトル+断面HUDの
  立ち上げ背景とした。
- 構成: スロット40/55/55/60/55/35s、総尺1215/1665/1665/1815/
  1665/1050f、15fフェード×5で正味9,000f。各シーン10〜15s
  サブカット3〜4本。章タイトル「第2章 骨格と、重さと風」は頭
  1.5s無音、章末は295〜300sで黒フェード（BGM継続）。
- `ConicalSectionHud`（section01〜03）: 右側プレート
  right:96/top:150/幅620px、SVG円錐断面（高さ4,000m・基部直径
  約6km・傾斜約53°、荷重伝達ラインのダッシュフロー、phase3で
  ケーソン模式ティック強調）。
- `ZoningHud`（section04〜05）: 右側プレートright:96/top:130/
  幅640px、800階層3帯（下層 港湾・インフラ／中層 業務・居住／
  上層 雲海・低気圧・低温）の段階点灯+高度目盛り
  0/2,000/3,776（富士山）/4,000m。気圧・気温の具体値はなし。
- filmGradeは第0・1章と同一値。検証: tsc/eslint 0件、
  Intro 2700f / Chapter1 6300f / Chapter2 9000f、要所フレーム
  out/ch02-frame-*.png 目視済み。
- テストレンダー実測: out/ep01_chapter2_300s.mp4 260.9MB、
  1920x1080・30fps・9,000f・300.011s、最終ミックス
  -14.26 LUFS / TP -0.05 dBTP / LRA 10.50。黒区間は章末
  フェード299.33〜299.97sのみ。無音(-45dB,1s+)は89.28〜
  90.79sの1件（発話間隔+BGMループ継ぎ目90sが重なった箇所）。
  TPは第0・1章より高く最終マスタリング対象。
  注意: /tmpは512MB tmpfsのため長尺レンダーは
  TMPDIR=~/workspace/fantom/.tmp-render 指定が必要
  （stitch段階でNo space leftになる）。

### 図解ハイブリッド3モード再設計+第3章足場（2026-12-21）

- 図解表示を「常時サイドHUD」から3モード運用へ再設計:
  `full`（フル画面図解10〜15s、背景を約brightness 0.35相当に暗転
  +中央に大判SVG段階描画、シーンHUDプレートは非表示）/
  `overlay`（短尺サイドHUD、退場はopacity+10pxスライド）/
  `none`（映像のみ、サブカット主体）。スケジュールは
  timeline.json各シーンの `hudWindows`
  [{component, mode, fromSec, toSec, phase?}]（章内相対秒、
  窓外はnone）。実装は `src/components/DiagramWindows.tsx`
  （暗転バックドロップ+振り分け）と各HUDの `mode` prop。
- 第2章ウィンドウ: section full 8〜20s（phase1、シルエット→53°→
  4,000m/約6km→荷重ライン段階描画）、section overlay 55〜67s
  （phase2荷重伝達）/110〜122s（phase3ケーソン）、zoning overlay
  168〜186s（雲海ピーク帯の高度目盛りのみ）。210s以降
  （風・振動・資材+断面図余韻）はnone。常時表示は解消。
- BGMループ継ぎ目恒久対応: 90s素材は弧形（頭尾が弱く継ぎ目で
  約20dB低下、89〜91sで露出）のため、prepが定常区間25〜75sから
  10sラップ・クロスフェードで40.0sシームレスループ
  `bgm_loop.wav`（-16 LUFS）を生成（timeline audio.bgmLoop）。
  第1・2・3章はbgmLoopをループ、第0章は終端フェードのある
  90s原素材を維持。継ぎ目RMS実測: ループ末尾38〜40s -16.03dB →
  頭40〜42s -15.96dB（連続）。
- 第2章末尾音声確認（9:41〜9:56=章内281〜296s）: 最終発話
  セグメント289.477s終了、289.491sから300sまで無音、ch02_06
  wav末尾は24.4s時点でRMS -42.8dBへ自然減衰（切れ目なし）。
  黒フェード295〜300sは映像のみで調整不要。
- 第3章（10:00〜15:00、300s）足場: 台本・ナレーション・専用
  静止画は未着のため、既存静止画流用のプレースホルダ6シーン
  （スロット45/50/60/55/50/40s、総尺1365/1515/1815/1665/1515/
  1200f、正味9,000f）+bgmLoopのみ（narrationJaはplaceholder、
  実素材化まで音声トラックなし）。章タイトル「第3章 生活と
  都市機能」。新規HUD: `VerticalFlowHud`（800階層縦動線、
  幹線シャトル+支線ノード、full 2.5〜15s / overlay 60〜72s）、
  `LifeSupportHud`（水・熱・電力/生活圏ユニット/区画隔離・復旧、
  nowrap、full 160〜175s / overlay 210〜225s）。265〜300sはnone。
  必要素材: 第3章台本、ナレーションch03_01..06.wav、専用静止画、
  prepへの第3章整列追加（CH03_NARRATION_STEMS定義済み）。
- 検証: prep正常（bgm_loop real、missing 1/27=enのみ、segments
  第0章33/第1章67/第2章87不変）、tsc/eslint 0件、コンポジション
  Intro 2700f / Chapter1 6300f / Chapter2 9000f / Chapter3 9000f。
  静止画12点（第2章full/overlay/none+第3章full/overlay/none、
  out/ch02v2-*.png・out/ch03-*.png、コンタクト
  out/hybrid-contact.png）目視済み。
- 第2章v2フルレンダー: out/ep01_chapter2_300s_v2.mp4 279.9MB、
  9,000f・300.011s、最終ミックス-14.19 LUFS / TP +0.04 dBTP /
  LRA 11.90（TPは最終マスタリング対象、bgmLoop定常化で旧版
  -0.05から上昇）。黒区間は章末フェード299.33〜299.97sのみ、
  無音(-45dB,1s+)なし（旧版89.28〜90.79sの継ぎ目無音は解消。
  88〜90s RMS -42.82dB→-30.00dB）。
- 第3章プレビュー: out/ep01_chapter3_preview30s.mp4 26.4MB、
  900f・30.016s（フル300sレンダーは素材確定後）。
