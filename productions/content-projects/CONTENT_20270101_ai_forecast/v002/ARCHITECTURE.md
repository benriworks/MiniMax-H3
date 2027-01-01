# 2027年のAI進化予想　新春ショート v002 の制作構成

実行場所は MiniMaxH3 のルート。Windows、Python、FFmpeg、H.264 NVENC、OpenCV、Pillow、NumPy、Noto Sans JP・Noto Serif JP の可変フォント、Segoe UI Bold を使用。版・音源・映像・ハッシュは [inputs.json](inputs.json)、[構成図](ARCHITECTURE_DIAGRAM.md)、[検査結果](qc.json)を参照。制作メディア本体は E:/CodexMedia/Projects/AI2027 配下で、Gitには含めない。

## 保存済み素材からの再編集

1. 初稿の [edit.json](../edit.json) と [rank_cg.py](../rank_cg.py)、Source/v001 の人物原画・映像、Audio/v001 の声・和太鼓・BGM、Renders/v001/cut01 の固定8区間を使う。v002 では Source/v002 の world・lab・robots、Audio/v002 の発話6件が必要。発話ごとに request.json と verified.json の照合も行う。第4位は retake.json の 05b を使う。
2. edit.py は24fpsのフレーム位置から発話、句の境界、和太鼓とBGMを配置。共通の editorial_captions と explanation_v1 を使用。第1位ではコールからCGまでBGMを追加で下げる。検査用の声・和太鼓・BGMと合わせて Audio/v002/mix02 に保存。ナレーション速度は等倍。
3. art.py は男女の実際の映像に、3本の新しい動画、globalcast.py と singularity.py の計算によるCGを組み合わせる。第1位の発話11・12は同じ時刻基準で描画し、話者交代によるCGの飛びを防ぐ。encode.py はほかの8区間を初稿からバイト単位で再利用。変更した6区間のみ映像化し、結合時に全編の音を加える。
4. posting.py は表紙と投稿素材を出力。verify.py は全編復号、画面の変化、台詞・字幕、音量、旧版の不変性と入力素材の一致を検査。実フレームと試聴結果は[編集レビュー](EDITING_REVIEW_JA.md)へ記録する。Driveの保存・再確認は別工程。

## 実行例

以下は今回の処理順。既存の媒体の上に再実行しない。再編集は制作コードと共に次版の出力ルートへ切り替える。edit.py の AUD と SRC は素材も兼ねるため、新しい版では元の収録先を明示し、verify.py の固定区間の照合先も実際の版・カットへ合わせる。

```powershell
$V = "productions/content-projects/CONTENT_20270101_ai_forecast/v002"
$E = "E:/CodexMedia/Projects/AI2027"
python -B "$V/edit.py" mix02
Copy-Item -LiteralPath "$E/Audio/v002/mix02/edit.json" -Destination "$V/edit.json"
python -B "$V/posting.py" poster poster01
python -B "$V/encode.py" mix02 cut01 reuse
python -B "$V/encode.py" mix02 cut01 3 5 7 9 11 12
python -B "$V/encode.py" mix02 cut01 join
python -B "$V/posting.py" cut01 poster01
python -B "$V/verify.py"
ffmpeg-skill check "$E/Exports/v002/AI-2027-Best5-v002.mp4" --platform shorts --content
python -B "$V/mobile.py"
python -B "$V/article_frames.py"
```

mobile.py は同解像度・AAC再利用の試写用コピーを Exports/v002/review に出力し、音声をPCMへ復号して一致を確認する。article_frames.py は [記事用画像台帳](article-images.json) に元映像、時刻、切り出し範囲、ハッシュを保存する。地球CGの欧文は segoeuib.ttf（SHA-256 b169e636719880976a97e94e3b1cb3dbe5f4a38eabc037bf9f2a9165154c3ad2）。

## 新規収録との境界

初稿の承認範囲は[再開記録](../RESUME_AND_KNOWHOW_JA.md)、調査は[出典メモ](SOURCES_JA.md)、企画履歴は revise.py を参照。台帳の更新と外部生成は再編集に不要。新規のH3映像には cuts の3件の指示を生成処理に渡し、音声には voice.py から script.json、retake.json を順に使用。受付情報はEドライブのみ。外部モデルの同一出力、他PCでの再現、実際の請求額は未確認。
