"""Sound short. Re-edit rendered frames and the five local Sound recordings only."""

import sys, json, argparse, subprocess
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image, ImageFont, ImageDraw, ImageFilter
import cv2
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from tools.studio.editorial_captions import phrase_lines, PROTECTED
from tools.studio.explainer_canvas import FONT

OUT = ROOT / "outputs" / "content-projects" / HERE.name
P = OUT / "_private"
FPS = 30
W, H = 1080, 1920
SR = 48000
END = 1026
CHAPTERS = [
    (0, "Codexで効果音を作る", "どっちが重い？", "A　音をオンにして聞き比べ"),
    (90, "Codexで効果音を作る", "どっちが重い？", "B　音をオンにして聞き比べ"),
    (180, "映像は同じ。", "変えたのは音だけ。", "CodexのSoundでステレオの効果音を生成"),
    (234, "音を文章で伝える", "Soundへの指示の要約", "小さなガラス玉が石に当たる、高く短い音。"),
    (315, "音を文章で伝える", "Soundへの指示の要約", "巨大な鋼球が鉄板に落ちる、低く長い響き。"),
    (405, "音の位置を合わせる", "「1秒後に衝突」と指定", "鋼球の音は約0.25秒で鳴り始めた。"),
    (495, "音の位置を合わせる", "着地まで音をずらす", "編集で1秒の位置へ。"),
    (585, "音を重ねる", "まずは、上昇音。", "編集で左から右へ"),
    (675, "音を重ねる", "次に、衝撃音。", "火花が散る余韻"),
    (765, "2つの音を重ねると…", "上昇音 ＋ 衝撃音", ""),
    (916, "最後に、もうひとつ。", "", ""),
    (966, "…泡だった。", "Codexで、音を作る。", "生成した効果音は5種類"),
]
WHITE = "#F6F9FA"
BLUE = "#68F2FF"
GOLD = "#FFB166"
GRAY = "#B9C8D3"
DIM = "#465361"
BLACK = "#060B15"
AUDIT = {}
SOUND = {}
EVENTS = []


def ease(u):
    v = min(1.0, max(0.0, u))
    return v * v * (3 - 2 * v)


