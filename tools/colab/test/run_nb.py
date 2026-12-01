"""Execute the notebook's cells on CPU with google.colab mocked and tiny weights (smoke test only)."""
import json, sys, types, os
from pathlib import Path
nb, tiny, root = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
cells = [c for c in json.load(open(nb))["cells"] if c["cell_type"] == "code"]
# mocks
g = types.ModuleType("google"); gc = types.ModuleType("google.colab")
drive = types.SimpleNamespace(mount=lambda p: Path(p, "MyDrive").mkdir(parents=True, exist_ok=True), flush_and_unmount=lambda: print("flushed"))
runtime = types.SimpleNamespace(unassign=lambda: print("unassigned"))
gc.drive, gc.runtime = drive, runtime; g.colab = gc
import importlib.machinery as im; g.__spec__ = im.ModuleSpec("google", None, is_package=True); gc.__spec__ = im.ModuleSpec("google.colab", None)
sys.modules.update({"google": g, "google.colab": gc})
ns = {}
for i, c in enumerate(cells):
    src = "".join(c["source"])
    src = src.replace("/content/drive", str(root / "drive")).replace('"/content"', f'"{root}"').replace("/content/", f"{root}/")
    if src.startswith("%%writefile"):
        first, body = src.split("\n", 1); Path(first.split()[1]).write_text(body); print(f"cell {i}: wrote lib"); continue
    if "nvidia-smi" in src and "drama_colab" not in src: print(f"cell {i}: skip GPU check"); continue
    if "pip\", \"install" in src: print(f"cell {i}: skip pip"); continue
    if "dc.download(" in src:
        src = src.replace("BASE_DIR, ENC_DIR = dc.download(ENGINE, ", "BASE_DIR, ENC_DIR = (TINY/'wan22-ti2v-5b', TINY/'wan22-ti2v-5b') #").replace("offload=True", "offload=False")
        ns["TINY"] = tiny
    if "SHOTS = [" in src:
        src += "\nfor s in SHOTS: s.update(width=128, height=96, frames=5, steps=2)\n"
        src += "SHOTS.append(dict(id='s02_i2v', first_frame='inputs/f.png', prompt='she turns', width=96, height=128, frames=5, steps=2))\n"
        src += "from PIL import Image; Image.new('RGB',(400,300),(9,9,9)).save(PROJECT/'inputs'/'f.png')\n"
    if "CONFIRM_RELEASE = False" in src: src = src.replace("CONFIRM_RELEASE = False", "CONFIRM_RELEASE = True")
    if "IPython.display" in src: src = src.replace("display(Video(", "print((").replace(", embed=True, width=640", "")
    print(f"--- cell {i}"); exec(compile(src, f"cell{i}", "exec"), ns)
