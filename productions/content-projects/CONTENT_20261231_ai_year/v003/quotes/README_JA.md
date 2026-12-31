# 横長 v003 の公式ページと告知の引用

2026年12月31日（日本時間）に確認。画像の基点は `E:/CodexMedia/Projects/AIYear2026/Source/v003/quotes`。各PNGと同名の撮影原本はその下の `original` に保存した。[台帳](manifest.json) に原寸、切り出し座標、撮影時刻、ハッシュと原投稿の照合結果がある。[構成段階の出典](../../v003-plan/sources.json) にはテスター事例の出典もある。ここでの確認は引用素材まで。

| 箇所 | 出典と画面範囲 | 引用画像 | 画面に併記するX投稿の該当表現 |
|---|---|---|---|
| 冒頭 | [OpenAI / Sound System Card](https://deploymentsafety.openai.com/sound) の発行元、12月23日の公開日、資料名 | sound.png 1860×990 | [@OpenAIDevs・12月24日](https://x.com/OpenAIDevs/status/2135893530501685493)「We’ve improved sound generation in ChatGPT and Codex.」 |
| 9月 | [OpenAI / ChatGPT Learn・DevDay 2026](https://learn.chatgpt.com/ja-JP/docs/whats-new/devday-2026) の公式イベント見出し、9月29日、ChatGPT「あなたの dot」 | dots.png 2460×1212 | [@OpenAI・9月29日](https://x.com/OpenAI/status/2104984504133918973)「always-on agents」 |
| 10月 | [Anthropic / Claude Duet の紹介](https://claude.com/ja/resources/articles/claude-duet) のClaudeヘッダー、Duetのアイコン、題名、10月21日 | duet.png 2028×1018 | [@claudeai・10月21日](https://x.com/claudeai/status/2112984664256241837)「a proactive agent」 |

## 引用の扱い

- OpenAIの[個別の発表記事](https://openai.com/index/introducing-dots/)とその日本語版、OpenAI Helpの更新履歴・Soundヘルプは撮影時にHTTP 403だった。9月は同日発表のDevDay公式ページ、12月は同日公開のSystem Cardを画面の出典として使う。9月の右側見出しはデバイス間のタスク引き継ぎに関する別項目。dotの説明は左側。日本語版は自動翻訳で、[英語版](https://learn.chatgpt.com/docs/whats-new/devday-2026)でも日付と機能を確認した。
- 記事向けの補足に [Meet dots](https://learn.chatgpt.com/docs/dots) の `dots-learn.png`（2304×1236）、[dot の紹介](https://learn.chatgpt.com/ja-JP/docs/dots) の `dots-ja.png`（2490×1302）も取得した。両方とも年末時点での解説。ここから9月当時の利用条件を推定しない。Duetは初出の10月21日と、12月10日の研究プレビュー終了後の提供範囲を区別する。
- 紹介する機能の説明に必要な画面だけを使う。ロゴやアイコンを単体で切り抜かず、発行元・時期・出典を原図外に示す。掲載元の [OpenAIブランド資料](https://openai.com/brand/) と [Anthropic商標ガイドライン](https://www.anthropic.com/legal/trademark-guidelines) を参照。ロゴ単独の利用、再配布、提携表現の許諾を取得したものではない。公表例と自作デモを区別する。

## 撮影と検証

1. Playwright CLI 0.1.27 の専用Chromeセッションで公開URLを開き、各ページの応答と見出しを確認。台帳の `viewport` はCSS幅・高さ、`dpr` は実画素倍率。新規ブラウザーコンテキストに指定し、ページ読み込み後に描画を待って最上部の表示領域をPNGで保存した。ページのスタイルや本文は編集していない。
2. FFmpegで `source.crop` の左端・上端・幅・高さを元PNGの画素単位で指定し、リサイズを挟まず矩形を抽出。原本から直接抽出したRGB24と保存済みPNGの復号RGB24のSHA-256を照合。5組すべて一致。幅780pxの確認用表示で文字とロゴの欠け、境界、日付の判読性を点検した。
3. 各元投稿はX公式の公開oEmbedエンドポイントで、投稿URL、アカウント、掲載日、上表の文字列を再照合した。添付映像・音声やタイムライン画面は取得していない。初回のWeb確認ではX原投稿ページが直接開かなかったため、X公式埋め込み用本文を使用した。検索の生成要約は使用していない。
4. ローカルの `AIYear2026/Cache/v003/quotes` 内に原本撮影時の `captures.js`、`event.js`、縮小確認画像、埋め込み応答を保存。再撮影は別版で行う。ページの更新・画面幅・自動翻訳・アニメーションの時点によって同じ構図の再取得は保証されない。
