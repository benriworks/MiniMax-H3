# 劇場ティザーの制作記事　調査メモ

確認日は2026年12月24日。映画館の本編前に短い映像を置くという発想の背景と、自作の映像や音に関する事実を分ける。外部作品のカット割り、音の聴こえ方、劇場設備の性能は評価していない。

## 外部の資料

| 資料 | 確認範囲 | 使い方 |
| --- | --- | --- |
| IMAX [Behind the Scenes of “Infinite Worlds”](https://www.imax.com/news/behind-the-scenes-of-infinite-worlds) | 公式サイトの英文。2019年5月7日付で、映画の本編前に上映される短編として紹介。閲覧時は[地域別ページ](https://www.imax.com/en/au/news/behind-the-scenes-of-infinite-worlds)に転送された。 | 劇場で本編を待つ時間の話題。現在の上映状況を示すものではない。 |
| IMAX [IMAX® Countdown: Sonic Anthem](https://www.youtube.com/watch?v=rQOA-24VWvI) | YouTubeの[公式oEmbed](https://www.youtube.com/oembed?format=json&url=https%3A%2F%2Fwww.youtube.com%2Fwatch%3Fv%3DrQOA-24VWvI)で題名と投稿元IMAX（@imaxmovies）のみを照合。 | 参考作品の識別。今回の独自制作に関する根拠には使わない。 |
| OpenAI [Generating sound in ChatGPT and Codex](https://help.openai.com/en/articles/20001764-generating-sound-in-chatgpt-and-codex) | 同日確認した公式ヘルプ。音の内容やタイミングを文章で指定し、ステレオの効果音を作って重ねられる。 | 機能の根拠。個別の音の生成結果や編集時の左右の動きとは区別する。 |

外部の映像、音声、画像、ロゴデータは取得せず、記事と映像にも転載しない。公式ページの画像は自作の工程を示せないため、記事の図版はこの案件の3D素材から選ぶ。IMAXの名称は発想の由来を説明するために用いる。公式映像、提携、認定、劇場の上映仕様が確認された作品であるかのように扱わない。

## 制作の記録

- [再開記録](../RESUME_AND_KNOWHOW_JA.md)で依頼、対象、採否を確認。
- [プリズムの描画](../aperture.glsl)と[書き出し](../aperture.py)で光線、色の広がり、カメラの前進を照合。実験装置の光学測定ではなく映像向けの演出。
- [トンネルの描画](../vault.glsl)と[書き出し](../vault.py)で移動式、ゲートの位置、描画間隔を照合。改訂でゲートの位置がそれぞれ7ずつ奥に移ったため、記事は輪の発光係数が最大になる設定上の時刻を説明する。画面全体の明るさや効果音のピークの実測とは別。
- [効果音の指示原稿](../sound-prompts.json)を参照。記事の日本語は英語の指示の要点。

## 草稿の受け渡し

`benriworks/blog` の既定ブランチで `AGENTS.md`、`docs/visual-identity.md`、`docs/tone-and-manner.md`、`src/components/mdx/Figure.tsx`、`content/topics/video-tech.mdx` を再照合。ファイルの識別子は順に `2491c0d9bc2c`、`c31e4e31cbf3`、`4a7fb14c4eea`、`ed802fa7646e`、`948089165d55`。短い制作記として、狙い、実際の手順、実験の範囲に絞る。

候補は `content/articles/prism-theater.mdx` と `public/images/articles/prism-theater/`。記事は下書きで日付は草稿作成日の仮置き。ブログ本体でのslugの重複確認、カバーとバナーの選定、実ファイル配置、ブログ側の検証、公開判断は未実施。
