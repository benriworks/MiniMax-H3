# 初日の出編　企画の記録

[再開記録](../RESUME_AND_KNOWHOW_JA.md) ／ [出典](../article/SOURCES_JA.md)

2026-12-31　共通企画CLIで、依頼元が指定した年始向けショート1本の制作範囲を記録した。企画名は sunrise_v01、動画IDは sunrise_short。29秒は指定された25〜30秒の中で選んだ構成案。完成品の評価や公開設定を操作する記録とは分けている。

| 版 | 入力 | この記録で決めたこと |
| --- | --- | --- |
| 1 | [create](01-create.json) | 「なぜ、初日の出は赤いのか？」を消音でも分かる縦動画にする |
| 2 | [research](02-research.json) | 国立天文台と気象庁の資料で、光が通る距離と波長による散乱の違いを照合 |
| 3 | [proposal](03-proposal.json) | 朝日のCG、同じ地点への光の通り道、方向を変える青い光、夕日との関係を1本にする |
| 4 | feedback（ローカルのみ） | 制作依頼の原文はローカルに保存。追加課金なしで本編を書き出して検査し、YouTubeへはアップロードしない |
| 5 | [accept](05-accept.json) | この依頼で示された制作対象だけを確定。別個の試写後の採用返答、上映や投稿、公開の許可は記録していない |

保存後に以下で読み戻し、project.revision が 5、project.phase が capture_planning、project.accepted_proposal の企画IDが sunrise_v01、返答IDが sunrise_brief と確認。保存した依頼文は04-feedback.jsonの text と全文が一致した。以降の書き出しと試写については案件の再開記録を参照。

```powershell
python -B -m tools.studio.content_workspace get --project-id CONTENT_20261231_first_sunrise --revision 5
```
