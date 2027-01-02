# AIでスタートダッシュ！ v001・v002　制作と再現

[制作記録](RESUME_AND_KNOWHOW_JA.md) ／ [独立したMermaid図](ARCHITECTURE_DIAGRAM.md) ／ [検査結果と入力台帳](verification.json)

## 入力

- MiniMaxH3のルートから実行。Windows、Python 3.12.2、Pillow 12.3.0、NumPy 1.26.4、SciPy 1.13.0、OpenCV 4.11.0、BudouX、FFmpeg 8.1.2。フォントは studio/public/template-assets/NotoSansJP-Variable.ttf。出力は24fpsのH.264 NVENCとAAC 48 kHz。DASH_CPU=1ならlibx264を選ぶ。今回はNVENC。
- 素材は E:/CodexMedia/Projects/AIStartDash の各分類下 v001、冒頭は [layout.py](layout.py) のOPEN。人物は[年末編の人物処理](../CONTENT_20261231_ai_year/actors.py)と[台帳](../CONTENT_20261231_ai_year/characters.json)を元の版から使用。年末編 ce38b49 と同じ2ファイルを同梱。以前のSkydiveのキャッシュと口位置を照合。未整備の環境では WINTER_LIBRARY に元の4動画を含むライブラリが必要。キャッシュごとに124枚を番号順にSHA-256の16進文字列へ変換し、連結してSHA-256を計算。
- [出典](SOURCES_JA.md)の撮影原本は Source/v001/refs/_private。Sound原本は Audio/v001 直下の54.1秒と8秒のWAV、継続用ファイルはローカルのみ。音声は Audio/v001/voice/selected02 に15本。素材と外部サービスの応答はリポジトリに含まない。録音は [台詞](lines.json)、[再収録](retakes.json)、[切り出し](voice_select.py) を参照。
- [narrate.py](narrate.py)、[pickups.py](pickups.py) は初回収録用の外部API処理。保存済み音声の再編集時には実行しない。原本の監査と選択のみをやり直す場合に限り voice_select.py --revision 2 を実行し、元の収録応答を照合する。

## 既存素材からの再編集

以下の例では既存の mix04、cut01 を保持。名前の衝突時は処理を止める。原本の照合後に未使用の版名で実行する。

```powershell
$p = 'productions/content-projects/CONTENT_20270103_ai_start_dash'
$env:TEMP = 'E:/CodexMedia/Projects/AIStartDash/Cache/v001'
$env:TMP = $env:TEMP
python -B "$p/soundtrack.py" mix05
if ($LASTEXITCODE -eq 0) { python -B "$p/render.py" cut02 mix05 }
if ($LASTEXITCODE -eq 0) { python -B "$p/cover.py" cut02 }
if ($LASTEXITCODE -eq 0) { python -B "$p/verify.py" cut02 }
```

1. [soundtrack.py](soundtrack.py) は実録音から発話区間を求め、必要な1行だけ速度を微調整する。共通の editorial_captions と表示用の改行を照合し、発話内の静かな部分に字幕境界を置く。冒頭の操作音にSoundの2原音を合成し、共通の default_bgm_bed と2段のラウドネス測定を使う。出力は master.wav、timeline.json、events.json、mix.json、台詞・曲・効果音の分離WAV。
2. [game.py](game.py) がゲームと動画の物理判定と描画を兼ねる。単体の python -B game.py ではSpaceで走行、もう一度Spaceでジャンプ、Hで幅半減、Rで再挑戦、Wで元の幅に戻す。動画では同じ時刻を与えてフレームを直接生成。手動操作の録画ではない。
3. [art.py](art.py) が既存人物に音量連動の口の動きを加え、ゲーム、引用、見出し、会話を合成。[render.py](render.py) が24fpsで逐次出力。音声の開始時刻は [採用時刻表](timeline.json)。[cover.py](cover.py) がゲームの空と男女を組み合わせて縦型サムネイルを出力。
4. [verify.py](verify.py) で信号・時刻・復号、字幕と判定の確認。再書き出しは Renders/v001 の下に別名で保存する。全編試聴と画面確認後に選んだ版を Exports の新しい版にコピーし、ハッシュを合わせる。投稿操作は含まない。

## v002　冒頭の年号と投稿タイトル

1. [year_title.py](year_title.py) は v001 の完成MP4、年を追記した YouTube-title.txt、概要欄・字幕・サムネイル、mix04、cut01/edit.json と元の映像素材を使う。旧題は Source/v001/YouTube-title-before-2027.txt に退避済み。元動画と冒頭素材のハッシュは [検査結果](year-verification.json) に記録。
2. 初回の実行は上記の環境で `python -B "$p/year_title.py" cut01`。再現時は `DASH_MEDIA` を入力をそろえたE上の別の作業ルートに設定し、Renders/v002/cut01 と Exports/v002 が存在しない状態で実行する。納品済みのディレクトリは消さない。
3. [art.py](art.py) の intro に年付きの1行目を渡し、冒頭168フレームと本編冒頭24フレームを出力。8秒のキーフレーム以降はv001の映像をコピーし、全編のAACを再利用。MP4の題名、尺、フレーム数、圧縮音声と8秒以降の復号映像の一致、全復号を検査する。Exports/v002 に5件を照合して保存。Driveの更新とYouTube Studioの設定は別途実施。
