# 初日の出編　記事の図版と確認範囲

2026-12-31　記事草稿（ローカルの article.zip） ／ [出典の照合](SOURCES_JA.md) ／ [本編の再開記録](../RESUME_AND_KNOWHOW_JA.md)

記事は「初日の出が赤く見えるとき、青い光はどこに行くか」を扱う。本編で次々に切り替わる昼と朝を記事では並べ、同じ海岸に届く光の長さをたどれるようにする。後半は、空の別の方向から届く青い光を説明する。図版は自作のアニメーションを使う。

## 本編のどこを取り出すか

メディア基点は E:/CodexMedia/Projects/FirstSunrise2027。Exports/v002/sunrise-v02.mp4 を復号。30fps、先頭を0コマとする。235、362、533、605コマの実画で主光線の方向、青い矢印と直接光の位置を確認した。採用した3枚は共通して x=0、y=180、幅1080、高さ1440。上の見出しと下の縮尺注記を含めた。縮小せず、JPEG品質96、色差間引きなしで保存した。

| 記事画像 | 位置 | 取り出す範囲の判断 |
| --- | --- | --- |
| paths.jpg（2160×1440） | 7.833秒（235コマ）と12.067秒（362コマ） | 左に太陽が高い昼、右に水平線に近い朝。大気を通る長さを示す目印と同じ位置の観測地点を併置 |
| scattering.jpg（1080×1440） | 17.767秒（533コマ） | 波長の異なる波の図、観測点へ向かう光、別方向に進む青い矢印を残す |

読者が見る順序を本文とキャプションで補い、縮尺どおりでないことを明記する。画像パスは /images/articles/first-sunrise/ を前提とする。動画用の縦表紙を記事カード用の横画像として登録しない。

## 草稿の検査

ローカルの benriworks/blog 作業フォルダーにある AGENTS.md、docs/tone-and-manner.md、docs/visual-identity.md、記事スキーマと2つの文章規範を参照。段落の冒頭、説明の順序と問いの回収、文の長さ、呼びかけの位置を点検。技術記事用の frontmatter スキーマで draft が true、science-education と video-tech が実在、slug が記事とガイドで未使用であることを確認。本文の MDX コンパイルと、本文と概要欄の2件の出典URLの一致も確認した。

本番ブログは変更していない。記事のカバー、ブログへの配置とCI、配信時の実機確認、採用と公開は未実施。

## 図版の再出力

2026-12-31の v002 は Exports/v002/article.zip（1,595,238 bytes、SHA-256 c4dd5502366533f47c25b67207b47a6b656998df93a3e9068c241929f400b34c）と Frames/v002/article/review.html。ZIPの5件はMDX、図2点、閲覧用HTML、files.json。ZIPのCRCと全件の読み戻し、台帳のサイズ・ハッシュ、HTML上の画像3箇所と拡大リンク2箇所、MDXの寸法を照合。スマホ幅360pxから左右の余白を引いた328px相当で、各図の見出し、観測地点、矢印、注記を目視した。実機のブラウザー操作は未検証。

[生成スクリプト](prepare.py) にメディア基点と、未使用の出力先の版を渡す。入力は v002 のみ。出力先は Frames/版/article/ と Exports/版/article.zip。ZIPを展開して review.html を開くと、外部サイトに接続せず記事を読める。幅600px以下では昼と朝を縦に並べる。リンクを押すと別タブで原寸の図を開く。記事本体と図のパスはブログへの受け渡し用。出力前後でSHA-256とZIP内の全データを比較する。

```powershell
python -B productions/content-projects/CONTENT_20261231_first_sunrise/article/prepare.py E:/CodexMedia/Projects/FirstSunrise2027 v003
```
