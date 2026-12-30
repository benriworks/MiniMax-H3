# Codexで効果音を作る「このボタン、何が起きる？」

2026年12月31日。`CONTENT_20261231_codex_sound_next` に共通CLIで保存した。前作は別案件のまま維持する。依頼文は[初期登録](01-create.json)のtopicを参照。視聴が伸びたという話はユーザーの申告で、視聴回数、視聴維持率、増加理由は確認していない。

| revision | 操作 | 内容 |
| --- | --- | --- |
| 1 | create | 原文と作業タイトルを登録 |
| 2 | [research](02-research.json) | 前作の聞き比べ方と公式2資料を整理 |
| 3 | [proposal](03-proposal.json) | 制作側の企画 `button_v01`、1本 `button_short`、仮尺34秒 |

```powershell
python -B -m tools.studio.content_workspace get --project-id CONTENT_20261231_codex_sound_next --revision 3
```

読み戻し時点でフェーズは `awaiting_feedback`、`accepted_proposal` はnull。特定の演出への採用返答や投稿許可があったとは扱わない。企画版と実際の動画の版は別に管理する。
