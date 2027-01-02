"""Winter duo from Skydive's duo/actors.py. Frames are 768 x 1344 at 24 fps.

Run once before parallel rendering if the old frame library is not installed.
WINTER_LIBRARY points at the media root containing the four MP4 paths in
characters.json. It is not needed to read the verified Skydive cache.
"""
import hashlib
import json
import os
from functools import lru_cache
from operator import index
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LIB = json.loads((HERE / "characters.json").read_bytes())
MOTIONS = Path(os.environ.get("WINTER_LIBRARY", ROOT.parent / "MiniMaxH3-worktrees/japan-ai-usage-20261117"))
PRIOR = ROOT / "outputs/content-projects/CONTENT_20261219_skydive_windows/_private/duo-motion-r1"
CACHE = Path("E:/CodexMedia/Projects/AIYear2026/Cache/v001/duo")
POSITIONS_SHA = "7b56ebc0e44858a6a77360363acea324bc08588f6e7c9affb06ddfc6b797c498"
FRAMES = 124
SIZE = (768, 1344)
KEYS = [0, 8, 16, 24, 32, 40, 48, 56, 64, 72, 80, 88, 96, 104, 112, 123]

# Manually measured centres and widths in the individual H3 clips.
LIPS = {
    "female-guide": (
        [382,382,382,382,376,370,371,370,370,369,368,372,380,382,383,382],
        [566,567,568,568,570,561,562,570,571,571,571,568,564,564,566,566],
        [33,33,33,33,33,29,27,25,25,25,25,26,31,33,33,33]),
    "female-concern": (
        [382,382,382,385,386,387,387,387,385,383,383,382,382,382,382,382],
        [566,566,572,592,603,607,608,608,597,586,584,580,577,575,574,574],
        [33,33,33,29,23,20,19,19,21,21,21,21,21,21,21,21]),
    "male-nod": (
        [369,370,374,376,380,387,388,388,383,380,379,378,377,376,375,375],
        [582,582,581,581,584,612,621,593,581,579,578,578,578,578,578,578],
        [44,44,44,44,44,42,41,45,45,45,45,45,45,45,45,45]),
    "male-question": (
        [368,368,370,401,434,438,439,439,439,438,434,425,394,370,361,361],
        [583,583,580,583,579,579,580,580,580,580,579,583,578,572,570,571],
        [43,43,48,66,68,69,69,69,69,69,69,69,68,67,67,67]),
}


def locate(image, key, n):
    """Refine the centre and tilt using line art near a known anchor."""
    x, y, w = (round(np.interp(n, KEYS, s)) for s in LIPS[key])
    r = w // 2
    patch = np.asarray(image.crop((x-r-9, y-17, x+r+10, y+18)).convert("L"), dtype=float)
    dy, dx = np.mgrid[-17:18, -r-9:r+10]
    weight = np.clip(np.percentile(patch, 70) - patch - 17, 0, 110) * np.exp(-dy**2 / 210)
    weight[np.abs(dx) > r+6] = 0
    if weight.sum() < 10:
        raise ValueError(f"Missing mouth landmark in {key} frame {n}")
    u, v = (weight * dx).sum() / weight.sum(), (weight * dy).sum() / weight.sum()
    tilt = ((dx-u)*(dy-v)*weight).sum() / (((dx-u)**2*weight).sum() + .01)
    return [round(x+u), round(y+v), w, round(float(np.clip(tilt, -.25, .25)), 3)]


def decoded(item):
    import cv2
    path = MOTIONS / item["path"]
    if path.stat().st_size != item["bytes"] or hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
        raise ValueError(f"Original H3 clip differs from the manifest: {path}")
    cap = cv2.VideoCapture(str(path))
    try:
        if cap.get(cv2.CAP_PROP_FPS) != 24:
            raise ValueError(f"Expected a 24 fps source: {path}")
        for n in range(FRAMES):
            ok, bgr = cap.read()
            if not ok or bgr.shape != (SIZE[1], SIZE[0], 3):
                raise ValueError(f"Bad frame {n} in {path}")
            yield Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
        if cap.read()[0]:
            raise ValueError(f"Unexpected extra frames in {path}")
    finally:
        cap.release()


