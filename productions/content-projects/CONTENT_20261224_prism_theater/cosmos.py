"""Render the independently designed stellar collapse and title ident."""

import sys, argparse, math
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageFont, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "outputs" / "content-projects"
Q = OUT / HERE.name / "_private"
sys.path[:0] = [str(ROOT), str(OUT / "CONTENT_20261224_codex_sound" / "_private" / "stage" / "deps")]
from tools.studio.explainer_canvas import FONT
from tools.studio.editorial_captions import phrase_lines
import moderngl

VERT = """#version 430
void main(){gl_Position=vec4(vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.,0.,1.);}
"""
STAR = """#version 430
in vec3 rgb;
out vec4 color;
void main(){
vec2 p=gl_PointCoord*2.-1.;
color=vec4(rgb*exp(-3.*dot(p,p)),1.);
}
"""


def custom_type():
    # Independent letter outlines, in em units. No external logo file.
    mask = np.zeros((1220, 6144), np.uint8)

    def poly(points, x=0, c=255):
        pts = np.array(points, float) + [x, 0]
        pts *= 7.4
        pts += [3072 - 258 * 7.4, 610 - 370]
        cv2.fillPoly(mask, [np.round(pts).astype(np.int32)], c)

    poly([(0, 0), (36, 0), (36, 100), (0, 100)])
    poly(
        [
            (0, 0),
            (46, 0),
            (69, 48),
            (92, 0),
            (138, 0),
            (138, 100),
            (104, 100),
            (104, 46),
            (79, 100),
            (59, 100),
            (34, 46),
            (34, 100),
            (0, 100),
        ],
        54,
    )
    poly([(0, 100), (48, 0), (96, 0), (145, 100), (105, 100), (98, 83), (46, 83), (39, 100)], 208)
    poly([(56, 60), (72, 22), (88, 60)], 208, 0)
    poly(
        [
            (0, 0),
            (46, 0),
            (74, 29),
            (101, 0),
            (146, 0),
            (97, 49),
            (149, 100),
            (102, 100),
            (74, 69),
            (44, 100),
            (-2, 100),
            (50, 49),
        ],
        367,
    )
    dist = cv2.distanceTransform(mask, cv2.DIST_L2, 5) - cv2.distanceTransform(
        255 - mask, cv2.DIST_L2, 5
    )
    return np.ascontiguousarray(dist[::-1], np.float32)


def typography():
    jp = "光の、その先へ。"
    assert phrase_lines(jp, 1600, 94) == [jp]
    result = []
    for label, size, gap, weight, cy in [
        (jp, 90, 21, 590, 1625),
        ("UNOFFICIAL  /  FAN CONCEPT", 42, 9, 550, 1998),
    ]:
        im = Image.new("L", (3840, 2160))
        f = ImageFont.truetype(str(FONT), size)
        f.set_variation_by_axes([weight])
        d = ImageDraw.Draw(im)
        length = sum(f.getlength(s) for s in label) + gap * (len(label) - 1)
        x = (3840 - length) / 2 + (45 if cy < 1700 else 0)
        for s in label:
            d.text((x, cy), s, fill=255, font=f, anchor="lm")
            x += f.getlength(s) + gap
        assert im.getbbox()[2] < 3540
        result.append(np.asarray(im)[::-1])
    return np.ascontiguousarray(np.stack(result, axis=-1))


def generate(dest, preview):
    W, H = (960, 540) if preview else (3840, 2160)
    ctx = moderngl.create_standalone_context(require=430)
    ctx.enable(moderngl.PROGRAM_POINT_SIZE)
    ctx.blend_func = moderngl.ONE, moderngl.ONE
    src = ctx.program(vertex_shader=(HERE / "stars.glsl").read_text(), fragment_shader=STAR)
    main = ctx.program(vertex_shader=VERT, fragment_shader=(HERE / "resolve.glsl").read_text())
    stars = ctx.vertex_array(src, [])
    v = ctx.vertex_array(main, [])
    pts = ctx.texture((W, H), 3, dtype="f2")
    texture = ctx.texture((6144, 1220), 1, custom_type().tobytes(), dtype="f4")
    types = ctx.texture((3840, 2160), 2, typography().tobytes())
    for j, (tex, name) in enumerate([(texture, "letters"), (types, "captions"), (pts, "sparks")]):
        tex.repeat_x = False
        tex.repeat_y = False
        tex.use(j)
        main[name].value = j
    types.build_mipmaps()
    main["size"].value = W, H
    src["scale"].value = W / 2450
    field = ctx.framebuffer([pts])
    frame = ctx.simple_framebuffer((W, H), components=4)
    dest.mkdir(parents=True, exist_ok=True)
    for i in (
        [0, 22, 43, 60, 78, 91, 97, 101, 109, 120, 123, 128, 137, 156, 191, 228, 287, 322]
        if preview
        else range(330)
    ):
        t = i / 30
        field.use()
        field.clear(0, 0, 0)
        ctx.enable(moderngl.BLEND)
        src["t"].value = t
        stars.render(mode=moderngl.POINTS, vertices=6 * 78000)
        ctx.disable(moderngl.BLEND)
        pts.build_mipmaps(0, 8)
        frame.use()
        texture.use(0)
        types.use(1)
        pts.use(2)
        main["t"].value = t
        v.render(vertices=3)
        img = np.frombuffer(frame.read(components=3, alignment=1), np.uint8).reshape(H, W, 3)[
            ::-1, :, ::-1
        ]
        buf = cv2.imencode(
            ".jpg", img, [1, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]
        )[1]
        with (dest / f"{i:04d}.jpg").open("xb") as fh:
            fh.write(buf)
        if i % 90 == 0:
            print(i, flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--preview", action="store_true")
    args = ap.parse_args()
    generate(args.output, args.preview)
