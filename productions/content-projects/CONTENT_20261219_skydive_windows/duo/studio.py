"""Winter duo. The only picture inside the Paint canvas is recorded footage."""

import math, numpy as np
from PIL import Image, ImageDraw, ImageOps
from functools import lru_cache
from cut import plan, DialogueDriver, clip, sha
import actors
from art import (
    label,
    left,
    line,
    dot,
    box,
    pill,
    rounded,
    spark,
    hero,
    still,
    pic,
    progress_detail,
    intro_card,
    tools_card,
    bar,
    detail,
    card,
    AUDIT,
)
import art

INK = "#060d23"
ICE = "#90eedb"
SUN = "#ffe177"
WHITE = "#fbfcff"
BLUE = "#89c6ff"
MUT = "#b9cbea"
PANEL = "#162b4d"
STUDIO = "#020311"


def center(im, s, x, y, sz, c=WHITE, wt=860, maxw=1760):
    label(im, s, x, y, sz, c, wt, "c", maxw)


def paste(im, src, x, y, w, h, r=0):
    assert x >= 0 and y >= 0 and x + w <= im.width and y + h <= im.height, (x, y, w, h)
    if src.size != (w, h):
        src = src.resize((w, h), Image.Resampling.BICUBIC)
    im.paste(src, (x, y), rounded((w, h), r) if r else None)


@lru_cache(4)
def background(short):
    w, h = (1080, 1920) if short else (1920, 1080)
    y, x = np.mgrid[0:h:5, 0:w:5]
    light = np.clip(1 - np.sqrt(((x - w * 0.75) / w) ** 2 + ((y - h * 0.19) / h) ** 2) * 1.45, 0, 1)
    pixels = (np.array([4, 9, 26]) + light[:, :, None] * np.array([20, 38, 64])).astype("uint8")
    im = Image.fromarray(pixels).resize((w, h))
    for i in range(26):
        x, y = (i * 269 + 69) % w, (i * 177 + 84) % h
        spark(im, x, y, 3 + i % 4, "#39597c")
    return im


def portrait(
    im, code, start, stop, t, driver, rect, *, top=224, width=768, border=False, offset=0, freeze=None
):
    sex = code.split("-")[0]
    active = driver and driver.state(t, sex)["speaking"]
    level = actors.speech_level(driver, t, sex)
    i = (
        freeze
        if freeze is not None
        else min(123, max(0, round(offset + (t - start) * min(25, (123 - offset) / (stop - start)))))
    )
    actors.character(
        im,
        code,
        i,
        rect,
        level=level,
        top=top,
        crop_width=width,
        radius=28,
        border=(SUN if sex == "male" else ICE) if active and border else None,
    )


def duet(im, t, d, a, b, concern=False, nod=False, revised=False):
    k = "male-nod" if nod else "male-question"
    female = "female-concern" if concern else "female-guide"
    for x, key in [(225, k), (980, female)]:
        if revised:
            # Preserve both hands in the gesture and match eye lines of the seated pair.
            w = 768 if key == "male-question" else 607 if not nod else 652
            y = 171 if key == "male-question" else 240
            portrait(im, key, a, b, t, d, (x, 172, 715, 700), border=True, top=y, width=w)
        else:
            portrait(
                im,
                key,
                a,
                b,
                t,
                d,
                (x, 189, 715, 681),
                border=True,
                top=223 if key == "male-question" else 241,
            )


def head(im, txt, tag="Windows版"):
    pill(im, 54, 40, 270, 80, ICE, "Skydive", INK, 48)
    left(im, txt, 373, 79, 61, WHITE, 855, 1140)
    label(im, tag, 1860, 78, 38, MUT, 690, "r", 410)


