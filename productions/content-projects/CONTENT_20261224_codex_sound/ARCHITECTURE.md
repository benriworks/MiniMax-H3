# 球の落下と効果音の編集・再現手順

[図](ARCHITECTURE_DIAGRAM.md) ／ [案件履歴](RESUME_AND_KNOWHOW_JA.md) ／ [素材のサイズ・SHA-256・動作環境](assets-v02.json)

## 入力と責任範囲

- ルートからの相対位置は下記の変数を使用する。共通CLIの調査と企画は [brief.json](brief.json) の順。SQLiteの記録はローカルにあり、再編集にDBアクセスや外部APIは不要。
- Soundへ渡した生成指示は [sound-prompts.json](sound-prompts.json)。音楽なしの5音を各1回生成した。原本は非公開で保存し、同一のWAVを作業名で複製。別PCには `_private/{glass,steel,portal,spin,pop}.wav` を安全に移し、台帳とハッシュを照合する。原本や生成の継続情報をGit・試写先に含めない。指示の再送では同じ録音を保証できない。
- [scene.py](scene.py) と [scene.glsl](scene.glsl) はOpenGLで球、床反射、波紋、光、粒を描画する。固定カメラ、1080×1920、30fps。abの連番を2回使い、fxでは新しい光と動きを加える。popは接地フレームの球を水滴に分ける。連番のハッシュは各フォルダー内のJPEG本体を名前の昇順に連結した値。
- [edit.py](edit.py) は保存済みの音を切り出し、タイミングとゲイン、左右のバランス、端のフェードを調整して重ねる。[配置表](events-v02.json) の時刻はマスター上のイベント、source_sampleは原音内でそのイベントに当たる位置、start_sampleはマスター上のファイル開始。上昇音は音源の先頭基準。波形の高さは各原音で正規化したピークの圧縮表示。聴感音量の比較には使わない。
- 文字は共通の `tools/studio/editorial_captions.py` で保護語・文節を確認し、Noto Sans JPの実フォントでさらに字面と座標を検査。字幕の記述は `CHAPTERS` と [音の説明を含むSRT](captions.ja.srt)。ナレーションなしのためTTS配列は空。外部映像・録音は使用していない。
- [check.py](check.py) が書き出したMP4をデコードする。映像の中央と発音を計測し、[検査票](verification-v02.json)へ記録する。編集判断は[試写記録](EDITING_REVIEW_JA.md)へ。投稿用テキストとSRTは別原稿。

## 再現例

Windows、Python 3.12.2、OpenGL 4.3、RTX 3070 Ti、ModernGL 5.13.0、glcontext 3.3.0、FFmpeg 8.1.2（h264_nvencとAAC）、ffprobe。その他のバージョンは素材台帳。編集用原音と生成済み連番があれば描画を省略できる。初回のみ空のstageへ描画し、既存の連番は検証モードで照合する。別のGPUやドライバーでバイト一致を保証しない。

```powershell
$id = 'CONTENT_20261224_codex_sound'
$a = "productions/content-projects/$id"
$o = "outputs/content-projects/$id"
# 既存素材がある場合
python -B "$a/scene.py" --verify
# 連番が存在しない場合のみ上の行に代えて python -B "$a/scene.py"
# 既存の版を保持し未使用の出力名を選ぶ
python -B "$a/edit.py" replay01 --preview
python -B "$a/edit.py" replay01
python -B "$a/check.py" "$o/replay01/codex-sound-replay01.mp4" --fx 27.5 --pop 32 --output "$o/replay01/qc.json"
```

記録時の実行名は v02。別PCでの通し実行は未検証。各版のMP4と検査票を保存し、既存の書き出し先へ再出力しない。初稿は別の音配置・旧構成で保存し、このコードは改訂版の再編集用。アプリUIやDrive送信の自動化は含まない。
