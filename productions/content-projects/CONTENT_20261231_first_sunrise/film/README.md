# 「なぜ、初日の出は赤いのか？」改訂版の編集手順

2026-12-31　sunrise_short v002、縦1080×1920、30fps、29.000秒。ZIP展開後はこのファイルがある階層を開く。リポジトリで編集するときは MiniMaxH3 のルートを使う。

## どこを編集するか

- 映像編集ソフトへ持ち込む場合、配布MP4と同じ0秒に media/Audio/v002/voice.wav と effects.wav を置く。どちらも29秒。元の動画の音は消し、ミックスを重ねない。完成音だけを使う場合は mix.wav。media/narration.srt はナレーション用の別字幕。MP4には要点を短くした日本語が焼き込まれている。SRTを動画上に同時表示すると文字が二重になる。
- ソースの起点は productions/content-projects/CONTENT_20261231_first_sunrise。film/assemble.py の paint に画面の表示語と時刻、write_cover に表紙の組版がある。海の太陽と波は ocean/dawn.glsl、光の色・散乱の方向は film/planet.glsl、地球の合成は film/world.py。音と表示の境界は30fps、PCMは1コマ1,600サンプル。
- 音は sound/take-03.json の display が表示用、text が読みの指定。語りを録り直さず調整する際は同梱した media/Audio/v001/take-03 の7音と sound/mix.py を使う。完全に作り直す手順は sound/README.md、海の試写は ocean/README.md。
- 投稿用のタイトルと概要欄は posting、出典と記事草稿は article、検査は qc。投稿や公開を実行するコードはない。ローカルの完成データは E:/CodexMedia/Projects/FirstSunrise2027/Exports/v002。

## 編集環境と再出力

制作時は Windows、Python 3.12.2、NumPy 1.26.4、SciPy 1.13.0、OpenCV 4.11.0、Pillow 12.3.0、BudouX 0.10.2、ModernGL 5.13.0、OpenGL 4.3対応のGeForce RTX 3070 Ti。FFmpeg 8.1.2、ffprobeとffmpeg-skillはPATH上のものを使う。ZIPにはNoto Sans JPとライセンス、字幕用の共通Pythonモジュールを同梱。Windowsの游明朝Demibold（C:/Windows/Fonts/yumindb.ttf）、日本語のWindows音声合成、実行環境は同梱していない。ZIP単独で使う場合は既存プロジェクトの依存フォルダーも無いためModernGLが必要。別環境の映像の完全一致は未検証。

以下はZIPの展開先で使う例。短いパスに展開し、Eドライブの未使用の保存先を指定する。海は手元の連番をコピーすることもできるが、ZIPには連番を描き直すコードと照合用の台帳を収録した。生成先は連番、可逆AVI、検査等を含めて約3GBを見込む。

```powershell
$job = 'productions/content-projects/CONTENT_20261231_first_sunrise'
$dest = 'E:/CodexMedia/Scratch/FirstSunrise2027/2026-12-31/reedit-01'
if (Test-Path -LiteralPath $dest) { throw '新しいフォルダーを指定してください' }
New-Item -ItemType Directory -Path "$dest/Frames/v001","$dest/Renders/v002","$dest/Exports/v002","$dest/Audio/v001" -Force
$env:TEMP = $dest
$env:TMP = $dest
Copy-Item -LiteralPath 'media/Audio/v001/take-03' -Destination "$dest/Audio/v001" -Recurse
python -B "$job/sound/mix.py" "$dest/Audio" v002
python -B "$job/ocean/render_sea.py" "$dest/Frames/v001/sea" --ss 2
python -B "$job/film/assemble.py" $dest v002
python -B "$job/film/encode.py" $dest v002
python -B "$job/film/assemble.py" $dest cover
python -B "$job/qc/check_sunrise.py" v002 --root $dest
```

元の制作PCで画だけを再編集する場合は、上の音声と海の作成の代わりに、素材ルートの Audio/v002 を保存先の Audio へ、Frames/v001/sea を保存先の Frames/v001 へフォルダーごとコピーする。元の出力先では上書きを防ぐため実行できない。全編を書き出したら、実測値とともに昼から朝、散乱から色の変化、最後の波音を目と耳で確かめる。
