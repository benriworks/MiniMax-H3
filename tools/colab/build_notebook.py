"""Build drama_scene_colab.ipynb from drama_colab.py so the two never drift apart."""
import json
import sys
from pathlib import Path

here = Path(__file__).parent
lib = (here / "drama_colab.py").read_text(encoding="utf-8")
out = Path(sys.argv[1]) if len(sys.argv) > 1 else here / "drama_scene_colab.ipynb"


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(True)}


def code(text, title=None):
    meta = {"cellView": "form"} if title else {}
    src = (f"# @title {title}\n" if title else "") + text.strip("\n")
    return {"cell_type": "code", "metadata": meta, "execution_count": None, "outputs": [],
            "source": src.splitlines(True)}


cells = [
md("""
# ドラマシーン生成（Google Colab / Wan）

MiniMaxH3 のドラマ制作で、ローカル ComfyUI の代わりに Colab の GPU でショットを作るためのノートブックです。

- **既定モデル**: Wan 2.2 TI2V-5B（文字だけ → 動画、または **最初のコマ画像 → 動画**）。1280×704 / 24fps。
- **予備モデル**: Wan 2.1 T2V-1.3B（文字だけ）。832×480 / 16fps。Colab L4 で実際に完走した組み合わせです。
- 生成物はすべて Google ドライブの `MyDrive/MiniMaxH3_Colab/takes/<ショットID>/take_001_.../` に保存します。**同じショットを撮り直しても上書きせず、新しい take が増えるだけです**（不採用カットも残ります）。
- 音声は出ません。台詞・ナレーション・BGM はこれまでどおり PC 側（Gemini TTS など）で付けます。

**使い方**: メニュー「ランタイム → ランタイムのタイプを変更」で **L4 GPU** を選び、上から順に ▶ を押します。編集するのは「4. ショット表」だけです。終わったら最後のセルで GPU を返却してください（返却しないとコンピューティング ユニットが減り続けます）。
"""),
code("""
import subprocess, shutil
info = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
                      capture_output=True, text=True).stdout.strip()
print("GPU:", info or "なし")
print("空きディスク:", round(shutil.disk_usage("/content").free / 1e9, 1), "GB")
if not info:
    raise SystemExit("GPU がありません。ランタイムのタイプで L4 を選んでから、もう一度実行してください。")
if "T4" in info:
    print("注意: T4 は BF16 が遅く VRAM 16GB のため非推奨です。L4 か A100 にしてください。")
""", "0. GPU を確認"),
code("""
from google.colab import drive
from pathlib import Path
drive.mount("/content/drive")
PROJECT = Path("/content/drive/MyDrive/MiniMaxH3_Colab")
for sub in ("inputs", "takes"):
    (PROJECT / sub).mkdir(parents=True, exist_ok=True)
print("作業フォルダ:", PROJECT)
print("最初のコマに使う画像は", PROJECT / "inputs", "に入れてください。")
""", "1. Google ドライブをつなぐ"),
code("""
import importlib.metadata as md, subprocess, sys
keep = sorted(f"{d.metadata['Name']}=={d.version}" for d in md.distributions()
              if (d.metadata.get("Name") or "").lower() in {"torch", "torchvision", "torchaudio", "triton"})
open("/content/keep-torch.txt", "w").write("\\n".join(keep) + "\\n")
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-c", "/content/keep-torch.txt",
                "diffusers==0.35.2", "transformers==4.57.6", "accelerate>=1.2,<2",
                "huggingface_hub[hf_xet]>=0.34,<1", "ftfy>=6.1", "sentencepiece>=0.1.99",
                "imageio-ffmpeg>=0.5"], check=True)
print("Colab 標準の PyTorch を維持:", ", ".join(keep))
""", "2. ライブラリを入れる（約1〜2分）"),
code("%%writefile /content/drama_colab.py\n" + lib),
code("""
ENGINE = "wan22_5b"  # @param ["wan22_5b", "wan21_1_3b"]
import sys, time, importlib
sys.path.insert(0, "/content")
import drama_colab as dc
importlib.reload(dc)
print("空きディスク:", dc.disk_free_gb(), "GB（必要: 5B は約 36GB、1.3B は約 17GB）")
t0 = time.monotonic()
BASE_DIR, ENC_DIR = dc.download(ENGINE, "/content/hf")
print(f"重みの取得: {time.monotonic() - t0:.0f} 秒")
t0 = time.monotonic()
engine = dc.Engine(ENGINE, BASE_DIR, ENC_DIR, offload=True, vae_tiling=True)
print(f"読み込み: {time.monotonic() - t0:.0f} 秒  ->", ENGINE, dc.gpu_name())
""", "3. モデルを取得して読み込む（初回 約3〜6分）"),
md("""
## 4. ショット表（ここを編集）

1行が1ショットです。項目:

| 項目 | 意味 |
|---|---|
| `id` | ショット名（英数字と `_-.`）。同じ id で回すと take が増えます |
| `prompt` | 英語推奨。人物・服・場所・光・カメラ・動きを具体的に。1ショット1動作 |
| `first_frame` | `inputs/` に置いた画像のパス。指定すると画像から動画（5B のみ）。キャラクターの顔と衣装を揃えたいときはこれを使う |
| `aspect` | `landscape`（横 1280×704）または `portrait`（縦 704×1280） |
| `preset` | `draft`（約2秒・30ステップ、確認用）／`final`（約5秒・50ステップ） |
| `seed` | 同じ seed・同じ設定なら近い結果。別案は seed を変える |
| `negative` | 省略可。出したくないもの |
| `note` | 省略可。メモ（generation.json に残る） |

まず `draft` で構図と動きを確認し、良かったものだけ `final` にするのがおすすめです。
"""),
code("""
SHOTS = [
    {
        "id": "s01_rooftop_run",
        "prompt": ("A young Japanese woman in a charcoal hooded jacket sprints across a wet concrete rooftop "
                   "at dusk, hood up, breath visible, city lights blurred behind her. Low tracking shot from "
                   "the side, the camera keeps pace with her. Cinematic, natural motion, film grain."),
        "aspect": "landscape", "preset": "draft", "seed": 1001,
        "note": "灰の街ふうのテスト。文字だけから",
    },
    # 最初のコマ画像から動かす例（inputs/ に画像を置いてから # を外す）
    # {
    #     "id": "s02_nagi_closeup",
    #     "first_frame": "inputs/nagi_closeup.png",
    #     "prompt": ("She slowly lowers her hood and looks up toward the camera, wind moving her short black "
    #                "hair. Static medium close-up, shallow depth of field, cold blue evening light."),
    #     "aspect": "landscape", "preset": "draft", "seed": 2001,
    # },
]
problems = dc.validate_shots(SHOTS, ENGINE, PROJECT)
print("\\n".join(problems) if problems else f"OK: {len(SHOTS)} ショット")
""", "4. ショット表"),
code("""
problems = dc.validate_shots(SHOTS, ENGINE, PROJECT)
if problems:
    raise SystemExit("ショット表を直してください:\\n" + "\\n".join(problems))
RESULTS = dc.render_all(engine, SHOTS, PROJECT, PROJECT / "takes")
ok = [t for t, r in RESULTS if r["status"] == "done"]
print(f"\\n完了 {len(ok)} / {len(RESULTS)}。保存先: {PROJECT / 'takes'}")
""", "5. 生成する"),
code("""
from IPython.display import Video, display
for take, rec in RESULTS:
    print(rec["shot_id"], take.name, rec["status"], rec.get("inference_seconds"), "秒")
    if rec["status"] == "done":
        display(Video(str(take / "output.mp4"), embed=True, width=640))
    else:
        print(rec.get("error"))
""", "6. 結果を見る"),
code("""
CONFIRM_RELEASE = False  # @param {type:"boolean"}
if CONFIRM_RELEASE:
    from google.colab import drive, runtime
    drive.flush_and_unmount()
    runtime.unassign()
else:
    print("チェックを入れてから実行すると、ドライブを保存して GPU を返却します。")
""", "7. 終わったら GPU を返却"),
]

nb = {"cells": cells, "metadata": {"accelerator": "GPU", "colab": {"gpuType": "L4", "provenance": []},
      "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 0}
out.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("wrote", out)
