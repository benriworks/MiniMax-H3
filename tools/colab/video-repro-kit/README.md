# Google Colab 動画生成 再現キット
2026-11-30 JST。Codex、Claude Code、その他、シェルで作業できるエージェント向け。Zipを展開し、`SKILL.md` とこのファイルを読ませる。インストール不要の引き継ぎ資料であり、読むだけでは接続・実行しない。

**渡すプロンプト例**
> このキットの SKILL.md と README.md を読み、まずオフライン検証だけ行って。Colabを使う場合は、今回許可されたGPU、CU上限、時間、回収先を確認し、初回はWan 2.1のカワセミを1本だけ。MP4の検証と対象GPUの返却までを結果に含めて。GPUが取れなければ追加購入・別GPUへの切替・無限再試行はしない。

## 中身と前提

- `recipes/wan21_l4_render.py` はカワセミ実測で使用した生成スクリプト。そのまま収録。プロンプト・重みの固定リビジョンと検証情報・seedを含む。Colab標準のPyTorchを継承するため、環境が変われば同一画素や同じ速度にはならない。
- `recipes/build_payload.py` は本キット用。VMにレシピを置いて一度だけ起動するCLI入力をオフラインで生成する。ColabのGPUを借りる機能はない。
- `scripts/watch_colab.py` と `scripts/fetch_video.py` は既存の監視・回収ヘルパー。Colab CLI 0.8.0向け。使い方は `--help`。
- `evidence/` は生成済み5本のマニフェスト。画像・動画・モデル本体・認証情報・アカウント固有の接続情報は含まない。お辞儀4本は条件の記録で、この配布物に実行一式は含めない。

計画に記録：目的 / 対象GPU / 最大試行回数 / CU上限 / 割当から返却までの期限 / 返却担当と代替手段 / 入力の送付先 / 保存先。ログにOAuth情報やアクセストークンを載せない。実在人物なら同意と利用規約を確認。初回のカワセミには入力画像不要。

## 1. GPUなしで準備

Ubuntu / WSL2上で、シェルの作業ディレクトリをこのフォルダにする。WindowsネイティブのCLIを動作前提にしない。Googleアカウントの認証は本人の許可済み環境で行い、コピーした認証ファイルを他のエージェントへ配らない。Python 3.12以上。既存の仮想環境がある場合は再作成しない。

```bash
python3 -m venv ~/.venvs/colab-cli
~/.venvs/colab-cli/bin/python -m pip install 'google-colab-cli==0.8.0'
CLI="$HOME/.venvs/colab-cli/bin/colab"
"$CLI" version
JOB="wan21-l4-$(date -u +%Y%m%d-%H%M%S)-$(python3 -c 'import secrets;print(secrets.token_hex(3))')"
mkdir -p "$HOME/colab-runs/$JOB"
OUT="$HOME/colab-runs/$JOB"
python3 recipes/build_payload.py "$JOB" > "$OUT/run.py"
python3 -m py_compile "$OUT/run.py"
"$CLI" --auth=oauth2 usage
"$CLI" --auth=oauth2 sessions
```

`ffprobe` を用意して `ffprobe -version` を確認。Windowsで保存する場合、WSLからアクセスできる自分のVideos等へ最後にコピーする。ここまでではGPU未確保。

## 2. L4確保・投入（承認範囲内のみ）

```bash
COLAB_CLI_ASSIGN_RETRIES=0 "$CLI" --auth=oauth2 new -s "$JOB" --gpu L4
"$CLI" --auth=oauth2 sessions
"$CLI" --auth=oauth2 usage
```

この環境変数は 0.8.0 の内部割当リトライを無効化する指定。503でも未割当とは決めつけず、確保中にタイムアウトした場合も別シェルで同名セッションを照会してから判断する。GPU名を照会し、endpoint、開始時刻、残高、消費率を記録。次の1行は読み取りのみ。

```bash
printf '%s\n' 'import os,shutil,subprocess; subprocess.run(["nvidia-smi","--query-gpu=name,memory.total","--format=csv,noheader"],check=True); print("disk_free_bytes",shutil.disk_usage("/content").free); print([x.strip() for x in open("/proc/meminfo") if x.startswith("MemAvailable:")])' | "$CLI" --auth=oauth2 exec -s "$JOB"
```

L4でなければ重みを取得しない。実測で約17.57 GB転送。キャッシュ・venv・出力の余裕を加算する。別シェルや別担当で返却できる状態にしてから、以下を**一度だけ**投入。

```bash
"$CLI" --auth=oauth2 exec -s "$JOB" --timeout 600 -f "$OUT/run.py"
```

別シェルで約2〜5分間隔に `usage` と `sessions`、または `python3 scripts/watch_colab.py --once` を照会する。進捗は依存→重み→ロード→推論→エンコード。CLIのtimeoutは無出力時間で、総時間やCUの上限ではない。運用上の上限までに回収と返却を行う。投入後に切れても同じ生成を再送しない。`colab ls -s "$JOB" "/content/$JOB"` で結果を確認。レシピが終わると `done.json` が最後に確定される。

## 3. 回収・返却

```bash
"$CLI" --auth=oauth2 download -s "$JOB" "/content/$JOB/done.json" "$OUT/done.json"
"$CLI" --auth=oauth2 download -s "$JOB" "/content/$JOB/output.mp4" "$OUT/output.mp4"
python3 scripts/verify_video.py "$OUT/done.json" "$OUT/output.mp4" --job "$JOB"
"$CLI" --auth=oauth2 sessions
# 今回の名前と控えたendpointの一致を確認してからだけ停止
"$CLI" --auth=oauth2 stop -s "$JOB"
"$CLI" --auth=oauth2 sessions
"$CLI" --auth=oauth2 usage
```

CLI終了コードだけに頼らない。動画は実際に再生し、Windowsへコピーした場合はコピー先でもハッシュを照合。検証が失敗しても、予算・期限内の回収を打ち切ったら今回分は返却する。対象endpointが残る、名前が不明、照会できない場合は他セッションを止めない。公式Colabの「セッションの管理」で対象を一意に特定できる場合に限り返却。識別も照会もできなければ「返却未確認」と報告し、人の操作に引き継ぐ。ローカルWSLの終了とクラウドの返却は別。

報告：モデルと版 / GPU・VRAM / 尺・解像度・fps・seed / 取得・推論・総時間 / 開始前後のCUと他セッションの有無 / 保存先・SHA-256・再生確認 / 返却後の対象消失。表示差0でも遅延精算はあり得る。

[Google公式CLI 0.8.0](https://github.com/googlecolab/google-colab-cli/blob/v0.8.0/README.md) · [Colabの制限](https://research.google.com/colaboratory/faq.html) · [公式Wan 2.1重み](https://huggingface.co/Wan-AI/Wan2.1-T2V-1.3B-Diffusers) · [公式UMT5配布元](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B-Diffusers)
