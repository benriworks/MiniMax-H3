# 冒頭アイキャッチ v002 の編集と再現

[構成図](ARCHITECTURE_DIAGRAM.md) ／ [素材と判断](../RESUME_AND_KNOWHOW_JA.md)

- 編集元は E:/CodexMedia/Libraries/ShortsOpeners/20270102。Source/v001/manifest.json の先頭2本の順序とハッシュを検証し、Audio/v001 のSound原音を再利用する。Source/v002/manifest.json に初回書き出し時のハッシュと版を記録。Gitには媒体や私有リンクを入れない。
- Windows、Python 3.12.2、FFmpeg 8.1.2、Pillow 12.3、OpenCV 4.11、NumPy 1.26.4、BudouX、Noto Sans JPの可変フォント。ルートの tools.studio.editorial_captions を使用する。
- opener.py の TOP、FOCUS、END が見本の表示文。差し替え時は実フォント幅と右端の余白を確認する。1秒で1行目、1.5秒で2行目を出す。第117フレームの強調は音声の4.875秒に合わせる。映像は原寸のまま連結し、見本だけにRGBAレイヤーを重ねる。効果音は48kHzのステレオ。
- 再編集時は OUT、CACHE、AUD、FR の出力だけを新しい版に変更する。既存の2本の入力と元のWAVは読み取り専用。次のコマンドはこのフォルダーで実行する。

```powershell
python -B opener.py preview layout01
python -B opener.py render
```

- 画像確認後に書き出し、ffprobe で24fpsと本数・尺、FFmpeg の全編復号でエラー、ffmpeg-skill check で黒画面・停止・音量を確認する。2本の7秒版は同一条件でPCM復号し一致を確認する。出力先に同名動画または音声があるときは上書きしない。
