# 『手前の湯のみ』制作の構成

2026年12月31日。構成図は [Mermaid版](ARCHITECTURE_DIAGRAM.md)、採用範囲と再開先は [制作履歴](RESUME_AND_KNOWHOW_JA.md) を参照。

## 入力と責務

企画 v03 の原文と、夜・朝・完全版の制作指示を [Studioの台帳](studio/README.md) に記録した。実画面を扱わない劇場アニメで、素材と検証は本案件に独立して残す。Studio本体と公開APIは変更していない。

- 画像は [生成指示](artwork.json) に基づく8枚。前の冬服の人物基準画2枚を ImageGen で描き直し、こたつ、茶器、湯気を両編に共通させた。初めに night、次に night から morning、pour、circle、question を作成。mochi は morning、newtea は pour と morning、season は pour と night を参照した。表示した night に対する本人の確認を人物の基準にする。
- [animation.py](animation.py) が共通 H3 クライアントと [9件の指示](cuts/) を使う。1カットにつき開始画1枚。ローカルの generation.json で受付を記録し、同一タスクを照会して再送を避ける。受付結果不明のまま再送しない。試写と完成版の再編集には保存済みの source.mp4 だけを使う。生成された動画側の音声は使わない。
- Sound の [語り](voice/README.md) は初回4組と読みの補正2組から9区間を編集。[生活音と結びの音](foley/README.md) は別録り。音声、効果音、結びの音を [soundtrack.py](soundtrack.py) で別々に配置し、48 kHzステレオPCMで出力。夜の問いの後は語りと音楽の各192,000サンプルが0であることを検査する。
- [picture.py](picture.py) は開始・終了フレームと時刻を対応させ、OpenCVで画角と朝の明るさを整える。原素材は1440×2560、24fps。縦4Kへの拡大と字幕描画を分けた。[titles.py](titles.py) が共通の文節処理を通した上で游明朝の実描画範囲を検査する。
- [assemble.py](assemble.py) が各編を合成し、完全版は音なしの2本と連結したPCMから作成。境界でAACの端数が重ならない。試写用の [screening.py](screening.py) は映像を再圧縮し、音声はAACを複製する。

## 検査と保管

[rushes.py](rushes.py) は動作・テロップ・連結箇所の確認画像を作成する。[inspect_film.py](inspect_film.py) は全編をデコードし、縮小した各フレーム、音量、PCMとの相関、結合直前と直後の4K像を比較する。[manifest.py](manifest.py) で音声原本とクラウドの受付情報を除く照合資料を作成する。

大容量データの起点は E ドライブの YearTurn2026_2027。Source と Audio は v001、Renders、Frames、Exports は初稿 v001 と改訂 v002。Git には入力と出力の照合値、指示、コード、草稿、検査記録を残す。原画、動画、音声、ZIP、受付ID、Driveの非公開リンクは含めない。
