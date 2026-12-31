# 新春AI進化予想ショートの制作構成

対象は CONTENT_20270101_ai_forecast / forecast-short v001。共通のアプリやStudioの操作に変更はない。作業記録は [再開記録](RESUME_AND_KNOWHOW_JA.md)、処理の関係は [構成図](ARCHITECTURE_DIAGRAM.md)。基点は年末解説版の ce38b49。

## 入力と責務

- [企画](brief.py) は標準の ContentWorkspace に本人の依頼、予想5件の根拠、撮影の対象外理由を残す。実演や公開の承認を作らない。今回は年越し編の morning.png を参照して、男女の冬服を紋付羽織と梅の振袖に変更した。朝日の神社と富士山を配した kimono.png が4カットの共通の開始画。
- [人物映像](animation.py) は cuts 配下の絵コンテと1枚目の画像からMiniMax H3の縦型2K映像を生成。greet 6秒、her 8秒、him 8秒、goodbye 5秒。受付・出力時間・使用量・ハッシュは各カットのローカル generation.json。音声は採用しない。
- [収録](narrate.py) で [最初の台本](lines.json) の14発話を作成。[再収録](pickups.py) は [読みの修正](retakes.json) の5件のみ。Gemini 2.5 Flash Preview TTS、女性Aoede・男性Charon、conversational_v3。字幕と音声の採用版は [タイムライン](edit.json) を正とする。発話速度は等倍。
- [音声編集](edit.py) は [テイク選択](selection.json) と各音声の記録を照合。24kHzで先頭・末尾の無音を整理し、台詞の途中の低音量点で字幕を切り替える。共通の editorial_captions で文節幅を検査した後、art.pyでも実描画幅を検査。BGMと和太鼓は [Sound用指示](sound-prompts.json) で新規生成した別音源。56秒のBGMだけを尺に合わせてテンポ調整し、explanation_v1 で会話中の減音を維持する。和太鼓2打を分け、各発表から0.04秒と0.29秒に同期。48kHzのマスターを作る。
- [縦型画面](art.py) で話者とテロップ、雪、通訳の波形、端末検索の想定例を合成。[順位CG](rank_cg.py) は立体的な金文字を投影し光源、扇、紙吹雪を更新。[作例](vignette.py) は家事ロボットの両腕と、飛行機・宿の提案から承認までを描く。人物は既存映像の再投影に頼らず、今回生成した原動画を切り分ける。

## 再編集

Windows、Noto Sans JP・Serif JP、Python、FFmpeg（NVENC）、OpenCV、Pillow、NumPy、BudouX が必要。版・入力の容量とSHA-256は [入力台帳](inputs.json)。媒体のルートは E:/CodexMedia/Projects/AI2027 で、Source、Audio、Frames、Renders、Exports、Cacheに分け、各v001を使用。認証情報、音声、動画、参照画、Soundの継続用ファイルや非公開URLをGitに含めない。

1. 別の版へ出す際はパスのv001とファイルの版を一緒に変更する。保存済みの人物4カット、Sound原音、TTSの収録記録と音声がある場合、生成処理は不要。生成を意図する場合だけ、対象台詞またはカットのプロンプトと受付状況を確認する。受付中に再送しない。
2. 案件ディレクトリで `python -B edit.py mix01`。作成した Audio/v001/mix01/edit.json と各ステムを試聴し、決定した時間割を案件ディレクトリに保存する。既存のミックスは上書きしない。
3. `python -B encode.py mix01 cut01 0 1 2 3 4 5 6 7 8 9 10 11 12 13`。一部のカットだけでもよい。完了した各カットのフレーム数を検査し、`python -B encode.py mix01 cut01 join` で14本を連結。H.264 24fps、AAC 48kHz。合成段階で再圧縮するのは音声のみ。
4. `python -B posting.py poster poster02` と `python -B posting.py cut01 poster02` でサムネイルと投稿用の5点を保存。投稿操作はしない。`python -B verify.py` で配布先のMP4を全復号し、[検査値](qc.json) と確認画像を取得。目視と試聴を [編集レビュー](EDITING_REVIEW_JA.md) に残す。

この手順は保存済み素材を用いた再編集用。別PCでの再現や生成サービスが同一結果を返すことは未検証。
