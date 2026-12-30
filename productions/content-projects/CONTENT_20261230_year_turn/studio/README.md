# 『手前の湯のみ』の企画台帳

2026年12月31日、案件 `CONTENT_20261230_year_turn` の共通CLIで、既存の企画と新しい回答を別々の操作として保存した。旧題「三つ目の湯のみ」を使うプロジェクトの表示名は初回の履歴に残る。現在の対象と版は採用した企画IDで特定する。

| Revision | 記録 | 対象 |
| --- | --- | --- |
| 1〜3 | [初回依頼](../create.json)、[自作例の参照](../research.json)、[比較用企画](../proposal.json) | `year_turn_v01`、採用なし |
| 4 | [添付原文](../PLAN_JA_v02.md)の2本を[企画として登録](04-proposal.json) | `year_turn_v02` |
| 5 | [5つの回答と反映方針](05-feedback.json) | v02からv03への変更 |
| 6 | [改訂案](06-proposal.json) | `year_turn_v03`、3本を提案 |
| 7〜8 | [実施指示](07-feedback.json)と[企画採用](08-accept.json) | 動画制作の指示。基準画の確認、完成品の採用、配信判断は別 |
| 9 | [記事4節](09-article.json) | [ブログ草稿](../article/temae-no-yunomi.mdx)に対応 |
| 10 | [人物への回答](10-feedback.json) | 「この二人で進める」。[二人の設定と基準画の照合値](duo-v001.json)を保存 |

## 照合

```powershell
python -B -m tools.studio.content_workspace get --project-id CONTENT_20261230_year_turn --revision 10
```

読み戻しで採用企画 `year_turn_v03`、根拠 `year_turn_v03_implementation`、3本の仮尺42秒、36秒、78秒、記事4節と人物確認 `year_turn_v03_duo` を確認した。実尺とレビュー結果は[案件の再開記録](../RESUME_AND_KNOWHOW_JA.md)で管理する。

本番の基準画2枚は映像の原本と同じくEの案件領域に保存する。Studioの人物登録はワークスペース内の実ファイルを要求するため、この記録では企画へのコメントとしてユーザーの原文を保持し、参照先の版と実画像のSHA-256で照合する。Studioの人物素材のインポートや `approve-character` は実行していない。

オリジナルアニメに操作画面の撮影対象はない。共通CLIの撮影区分に「対象外」がないため、撮影成功や撮影失敗を架空に記録せず、絵コンテは[制作計画](../PLAN_JA_v03.md)で管理する。revision 10でCLIの撮影可否と絵コンテが未登録のため `ready_for_production` は false。ここでは技術検査、試聴、公開を判定しない。

操作JSONの番号は記録後のrevision、ハイフン以降はCLIのaction。既存の操作には同じoperation_idを使用する。旧版の内容変更や別案件への流用は行わない。
