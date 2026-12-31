# 長尺 v003 構成案の制作と再現

[構成案](PLAN_JA.md) ／ [処理図](ARCHITECTURE_DIAGRAM.md) ／ [台帳](sources.json) ／ [PDF生成](board.py)

対象は本編準備用の図解資料。保存済みの5音から波形を求め、自作の3D映像の連番と冬服二人の静止フレームを組み込む。動画・音源の生成やAPI送信は行わない。v002の発表24項目と出典の並びは[共通の月別台帳](../sources.json)を使う。両社のX投稿と発表記事は資料の下線から直接開ける。添付の第三者映像やロゴの単体素材は含めていない。資料上の演出案と公式の事例を分けた。

## 入力と処理

- Windows、Python 3.12、ReportLab 5.2.0、fontTools 4.51.0、Pillow、NumPy、PyMuPDF、pypdf、Popplerのpdftoppmを使用。Noto Sans JPのウェイト500と800を同じ可変フォントから作成。リポジトリはv002の個人fork b1775bf を基点に本ディレクトリを加える。アプリの機能変更はない。
- E:/CodexMedia/Projects を媒体の起点とする。CodexSoundNext20261231 の Frames/v001 から同じボタンの16・20フレーム目と宇宙船の73フレーム目（0始まり）、Audio/v001 から既存の効果音5件を読み込む。波形は音ごとに絶対値の最大ピークで正規化して表示。音量比較には使わない。二人は Skydive 冬服のローカル展開済み連番から male-question/041.png と female-guide/064.png を使う。展開先は[人物処理](../actors.py)にある PRIOR。原音・連番はGitから取得できない。
- AIYear2026 の Cache/v003-plan にフォント、静止画の下見とPDF校正用ファイル、Frames/v003-plan に5ページの確認画像、Source/v003-plan/check.json に入力11件の相対位置・容量・SHA-256と出力要約を保管。Exports/v003-plan/AI-2026-v003-plan.pdf は提出用のPDF。保存済み版は維持する。

## 再検査

リポジトリ直下で、既存メディアのある同じ環境から実行する。

```powershell
$E = 'E:/CodexMedia/Projects/AIYear2026'
$env:TEMP = "$E/Cache/v003-plan"
$env:TMP = $env:TEMP
$env:PYTHONUTF8 = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
python productions/content-projects/CONTENT_20261231_ai_year/v003-plan/board.py
```

通常は校正版だけを書き直し、Sourceの台帳とExportsの提出版を保持する。初回の提出版作成時にのみオプション `--publish-pdf` を指定した。ローカルへの排他的な新規保存だけを行い、外部サービスに送信しない。変更時は先に別版の保存先を決める。

2026-12-31に全5ページの文字幅、指定台詞、リンク39件のURL集合（22種類）を検査。Popplerで全ページをPNG化し、視覚確認後の画像と提出版の再描画画像が一致した。提出PDFは890,482 bytes、SHA-256 は `c414e0c2c0561d1e4911c2d867479ce189e93a55efc1dc7cb6be7b55a5ce70b5`。実機のタップや別PCでの再制作、本編への採用は未確認。