def cap(im, tl, n):
    is_s = tl["kind"] == "short"
    y = 1362 if is_s else 900
    if not is_s:
        ImageDraw.Draw(im).rectangle((0, y, 1919, 1079), fill=INK)
    for c in tl["subs"]:
        if c["a"] <= n < c["b"]:
            male = c["speaker"] == "male"
            words = c["text"].split("\n")
            for i, txt in enumerate(words):
                center(
                    im,
                    txt,
                    495 if is_s else 960,
                    (1474 if is_s else 984) + (i - (len(words) - 1) / 2) * (91 if is_s else 77),
                    62 if is_s else 57,
                    SUN if male else WHITE,
                    810,
                    875 if is_s else 1740,
                )
            break
    y = 1624 if is_s else 1075
    a, b = (78, 916) if is_s else (0, 1919)
    if is_s:
        line(im, [(a, y), (b, y)], "#243751", 7)
    line(im, [(a, y), (round(a + (b - a) * (n + 1) / tl["frames"]), y)], ICE, 8)


def full_cut(n, tl, d):
    t = n / 30
    r = tl["version"] != "v01"
    im = background(False).copy()
    if t < 4.02:
        head(im, "昼の絵を頼んだのに、三日月？", "Windows版 ChatGPT")
        paste(im, still(93), 705, 177, 1168, 680, 27)
        portrait(im, "male-question", 0, 4.02, t, d, (42, 175, 638, 684), top=214)
    elif t < 10.17:
        head(im, "描いている途中で「夜にして」", "文字で指示")
        s = 52 if t < 7.88 else 61
        paste(im, still(s), 48, 177, 1168, 680, 27)
        pill(im, 85, 215, 262, 74, INK, "変更前" if s == 52 else "変更後", SUN, 43)
        portrait(im, "female-guide", 4, 10.17, t, d, (1240, 175, 638, 684), top=239)
    elif t < 13.29:
        head(im, "画像を一枚、生成しただけ？", "ペイントで実演")
        duet(im, t, d, 10.17, 13.29, True, revised=r)
    elif t < 18.36:
        im = tools_card().copy()
        if r:
            ImageDraw.Draw(im).rectangle((0, 0, 1919, 142), fill=art.NAVY)
            head(im, "ペイントの道具を使う", "最初の指示")
            z = 711 if t < 15.4 else 236 if t < 16.85 else 1461
            w = {711: 344, 236: 326, 1461: 540}[z]
            box(im, (z - w // 2, 383, z + w // 2, 583), None, 16, SUN, 7)
    elif t < 21.69:
        head(im, "画面を見ながらPCを操作", "Windows版 ChatGPT")
        paste(im, pic("stage", round((67.65 + t - 18.36) * 30)), 52, 185, 1110, 646, 26)
        if r:
            box(im, (1192, 182, 1870, 832), PANEL)
            left(im, "Windows版", 1238, 281, 57, ICE, 850)
            left(im, "ChatGPT", 1229, 401, 103, WHITE, 870)
            left(im, "マウスと", 1238, 553, 62, SUN, 830)
            left(im, "キーボードを操作", 1238, 644, 62, SUN, 830)
            left(im, "出典　OpenAI「Meet Skydive」", 1238, 767, 34, MUT, 600)
        else:
            portrait(im, "female-guide", 18.36, 21.69, t, d, (1198, 179, 665, 663), top=225)
    elif t < 27.0:
        step = 3 + sum(t >= xx for xx in [22.73, 23.75, 25.42])
        im = intro_card(step).copy()
        if r:
            ImageDraw.Draw(im).rectangle((0, 0, 1919, 142), fill=art.NAVY)
            head(im, "最初の指示は昼の風景", "文字入力")
    elif t < 83.5:
        s = t + 11
        f = round(s * 30)
        im = art.stage(f, True)
        if 33.53 <= t < 41.01:
            box(im, (1335, 123, 1885, 884), art.NAVY, 0)
            q = t < 37.74
            portrait(
                im,
                "male-nod" if q else "female-guide",
                33.5 if q else 37.74,
                37.74 if q else 41.01,
                t,
                d,
                (1340, 129, 529, 539),
                top=231,
                border=True,
            )
            center(im, "太陽はまだ" if q else "文字で送信", 1604, 762, 62, SUN if q else ICE, 880, 482)
        if r and 49.5 <= t < 52.94:
            box(im, (1334, 120, 1880, 885), art.NAVY, 0)
            portrait(
                im,
                "male-nod",
                49.5,
                52.94,
                t,
                d,
                (1340, 130, 529, 536),
                top=254,
                width=652,
                border=True,
            )
            center(im, "約5秒で紺色に", 1601, 765, 60, SUN, 860, 516)
        if r and 52.94 <= t < 54.35:
            box(im, (1365, 775, 1850, 858), art.PANEL, 0)
            left(im, "ここに家が…", 1384, 817, 51, WHITE, 820, 450)
        if 71.42 <= t < 76.17:
            box(im, (1333, 120, 1879, 887), art.NAVY, 0)
            card(im, "もう一度、右上")
            sec = 80.44 + (t - 71.42) * 0.50
            scene = pic("stage", round(sec * 30))
            paste(im, scene.crop((935, 22, 1176, 262)), 1375, 277, 453, 451, 16)
            center(im, "再生速度  0.5倍", 1603, 802, 45, SUN, 790, 470)
    elif t < 89:
        head(im, "変える部分と残す部分を伝える", "変更前" if t < 85.86 else "変更後")
        if r:
            portrait(im, "male-nod", 83.5, 89, t, d, (48, 174, 638, 678), top=245, width=651)
            paste(im, still(52 if t < 85.86 else 61), 713, 175, 1155, 673, 26)
            pill(im, 755, 221, 365, 80, INK, "空を紺色に", SUN, 49)
            pill(im, 755, 696, 403, 80, INK, "丘は残す", ICE, 49)
            cap(im, tl, n)
            return im
        paste(im, still(52 if t < 85.86 else 61), 56, 175, 1155, 673, 26)
        portrait(im, "male-nod", 83.5, 89, t, d, (1231, 174, 640, 678), top=244)
        pill(im, 101, 225, 365, 80, INK, "空を紺色に", SUN, 49)
        pill(im, 100, 696, 403, 80, INK, "丘は残す", ICE, 49)
    elif t < 96.32:
        head(im, "試す前に、画面を確認", "Windows版 ChatGPT")
        portrait(im, "female-concern", 89, 96.32, t, d, (1215, 173, 645, 683), top=211)
        left(im, "Skydive に送られるのは", 92, 297, 72, WHITE, 780, 1050)
        left(im, "デスクトップ全体", 77, 484, 123, SUN, 904, 1100)
        line(im, [(87, 627), (1129, 627)], "#456381", 4)
        left(im, "通知を切る　／　私的な資料を閉じる", 95, 720, 54, ICE, 791, 1090)
        left(im, "出典　OpenAI「Meet Skydive」", 99, 833, 34, MUT, 600)
    elif t < 100.4:
        head(im, "通知を切って、資料を閉じてから", "始める前に")
        duet(im, t, d, 96.32, 100.4, True, True, r)
    else:
        return hero("finish").copy()
    cap(im, tl, n)
    return im


def short_head(im, txt, accent=ICE):
    pill(im, 64, 104, 510, 73, accent, "Windows版 ChatGPT", INK, 43)
    left(im, "Skydive", 55, 259, 115, WHITE, 920, 827)
    left(im, txt, 62, 414, 78, SUN, 870, 922)


def short_pals(im, t, d, start, end, ask=False, guide=False, revised=False):
    for x, k in [
        (55, "male-question" if ask else "male-nod"),
        (520, "female-guide" if guide else "female-concern"),
    ]:
        if revised:
            cw, y = {
                "male-question": (768, 200),
                "male-nod": (619, 268),
                "female-guide": (768, 241),
                "female-concern": (620, 259),
            }[k]
            portrait(im, k, start, end, t, d, (x, 1024, 447, 349), width=cw, top=y, border=True)
        else:
            portrait(im, k, start, end, t, d, (x, 1004, 447, 349), top=235, border=True)


def canvas(im, n):
    paste(im, pic("stage", n), 36, 510, 994, 578, 28)


def short_cut(n, tl, d):
    t = n / 30
    r = tl["version"] != "v01"
    im = background(True).copy()
    if t < 9.93:
        short_head(im, "描画中に、夜に!? " if t < 2.9 else "ペイントで実演")
        if t < 2.9:
            src = still(52 if t < 1.44 else 93)
            start = 0
            end = 2.9
        else:
            src = pic("stage", round((26 + (t - 2.9) * 3.65) * 30))
            start = 2.9
            end = 9.93
        paste(im, src, 58, 476 if r else 491, 910, 530 if r else 491, 30)
        if r and t < 2.9:
            pill(im, 83, 503, 226, 65, INK, "最初の空" if t < 1.44 else "完成した絵", ICE, 36)
        elif r and t < 5.93:
            pill(im, 83, 881, 492, 87, INK, "最初の注文は昼の絵", SUN, 44)
        if t >= 2.9:
            pill(im, 78, 515, 211, 60, INK, "早送り", ICE, 36)
        short_pals(im, t, d, start, end, ask=t < 2.9, guide=t >= 2.9, revised=r)
    elif t < 17.15:
        short_head(im, "文字で「夜にして」")
        canvas(im, n + 1344)
        # Retain a readable inset after the two-second input has disappeared.
        if t < 14.16:
            if r:
                paste(im, pic("input", 1635), 53, 546, 945, 189, 20)
                key = "空を紺色に" if t < 11.64 else "白い三日月に"
                pill(im, 456, 764, 501, 81, INK, key, SUN, 50)
            else:
                paste(im, pic("input", 1635), 53, 546, 945, 189, 20)
            pill(im, 61, 775, 370, 65, INK, "入力文を再掲", WHITE, 38)
        passed = max(0, t - 10.2)
        left(im, "等速", 58, 1196, 59, ICE, 850)
        left(
            im,
            ("送信後  %.1f 秒" % passed) if t < 15.633 else "約5秒で紺色に",
            252,
            1190,
            78,
            SUN,
            890,
            741,
        )
        line(im, [(68, 1319), (930, 1319)], PANEL, 17)
        line(im, [(68, 1319), (68 + round(min(1, passed / 5.43) * 862), 1319)], ICE, 17)
    elif t < 21.92:
        short_head(im, "丘はそのまま")
        sec = 62.0 + (t - 17.15) * 3.76
        paste(im, pic("stage", round(sec * 30)), 58, 476 if r else 491, 910, 530 if r else 491, 30)
        pill(im, 78, 514, 223, 60, INK, "早送り", ICE, 36)
        short_pals(im, t, d, 17.15, 21.92, guide=True, revised=r)
    elif t < 29.02:
        short_head(im, "白い丸が…" if t < 24.28 else "丸を重ねると？")
        sec = 80.45 + (t - 21.92) * 0.25
        if r:
            # Start with the full canvas so the detail has a clear location.
            if t < 23.93:
                src = pic("stage", round(sec * 30))
                paste(im, src, 58, 476, 910, 530, 30)
                box(im, (735, 502, 906, 661), None, 16, SUN, 6)
                pill(im, 82, 511, 340, 66, INK, "スロー再生", ICE, 39)
                portrait(
                    im, "male-question", 21.92, 23.93, t, d, (54, 1025, 447, 349), top=218, border=True
                )
                portrait(
                    im, "female-concern", 21.92, 23.93, t, d, (520, 1025, 447, 349), top=243, width=652
                )
                cap(im, tl, n)
                return im
        src = pic("stage", round(sec * 30))
        crop = src.crop((885, 0, 1230, 345))
        paste(im, crop, 82, 515, 818, 818, 42)
        pill(im, 111, 549, 350, 70, INK, "右上をスロー再生", ICE, 35)
    else:
        short_head(im, "三日月と星まで！" if t < 32.5 else "完成まで約90秒")
        sec = min(93.9, 86.74 + (t - 29.02))
        paste(im, pic("stage", round(sec * 30)), 58, 476 if r else 491, 910, 530 if r else 491, 30)
        short_pals(im, t, d, 29.02, 36.8, guide=True, revised=r)
    cap(im, tl, n)
    return im


def render(tl):
    d = DialogueDriver(tl["chapters"][0]["turns"], 30)
    cut = short_cut if tl["kind"] == "short" else full_cut
    return lambda n: cut(n, tl, d)
