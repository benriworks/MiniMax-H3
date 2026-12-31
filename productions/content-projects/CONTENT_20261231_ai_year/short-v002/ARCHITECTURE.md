# 縦型ショート v002 の等倍比較

[処理図](ARCHITECTURE_DIAGRAM.md) ／ [変更点と試写](EDITING_REVIEW_JA.md) ／ [採用音声とハッシュ](inputs.json) ／ [時刻表](edit.json) ／ [検査値](qc.json)

## 比較条件

初出の [short-v001](../short-v001/ARCHITECTURE.md) は 1.2 倍。等倍版は同じ14テイクの 24 kHz モノラル WAV を使用する。発話の先頭と末尾の無音を切る規則は以前のまま。両端の切り出し以外は収録原音の PCM を直接複製し、完全一致を確認する。以前の 1.2 倍のミックスを引き延ばさない。BGM は同じローカル原曲「日々是好日」、同じ explanation_v1、発話中の減音、終端フェードを使い、新しい尺に合わせてミックスする。Content ID登録なし。

- 基点は個人forkの 16b610936fcfb2731d4fc08cc0b6231b87bc4d52。親の [人物処理](../actors.py)、[ミックス](../mix.py)、[縦型の時間割](../short-v001/sequence.py)、[画面](../short-v001/art.py)、[書き出し](../short-v001/encode.py)、[検査](../short-v001/check.py) をそのまま読み込む。環境・依存素材は[基準版の入力台帳](../short-v001/inputs.json)を参照。FFmpeg h264_nvenc、Python 3.12、Noto Sans JP を使用した。Studio本体に変更なし。
- [compare.py](compare.py) は基準版の素材を読み込んだ後、独立した Python プロセス内で出力ディレクトリ・名前・音声読込先を設定する。フレーム位置と台詞中の低音量点から字幕を再配置。既存のレンダラーが原音の振幅に合わせて人物の口を動かす。タイトル・説明・サムネイルは元のファイルとバイト単位で一致する。
- 動画、音声、画像の基点は E:/CodexMedia/Projects/AIYear2026。元音声は Audio/short-v001/outputs、利用した部分は Audio/short-v002/clean、ミックスは同じ版の master。Renders/short-v002/a は14カットと結合版、Frames/short-v002 は画面一覧、Exports/short-v002 は試写用の5点。Gitには原音、実動画、API応答は含まれない。新規生成API呼び出しはない。

## 保存済み素材で再検査する

リポジトリ直下から既存の時間割と等倍ミックスを使う。新しい未使用の英数字の名前を指定する。検査用の書き出しと確認画像は別名にする。初回用の引数なし実行は既存の edit.json がある場合に停止する。別のPC上での再現は未確認。

```powershell
$env:TEMP = 'E:/CodexMedia/Projects/AIYear2026/Cache/short-v002'
$env:TMP = $env:TEMP
$env:PYTHONUTF8 = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
python productions/content-projects/CONTENT_20261231_ai_year/short-v002/compare.py --replay replay01
```
