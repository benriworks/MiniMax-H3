# GPT-6.3 Astra v01 の再編集

コードは個人フォークの codex/gpt63-astra-20261212、この資料と同じツリー。共通部の基準は a511022。記録と再生用の納品物を分離する。入力と出力のサイズ・SHA-256は [台帳](media-manifest.json) に記録する。別PCでの再現は未検証。

## 必要なもの

- Linux x86_64、Python 3.12.14、numpy 2.3.5、scipy 1.17.0、opencv-python-headless 5.1.0.95、pillow 13.0.0、skia-python 144.1、requests 2.34.2、playwright 1.62.0、Chromium、g++、FFmpeg と ffprobe。補助認識は faster-whisper 1.2.1 の small モデルで日本語・CPU int8。
- リポジトリの studio/public/template-assets/NotoSansJP-Variable.ttf と、[Inter Tight](https://github.com/google/fonts/tree/main/ofl/intertight) の可変ウェイト版を refs/InterTight.ttf に配置。OFL.txt も refs/OFL-InterTight.txt に残す。DejaVu Sans Mono は OS のフォント。
- 既存の冬服編 chatgpt62-chat-full-v01.mp4 を出力ルートの _private/ へ置く。329af52 の台帳と照合。cast.py の windows に元の秒数、x、y、幅、高さを記録。参照するのは人物領域のみ。音と字幕は取り込まない。
- 同じ版を再編集するときは撮影PNGと markers.json、voice/ の対象WAV・読み設定JSONを台帳と照合して利用する。これらはcloneには付属しない。音声を新たに作る場合のみ [Nemo 0.26.0](https://github.com/VOICEVOX/voicevox_nemo_engine/releases/tag/0.26.0) Linux CPU x64 版を 127.0.0.1 の50121番で起動。vvppのSHA-256は c28722fe4af0f52907111317c8fc33471f3bf301209e365dc50ec417dd130d56。発話IDには読み・声・速度・抑揚・エンジン版を含める。合成条件を変える場合はIDも更新する。

## 実行順

v01固定の生成処理は空の別cloneを使う。既存の出力がある場所では実行しない。改訂は出力パスと版表記をそろえて変更し、旧版を残す。次の例は上記素材を準備した状態の再編集。新規にWebを撮り直す場合のみ、事前に案件ディレクトリで `python3 quotes.py "$O"` と `python3 title_capture.py` を実行。公式ページのレイアウト変更や再生時刻の差を考慮し、引用位置とラベルを確認し直す。

```bash
ID=CONTENT_20261212_gpt63_astra
O="$PWD/outputs/content-projects/$ID"
mkdir -p "$O"/{_private,refs,voice,stems,qa,release/v01/{short,full}}
cd "productions/content-projects/$ID"
g++ -O3 -shared -fPIC -ffast-math felt.cpp -o "$O/_private/felt.so"
python3 cast.py
python3 voice.py
python3 audio_mix.py short full
python3 example.py
for kind in short full; do
  python3 movie.py "$kind" check && python3 movie.py "$kind" render && python3 verify.py "$kind"
done
python3 kit.py
```

voice.py は実行時にサーバーの版を照合する。音声がすべて保存済みならこの行を省略できる。発話部分は共通BGMの explanation_v1 を使用し、短い合間をまとめて音量の上下を抑える。打球と課題の試聴区間はBGMを外す。verify.py は最終AACから音の最初の閾値通過を測定し、予定との差5ミリ秒以内をこの素材の検査条件とする。波形の小さな別素材への一律適用はしない。qa/decoded-* から各区間を確認する。

企画の作成は register.py で別途行う。既存台帳では重複実行しない。採用の記録は当該企画の返答にだけ適用し、画像、作品、投稿の承認を自動適用しない。
