"""Typeset the user's Paint recording. Never draw a substitute for the native input or the artwork."""

from functools import lru_cache
from PIL import Image, ImageFont, ImageDraw
import json, math
import numpy as np
from edit import SIZE, FONT
from material import OUT, CACHE, FPS, source_frame

W, H = 1920, 1080
INK = "#0c1b38"
WHITE = "#ffffff"
AUDIT = {}


@lru_cache(140)
def font(s, w):
    f = ImageFont.truetype(str(FONT), s)
    f.set_variation_by_axes([w])
    return f


@lru_cache(1800)
def glyph(s, size, color, weight):
    f = font(size, weight)
    x0, y0, x1, y1 = f.getbbox(s)
    mask = Image.new("L", (x1 - x0 + 10, y1 - y0 + 10))
    ImageDraw.Draw(mask).text((5 - x0, 5 - y0), s, font=f, fill=255)
    mask = mask.crop(mask.getbbox())
    return mask


def label(im, s, x, y, size, color=INK, weight=750, align="c", limit=1770):
    tile = glyph(s, size, color, weight)
    l = round(x - {"c": 0.5, "l": 0, "r": 1}[align] * tile.width)
    t = round(y - tile.height / 2)
    if tile.width > limit or l < 0 or l + tile.width > im.width or t < 0 or t + tile.height > im.height:
        raise ValueError((s, x, y, size, tile.width, limit, l, t))
    im.paste(color, (l, t, l + tile.width, t + tile.height), tile)
    AUDIT[(s, size, x, y)] = dict(
        text=s, px=size, extent=[l, t, l + tile.width, t + tile.height], max_width=limit
    )


def box(im, rect, fill, r=25, border=None, bw=2):
    ImageDraw.Draw(im).rounded_rectangle(rect, r, fill=fill, outline=border, width=bw)


def line(im, pts, c, w=5):
    ImageDraw.Draw(im).line(pts, fill=c, width=w, joint="curve")


def dot(im, x, y, r, c):
    ImageDraw.Draw(im).ellipse((x - r, y - r, x + r, y + r), fill=c)


NAVY = "#0b1832"
PANEL = "#172c4c"
SOFT = "#a9c2df"
LEMON = "#ffdd60"
AQUA = "#6de6cd"
SKY = "#98daea"
PAPER = "#f9f9f3"
FOREST = "#469d68"
RED = "#ff5b54"
MAPS = {k: json.loads((CACHE / (k + ".json")).read_bytes()) for k in ["input", "tool", "stage", "stills"]}


def left(im, s, x, y, size, c=WHITE, w=800, limit=1730):
    label(im, s, x, y, size, c, w, "l", limit)


def pill(im, x, y, w, h, fill, s, ink, size=34, weight=840):
    box(im, (x, y, x + w, y + h), fill, h // 2)
    label(im, s, x + w / 2, y + h / 2, size, ink, weight, limit=w - 14)


def pic(kind, n):
    return loaded(kind, MAPS[kind][str(min(2849, max(0, int(n))))])


@lru_cache(26)
def loaded(kind, n):
    with Image.open(CACHE / kind / f"{n:04d}.png") as im:
        return im.convert("RGB")


def still(s):
    return pic("stills", round(s * FPS))


@lru_cache(24)
def rounded(size, r):
    mask = Image.new("L", size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), r, fill=255)
    return mask


def place(im, source, x, y, w=None, h=None, corner=0):
    if w and not h:
        h = round(w * source.height / source.width)
    if w and source.size != (w, h):
        source = source.resize((w, h), Image.Resampling.LANCZOS)
    if x < 0 or y < 0 or x + source.width > W or y + source.height > H:
        raise ValueError((x, y, source.size))
    im.paste(source, (int(x), int(y)), rounded(source.size, corner) if corner else None)


def arrow(im, x, y, l, c, w=8):
    line(im, [(x, y), (x + l, y)], c, w)
    line(im, [(x + l - 22, y - 21), (x + l, y), (x + l - 22, y + 21)], c, w)


def spark(im, x, y, r, ink):
    pts = [
        (
            x + math.cos(i * math.pi / 4) * r * (1 if i % 2 == 0 else 0.28),
            y + math.sin(i * math.pi / 4) * r * (1 if i % 2 == 0 else 0.28),
        )
        for i in range(8)
    ]
    ImageDraw.Draw(im).polygon(pts, fill=ink)


