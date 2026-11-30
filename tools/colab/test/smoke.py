import sys, json, subprocess
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import drama_colab as dc
from PIL import Image
tiny, proj = Path(sys.argv[2]), Path(sys.argv[3])
(proj/"inputs").mkdir(parents=True, exist_ok=True)
Image.new("RGB", (300, 500), (200, 80, 40)).save(proj/"inputs"/"nagi_first.png")
takes = proj/"takes"
# wan22 (T2V + I2V on shared components), offload off on CPU
eng = dc.Engine("wan22_5b", tiny/"wan22-ti2v-5b", tiny/"wan22-ti2v-5b", offload=False, vae_tiling=True)
eng.t2v.vae.enable_tiling(tile_sample_min_height=64, tile_sample_min_width=64, tile_sample_stride_height=48, tile_sample_stride_width=48)
shots = [
  {"id": "s01_t2v", "prompt": "a hooded woman runs across a rooftop", "width": 128, "height": 96, "frames": 5, "steps": 2, "seed": 1},
  {"id": "s02_i2v", "prompt": "soldiers open the door slowly", "first_frame": "inputs/nagi_first.png", "width": 96, "height": 128, "frames": 9, "steps": 2, "seed": 2},
  {"id": "s01_t2v", "prompt": "a hooded woman runs across a rooftop", "width": 128, "height": 96, "frames": 5, "steps": 2, "seed": 1},
]
print("validate repeat ok ->", dc.validate_shots(shots, "wan22_5b", proj))
print("validate bad ->", dc.validate_shots([{"id":"x y","prompt":"","frames":6,"first_frame":"nope.png","width":100,"height":96}], "wan22_5b", proj))
res = dc.render_all(eng, shots, proj, takes)
res += dc.render_all(eng, shots[:1], proj, takes)  # same id again -> new take, never overwrite
for take, rec in res:
    assert rec["status"] == "done", rec.get("traceback")
    v = take/"output.mp4"
    assert dc.sha256_file(v) == rec["sha256"]
    p = json.loads(subprocess.check_output(["ffprobe","-v","error","-count_frames","-show_streams","-of","json",str(v)]))["streams"][0]
    print(take.relative_to(proj), rec["mode"], p["width"], p["height"], p["avg_frame_rate"], p["nb_read_frames"])
# wan21 T2V-only path with borrowed encoder, and that i2v is refused
e21 = dc.Engine("wan21_1_3b", tiny/"wan21-t2v-1.3b", tiny/"wan22-ti2v-5b", offload=False)
r = dc.render_all(e21, [{"id":"k01","prompt":"the camera tracks her jump","width":64,"height":48,"frames":5,"steps":2}], proj, takes)
assert r[0][1]["status"] == "done", r[0][1].get("traceback")
print("wan21 i2v refused ->", dc.validate_shots([{"id":"k02","prompt":"x","first_frame":"inputs/nagi_first.png"}], "wan21_1_3b", proj))
print(sorted(str(p.relative_to(takes)) for p in takes.iterdir()))
print(sorted(p.name for p in (takes/"s01_t2v").iterdir()))
print(open(takes/"takes_log.jsonl").read().count("\n"), "log lines")
