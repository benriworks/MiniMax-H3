# ChatGPT と Claude Code 技術解説 v002

[処理図](ARCHITECTURE_DIAGRAM.md) ／ [再開履歴](../RESUME_AND_KNOWHOW_JA.md) ／ [入力・環境・検証テイク](inputs.json) ／ [時間割](timeline.json)

## 依存関係

個人forkの 037c141 に保存した初版の [人物処理](../actors.py)・[音声ミックス](../mix.py)・[画面台帳](../captures.json)・[公式履歴](../sources.json) と本ディレクトリを組み合わせる。Studioの一般機能は変更しない。フォントはNoto Sans JP。Windows上のPython、Pillow、OpenCV、NumPy、FFmpegの対象版と入力のSHA-256は入力台帳を参照。初回の書き出しは h264_nvenc を使用。日本語の改行には共通の editorial_captions と BudouX を使う。

- 映像・原音は E:/CodexMedia/Projects/AIYear2026 が基点。Source/v001 の公式図とメニュー、既存の冬服H3動画・位置情報をそのまま読み込む。人物4点の入力は [人物台帳](../characters.json) と WINTER_LIBRARY、展開済みの人物フレームの扱いは[初版の構成](../ARCHITECTURE.md)を参照。Gitには含まれない。
- Source/v002 は企画操作と受け渡しの記録。revision.py は今回の原文・解釈の保存用で、記録済みの案件に再送しない。
- Audio/v002/outputs は Gemini 2.5 Flash Preview TTS の Charon と Aoede、conversational_v3。初回の lines.json を保存し、再録した番号だけ retakes.json の表示・読み・ページと対応する -r2 の録音を優先する。narrate.py、retake.py は初回の録音用。未確定の送信を再試行しない。受領・使用トークンはテイク別に保存し、請求額は算定していない。
- timeline.py は音声と原稿を照合してミックスと字幕を作る。AI_YEAR_BGM は手元の「日々是好日」のパス。SHA-256を確認し、explanation_v1 と2段階の loudnorm を適用。完成後の Audio/v002/master 以下は保護する。Content ID登録なし。
- render.py は時間割を読み、音声の振幅に応じた口の動き、スピーカーと図、公式画像、字幕を合成。26区間を連結し、48kHzのAACを多重化。verify.py は全編の復号、音量、字幕中央時点の文字領域を照合。posting.py は章とサムネイル、records.py は台帳の初回出力用。Exports/v002 の受け渡し5点は書き換えない。

## 音声・原図を再利用する検査例

リポジトリ直下から、未使用の出力名を指定する。次の例では原音・確定済みの時間割・ミックスを読み、APIの送信を行わない。別PCの再現は未検証。

```powershell
$V = 'productions/content-projects/CONTENT_20261231_ai_year/v002'
$E = 'E:/CodexMedia/Projects/AIYear2026'
$env:TEMP = "$E/Cache/v002"
$env:TMP = $env:TEMP
$env:PYTHONUTF8 = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
python "$V/render.py" replay01
if ($LASTEXITCODE -eq 0) {
    python "$V/verify.py" "$E/Renders/v002/replay01/AI-2026-tech-v002.mp4"
}
```

再検査の要約と確認画像は replay01 に保存する。初回 a の検証結果は [qc.json](qc.json)、確認画像は Frames/v002。音声・字幕の変更が必要な場合は別版を設け、固有の出力先を決めてから時間割を更新する。
