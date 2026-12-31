"""Regression for 2027-01-01 (Colab L4): an out-of-memory decode must free its tensors before the next try."""
import gc, sys, weakref
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import torch
import drama_colab as dc
from PIL import Image

assert dc.decode_plan(704 * 1280, 21.6) == [("bf16", False), ("bf16", True)]  # L4
assert dc.decode_plan(704 * 1280, 39.0)[0] == ("fp32", False)                  # A100
tiny, proj = Path(sys.argv[2]), Path(sys.argv[3])
(proj / "inputs").mkdir(parents=True, exist_ok=True)
Image.new("RGB", (720, 1280), (60, 60, 90)).save(proj / "inputs" / "f.jpg")
eng = dc.Engine("wan22_5b", tiny / "wan22-ti2v-5b", tiny / "wan22-ti2v-5b", offload=False)
vae = eng.t2v.vae
shot = {"id": "s", "width": 128, "height": 256, "first_frame": "inputs/f.jpg", "prompt": "x", "frames": 9, "steps": 1}
real, held, state = vae.decoder.forward, [], {"fail": 0, "calls": 0}


def fake(x, *a, **k):
    if state["fail"] and not state["calls"]:
        assert not [r for r in held if r() is not None], "the failed attempt still holds tensors"
    out = real(x, *a, **k)
    held.append(weakref.ref(out))
    held.extend(weakref.ref(t) for t in vae._feat_map if isinstance(t, torch.Tensor))
    state["calls"] += 1
    if state["fail"] and state["calls"] == 2:  # fail in the middle, like the real run
        state["fail"] -= 1
        state["calls"] = 0
        raise torch.cuda.OutOfMemoryError("simulated")
    return out


vae.decoder.forward = fake
plan = dc.decode_plan
dc.decode_plan = lambda px, free: [("fp32", False), ("bf16", False), ("bf16", True)]
for fails, label in ((0, "cpu_fp32"), (1, "cpu_bf16"), (2, "cpu_bf16_2tiles")):
    held.clear(); state.update(fail=fails, calls=0)
    take, rec = dc.render_shot(eng, shot, proj, proj / "takes")
    assert rec["status"] == "done" and rec["decode"] == label, rec
    print("ok", fails, "failures ->", label)
held.clear(); state.update(fail=3, calls=0)
take, rec = dc.render_shot(eng, shot, proj, proj / "takes")
assert rec["status"] == "failed" and (take / "latents.pt").exists()
gc.collect()
assert not [r for r in held if r() is not None], "a failed shot still holds tensors"
state.update(fail=0, calls=0)
assert dc.render_shot(eng, shot, proj, proj / "takes")[1]["status"] == "done"
print("ok all fail -> memory freed, latents kept, next shot works")

# The two blended halves must line up with the full decode.
vae.decoder.forward = real
z = torch.randn(1, vae.config.z_dim, 3, 40, 22)
with torch.inference_mode():
    full = vae.decode(z, return_dict=False)[0]
    two = dc.decode_in_two_tiles(vae, z)
    flat = dc.decode_in_two_tiles(vae, z.transpose(3, 4))
assert two.shape == full.shape and flat.shape == full.transpose(3, 4).shape
h = full.shape[3]
edge = (two - full).abs()
print("tiles vs full: max diff outside the seam", float(torch.cat([edge[:, :, :, : h // 5], edge[:, :, :, -h // 5 :]], 3).max()),
      "| mean diff", float(edge.mean()), "| signal std", float(full.std()))