def bar(im, part, title, tag=None, accent=AQUA):
    for i, c in enumerate([AQUA, LEMON, RED]):
        dot(im, 64 + i * 29, 64, 11, c)
    left(im, "Skydive", 158, 61, 44, WHITE, 850, 210)
    left(im, f"{part:02d}", 389, 63, 37, accent, 850, 56)
    line(im, [(462, 44), (462, 82)], "#4c6380", 3)
    left(im, title, 496, 60, 49, WHITE, 810, 1030)
    if tag:
        pill(im, 1614, 30, 254, 62, accent, tag, NAVY, 34)


# The background in all title cards comes directly from a crop of the supplied screen.
@lru_cache(7)
def hero_base(time):
    image = Image.new("RGB", (W, H), NAVY)
    p = still(time).resize((1854, 1080), Image.Resampling.LANCZOS)
    image.paste(p, (108, 0))
    mask = np.broadcast_to(np.clip((1090 - np.arange(W)) / 570, 0, 1) ** 1.35, (H, W))
    image.paste(NAVY, (0, 0, W, H), Image.fromarray((mask * 255).astype("uint8")))
    return image


@lru_cache(10)
def hero(kind):
    im = hero_base(93 if kind not in ("day", "night") else (52 if kind == "day" else 61)).copy()
    if kind == "cover":
        im.paste(im.crop((0, 0, W - 108, H)), (108, 0))
        im.paste(NAVY, (0, 0, 108, H))
        pill(im, 76, 73, 522, 92, AQUA, "Windows版 ChatGPT", NAVY, 46)
        left(im, "Skydive", 61, 313, 184, WHITE, 920, 845)
        left(im, "描いてる途中で", 76, 545, 87, WHITE, 880, 790)
        left(im, "夜にして！", 55, 761, 144, LEMON, 910, 795)
        line(im, [(74, 891), (716, 875)], LEMON, 12)
    elif kind == "open":
        pill(im, 75, 65, 493, 78, AQUA, "Windows版 ChatGPT", NAVY, 43)
        left(im, "Skydive", 60, 270, 173, WHITE, 910, 800)
        left(im, "ペイントで", 74, 453, 95, WHITE, 830, 770)
        left(im, "風景を描く", 71, 593, 109, LEMON, 890, 780)
    elif kind == "finish":
        pill(im, 72, 70, 501, 76, AQUA, "Windows版 ChatGPT", NAVY, 42)
        left(im, "Skydive", 60, 286, 166, WHITE, 900, 768)
        left(im, "文字で変えた", 73, 497, 85, WHITE, 830, 765)
        left(im, "夜の景色", 68, 645, 125, LEMON, 920, 751)
    else:
        pill(im, 75, 72, 343, 77, AQUA, "描画の途中で", NAVY, 43)
        left(im, "夜にして", 59, 324, 147, LEMON, 900, 775)
        left(im, "と頼んだら？", 77, 516, 87, WHITE, 830, 725)
    return im


def backdrop():
    return Image.new("RGB", (W, H), NAVY)


@lru_cache(3)
def official():
    from voice import sha

    source = OUT / "official/guide-windows.png"
    if sha(source) != "6a3521ff1de8d95b3fe96627471d1c4ea90cdca5645187a389934d288c3d4653":
        raise ValueError("Guide changed. Review Windows availability and crop before rendering.")
    with Image.open(source) as im:
        return im.convert("RGB").crop((344, 447, 1237, 556))


@lru_cache(15)
def intro_card(step):
    im = backdrop()
    if step == 0:
        bar(im, 1, "Windows版で使う", "ChatGPT")
        box(im, (50, 135, 1870, 867), PANEL, 32)
        left(im, "2026年12月18日", 119, 236, 57, AQUA, 840)
        left(im, "Skydive", 105, 438, 170, WHITE, 900)
        left(im, "Windows に対応", 893, 450, 88, LEMON, 830, 923)
        art = official()
        place(im, art, 117, 570, 1686, corner=16)
        left(
            im,
            "出典　OpenAI「Meet Skydive」12月18日追記  ／  ChatGPT Learn「Skydive」",
            126,
            819,
            31,
            SOFT,
            550,
        )
    elif step == 1:
        bar(im, 1, "画面を見ながら操作", "ペイント")
        part = still(70).resize((1214, 708))
        place(im, part, 60, 144, corner=22)
        side(im, "操作の例", "図形を選ぶ", "色を塗る", LEMON)
        place(im, pic("tool", 800).crop((331, 6, 581, 112)), 1432, 425, 340, corner=13)
        place(im, pic("tool", 800).crop((749, 0, 1220, 119)), 1368, 703, 456, corner=13)
    else:
        bar(im, 2, "最初の指示", "文字入力")
        left(im, "ペイントで、こんな風景を", 69, 219, 75, WHITE, 870)
        place(im, pic("input", 66), 69, 309, 1782, corner=21)
        if step == 2:
            left(im, "送ったテキスト", 80, 834, 40, SOFT, 700)
        else:
            for i, (word, color) in enumerate(
                [
                    ("青い空", SKY),
                    ("緑の丘", "#9ada77"),
                    ("赤い屋根の家", "#ff8a7b"),
                    ("黄色い太陽", LEMON),
                ]
            ):
                x = [73, 464, 836, 1362][i]
                active = i <= step - 3
                dot(im, x + 23, 830, 21, color if active else "#526683")
                left(im, word, x + 70, 828, 53, WHITE if active else "#8ca3bf", 810, 422)
    return im


