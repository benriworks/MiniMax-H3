"""Original motion graphics. Coordinates refer to final output pixels."""

import math, random, sys, os, subprocess
from math import sin, cos, pi, sqrt, exp
from functools import lru_cache as cache
import numpy as np
import cv2
import skia as sk
from PIL import Image, ImageDraw, ImageFont
from register import D, O, R

cv2.setNumThreads(1)
WHITE = "#F4F7FE"
MUTED = "#ABC2D5"
ICE = "#83DEFB"
LIME = "#DEFD5C"
BLUE = "#5988FF"
CORAL = "#FF986A"
INK = "#061121"
DARK = "#0D2338"
BLACK = "#030B15"
SAMP = sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kNone)


def cl(x):
    return max(0, min(1, x))


def ease(x):
    return 1 - (1 - cl(x)) ** 3


def smooth(x):
    x = cl(x)
    return x * x * (3 - 2 * x)


def blend(a, b, p):
    return a * (1 - p) + b * p


def col(c, a=1):
    return (round(255 * cl(a)) << 24) | int(c[1:], 16)


def paint(c, a=1, w=0):
    p = sk.Paint(AntiAlias=True, Color=col(c, a))
    if w:
        p.setStrokeWidth(w)
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    return p


def rect(x, y, w, h):
    return sk.Rect.MakeXYWH(x, y, w, h)


def pic(arr):
    return sk.Image.fromarray(np.ascontiguousarray(arr), colorType=sk.ColorType.kRGBA_8888_ColorType)


@cache(60)
def font(kind, size, weight):
    file = {
        "j": R / "studio/public/template-assets/NotoSansJP-Variable.ttf",
        "e": O / "refs/InterTight.ttf",
        "n": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    }[kind]
    f = ImageFont.truetype(str(file), size)
    if kind != "n":
        f.set_variation_by_axes([weight])
    return f


@cache(880)
def tp(msg, kind, size, weight, color):
    f = font(kind, size, weight)
    box = f.getbbox(msg, stroke_width=0)
    im = Image.new("RGBA", (box[2] - box[0] + 8, box[3] - box[1] + 8))
    ImageDraw.Draw(im).text((4 - box[0], 4 - box[1]), msg, font=f, fill=color)
    return pic(np.asarray(im.crop(im.getbbox())))


@cache(40)
def asset(name, box=None):
    im = Image.open(O / "_private" / name).convert("RGBA")
    if box:
        im = im.crop(box)
    return pic(np.asarray(im))


@cache(7)
def sky(w, h, mode):
    y, x = np.ogrid[:h, :w]
    x = x.astype("f") / w
    y = y.astype("f") / h
    canvas = np.zeros((h, w, 4), "uint8")
    blue = mode % 3 == 0
    rad = np.exp(-((x - (0.78 if blue else 0.23)) ** 2 * 3.9 + (y - 0.40) ** 2 * 6.2))
    warm = np.exp(-((x - (0.08 if blue else 0.90)) ** 2 * 5 + (y - 0.82) ** 2 * 9))
    rng = np.random.default_rng(478)
    noise = rng.normal(0, 0.9, (h, w)).astype("f")
    for i in range(3):
        canvas[:, :, i] = np.clip(
            [4, 10, 21][i] + rad * [8, 31, 58][i] + warm * [15, 14, 38][i] + noise, 0, 255
        )
    canvas[:, :, 3] = 255
    return pic(canvas)


