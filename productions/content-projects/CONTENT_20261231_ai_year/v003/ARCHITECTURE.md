# 横長 v003 の編集と再現

2026年12月31日。基点は個人forkの 16b610936fcfb2731d4fc08cc0b6231b87bc4d52。[独立した処理図](ARCHITECTURE_DIAGRAM.md) ／ [構成案](../v003-plan/PLAN_JA.md) ／ [編集と試写](EDITING_REVIEW_JA.md) ／ [素材台帳](inputs.json) ／ [検査結果](qc.json)

## 入力の境界

- メディア基点は E:/CodexMedia/Projects/AIYear2026。冬服の男女4テイクの既存キャッシュは[人物処理](../actors.py)の PRIOR または CACHE。口位置と496枚の入力を確認。原動画は[以前の入力台帳](../v002/inputs.json)と[人物指定](../characters.json)を参照。書き出し済みの動画、音声、原画、認証情報、撮影した私的な画面はGitに含めない。
- [12か月の台帳](../sources.json)、[特集の出典](../v003-plan/sources.json)、[各社サイトとXの照合](quotes/README_JA.md)、Source/v001 の公開範囲の図、Source/v003/quotes の見出しを使用。BGMは環境変数 AI_YEAR_BGM で指定した保有音源のSHA-256を照合。音楽の再生成なし。
- [冒頭の復元](opening/CHECK_JA.md)は自作3Dモデルと前作の5音の保有原本から。Renders/v003/opening/intro.mp4 と Audio/v003/opening/ のPCM、Frames/v003/opening/button の26枚を使用。音の開始位置の補正は効果音ごとに異なる。
- [時刻表](timeline.json)の H は横長 v002、J は短尺 v001、N は新規収録。[収録原稿](lines.json)と[録り直し](retakes.json)で表示と読みを分離。今回は voices.py が17件、pickups.py が4件を生成。送信前後の記録は Audio/v003/outputs に置く。同じ媒体の再編集にTTSは不要。保存のない端末でこれらを実行すると生成APIが呼ばれる。音声を再生成しても同じ収録にならない。
- [台帳](inputs.json)で個別のbytes、SHA-256、フレーム群の合計と順序付きのハッシュ、Python、NumPy、OpenCV、Pillow、FFmpeg、Noto Sans JPを記録。グループはパス順の数値名PNGに対し16進小文字のSHA-256を上から連結し、再びSHA-256を計算。

## 編集工程

1. [cut.py](cut.py) が原音・発話者・範囲を照合。既存収録は字幕の境界を使い、FFmpegの atrim と atempo=1.2 で24 kHzの音声を作る。音声長の実測値と音量谷から字幕を配置。共通 editorial_captions と実フォントで保護語、68px、最大2行を確認。月末は次の台詞とは独立した12フレームを予約する。
2. 既存 mix.py の原曲、クロスフェード、発話中の減音と二段階のラウドネス正規化を使用。前奏の効果音、声、BGM、月替わり、通知、クリックを合成。マスターは Audio/v003/master/mix.wav。13.25秒までBGMを入れない。
3. [visual.py](visual.py) は v002 の図、冬服の人物、Xの短い引用、権限の説明、記事の事例を発話単位で描画。[bridges.py](bridges.py) が月替わりを付加。[encode.py](encode.py) は冒頭216フレームと40カットを連結し、BT.709の色タグを確定。24fps、H.264、AAC 48kHz、NVENC、3並列。
4. 初回 a で文字・表情を確認。a の検査結果と字幕は同じレンダー先へ保存。b で改行に関わる04・08・11・13・19と結び39だけ再描画。他は同一ボリューム上の変更しないカットをハードリンクで利用した。新規に全カットを作るときは現行のコードと未使用のディレクトリを使う。
5. [verify.py](verify.py) で動画・音声全復号、文字と音量を検査。[publish_kit.py](publish_kit.py) は検査済み b と[投稿原稿](YOUTUBE_JA.md)から手元の試写5点を作る。動画を外部に投稿する機能はない。[inventory.py](inventory.py) は出力と旧版を照合して記録する。

## 保存済み素材からの検査例

リポジトリ直下のPowerShellから、未使用の名前で画像を再構成する。既存の時刻表、原音から速度処理済みのPCM、ミックス、人物、ボタン、既存の引用が必要。ドライブ不在の場合は先に素材の所在を照合する。再検査用の出力先に既存カットを入れない。

```powershell
$part = "productions/content-projects/CONTENT_20261231_ai_year/v003"
$media = "E:/CodexMedia/Projects/AIYear2026"
$env:TEMP = "$media/Cache/v003"
$env:TMP = $env:TEMP
$env:PYTHONDONTWRITEBYTECODE = "1"
$edition = "recheck-" + (Get-Date -Format yyyyMMdd-HHmmss)
python "$part/encode.py" $edition
if ($LASTEXITCODE -eq 0) {
  python "$part/verify.py" "$media/Renders/v003/$edition/AI-2026-v003.mp4"
}
```

作成済みの台帳・字幕・マスターや投稿素材を変更しない。別PCでの復元、別GPUでのビット一致、スマートフォンでの再生は未検証。
