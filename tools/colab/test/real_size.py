"""Regression for the 2026-12-01 Colab failure: decode at the real 704x1280 size (tiny random weights)."""
import sys, json, subprocess
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import drama_colab as dc
from PIL import Image
tiny, proj = Path(sys.argv[2]), Path(sys.argv[3])
(proj / "inputs").mkdir(parents=True, exist_ok=True)
Image.new("RGB", (720, 1280), (60, 60, 90)).save(proj / "inputs" / "f.jpg")
eng = dc.Engine("wan22_5b", tiny / "wan22-ti2v-5b", tiny / "wan22-ti2v-5b", offload=False)
shots = [{"id": "p_i2v", "aspect": "portrait", "first_frame": "inputs/f.jpg", "prompt": "she turns", "frames": 9, "steps": 1},
         {"id": "l_t2v", "aspect": "landscape", "prompt": "a rooftop", "frames": 5, "steps": 1}]
assert not dc.validate_shots(shots, "wan22_5b", proj)
for take, rec in dc.render_all(eng, shots, proj, proj / "takes"):
    assert rec["status"] == "done", rec.get("traceback")
    p = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-of", "json", str(take / "output.mp4")]))["streams"][0]
    print(rec["shot_id"], rec["decode"], p["width"], p["height"], p["nb_read_frames"], (take / "latents.pt").stat().st_size)
# re-decode from saved latents into a copy of a take
import shutil
t = next((proj / "takes" / "p_i2v").iterdir()); c = t.with_name(t.name + "_redecode"); shutil.copytree(t, c); (c / "output.mp4").unlink()
v = dc.decode_saved(c, eng, want_i2v=True); print("redecoded", v.stat().st_size, json.loads((c / "generation.json").read_text())["decode"])