def _complete(folder):
    positions = folder / "positions.json"
    return (
        positions.is_file() and hashlib.sha256(positions.read_bytes()).hexdigest() == POSITIONS_SHA
        and all((folder / key / f"{n:03d}.png").is_file() for key in LIPS for n in range(FRAMES))
    )


@lru_cache(maxsize=1)
def prepare():
    """Only read the previous project. Reconstruct missing frames on E:."""
    for folder in (PRIOR, CACHE):
        if _complete(folder):
            return folder
    positions = {}
    for item in LIB:
        key = item["id"]
        dest = CACHE / key
        dest.mkdir(parents=True, exist_ok=True)
        positions[key] = []
        for n, frame in enumerate(decoded(item)):
            path = dest / f"{n:03d}.png"
            positions[key].append(locate(frame, key, n))
            if path.exists():
                with Image.open(path) as previous:
                    if previous.size != SIZE or previous.convert("RGB").tobytes() != frame.tobytes():
                        raise ValueError(f"Existing frame differs from source: {path}")
            else:
                with path.open("xb") as handle:
                    frame.save(handle, format="PNG", compress_level=1)
    data = (json.dumps(positions, indent=2) + "\n").encode("utf-8")
    if hashlib.sha256(data).hexdigest() != POSITIONS_SHA:
        raise ValueError("Regenerated lip positions differ from the reviewed template")
    path = CACHE / "positions.json"
    if not path.exists():
        with path.open("xb") as handle:
            handle.write(data)
    if not _complete(CACHE):
        raise ValueError(f"Incomplete actor cache: {CACHE}")
    return CACHE


@lru_cache(maxsize=1)
def anchors():
    return json.loads((prepare() / "positions.json").read_bytes())


@lru_cache(maxsize=16)
def _frame(key, n):
    with Image.open(prepare() / key / f"{n:03d}.png") as im:
        if im.size != SIZE:
            raise ValueError(f"Unexpected size in {key} frame {n}")
        return im.convert("RGB")


def sample(key, n, level=0):
    """Return a fresh PIL RGB frame, adding mouth motion only for the active voice."""
    n = index(n)
    if key not in LIPS or not 0 <= n < FRAMES or not 0 <= level <= 1:
        raise ValueError((key, n, level))
    result = _frame(key, n).copy()
    guiding = key == "female-guide" and 48 <= n <= 86
    if not level or (guiding and level < .45):
        return result
    x, y, w, slope = anchors()[key][n]
    layer = Image.new("RGBA", (400, 240))
    dr = ImageDraw.Draw(layer)
    smile = (-.055 if key == "female-concern" and n >= 25 else .053) * w
    height = w * (.125 + .233 * level)
    if guiding:
        height = max(height, w * .34)
    if key == "male-question":
        height *= .83

    def point(f, q):
        dx = f * (.5 * w)
        dy = dx * slope + smile * (1 - 2*f*f) + (1 - f*f)**.68 * height * (q - .40)
        return round((50 + dx) * 4), round((30 + dy) * 4)

    def shell(q0, q1, color, extent=1):
        u = np.linspace(-extent, extent, 23)
        dr.polygon([point(f, q0) for f in u] + [point(f, q1) for f in u[::-1]], fill=color)

    shell(0, 1, "#653537")
    shell(.075, .9, "#883d3f", .93)
    if height > 6:
        shell(.57, .91, "#d77e78", .66)
        shell(.07, .23, "#fff0d9", .79)
    layer = layer.resize((100, 60), Image.Resampling.LANCZOS)
    result.paste(layer, (x-50, y-30), layer)
    return result


if __name__ == "__main__":
    print(prepare())
