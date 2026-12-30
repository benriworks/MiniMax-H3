# 『このボタン、何が起きる？』資料と確認範囲

2026年12月31日。読者は、自分で用意した短い動きに、意図した効果音を付けたい人。今回は赤い押しボタンを使い、音を替える比較と音を重ねる比較を分けて扱う。

## 公式資料

- [OpenAI Help Center「Generating sound in ChatGPT and Codex」](https://help.openai.com/en/articles/20001764-generating-sound-in-chatgpt-and-codex)。効果音の内容や鳴るタイミングを文章で指定し、結果を聴いて調整を頼む例を確認。本文では各利用者の契約や残りの利用量を推定しない。
- [OpenAI「Sound System Card」](https://deploymentsafety.openai.com/sound)（2026年12月23日）。Introductionで、文章から新しい音を作ること、既存録音の編集に対応しないことを確認。今回のファイルの頭出しと合成は制作側の編集に分けた。
- 両ページの本文をWebで確認。撮影担当はこのPCで専用ウィンドウの有無も確認した。収録対象のSound専用画面はアプリ一覧で見つからず、ログイン済みUIの表示、可読性、画面録画は未確認。生成にはこのPCのCodexのSoundプラグインを使用した。機能自体が使えないとの判断には広げない。
- 公式ページの別途撮影ではHelpはHTTP 403だったので除外。System CardはHTTP 200で、メディア案件 `CodexSoundNext20261231` の `Source/v001/card.png`（1500×1100、121,627 bytes、SHA-256 `EBF04869661A02ED22595DC5A784A7914032C8F08CA7FDD1EE85D0848D8DEC07`）で見出しとIntroductionを目視確認。確認用の原本を動画と記事ZIPには入れない。

## 制作資料

- 前作の[制作記録](https://github.com/benriworks/MiniMax-H3/blob/903267ee6f8158e6ca134bab7261666d6934df38/productions/content-projects/CONTENT_20261224_codex_sound/RESUME_AND_KNOWHOW_JA.md)と[記事](https://github.com/benriworks/MiniMax-H3/blob/903267ee6f8158e6ca134bab7261666d6934df38/productions/content-projects/CONTENT_20261224_codex_sound/article/codex-sound-sphere.mdx)で、画の条件をそろえ、音の立ち上がりと動作を別々に計測したことを確認。前作の映像、音、試験結果を今回の測定値に混ぜない。
- 今回の[生成指示](../sound/sound-prompts.json)の英語原文と、読者用の日本語例を照合。制作中に生成した6音をすべて聴取し、音の特徴を波形と比較した。
- ブログ側はローカルにある `benriworks/blog` のAGENTS.md、画像規定、執筆基準、記事スキーマと映像技術・AI開発の両トピックを確認。MDXは草稿。試聴HTMLは独立したレビュー用であり、ブログの既存機能ではない。ブログ用のカバーやバナー、公開時点の規約の再確認、実ファイル配置、記事の公開は別工程。