def side(im, title, a, b, c=LEMON):
    box(im, (1340, 135, 1865, 866), PANEL, 27)
    left(im, title, 1383, 228, 45, AQUA, 760, 435)
    line(im, [(1383, 289), (1818, 289)], "#425977", 3)
    left(im, a, 1384, 365, 60, WHITE, 850, 444)
    left(im, b, 1384, 639, 60, c, 850, 444)


@lru_cache(2)
def tools_card():
    im = backdrop()
    bar(im, 2, "使うのはペイントの道具", "最初の指示")
    left(im, "図形と塗りつぶしで描く", 74, 255, 101, WHITE, 865)
    place(im, pic("tool", 800), 74, 400, 1772, corner=16)
    for x, w, word in [(236, 210, "塗りつぶし"), (711, 338, "図形"), (1461, 490, "色")]:
        line(im, [(x, 599), (x, 678)], AQUA, 5)
        dot(im, x, 688, 8, AQUA)
        label(im, word, x, 765, 57, LEMON, 800)
    return im


@lru_cache(5)
def request_parts(step):
    im = backdrop()
    bar(im, 2, "最初に頼んだ風景", "文字入力")
    left(im, "ペイントで描いてほしいもの", 66, 210, 77, WHITE, 840)
    # Editorial colour key for the brief, independent of the live canvas.
    for i, (s, c) in enumerate(
        [
            ("青い空", SKY),
            ("緑の丘", "#9ada77"),
            ("赤い屋根の白い家", "#fc7964"),
            ("右上に黄色い太陽", LEMON),
        ]
    ):
        x = 64 + 912 * (i % 2)
        y = 319 + 264 * (i // 2)
        box(im, (x, y, x + 876, y + 234), PANEL, 27, c if i == step else None, 6)
        dot(im, x + 89, y + 118, 45, c if i <= step else "#496080")
        left(im, s, x + 170, y + 114, 77, WHITE if i <= step else SOFT, 850, 675)
    return im


def opening(n, revised=False):
    t = n / FPS
    if t < 6.28:
        return hero("open").copy()
    if t < 10.48:
        return hero("day" if t < 8.58 else "night").copy()
    if t < 17.15:
        return intro_card(0).copy()
    if revised and t < 21.35:
        im = intro_card(1).copy()
        place(im, pic("stage", round((67.0 + t - 17.15) * FPS)), 60, 144, 1214, 708, corner=22)
        return im
    if t < 21.35:
        return intro_card(1).copy()
    if t < 25.25:
        im = backdrop()
        bar(im, 1, "今回の指示方法", "文字入力")
        left(im, "Skydive の入力欄", 72, 239, 89, WHITE, 860)
        current = pic("input", min(66, round((t - 21.35) * FPS)))
        place(im, current, 69, 343, 1782, corner=18)
        return im
    if t < 32.77:
        step = 2 + sum(t >= x for x in (26.87, 27.97, 29.03, 30.72))
        if revised and step > 2:
            return request_parts(step - 3).copy()
        return intro_card(step).copy()
    if t < 36.14:
        return tools_card().copy()
    return None


def detail(im, scene, rect, name):
    # The detail and main picture always reference the same PTS.
    x, y, x1, y1 = rect
    p = scene.crop(rect)
    line(
        im,
        [
            (x + 47, y + 128),
            (x1 + 47, y + 128),
            (x1 + 47, y1 + 128),
            (x + 47, y1 + 128),
            (x + 47, y + 128),
        ],
        LEMON,
        4,
    )
    place(im, p, 1384, 278, 436, corner=13)
    left(im, name, 1384, 817, 51, WHITE, 820, 448)


def card(im, heading):
    box(im, (1340, 128, 1870, 868), PANEL, 26)
    left(im, heading, 1384, 203, 43, AQUA, 780, 444)


def swatch(im, x, y, r, c):
    dot(im, x, y, r + 5, WHITE)
    dot(im, x, y, r, c)


def progress_detail(im, t, src, live, revised=False):
    # Native frame at left. Right column changes only at the observed operations.
    if t < 52:
        card(im, "ペイントの操作")
        steps = [
            (0, "キャンバス", "大きさを調整"),
            (41.78, "空", "水色で塗る"),
            (42.65, "丘の輪郭", "曲線を引く"),
            (43.76, "奥の丘", "黄緑で塗る"),
            (44.5, "丘の色", "緑を調整"),
            (49.75, "手前の丘", "曲線を引く"),
            (51.65, "手前の丘", "濃い緑で塗る"),
        ]
        _, subject, verb = [s for s in steps if t >= s[0]][-1]
        left(im, subject, 1384, 349, 61, WHITE, 850, 443)
        left(im, verb, 1384, 466, 60, LEMON, 850, 444)
        if t < 41.65:
            box(im, (1385, 585, 1824, 787), "#344966", 16)
            box(im, (1446, 609, 1763, 762), WHITE, 3)
            label(im, "1200 × 700", 1604, 687, 45, NAVY, 800, limit=315)
        else:
            tool = pic("tool", src)
            # A magnified view of the live palette, upstream of any caption.
            place(im, tool.crop((755, 5, 1279, 125)), 1382, 592, 446, corner=9)
            left(im, "選択中の色", 1387, 784, 38, SOFT, 690)
            dot(im, 1784, 783, 38, WHITE)
            dot(im, 1784, 783, 34, tool.getpixel((805, 39)))
    elif t < 63.94:
        card(im, "追加の指示")
        if t < 55.06:
            left(im, "やっぱり", 1380, 365, 70, WHITE, 880, 442)
            left(im, "夜の景色に", 1375, 492, 83, LEMON, 900, 458)
            swatch(im, 1455, 720, 60, SKY)
            arrow(im, 1551, 720, 103, WHITE)
            swatch(im, 1754, 720, 60, "#192b51")
        else:
            left(im, "空の色を変更", 1384, 324, 54, WHITE, 850, 452)
            passed = min(5.4, t - 55.0)
            if t < 60.43:
                label(im, "送信から", 1597, 471, 44, SOFT, 680)
                label(im, f"{passed:0.1f} 秒", 1604, 630, 106, LEMON, 900, limit=430)
            else:
                label(im, "約5秒後", 1599, 554, 89, LEMON, 900, limit=431)
                label(im, "紺色に", 1598, 685, 56, WHITE, 850, limit=430)
            line(im, [(1391, 789), (1811, 789)], "#526783", 13)
            line(im, [(1391, 789), (1391 + round(420 * passed / 5.4), 789)], AQUA, 13)
        if t < 55.08:
            # Real input as it was typed. The sky, where it will change, stays in view.
            place(im, pic("input", src), 88, 162, 1190, corner=18)
        elif revised and t < 58.60:
            # The canvas and timer keep running. Only the prompt is held for reading.
            place(im, pic("input", 1635), 88, 162, 1190, corner=18)
            pill(im, 91, 417, 322, 65, NAVY, "入力文を再掲", AQUA, 39)
    elif t < 78.92:
        card(im, "家を拡大")
        detail(
            im, live, (373, 235, 703, 607), "白い壁" if t < 69 else "赤い屋根" if t < 73.1 else "ドアと窓"
        )
    elif t < 87.4:
        card(im, "右上を拡大")
        detail(im, live, (935, 22, 1176, 262), "白い円" if t < 81.78 else "重ねて三日月")
    else:
        card(im, "仕上げ")
        left(im, "星を追加", 1376, 352, 75, WHITE, 840, 443)
        for i, r in enumerate([32, 44, 26, 37]):
            spark(im, 1424 + 117 * i, 487, r, LEMON)
        left(im, "最初の送信から", 1383, 634, 41, SOFT, 720)
        left(im, "約90秒", 1373, 759, 94, AQUA, 900, 458)


def stage(n, revised=False):
    t = n / FPS
    im = backdrop()
    if t < 37:
        bar(im, 3, "ペイントを開く")
        place(im, pic("stage", 260), 47, 128, corner=16)
        card(im, "描画スタート")
        left(im, "新しい", 1380, 402, 86, WHITE, 860, 466)
        left(im, "キャンバス", 1378, 547, 81, LEMON, 880, 468)
        return im
    if t < 44:
        bar(im, 3, "空と丘を描く", "4倍速")
    elif t < 52:
        bar(im, 3, "丘の色を決める", "2倍速")
    elif t < 63.94:
        bar(im, 4, "描画中に「夜にして」", "等速", LEMON)
    elif t < 78.92:
        bar(im, 5, "丘を残して家を描く", "等速")
    elif t < 87.4:
        bar(im, 5, "丸を重ねて三日月に", "等速")
    else:
        bar(im, 5, "夜の風景が完成", "等速")
    src = source_frame(n)
    live = pic("stage", src)
    place(im, live, 47, 128, corner=12)
    progress_detail(im, t, src, live, revised)
    return im


@lru_cache(6)
def ending(step):
    im = backdrop()
    if step < 2:
        bar(im, 6, "指示を途中で変えるには", "文字入力")
        left(
            im,
            "入力欄をもう一度選ぶ" if step == 0 else "変える部分と、残す部分を指定",
            70,
            228,
            73,
            WHITE,
            860,
        )
        place(im, pic("input", 1635), 69, 320, 1782, corner=21)
        if step == 0:
            pill(im, 70, 733, 335, 95, AQUA, "追加入力", NAVY, 51)
            left(im, "作業中の Skydive に続きを送る", 468, 779, 57, WHITE, 810, 1310)
        else:
            pill(im, 70, 733, 275, 95, LEMON, "変える", NAVY, 49)
            left(im, "空を紺色に", 385, 779, 65, WHITE, 870)
            pill(im, 969, 733, 275, 95, AQUA, "残す", NAVY, 49)
            left(im, "緑の丘", 1294, 779, 65, WHITE, 870)
    else:
        bar(im, 6, "始める前の確認")
        place(im, still(93), 61, 197, 1026, corner=24)
        left(im, "共有される範囲", 1159, 236, 47, AQUA, 750)
        left(im, "デスクトップ", 1150, 365, 89, WHITE, 880, 700)
        left(im, "全体", 1147, 498, 93, LEMON, 900)
        line(im, [(1162, 592), (1827, 592)], "#314968", 3)
        left(im, "通知をオフに", 1160, 672, 52, WHITE, 800)
        left(im, "私的な資料を閉じる", 1160, 770, 52, WHITE, 800)
        left(im, "出典　OpenAI「Meet Skydive」", 64, 846, 30, SOFT, 650)
    return im


def frame(n, tl):
    t = n / FPS
    revised = tl["version"] != "v01"
    if t < 36.14:
        im = opening(n, revised)
    elif t < 94.5:
        im = stage(n, revised)
    elif revised and 99.2 <= t < 104:
        im = backdrop()
        bar(im, 6, "変える部分と、残す部分を指定", "変更前" if t < 101.25 else "変更後")
        place(im, pic("stage", 1560 if t < 101.25 else 1830), 47, 128, corner=12)
        box(im, (1340, 128, 1870, 868), PANEL, 26)
        for y, word, colour, txt in [(220, "変える", LEMON, "空を紺色に"), (554, "残す", AQUA, "緑の丘")]:
            pill(im, 1383, y, 242, 77, colour, word, NAVY, 46)
            left(im, txt, 1382, y + 168, 76, WHITE, 850, 452)
    elif revised and 104 <= t < 111.77:
        im = ending(2).copy()
        place(im, pic("stage", round((86.73 + t - 104) * FPS)), 61, 197, 1026, 598, corner=24)
    elif t < 104:
        im = ending(0 if t < 99.2 else 1).copy()
    elif t < 111.77:
        im = ending(2).copy()
    else:
        return hero("finish").copy()
    ImageDraw.Draw(im).rectangle((0, 898, 1919, 1079), fill="#051027")
    for cap in tl["subs"]:
        if cap["a"] <= n < cap["b"]:
            lines = cap["text"].split("\n")
            for i, s in enumerate(lines):
                label(im, s, 960, 983 + (i - (len(lines) - 1) / 2) * 74, SIZE, WHITE, 760, limit=1730)
            break
    ImageDraw.Draw(im).rectangle((0, 1073, round(W * (n + 1) / tl["frames"]), 1079), AQUA)
    return im
