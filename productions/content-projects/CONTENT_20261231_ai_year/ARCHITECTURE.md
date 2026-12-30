# 2026年を振り返る解説動画の再編集

[図](ARCHITECTURE_DIAGRAM.md) ／ [再開と判断](RESUME_AND_KNOWHOW_JA.md) ／ [入力台帳](inputs.json) ／ [画面台帳](captures.json)

案件内のPythonで既存のStudio部品を利用。Studioの起動、設定、一般機能、画面の変更はない。個人forkの a511022 が共通コードの基点。再現には本案件を保存したコミット、Windows、Python 3.12.2、FFmpeg 8.1.2、Pillow 12.3.0、OpenCV 4.11、numpy 1.26.4、BudouX、同じNoto Sans JPとメディアが必要。フォント・共通モジュールと入力の版は台帳で照合する。

## 企画から素材まで

- `plan.py` は Studio CLI を5回呼び、原文・調査・現物確認・横長1本の企画・返答の解釈を保存する。新規案件用。記録済みの案件の再編集で再実行しない。
- `sources.json` の月ごとにChatGPTとClaude Codeを並べる。0〜23の番号はこの順で固定。`lines.json` は表示と読み、`pages.json` は字幕の切れ目。画面は `diagrams.py` の作例と `captures.json` にある引用。説明時点の素材がある場合は撮り直しをしない。
- 大容量の基点は `E:/CodexMedia/Projects/AIYear2026`。部門別の `v001` が初回。Source に実際のメニューと引用、Audio/outputs 相当に各発話の要求・応答・検証記録・WAV、Audio の master に分離音声とミックス、Frames に確認用の画像、Renders/a に27カットと結合版、Exports に試写物。実際の順番は `Audio/v001/outputs/00/voice.wav`、`Renders/v001/a/AI-2026.mp4` など。私的原本と生成応答は外へ出さない。
- `narrate.py` の直接実行は新規TTS用。今回だけ27行を原稿固定後に22.2秒間隔で送信し、Gemini 2.5 Flash Preview TTS、Charon／Aoede、conversational_v3 を使用。検証済みの声のファイルを再編集に使う。未確定の送信は再試行しない。
- 男女は [4素材](characters.json) のH3冬服版。既存の展開済み496枚を読み、なければ `WINTER_LIBRARY` 以下の素材からEのCacheへ構成。口の中心を追跡し、話者のPCM強度で開閉を重ねる。新規人物生成なし。
- `timeline.py` は24kHzの声、記録、原稿を照合。共通の editorial_captions と実幅で検査し、発話内の小音量点付近へ字幕の境目を置く。`mix.py` は手元の「日々是好日」をハッシュ照合し、80秒区間の継ぎ目を1.6秒重ねる。explanation_v1 の減音を会話の短い間にも保ち、二段の loudnorm で48kHzに整える。原曲は再配布しない。[音源](https://amachamusic.chagasi.com/music_nichinichikorekoujitsu.html)／[条件](https://amachamusic.chagasi.com/terms.html)。Content ID登録なし。

## 既存音声での再編集例

リポジトリ直下で、保存済みの `timeline.json`、原音、`master/mix.wav`、引用画像、人物を用意する。下の例は同じ初版の再編集検査。映像と検査の出力を新しいフォルダに分ける。別PCでの動作は未確認。

```powershell
$P = 'productions/content-projects/CONTENT_20261231_ai_year'
$E = 'E:/CodexMedia/Projects/AIYear2026'
$env:TEMP = "$E/Cache/v001"
$env:TMP = $env:TEMP
$env:PYTHONUTF8 = '1'
python "$P/actors.py"
python "$P/render.py" replay01
python "$P/verify.py" "$E/Renders/v001/replay01/AI-2026.mp4"
```

同じ再編集名は使えない。H.264 NVENC、24fps、AAC、3並列。再編集では確認画像、qc.json の既存記録も保護する。新規制作時の順は企画記録、音声、時間割とミックス、書き出し、検査、投稿素材、書き出し版のコピーと一致確認、`records.py` の台帳作成。音を作り直す場合は新たな版と未使用の出力先を設定し、`AI_YEAR_BGM` に曲のローカルパスを渡す。音楽、発話、資料の入力を欠く場合は検証範囲を限定する。

`verify.py` は映像と音声全体の復号、長さ、音量、フレーム数と、字幕75状態の各中央フレームを照合。口の音素同期、日本語の好み、全端末での見え方は保証しない。Driveへの転送・本人の試聴・公開は個別に管理する。
