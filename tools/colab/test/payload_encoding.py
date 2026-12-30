"""The payload must be ASCII and carry the Japanese text intact under any console encoding."""
import ast, json, os, subprocess, sys, tempfile
from pathlib import Path

cli = Path(__file__).resolve().parents[1] / "cli"
tmp = Path(tempfile.mkdtemp())
img = tmp / "a.jpg"
img.write_bytes(b"\xff\xd8test")
shots = json.loads((cli / "example_haino_shots.json").read_text(encoding="utf-8"))
names = {s["first_frame"].removeprefix("inputs/") for s in shots if s.get("first_frame")}
outs = []
for enc in ("utf-8", "cp932", "cp1252"):
    cmd = [sys.executable, str(cli / "build_drama_payload.py"), "enc-test", str(cli / "example_haino_shots.json")]
    for n in names:
        cmd += ["--image", f"{n}={img}"]
    outs.append(subprocess.run(cmd, env=dict(os.environ, PYTHONIOENCODING=enc), capture_output=True, check=True).stdout)
assert outs[0] == outs[1] == outs[2]
src = outs[0].decode("ascii")
tree = ast.parse(src)
embedded = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "write_text"
            and n.args and isinstance(n.args[0], ast.Constant)]
lib = (cli.parent / "drama_colab.py").read_text(encoding="utf-8")
assert lib in embedded
assert shots in [json.loads(t) for t in embedded if t.startswith("[")]
for t in embedded:
    if not t.startswith("["):
        ast.parse(t)
print("payload encoding ok", len(src))