class Frame:
    def __init__(self, short=False):
        self.v = short
        self.w, self.h = (1080, 1920) if short else (1920, 1080)
        self.x = self.w / 2
        self.data = np.empty((self.h, self.w, 4), dtype=np.uint8)
        self.surf = sk.Surface.MakeRasterDirect(sk.ImageInfo.MakeN32Premul(self.w, self.h), self.data)
        self.c = self.surf.getCanvas()
        self.audit = set()

    def bg(self, t, mode=0):
        self.c.drawImage(sky(self.w, self.h, mode), 0, 0)
        rnd = random.Random(440)
        for i in range(136 if mode == 0 else 43):
            x, y = rnd.random() * self.w, rnd.random() * self.h
            r = rnd.uniform(0.7, 2.2)
            a = cl(0.27 + 0.20 * sin(i * 0.35 + t * 1.2))
            self.dot((x + t * 4 * r) % self.w, y + 8 * sin(0.42 * t + x), r, WHITE, a)

    def box(self, x, y, w, h, c, rad=0, a=1, stroke=0):
        if w <= 0 or h <= 0:
            return
        self.c.drawRoundRect(rect(x, y, w, h), rad, rad, paint(c, a, stroke))

    def dot(self, x, y, r, c, a=1, stroke=0):
        if r > 0:
            self.c.drawCircle(float(x), float(y), float(r), paint(c, a, stroke))

    def seg(self, x1, y1, x2, y2, c=WHITE, w=3, a=1):
        self.c.drawLine(float(x1), float(y1), float(x2), float(y2), paint(c, a, w))

    def path(self, pts, c, w=0, a=1, close=False):
        if len(pts) < 2:
            return
        path = sk.Path()
        path.moveTo(*pts[0])
        for xy in pts[1:]:
            path.lineTo(*xy)
        if close:
            path.close()
        self.c.drawPath(path, paint(c, a, w))

    def grad(self, x, y, w, h, c1, c2, a1, a2, vertical=False):
        p = sk.Paint()
        p.setShader(
            sk.GradientShader.MakeLinear(
                [(x, y), (x, y + h) if vertical else (x + w, y)], [col(c1, a1), col(c2, a2)]
            )
        )
        self.c.drawRect(rect(x, y, w, h), p)

    def glow(self, x, y, r, color, a):
        p = sk.Paint()
        p.setShader(
            sk.GradientShader.MakeRadial(
                (float(x), float(y)),
                float(r),
                [col(color, a), col(color, a * 0.25), col(color, 0)],
                [0, 0.44, 1],
            )
        )
        self.c.drawCircle(float(x), float(y), float(r), p)

    def blit(self, im, x, y, w, h, rad=0, a=1, fit="cover", anchor=0.5):
        self.c.save()
        if rad:
            self.c.clipRRect(sk.RRect.MakeRectXY(rect(x, y, w, h), rad, rad), doAntiAlias=True)
        else:
            self.c.clipRect(rect(x, y, w, h))
        sw, sh = im.width(), im.height()
        scale = (max if fit == "cover" else min)(w / sw, h / sh)
        nx, ny = x + (w - sw * scale) / 2, y + (h - sh * scale) * anchor
        alpha = sk.Paint(Alphaf=cl(a), AntiAlias=True) if a < 1 else None
        self.c.drawImageRect(im, rect(nx, ny, sw * scale, sh * scale), SAMP, alpha)
        self.c.restore()

    def text(self, x, y, s, size, c=WHITE, wt=740, align="l", kind="j", a=1, limit=None):
        if not s.strip():
            return 0
        im = tp(s, kind, size, wt, c)
        w, h = im.width(), im.height()
        x = round(x - {"l": 0, "c": w / 2, "r": w}[align])
        y = round(y - h / 2)
        if limit and w > limit:
            raise ValueError((s, w, limit))
        if self.c.getTotalMatrix().isIdentity():
            self.audit.add((s, x, y, w, h))
            if x < 0 or y < 0 or x + w > self.w or y + h > self.h:
                raise ValueError(("screen", s, x, y, w, h))
        self.c.drawImage(im, x, y, SAMP, sk.Paint(Alphaf=cl(a)) if a < 1 else None)
        return w

    def center(self, x, y, s, size, c=WHITE, wt=740, kind="j", a=1, limit=None):
        return self.text(x, y, s, size, c, wt, "c", kind, a, limit)

    def num(self, x, y, s, size, c=WHITE, wt=780, align="l", a=1, limit=None):
        return self.text(x, y, s, size, c, wt, align, "e", a, limit)

    def wave(self, x, y, w, h, t, c=ICE, n=65):
        for i in range(n):
            u = i / (n - 1)
            l = (
                (0.12 + 0.85 * abs(sin(i * 14.73 + 0.55 * t))) ** 2
                * (0.54 + 0.46 * cos(u * 20 + t * 2.8))
                * (0.58 + 0.42 * sin(pi * u))
            )
            q = h * l / 2 + 1
            self.seg(
                x + w * u, y - q, x + w * u, y + q, c, 3 if n > 30 else 5, 0.52 + 0.42 * sin(pi * u)
            )

    def snap(self):
        return self.surf.makeImageSnapshot()

    def write(self, p):
        cv2.imwrite(str(p), self.data[:, :, :3])


def encode(path, audio, kind="full", crf=17):
    return subprocess.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-y",
            "-f",
            "rawvideo",
            "-pixel_format",
            "bgr0",
            "-video_size",
            "1080x1920" if kind == "short" else "1920x1080",
            "-framerate",
            "24",
            "-i",
            "-",
            "-i",
            str(audio),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-vf",
            "scale=out_color_matrix=bt709:flags=fast_bilinear,format=yuv420p",
            "-c:v",
            "libx264",
            "-crf",
            str(crf),
            "-preset",
            "veryfast",
            "-threads",
            "3",
            "-g",
            "48",
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_primaries",
            "bt709",
            "-c:a",
            "copy" if str(audio).endswith("m4a") else "aac",
            "-movflags",
            "+faststart",
            str(path),
        ],
        stdin=subprocess.PIPE,
    )
