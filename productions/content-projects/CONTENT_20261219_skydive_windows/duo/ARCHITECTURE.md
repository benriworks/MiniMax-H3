# ペイント実演を冬服の男女で紹介する2本の制作

[案件と最新版](../RESUME_AND_KNOWHOW_JA.md)／[独立した処理図](ARCHITECTURE_DIAGRAM.md)／[初稿と改訂版の比較](EDITING_REVIEW_JA.md)

## 入力と保存範囲

コード基点は個人forkの ea038a9。案件固有の処理で、共通アプリの機能変更はない。環境・入力・共通コードの版、容量、SHA-256を [inputs.json](inputs.json)、動作を [characters.json](characters.json)、台詞を [takes.json](takes.json) に保存する。ハッシュは制作時のファイルを対象とする。改行コードの異なるチェックアウトではソースのハッシュも変わる。

- `SKY_MEDIA_ROOT` は媒体を持つリポジトリルート。媒体の基準を `outputs/content-projects/CONTENT_20261219_skydive_windows` とする。`SKY_CLIP` は本人が指定した95秒の無音抜粋 `skydive-paint-demo_4k.mp4` のみ。`../paint/material.py` と [従来の矩形台帳](../paint/media.json) を利用する。元録画全体を探す処理はない。入力文2回と操作画面を個別に切り出し、タスクバー、スタートメニューは出さない。
- `WINTER_LIBRARY` は既存の冬服版 review-v02 を持つ作業ツリーのルート。男性の濃紺のリブニット、女性のアイボリーのケーブルニットのH3動画4本（768×1344、24fps、各124フレーム）。`actors.py` が顔の移動に合わせて発話領域を測る。画面の左に質問役、右に解説役を置く。対話では話者の声の強さに応じて口の開きを重ね、聞き手には元のうなずきや視線を残す。音素単位の同期はしていない。
- `voice/duo-v03` と `voice/duo-v04` にある Gemini 2.5 Flash Preview TTS の録音を利用する。男性はCharon、女性はAoede。`talk.py` でv03の要求と結果を、`cut.py` でv04の要求と結果を確認する。`dialogue.json` と `retake.py` は前工程の候補を含む。実際に使う部分の読み、元ファイル、切り出し秒と検証値は `takes.json`、表示文と発話・字幕の位置は [縦](time-short-v02.json) と [横](time-full-v02.json) にある。34本を試聴し、23本の元音声から必要箇所を再利用。新たな音声・人物のAPI呼び出しは0件。
- `SKY_MUSIC` はローカル曲 `nichinichikorekoujitsu.mp3`。[甘茶の音楽工房「日々是好日」](https://amachamusic.chagasi.com/music_nichinichikorekoujitsu.html) を [利用条件](https://amachamusic.chagasi.com/terms.html) に従い使用。両版ともContent ID登録なし。`../paint/sound.py` で explanation_v1 の発話中減音・フェードを適用する。
- 出典は [OpenAI「Meet Skydive」](https://openai.com/index/meet-skydive/) と [Windows版ガイド](https://learn.chatgpt.com/ja-JP/docs/features/skydive?skydive-platform=windows)。2026-12-20、操作、作業中の変更、画面の送信範囲を再確認。実演はペイントの実画面。公式画面の原本は前版で保存済み。今回の映像は実演主体で、公式説明の要約には出典を表示した。

## 組み立てと検査

`cut.py` は原音を24kHzのまま指定秒数で切り、端に6msのフェードを付ける。`editorial_captions.py` で文節改行と固有名詞、`studio.py` で実フォント幅と描画領域を検査。`make.py` は実演、人物、字幕、音楽を統合し、FFmpegのh264_nvencとAACで版ごとに別出力する。初稿と改訂版で映像を変え、台詞と時間軸は固定した。縦動画は専用の画角と配置を持つ。

- `inspect_master.py` は音声と映像を全編デコード、字幕・フレーム・音量・実時間を検査する。`--all` で全フレームを再描画と比較し、各画面の平均絶対差を記録する。縮小サイズは縦270×480、横480×270。音は24kHzモノラルでAACと合成時のPCMの相関を確認。媒体の検査と人の採用は別工程。
- `posting.py` は各版の完成画と二人の動作からサムネイルを組み、概要欄とタイトルを保存する。`article_pack.py` は [記事草稿](article-v02.md) と `blog/paint-v01` の6画像から比較付きの配布用HTMLを作る。共有はプログラムの外で行う。原本・音声・実ファイル・Drive照合ログはGit外。

## 保存済み素材から再現する

Windows、Python 3.12.2、FFmpeg 8.1.2、ffprobe、NVENC対応GPU、Chrome。依存の詳細は入力台帳を参照。4個の環境変数を上記のローカル素材に合わせる。出力を保護するため、新規の作業コピーと空の出力枠を使い、既存の音声・画像と検証ファイル一式を用意する。録画番号を30で割らず、各フレームの元の表示時刻を参照する。既存の切り出しキャッシュ、口元座標を使う場合は対応する抽出処理を省略できる。リポジトリルートからの例を示す。

```powershell
$env:PYTHONUTF8 = '1'
$p = 'productions/content-projects/CONTENT_20261219_skydive_windows'
$a = "$p/duo"
python -B "$p/paint/material.py"
python -B "$a/actors.py"
python -B "$a/cut.py"
foreach ($kind in @('short','full')) {
    python -B "$a/make.py" $kind v02
    python -B "$a/inspect_master.py" $kind v02 --all
}
python -B "$a/posting.py" --build
python -B "$a/posting.py" --check
python -B "$a/article_pack.py" --check
```

初稿の再現は make と inspect_master の版を v01 に替える。既存のレビューを上書きしない。別PCでの実行、APIの新規生成、ハードウェア間のバイト一致は未確認。
