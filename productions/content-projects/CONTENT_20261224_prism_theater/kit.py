"""Export the editorial kit from original rasterized 3D and vector letter shapes."""

from pathlib import Path
import numpy as np, cv2, json
from PIL import Image, ImageFont, ImageDraw
from cosmos import custom_type, FONT, HERE, OUT as OUTPUTS

O = OUTPUTS / HERE.name
V = O / "v02"


def poster():
    source = Image.open(O / "_private" / "vault" / "0051.jpg")
    W, H = 1920, 1080
    # Position the vanishing point to the right of the typography.
    bg = source.crop((248, 480, 2384, 1680)).resize((W, H), Image.Resampling.LANCZOS)
    x = np.arange(W)[None, :, None] / W
    vignette = 1.0 - 0.78 * np.clip(1 - x / 0.76, 0, 1) ** 0.78
    im = Image.fromarray(np.uint8(np.asarray(bg) * vignette))
    d = ImageDraw.Draw(im)

    def caption(txt, y, size, weight, colour):
        f = ImageFont.truetype(str(FONT), size)
        f.set_variation_by_axes([weight])
        d.text((134, y), txt, font=f, fill=colour, anchor="lm", stroke_width=2, stroke_fill="#001322")

    mask = Image.fromarray(np.uint8(np.clip(custom_type()[::-1] + 0.5, 0, 1) * 255))
    shape = mask.crop(mask.getbbox()).resize((932, 199), Image.Resampling.LANCZOS)
    im.paste("#011427", (140, 434, 1072, 633), shape)
    im.paste("#f6fdff", (134, 424, 1066, 623), shape)
    caption("光の、その先へ。", 763, 105, 800, "#89efff")
    caption("非公式ファン映像   /   4K", 306, 50, 680, "#ffffff")
    im.save(V / "thumbnail.jpg", quality=95, subsampling=0)
    for w in (320, 160):
        im.resize((w, int(w * 9 / 16)), Image.Resampling.LANCZOS).save(V / f"thumb-{w}.png")


if __name__ == "__main__":
    poster()
    draft = json.loads((HERE / "youtube.json").read_text(encoding="utf8"))
    for key in ("title", "description"):
        (V / f"youtube-{key}.txt").write_bytes((draft[key] + "\n").encode("utf8"))
