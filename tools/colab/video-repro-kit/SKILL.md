---
name: colab-video-repro
description: Reproduce GPU video generation via the official Google Colab CLI, verify the MP4, and release only the run's own runtime. Use for Colab video generation, reproduction, or recovery.
---

# Colab 動画生成：引き継ぎ用

1. [README.md](README.md) の作業条件を埋める。GPU・CU・時間・入力の転送先・成果物の保存先が合意済みか確認。照会だけの依頼なら割り当てない。
2. Ubuntu / WSL2 から公式 CLI で `usage` と `sessions`。既存の割当を記録し、今回の名前を一意にする。実GPUを確認し、指定外なら今回分だけ返却。認証や割当失敗を迂回せず、結果が曖昧ならまず同じセッションを照会。
3. 初回は入力画像不要の Wan 2.1 カワセミを推奨。ローカルに巨大な重みや CUDA を入れない。重みは開発元の公式配布先を優先し、VM上で取得する。本手順のランチャーは1ジョブ1投入。
4. 別の監視経路と返却担当を確保してから実行。CUはアカウント全体、時間内にMP4回収と返却が終わるように打ち切る。監視表示もCLIのタイムアウトも自動返却ではない。
5. 完了JSON、サイズ、SHA-256、動画ストリーム、目視を確認。停止前に名前とendpointを照合し、停止後は対象endpointが消えたことと利用状況を確認。返却未確認は成功扱いにしない。
6. [実測と画質比較](RESULTS.md) は過去の実測。H3/A100は未生成。ビット単位の同一出力も未保証。