def audio():
    """Align measured attacks. No sample synthesis or library stems."""
    data = np.zeros((END * SR // FPS, 2), dtype=np.float64)
    for k in ["glass", "steel", "spin", "portal", "pop"]:
        sr, x = wavfile.read(P / (k + ".wav"))
        assert sr == SR and x.ndim == 2 and x.shape[1] == 2 and x.dtype == np.int16
        SOUND[k] = x.astype(float) / 32768

    def cue(k, t, offset=None, level=-5, tail=6, pan=False):
        a = SOUND[k].copy()
        peak = np.max(abs(a))
        attack = (
            np.argmax(abs(a).max(axis=1) > peak * 0.05) if offset is None else int(round(offset * SR))
        )
        j = round(t * SR) - int(attack)
        a = a[: min(len(a), len(data) - j, round(tail * SR) + int(attack))]
        a *= 10 ** (level / 20) / peak
        a[:240] *= np.linspace(0, 1, 240)[:, None]
        ramp = min(len(a) // 4, round(0.14 * SR))
        a[-ramp:] *= np.linspace(1, 0, ramp)[:, None]
        if pan:
            # Use the original stereo channels with a smooth balance sweep.
            p = np.clip((np.arange(len(a)) / SR - 0.45) / 1.26, 0, 1)
            a[:, 0] *= 1 - 0.84 * p
            a[:, 1] *= 0.16 + 0.84 * p
        data[j : j + len(a)] += a
        EVENTS.append(
            dict(
                sound=k,
                frame=round(t * FPS),
                at_s=t,
                source_sample=int(attack),
                start_sample=j,
                peak_dbfs=level,
                pan=pan,
            )
        )

    for t in (1, 8.77):
        cue("glass", t, level=-2.3, tail=1.65)
    for t in (4, 11.6, 18.4):
        cue("steel", t, level=-3.7, tail=2.35 if t == 11.6 else 2.5)
    cue("steel", 14.45 + 11765 / SR, level=-4.3, tail=1.62)
    cue("spin", 20.0, 0, level=-3, pan=True)
    cue("portal", 23.2, 0.538, level=-3.3, tail=2.14)
    cue("spin", 25.69, 0, level=-3.7, pan=True)
    cue("portal", 27.5, 0.538, level=-3.25, tail=3.94)
    cue("pop", 32, level=-3.9)
    assert abs(data).max() < 0.90
    return data


@lru_cache(maxsize=100)
def font(size, weight):
    f = ImageFont.truetype(str(FONT), size)
    f.set_variation_by_axes([weight])
    return f


@lru_cache(maxsize=1024)
def ink(label, size, color, weight):
    f = font(size, weight)
    x, y, x2, y2 = f.getbbox(label)
    im = Image.new("RGBA", (x2 - x + 10, y2 - y + 12))
    ImageDraw.Draw(im).text((5 - x, 6 - y), label, font=f, fill=color)
    return im.crop(im.getbbox())


def text(im, label, y, size, cl=WHITE, x=540, align="center", bold=830, limit=950):
    tile = ink(label, size, cl, bold)
    w, h = tile.size
    left = round(x - w / 2 if align == "center" else (x - w if align == "right" else x))
    top = round(y - h / 2)
    if not (left >= 32 and top > 20 and left + w <= 1050 and top + h < 1880 and w <= limit):
        raise ValueError((label, x, y, w, h, limit))
    key = (label, size, bold)
    if key not in AUDIT:
        assert phrase_lines(
            label,
            limit + 10,
            size,
            protected=PROTECTED + ("Sound", "1秒後", "0.25秒", "ガラス玉", "上昇音", "衝撃音"),
        ) == [label], label
        AUDIT[key] = [label, size, w, limit]
    im.paste(tile, (left, top), tile)
    return left + w


@lru_cache(maxsize=6)
def shade(tone=0):
    y = np.arange(H, dtype=np.float32)
    alpha = np.interp(
        y,
        [0, 250, 365, 630, 1060, 1250, 1420, 1680, 1920],
        (
            [0.62, 0.4, 0.1, 0, 0, 0.16, 0.54, 0.8, 0.94]
            if tone == 0
            else [0.82, 0.65, 0.43, 0.02, 0.05, 0.36, 0.82, 0.94, 1]
        ),
    )
    return Image.fromarray(np.repeat(np.uint8(255 * alpha)[:, None], W, axis=1), "L")


def scene(src, n, tone=0):
    img = cv2.imread(str(P / "stage" / src / f"{n:04d}.jpg"))
    assert img is not None
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    im.paste(BLACK, (0, 0, W, H), shade(tone))
    return im


def rule(im, x, y, x2, y2, color, width=2):
    ImageDraw.Draw(im).line((round(x), round(y), round(x2), round(y2)), fill=color, width=width)


def brand(im, tag, cl=WHITE):
    # Trim, typographic series mark, apart from the shot.
    for j, h in enumerate((14, 31, 52, 28, 42, 16)):
        rule(im, 86 + j * 10, 120 - h / 2, 86 + j * 10, 120 + h / 2, cl, 6)
    text(im, "Codex", 117, 51, WHITE, 161, "left", 790)
    rule(im, 338, 98, 338, 138, DIM, 2)
    text(im, tag, 119, 37, cl, 372, "left", 680)


def heading(im, label, n, cl=WHITE, size=91):
    text(im, label, 253 + round(15 * (1 - ease(n / 9))), size, cl)


def pad(im, s="ステレオで試聴"):
    d = ImageDraw.Draw(im)
    d.arc((340, 1516, 390, 1568), 180, 360, BLUE, width=6)
    d.rounded_rectangle((340, 1540, 352, 1563), 4, BLUE)
    d.rounded_rectangle((378, 1540, 390, 1563), 4, BLUE)
    text(im, s, 1541, 41, WHITE, 420, "left", 660)


@lru_cache(maxsize=120)
def waveform(k, seconds, count, origin):
    a = abs(SOUND[k]).max(axis=1)
    bins = np.rint((np.linspace(0, seconds, count + 1) + origin) * SR).astype(int)
    peak = a.max()
    return [
        float(np.max(a[max(0, i) : max(0, j)], initial=0) / peak) ** 0.53
        for i, j in zip(bins, bins[1:])
    ]


def trace(im, k, y, cl, play, span, x=105, w=826, h=125, origin=0, marker=True):
    d = ImageDraw.Draw(im)
    values = waveform(k, span, w // 9, origin)
    for j, v in enumerate(values):
        xp = x + 9 * j
        height = round(max(2, h * v / 2))
        col = cl if (play is None or play / span >= j / len(values)) else DIM
        d.rounded_rectangle((xp, y - height, xp + 5, y + height), 2, fill=col)
    if marker and play != None and 0 <= play <= span:
        pos = x + round((w - 4) * play / span)
        rule(im, pos, y - h * 0.61, pos, y + h * 0.61, WHITE, 3)
        d.ellipse((pos - 5, y - h * 0.61 - 5, pos + 5, y - h * 0.61 + 5), WHITE)


@lru_cache(maxsize=8)
def dark(still):
    bg = scene("ab", still).filter(ImageFilter.GaussianBlur(63))
    return Image.blend(bg, Image.new("RGB", (W, H), BLACK), 0.77)


def cut(n):
    t = n / FPS
    if n < 180:
        k = n % 90
        im = scene("ab", k)
        a = n < 90
        cl = BLUE if a else GOLD
        brand(im, "ステレオの効果音を生成", WHITE)
        heading(im, "どっちが重い？", k)
        text(im, ("A" if a else "B"), 1420, 116, cl, 112, "left", 900)
        trace(
            im,
            "glass" if a else "steel",
            1420,
            cl,
            k / 30,
            3,
            x=246,
            w=662,
            h=124,
            origin=-0.795 if a else -0.755,
        )
        pad(im, "音をオンにしてね")
    elif n < 234:
        k = n - 180
        im = scene("ab", min(119, 90 + k // 2), 1)
        brand(im, "Sound で効果音を生成", BLUE)
        heading(im, "映像は同じ。", k, size=102)
        text(im, "変えたのは音だけ。", 1435, 86, BLUE)
    elif n < 405:
        k = n - 234
        im = dark(119).copy()
        brand(im, "Sound への指示（要約）", BLUE)
        heading(im, "音を文章で伝える", k, size=88)
        for i, (name, label, tail, cl, lead) in enumerate(
            [
                ("glass", "小さなガラス玉", "石に当たる、高く短い音", BLUE, 9847 / SR),
                ("steel", "巨大な鋼球", "鉄板に落ちる、低く長い響き", GOLD, 11765 / SR),
            ]
        ):
            y = 542 + i * 567
            if i == 1 and k < 81:
                continue
            s = t - [8.77, 11.6][i] + lead
            text(im, "AB"[i], y, 80, cl, 103, "left")
            text(im, label, y, 77, WHITE, 230, "left")
            text(im, tail, y + 128, 56, cl, 108, "left", 730)
            trace(im, name, y + 306, cl, s, 1.99, h=195)
    elif n < 585:
        k = n - 405
        after = k >= 90
        s = t - (17.4 if after else 14.45)
        change = ease((k - 90) / 15)
        im = dark(119).copy()
        brand(im, "鋼球の音を合わせる", GOLD)
        heading(im, "着地まで音をずらす" if after else "「1秒後に衝突」と指定", k % 90, size=78)
        j = min(68, max(0, round(s * 30)))
        # Only the actual shot appears in the timeline, the rest is a diagram.
        clip = scene("ab", j).crop((0, 344, 1080, 1280)).resize((666, 577), Image.Resampling.LANCZOS)
        im.paste(clip, (207, 360))
        a = 11765 / SR
        off = change * (1 - a)
        mark = 520
        for j in range(11):
            x = 110 + 82 * j
            rule(im, x, 1100, x, 1117 if j % 5 else 1135, GRAY, 2)
        for j in range(3):
            text(im, f"{j}秒", 1054, 40, GOLD if j == 1 else GRAY, 110 + 410 * j, bold=690)
        rule(im, mark, 1092, mark, 1380, GOLD, 4)
        trace(im, "steel", 1248, GOLD, s, 2, x=110, w=820, h=198, origin=-off)
        text(
            im,
            (
                "着地と音が一致"
                if after and change == 1
                else ("音を移動中" if after else "音は約0.25秒で開始")
            ),
            1484,
            76,
            GOLD if after else WHITE,
        )
        text(im, "編集後" if after else "生成した原音", 1591, 44, GRAY, bold=650)
    elif n < 765:
        a = n < 675
        k = n - (585 if a else 675)
        cl = BLUE if a else GOLD
        im = dark(25).copy()
        brand(im, "効果音を重ねる", cl)
        heading(im, "まずは、上昇音。" if a else "次に、衝撃音。", k)
        for i, (label, key, color, pos) in enumerate(
            [("上昇音", "spin", BLUE, t - 20), ("衝撃音", "portal", GOLD, t - 23.2 + 0.538)]
        ):
            y = 603 + i * 510
            visible = a == (i == 0)
            text(im, "0" + str(i + 1), y, 65, color if visible else DIM, 108, "left", 850)
            text(im, label, y, 77, WHITE if visible else DIM, 245, "left")
            trace(im, key, y + 210, color if visible else DIM, pos if visible else None, 2.56, h=238)
        text(im, "編集で左から右へ" if a else "火花が散る余韻", 1544, 60, cl)
    elif n < 945:
        k = n - 765
        im = scene("fx", k)
        if k < 52:
            brand(im, "効果音を重ねる", BLUE)
            heading(im, "重ねると…", k, size=101)
            text(im, "上昇音 ＋ 衝撃音", 1515, 62)
        elif k >= 151:
            text(im, "最後に、もうひとつ。", 1493, 72)
    else:
        k = n - 945
        im = scene("pop", min(k, 89))
        if k < 15:
            text(im, "最後に、もうひとつ。", 1493, 72)
        if k >= 21:
            brand(im, "生成した効果音は5種類", WHITE)
            text(im, "…泡だった。", 809 + round(38 * (1 - ease((k - 21) / 10))), 121)
            text(im, "Codexで、音を作る。", 1454, 72, BLUE)
    return im


def thumbs(d):
    im = scene("fx", 80, 1)
    text(im, "Codex", 239, 143, BLUE, bold=900)
    text(im, "効果音で", 453, 147, bold=900)
    text(im, "重さが変わる？", 1474, 120, WHITE, bold=900)
    im.save(d / "thumbnail.jpg", quality=96, subsampling=0)
    for w in (180, 360):
        im.resize((w, w * 16 // 9), Image.Resampling.LANCZOS).save(d / f"thumb-{w}.png")


def main():
    args = argparse.ArgumentParser()
    args.add_argument("version")
    args.add_argument("--preview", action="store_true")
    options = args.parse_args()
    path = OUT / options.version
    path.mkdir(parents=True, exist_ok=True)
    mix = audio()
    movie = path / f"codex-sound-{options.version}.mp4"
    thumbs(path)
    if options.preview:
        for j in [0, 42, 125, 211, 260, 308, 372, 439, 521, 555, 647, 733, 812, 831, 929, 964, 997]:
            cut(j).resize((360, 640), Image.Resampling.LANCZOS).save(path / f"frame-{j}.png")
        return
    if movie.exists():
        raise FileExistsError(movie)
    wavfile.write(path / "mix.wav", SR, (mix * 32767).round().astype("<i2"))
    (path / "events.json").write_text(json.dumps(EVENTS, indent=2))
    (path / "titles.json").write_text(
        json.dumps(dict(fps=FPS, subtitles=CHAPTERS, tts=[]), ensure_ascii=False, indent=2),
        encoding="utf8",
    )
    p = subprocess.Popen(
        [
            "ffmpeg",
            "-nostdin",
            "-n",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "rawvideo",
            "-vcodec",
            "rawvideo",
            "-pixel_format",
            "rgb24",
            "-video_size",
            "1080x1920",
            "-framerate",
            "30",
            "-i",
            "pipe:0",
            "-i",
            str(path / "mix.wav"),
            "-vf",
            "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-c:v",
            "h264_nvenc",
            "-preset",
            "p6",
            "-rc",
            "vbr",
            "-cq",
            "17",
            "-b:v",
            "0",
            "-g",
            "90",
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            str(movie),
        ],
        stdin=subprocess.PIPE,
    )
    for n in range(END):
        im = cut(n)
        p.stdin.write(im.tobytes())
        if n % 150 == 0:
            print("frame", n, flush=True)
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("encoding failed")
    (path / "text-audit.json").write_text(
        json.dumps(list(AUDIT.values()), ensure_ascii=False, indent=1), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
