# 予約から返却までの改訂版　制作構成

2027年1月3日　carshare_short v004・v005。rev04 は今回の改訂作業をまとめたディレクトリ。映像と音の流れは[構成図](ARCHITECTURE_DIAGRAM.md)、画面の設計は[編集レビュー](EDITING_REVIEW_JA.md)を参照。旧版は[以前の制作構成](../ARCHITECTURE.md)に残した。

## 入力

- 以前と同じ E:/CodexMedia/Projects/CarShareShort20270102 をメディア基点にする。Source/v001/camera.json、Cache/v001 の実写と俯瞰、Audio/v001 の既存BGMと撮影時の効果音、Frames/v002/article を再利用。旧版用の portrait.py と sound/mix.py は共通部品として取り込む。
- Source/v004/app の manifest.json は公式画像14枚の原本URL・用途・座標候補・容量・SHA-256。動画に使う7枚の出典と説明の範囲は[引用記録](article/SOURCES_JA.md)、実際の切り出し位置は [picture.py](picture.py) の quotes。原画像の単独配布は行わない。
- Audio/v004 の aoede01.wav、aoede02.wav、aoede03.wav と各同名JSONは生成原本と照合記録。[初稿](voice.json) と [改稿](voice2.json) の display と reading を分け、音声APIへ読みと演技指示のみ送った。[speak.py](speak.py) は新しい声が必要な場合に限り使う。GeminiのAPI認証は環境変数。テイクを生成し直しても音は一致しない。
- 実行環境、共通フォント、プロキシの解像度は旧版と共通。原本、画像、記事本文はGitの外に保管。別PCでの再構築は未検証。

## 処理

1. [steady.py](steady.py) がドアと収納まわりの固定部分を縮小して追跡する。フレーム間の平行移動・回転・拡大率を部分アフィン変換で推定し、短い揺れを取り除くための行列を Cache/v004/tracks.json に記録。描画時に切り出しと合成して1回だけ座標を変換する。
2. [score.py](score.py) が [timing.json](timing.json) の採用範囲と基準時刻で語り17区間を組む。24kHzの声を48kHz化。速度と音程は変えない。前作の曲の中から波形が近い区間を探し、0.65秒のクロスフェードで長さを合わせた。発話中は explanation_v1 で減音。撮影実音5区間を重ねる。音声検証の正本は Audio/v004/audio-edit.json。途中で数値の保存に失敗した edit.json は使わない。保存済みのWAV全サンプルと再計算結果を照合した。
3. [picture.py](picture.py) が27カットと23種類の字幕をフレーム位置から選ぶ。撮影静止画12カット、アプリの引用7カット、動画8カット。文字は共通の editorial_captions とNoto Sans JPで検査。中央に操作を置き、注釈は2行で表示。冒頭24フレーム目の画像をカバーとして保存する。
4. [encode.py](encode.py) がH.264/AACの本編と試写版を出力し、全コマ復号、中央部の暗転、想定外の静止、音量、同期、Shorts検査を行う。静止画またはアプリの表示を含む区間では、静止を意図したものとして区別する。中央部の検査は縮小した90×160の画面の x=8〜81、y=49〜92 で輝度10未満が91%を超える箇所を記録する。
5. [package.py](package.py) で音声原稿とSRT、アプリ全場面と概要・記事の注釈、記事画像3枚の寸法とハッシュ、MP4と検査結果、ZIPの中身を確認。投稿先への自動送信は行わない。

## 保存済みメディアを使う実行例

リポジトリ直下から実行。v006 は未使用の場合に限る。Cache/v004/tracks.json と Audio/v004/mix.wav は既存の検証済みファイルをそのまま使う。新たに作る場合は新しいメディア基点に入力をそろえ、先に steady.py に基点、score.py に基点と v004 を渡す。各工程でエラーがあれば次へ進めない。

```powershell
$job='productions/content-projects/CONTENT_20270102_carshare/rev04'
$media='E:/CodexMedia/Projects/CarShareShort20270102'
$v='v006'
if ((Test-Path "$media/Renders/$v") -or (Test-Path "$media/Exports/$v")) { throw '別の版を選択' }
python -B "$job/picture.py" $media $v preview
python -B "$job/picture.py" $media $v render
python -B "$job/encode.py" $media $v encode qc
python -B "$job/encode.py" $media $v review encode qc
python -B "$job/package.py" $media $v
```
