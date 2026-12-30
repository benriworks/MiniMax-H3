"""Render the vertical video title card with Chromium, then proof the JPEG via FFmpeg."""

import argparse
import base64
import html
import os
from pathlib import Path
import subprocess
import sys

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from tools.studio.editorial_captions import phrase_lines
from tools.studio.explainer_canvas import FONT

DEFAULT = Path("E:/CodexMedia/Projects/CodexSoundNext20261231")
SCRATCH = Path("E:/CodexMedia/Scratch/CodexSoundNext20261231/2026-12-31")
LABELS = [
    ("Codex", 231, 143, "#68f2ff"),
    ("効果音で", 447, 147, "#f6f9fa"),
    ("何が起きる？", 1492, 134, "#f6f9fa"),
]


def uri(path, mime):
    return "data:" + mime + ";base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def render(root, version, scratch, preview=False):
    frame = root / "Frames/v001/button/same/0000.jpg"
    destination = scratch / "thumbnail-tests" if preview else root
    output = destination / "Exports" / version / "thumbnail.jpg"
    proofs = destination / "Renders" / version
    targets = {w: proofs / f"thumb-{w}.png" for w in (360, 180)}
    for path in (output, *targets.values()):
        if path.exists():
            raise FileExistsError(path)
        path.parent.mkdir(parents=True, exist_ok=True)
    scratch.mkdir(parents=True, exist_ok=True)
    os.environ.update(TMP=str(scratch), TEMP=str(scratch))
    labels = []
    for title, center, size, color in LABELS:
        if phrase_lines(title, 950, size) != [title]:
            raise ValueError(title)
        labels.append(
            f'<div style="top:{center}px;font-size:{size}px;color:{color}">'
            f'{html.escape(title)}</div>'
        )
    card = f"""<!doctype html><html lang="ja"><meta charset="utf-8"><style>
        @font-face {{font-family:Title;src:url({uri(FONT, 'font/ttf')});font-weight:100 900}}
        body {{margin:0;overflow:hidden;background:#060b15}}
        img {{position:absolute;top:-190px;left:-108px;width:1296px}}
        main {{position:absolute;inset:0;background:
              radial-gradient(ellipse 55% 16% at 13% 34%,#0ddfff45,transparent 92%),
              radial-gradient(ellipse 52% 15% at 87% 34%,#ff5f2b38,transparent 92%),
              linear-gradient(#060b15e6,#060b15db 15%,#060b15b0 23%,
              transparent 35%,transparent 66%,#060b15da 76%,#060b15f5 96%)}}
        div {{position:absolute;left:50%;transform:translate(-50%,-50%);
             font:900 100px/1 Title;white-space:nowrap;
             text-shadow:0 3px 24px #050a1280}}
    </style><body><img src="{uri(frame, 'image/jpeg')}"><main>{''.join(labels)}</main></body></html>"""
    with sync_playwright() as browser_api:
        browser = browser_api.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        page.set_content(card)
        page.evaluate("document.fonts.ready")
        assert page.evaluate("document.fonts.check('900 147px Title', '効果音で')")
        assert page.locator("img").evaluate("im => im.naturalWidth === 1080 && im.naturalHeight === 1920")
        for label in page.locator("div").all():
            box = label.bounding_box()
            assert box["x"] >= 60 and box["x"] + box["width"] <= 1020, box
            assert box["y"] >= 100 and box["y"] + box["height"] <= 1620, box
        data = page.screenshot(type="jpeg", quality=96)
        browser.close()
    with output.open("xb") as fd:
        fd.write(data)
    for w, path in targets.items():
        subprocess.run([
            "ffmpeg", "-v", "error", "-n", "-i", str(output), "-vf",
            f"scale={w}:{w * 16 // 9}:flags=lanczos", "-frames:v", "1", str(path)
        ], check=True)


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--root", type=Path, default=DEFAULT)
    args.add_argument("--version", default="v002")
    args.add_argument("--scratch", type=Path, default=SCRATCH)
    args.add_argument("--preview", action="store_true")
    opts = args.parse_args()
    render(opts.root, opts.version, opts.scratch, opts.preview)
