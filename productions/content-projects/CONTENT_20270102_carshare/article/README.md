# 三井のカーシェアーズの鍵と返却手順　記事用の受け渡し

2027年1月2日。 記事草稿（ローカルの article.zip） ／ [出典と対象条件](SOURCES_JA.md) ／ [タイトル案](../posting/youtube-title.txt) ／ [概要欄案](../posting/youtube-description.txt)

## 記事の範囲

会員登録と予約を済ませた人が、車のそばで「鍵はどこにあるか」「看板はどこへ動かすか」「何を確認すれば返却が済むか」を順に探せるようにする。本文は動画の補足として、出発時と返却時で逆になる鍵の回し方、利用中に車を離れる場合、アプリ内の準備画面、利用終了メールを説明した。撮影当時のスマホ画面を現行仕様として示さない。

## 実写の配置

元映像から3枚を切り出し、Frames/v002/article/stills.json に抽出フレーム、範囲、容量、SHA-256を記録した。鍵に手を伸ばす位置、看板の持ち手、返却時の向きを確認した。画像に動画の字幕は入れていない。

| 受け渡しセットの相対パス | 画像の役割と確認箇所 |
| --- | --- |
| `images/articles/mitsui-carshare-key/key.jpg` | 助手席の収納を開き、奥の鍵へ手を伸ばす。画面の反射や車内のQRコードは除く。 |
| `images/articles/mitsui-carshare-key/sign.jpg` | 持ち手付きの青い看板。看板の形と文字がわかり、周辺の車の番号や駐車場所が読み取れない構図を選ぶ。 |
| `images/articles/mitsui-carshare-key/return.jpg` | 鍵をキーボックスへ戻す手元。鍵の位置と指の動きがわかることを確認する。 |

1. ブログに渡す際は3枚を `public/images/articles/mitsui-carshare-key/` へ配置する。本文の Figure は `/images/articles/mitsui-carshare-key/` から始め、`/blog` は付けない。
2. Figure は1600×900のJPEG。実画と alt、caption を照合した。ブログに組み込んだ時点で幅360pxの表示と拡大時の写り込みを再確認する。
3. MDX は `content/guides/mitsui-carshare-key.mdx` 用。現時点はローカルの草稿で、記事の本番環境には配置しない。音声の制作方法は動画の概要欄に記載した。

## 検査と公開前の残り

ローカルの benriworks/blog にある AGENTS.md、docs/tone-and-manner.md、docs/visual-identity.md、日本語技術文と認知リズムの文章規範を参照。各段落の冒頭、編集上の指示語の混入、問いの回収、文の長さ、節の区切りを点検した。ブログ実装の articleFrontmatterSchema で guide、draft が true であること、life-tools の実在、記事とガイドの slug 重複なしを照合。MDX 本文のコンパイルと、概要欄にある4件の公式リンクがすべて本文にも含まれることを確認した。

記事用カバーは未作成。縦動画のタイトル入り画像をブログのアイキャッチへ転用しない。日付は草稿作成日を仮置きした。公開する場合は運営者が内容と公開日を確認し、公開用カバー画像と代替文を設定してからブログ側のコンテンツ検証、リンク検査、型検査、Lint、テスト、ビルドを実施する。今回ブログのリポジトリへの配置、投稿、一般公開は行っていない。
