# 年間解説の縦型ショート v001

[処理図](ARCHITECTURE_DIAGRAM.md) ／ [入力台帳](inputs.json) ／ [編集判断と確認](EDITING_REVIEW_JA.md) ／ [再開記録](../RESUME_AND_KNOWHOW_JA.md)

個人forkの b1775bf を基点とする。v002の24件から各月1件を選び、親ディレクトリの人物処理とミックス、v002のフォント・人物切り出し、Noto Sans JP、共通字幕処理を使用。対象は Windows、FFmpeg の h264_nvenc、Pythonと依存ライブラリは台帳に記録。映像一式は E:/CodexMedia/Projects/AIYear2026 の各区分の short-v001。公式原図は Source/v001、人物は [既存4素材](../characters.json) と展開済みの496フレーム。BGM は AI_YEAR_BGM に指定した手元の「日々是好日」をハッシュ照合し、explanation_v1 に従って発話中に減音。Content ID登録なし。

## 手順と出力

1. brief.py は案件の企画履歴を7から10へ更新した記録。記録済みの案件には再実行しない。
2. 新規音声の取得は narrate.py、retake.py、opening.py、pickup.py の順。Gemini 2.5 Flash Preview TTS の Charon／Aoede。初回14件は lines.json。差し替え04・05は retakes.json の r2、冒頭は retakes5.json の文で quoted_dialogue_v2 の r6。途中の冒頭案も原本を保持。標準プロファイルを使った r5 は HTTP 400 で拒否されたため、エラー内容を確認し、台詞の読み上げ専用プロファイルで別テイクを収録した。既存録音での再編集に生成APIは不要。
3. sequence.py は採用テイクの録音と原稿・ハッシュを照合。FFmpeg atempo=1.20 の出力を Audio/short-v001/tempo に保存。両端の無音を各最大110msだけ調整し clean へ保存。24kHz PCMと24fpsを基に、共通の editorial_captions で字幕の語と字幅を検査。中間の字幕境界は低音量点を優先。edit.json と SRT を出力し、48kHzのミックスを master に作る。
4. art.py と encode.py が縦型の字幕・図解・月替わりを描画。check.py は全編の復号・音量と字幕・アイキャッチの実フレームを検査。投稿用の画像とテキストは posting.py。検査後、Renders/short-v001/a の動画を Exports/short-v001 に複製して照合。records.py で入力と出力のハッシュを記録。v003の構成資料の検査台帳もここから別ファイルへ写す。

## 録音済み素材からの再編集

リポジトリ直下で実行。保存済みの edit.json、音声、人物、公式図が必要。再検査では未使用のフォルダー名を指定する。出力aは保存し直さない。別PCは未検証。

```powershell
$S='productions/content-projects/CONTENT_20261231_ai_year/short-v001'
$env:TEMP='E:/CodexMedia/Projects/AIYear2026/Cache/short-v001'
$env:TMP=$env:TEMP
$env:PYTHONUTF8='1'
$env:PYTHONDONTWRITEBYTECODE='1'
python "$S/encode.py" replay01
if ($LASTEXITCODE -eq 0) { python "$S/check.py" replay01 }
```
