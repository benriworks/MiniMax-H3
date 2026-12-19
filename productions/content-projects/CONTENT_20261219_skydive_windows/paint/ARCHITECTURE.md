# Windows版Skydive ペイント実演の制作と再現

[案件と進捗](../RESUME_AND_KNOWHOW_JA.md) ／ [独立した処理図](ARCHITECTURE_DIAGRAM.md) ／ [編集判断](EDITING_REVIEW_JA.md)

## 構成

- 案件固有のPython制作スクリプト。Studioの共通機能の変更はない。コードは個人forkの a511022f61ccccba08fd02d1d90e371e78041935 を基点にしたこのディレクトリ。共通4ファイルのハッシュ、使用曲とTTS使用量は [build-inputs.json](build-inputs.json) にある。
- `voice.py` は`SKY_MEDIA_ROOT` の下の `outputs/content-projects/CONTENT_20261219_skydive_windows` を素材基準にする。省略時はコードのワークツリー。`lines.json` の表示文と読みを区別し、保存済みの request、verified とWAVの整合を検査する。`voice/v01` の5本と `voice/paint-v02` の7本を共用。Gemini 2.5 Flash Preview TTS の Aoede、24 kHz。新規7本は計45.037秒、応答に記録された合計1,597トークン。請求額は未確認。通常の編集ではAPI呼び出しなし。未生成の新規台詞を明示して `--generate` を付ける場合だけ別工程となり、再生成した音を既存の尺と同じとは扱わない。
- `material.py` は指定の95秒抜粋のファイル名とSHA-256を照合する。隣の録画は探索しない。入力の映像時刻を表示用30fpsの最近傍へ割り当てる。`_private/paint-input-r1` に入力欄・道具・画面・記事用静止画と元の時刻対応を保持する。初期ウィンドウは (340,122) から (3500,1962) まで。18秒以降のキャンバスは (722,447) から (3118,1843) まで。座標は左上が原点で右辺と下辺を含まない。入力欄の矩形、原本と派生のハッシュは [media.json](media.json) にある。実演素材にデスクトップ全景を使わない。
- `edit.py` が [台詞](lines.json) と共通 `editorial_captions.py` から [音声・字幕・章の時間表](timeline-v02.json) を作る。`art.py` は Pillow と Noto Sans JP Variable で実画面、全体と同じ時刻の拡大、公式ガイドの利用対象の抜粋、字幕を配置する。字幕の基準は56px・幅1730px。`sound.py` は `explanation_v1` を使い、曲の冒頭80秒を1.6秒の重なりでつないでからナレーションを合成する。
- `produce.py` は出力先の存在を検査し、一時フォルダーで H.264 NVENC と AAC へ変換してから版ごとのフォルダーを確定する。`check.py` はデコード、音量、フレーム数、実画面と字幕位置、空の色が変わる境界、素材時刻を確認。`verify_render.py` は全フレームを縮小して再描画と照合し、音声の波形を比較する。`package_review.py` は投稿3点を作り、記事HTML、Markdown、6画像、素材台帳をZIPに収める。ZIPの展開後にローカルのChromeで390pxと1440pxを確認。アップロードと公開を行うコードはない。

## 再現手順

Windows、Python 3.12.2、FFmpeg 8.1.2（ffprobeとh264_nvenc）、NVIDIAの対応GPU、OpenCV 4.11.0、Chromeを使った。フォントのハッシュとPythonパッケージの版は [検査結果](qc-v02.json) にある。音源・録画・公式原図・作業用キャッシュ・音声・納品物はGitに含まれない。

1. 別の空の素材用ルートを用意する。`SKY_MEDIA_ROOT` はそのルート、`SKY_CLIP` は `skydive-paint-demo_4k.mp4`、`SKY_MUSIC` は `nichinichikorekoujitsu.mp3` の正しい絶対パスに設定する。既存レビュー版は上書きしない。
2. 素材基準の `official/guide-windows.png` と、時間表に載った12台詞に対応する `voice/<版>/<ID>/Aoede/` 一式をローカルの保存済み素材から用意する。公式画面は1600×1480の保存画像内の (344,447) から (1237,556) を使った。Webページの再撮影時は座標と内容を再確認する。
3. リポジトリのルートで以下を実行する。キャッシュを使い回す場合は原本と画像のハッシュを再確認する。初稿は `produce.py v01` と `check.py v01`。別のルートでの再現とNVENCのバイト単位の一致は未検証。

```powershell
$env:PYTHONUTF8 = '1'
$a = 'productions/content-projects/CONTENT_20261219_skydive_windows/paint'
python -B "$a/voice.py"
python -B "$a/material.py"
python -B "$a/produce.py" v02
python -B "$a/check.py" v02
python -B "$a/verify_render.py" v02
python -B "$a/package_review.py" --build
python -B "$a/package_review.py" --check
```

4. [初稿](qc-v01.json) と [改訂版](qc-v02.json) の検証記録、[投稿・記事の照合表](posting-v02.json) は制作時点の結果。再出力の際はコードも別の作業コピーを使い、既存記録を保持する。`posting-v02.json` があると再検査はバイト一致を要求するため、別生成のハッシュが異なる場合は新規の検査台帳を用意する。画面・音の再確認、採用と公開は別に扱う。
