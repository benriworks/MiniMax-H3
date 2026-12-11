# 公式資料と確認範囲

確認日 2026-12-12 JST。OpenAIの[ニュースRSS](https://openai.com/news/rss.xml)で発表は12月11日19時 UTC、日本時間12月12日4時。利用枠と料金の情報はこの時点での発表・仕様に限る。

## 発表とデモ

- OpenAI [GPT-6.3 Astra のご紹介](https://openai.com/ja-JP/index/introducing-gpt-6-3-astra/) ／ [原文](https://openai.com/index/introducing-gpt-6-3-astra/)。見出し、テニスの再構成、動画と音の扱い、持続モード、提供条件を照合。対象はAIで生成した一つのテニス動画。物理座標を計測した実写の精度検証には使わない。
- 公式デモの再生ボタンの時刻を種類別に取得し、時間順に並べた。最初の打球1.337秒、地面へのバウンド2.017秒、次の打球2.737秒。間隔は0.680秒と0.720秒。打球から返球まで1.400秒。3点は公式のラベル。音は自作。図中の高さ・奥行き・波形は説明用の表現で、OpenAIの生座標・録音・計測した波形として扱わない。
- 記事のタイトル取得は1440×1120の2倍、図・段落は1440×1470の2.5倍。出典は画面内・投稿文にも記載。title.png は左上と右下 (32,152)–(2848,1748)。demo-shot.png は全体 (61,324)–(2402,1275)、サーブ側 (64,327)–(1616,1201)、音声欄 (75,1412)–(2386,2170)。各場面で共通原図に戻る。段落の引用は persist、score、notice に限定。非公開の撮影原本は _private/ で保管。
- [モデル更新情報](https://help.openai.com/en/articles/9624314-model-release-notes)も参照。ChatGPT・CodexでPlus、Pro、Business、Edu、Enterprise向けに順次提供。3倍はPlus、Pro、BusinessでのGPT-6.2 Astra比。個別アカウントの表示、全プランの倍率、処理速度には広げない。

## 使い方と比較条件

- [動画の分析](https://developers.openai.com/api/docs/guides/tools-video-understanding)。音やフレームを参照する仕組みと料金の考え方。例題は自作画面と合成音で検証する教材。アプリの実操作やモデルからの実測回答は収録していない。
- [持続モード](https://developers.openai.com/api/docs/guides/persistent-reasoning)。CodexとResponses API。APIはベータ。数学の数字は発表本文の比較で、難しい研究問題における推論強度maxの67.3%と持続モードで1問あたり最大24時間の78.5%。差は11.2ポイント。開発業務への効果は未測定。
- [モデル仕様・料金](https://developers.openai.com/api/docs/models/gpt-6.3-astra)。標準テキスト100万トークンの単価と入力272,000超の条件。キャッシュ書き込みと読み取りを区別。0.12ドルは通常の入出力のみ。
- [VOICEVOX Nemo](https://voicevox.hiroshiba.jp/nemo/) の女声1・男声2。動画末尾と投稿文に「VOICEVOX Nemo」を記載。既存作の人物領域に当該回の声を新規合成。BGMはリポジトリの楽曲生成処理。Content ID登録なし。

## 記事の図版候補

[記事草稿](article-draft-v01.md) ／ [素材と媒体の照合表](media-manifest.json)。配置とデータは納品版 article/asset-manifest.json に集約。図の文章や数値は草稿の該当段落にも記載。

| ファイル | 内容・用途 | 出自・確認 |
|---|---|---|
| app-rally-view.webp | サーブ側の映像と二つの推定図を同時に示す。1600×598、62,382 bytes | 上記の発表ページのデモ部分。公表済み資料から必要範囲を引用し、出典を画像の直下に記載。個人の操作画面を含まない。掲載の最終判断は保留 |
| rally.svg | 最初の打球から次の打球まで。1200×630 | 上記3マーカーから比率を計算した自作図。数値を表でも提示 |
| chime.svg | 2秒で50％、4秒で100％。1200×630 | 自作教材に基づく時間軸の図。UIの実写としては使用しない |
| check-the-chime.mp4 | 6秒の練習問題。1920×1080、144フレーム | 画面、風景画、録音の代わりに使う音をすべて作成。実在のアカウントや機密情報を含まない |

記事の想定先は benriworks/blog。対象側のAGENTS.md、docs/visual-identity.md、frontmatterのスキーマ、ai-developmentの実在を確認。ブログの公開用表紙・バナーと本番の動画リンクは別途選定。実アプリの画面は未取得。MDXはdraftの候補として同梱した。
