"""AIでスタートダッシュ！ Original pixel runner, rendered or playable with Tk.

Space starts the run. Press Space again to jump. After a miss, H halves the
gap, R retries. Both the film and game use the same step and sprite functions.
"""
from functools import lru_cache
from math import cos, sin, tau
from random import Random

from PIL import Image, ImageDraw

W, H, FLOOR = 216, 192, 125
START, EDGE, SPEED, FLAG = 32, 76, 64, 172
INK = "#151a38"
DARK = "#35426b"
STEEL = "#718fb6"
LITE = "#b4dbed"
FROST = "#edfaff"
WHITE = "#ffffff"
CORAL = "#ff384a"
WINE = "#9d1846"
SUN = "#ffdd46"
SY = "#ff8a36"
TEAL = "#1efaff"
NEAREST = Image.Resampling.NEAREST


def _box(d, x, y, w, h, color):
    d.rectangle((x, y, x + w - 1, y + h - 1), fill=color)


def _disc(d, x, y, r, color):
    d.ellipse((x - r, y - r, x + r, y + r), fill=color)


def _spark(d, x, y, r, color):
    d.line((x-r, y, x+r, y), fill=color)
    d.line((x, y-r-1, x, y+r+1), fill=color)
    if r >= 3:
        _box(d, x-1, y-1, 3, 3, color)


def _panel(d, x, y, w, h, b, c):
    # Bevelled rectangle on an integer grid.
    d.polygon([(x+b, y), (x+w-1-b, y), (x+w-1, y+b),
               (x+w-1, y+h-1-b), (x+w-1-b, y+h-1), (x+b, y+h-1),
               (x, y+h-1-b), (x, y+b)], fill=c)


@lru_cache(maxsize=160)
def _bot(frame, pose):
    """48 by 44. The foot contact is (26,42)."""
    im = Image.new("RGBA", (48, 44))
    d = ImageDraw.Draw(im)
    a = frame * tau / 16
    stride = cos(a)
    lift = abs(stride)
    cheer, jump, fall = pose == "cheer", pose == "jump", pose == "fall"
    stand = pose == "stand"
    if stand or cheer:
        lift = 0
        stride = 0.35
    if jump or fall:
        lift = 1
        stride = .85
    y = -round(2 * lift)
    # Legs with boot soles and bright toe caps.
    for sign in (1, -1):
        dx = sign * stride
        back = max(0, -dx)
        h = round(2 * lift + back * 4)
        if jump:
            h += 2 if sign == 1 else 3
        if fall:
            h = 0 if sign == 1 else 3
        if pose == "run":
            h += round(4 * max(0, sin(a) * sign))
        x1 = 25 + round(10 * dx)
        y1 = 38 - h
        xk = 25 + round(5 * dx + lift * 3)
        yk = 34 + y - round(2 * max(0, dx))
        d.line([(25, 31+y), (xk, yk), (x1, y1)], INK, 6, joint="curve")
        d.line([(25, 31+y), (xk, yk), (x1, y1)], DARK, 3)
        _panel(d, x1-4, y1-2, 12, 7, 2, INK)
        _panel(d, x1-2, y1-1, 8, 4, 1, WHITE if sign < 0 else LITE)
        _box(d, x1-3, y1+2, 9, 1, STEEL)
        _box(d, x1-3, y1-1, 2, 3, CORAL)
    # Far hand.
    def arm(front):
        side = -1 if front else 1
        sx = 24 + 5 * side
        ex = sx + round(side * stride * 7)
        ey = 30 + y - round(max(0, side * stride) * 5)
        if jump or fall:
            ex, ey = (12, 30+y) if front else (42, 21+y)
        if cheer:
            ex, ey = (11, 13+y) if front else (43, 12+y)
        d.line((sx, 26+y, ex, ey), INK, 6)
        d.line((sx, 26+y, ex, ey), STEEL, 2)
        _panel(d, ex-4, ey-4, 9, 9, 3, INK)
        _panel(d, ex-2, ey-2, 5, 5, 1, FROST if front else LITE)
        _box(d, ex-1, ey+1, 3, 1, STEEL)
    arm(False)
    _panel(d, 17, 21+y, 16, 14, 4, INK)
    _panel(d, 19, 22+y, 12, 10, 3, LITE)
    _panel(d, 23, 22+y, 8, 8, 2, WHITE)
    _box(d, 27, 27+y, 3, 2, "#1788ca")
    arm(True)
    # Scarf in two folds.
    drift = round(sin(a)*2)
    edge = [(24, 21+y), (16, 18+y), (10, 19+y), (2, 15+y+drift),
            (4, 20+y+drift), (0, 23+y+drift), (8, 27+y), (17, 25+y),
            (23, 27+y)]
    d.polygon(edge, INK)
    d.polygon([(21, 22+y), (16, 20+y), (9, 21+y), (5, 18+y+drift),
               (6, 21+y+drift), (3, 23+y+drift), (9, 25+y), (17, 23+y),
               (20, 25+y)], CORAL)
    d.line([(7, 21+y+drift), (10, 22+y), (17, 21+y)], "#ff9460", 1)
    _panel(d, 16, 20+y, 19, 7, 2, INK)
    _panel(d, 18, 21+y, 15, 5, 1, WINE)
    _box(d, 18, 22+y, 15, 2, CORAL)
    # Porcelain shell with a single signal lamp and curved obsidian visor.
    _box(d, 21, 4+y, 3, 6, INK)
    _box(d, 17, 3+y, 6, 3, INK)
    _disc(d, 17, 5+y, 3, INK)
    _disc(d, 17, 5+y, 2, CORAL)
    _box(d, 16, 4+y, 2, 1, "#fff59e")
    _panel(d, 15, 6+y, 26, 18, 5, INK)
    _panel(d, 17, 8+y, 22, 14, 4, LITE)
    _panel(d, 18, 8+y, 21, 12, 4, WHITE)
    _panel(d, 23, 10+y, 18, 12, 3, INK)
    _panel(d, 25, 11+y, 14, 5, 2, "#283457")
    d.line((26, 12+y, 31, 12+y), "#4b6890")
    for x in (28, 35):
        if cheer:
            d.line([(x-1, 17+y), (x, 15+y), (x+1, 15+y),
                    (x+2, 17+y)], TEAL, 2)
        elif fall:
            d.line([(x-1, 14+y), (x+1, 16+y), (x-1, 18+y)], TEAL, 2)
        else:
            _box(d, x, 14+y, 2, 5, TEAL)
            _box(d, x, 14+y, 2, 1, FROST)
    _panel(d, 13, 12+y, 9, 10, 3, INK)
    _panel(d, 14, 13+y, 7, 8, 2, STEEL)
    _panel(d, 15, 13+y, 6, 6, 2, WHITE)
    _box(d, 16, 15+y, 4, 2, "#2c83bc")
    return im


def sprite(u: float) -> Image.Image:
    """Transparent 384x352 runner, one stride per unit, seamless at u=1."""
    return _bot(round(16*u) % 16, "run").resize((384, 352), NEAREST)


def _puff(d, x, y, scale=1):
    # Rounded scallops and horizontal trailing streaks.
    lobes = [(-27, -2, 4), (-20, -6, 7), (-9, -10, 10), (3, -14, 14),
             (15, -7, 8), (25, -4, 5), (32, -2, 3)]
    for dx, dy, r in lobes:
        cx = x + round(dx*scale)
        cy = y + round(dy*scale)
        size = round(r*scale)
        _disc(d, cx, cy, size, "#c9f8ff")
        _disc(d, cx, cy-2, size, WHITE)
    _box(d, x-round(30*scale), y-4, round(63*scale), 5, "#ccf3ff")
    _box(d, x-round(35*scale), y-1, round(73*scale), 2, "#e8fbff")
    _box(d, x-round(21*scale), y+2, round(38*scale), 1, "#a9e8ff")


@lru_cache(maxsize=1)
def _sky():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    # Dense, quantised gradient with a little reflected light at the horizon.
    bands = ["#3270da", "#347fe5", "#3792ee", "#36a4ee", "#3ab4f0",
             "#48c2f6", "#5fcefa", "#73def9", "#97e9ff", "#bcefff",
             "#dbf6ff", "#ffeebc"]
    for j, col in enumerate(bands):
        _box(d, 0, j*8, W, 8, col)
    for r, col in ((21, "#68cefa"), (17, "#8adeff"), (14, "#c4eeff"),
                   (12, "#fffab9"), (10, "#ffea72")):
        _disc(d, 146, 30, r, col)
    for x, y, length in [(14, 12, 17), (10, 15, 13), (69, 30, 31),
                         (73, 32, 39), (156, 44, 23), (172, 42, 27)]:
        _box(d, x, y, length, 1, "#97edff")
    return img


def _peak(d, x, y, w, color, shade, snow):
    base = 114
    high = (x, y)
    d.polygon([(x-w, base), (x-22, y+22), (x-18, y+21),
               (x-6, y+7), (x-4, y+6), high,
               (x+19, y+19), (x+24, y+20), (x+w, base)], color)
    d.polygon([high, (x+19, y+19), (x+24, y+20), (x+w, base),
               (x+25, base), (x+9, y+24), (x+11, y+21),
               (x+5, y+15), (x+7, y+15)], shade)
    if snow:
        d.polygon([high, (x-6, y+7), (x-14, y+16), (x-8, y+13),
                   (x-9, y+18), (x-3, y+12), (x+1, y+14),
                   (x+2, y+10), (x+7, y+13), (x+4, y+7)], "#eefaff")
        d.polygon([high, (x+16, y+16), (x+9, y+12),
                   (x+12, y+18), (x+7, y+14)], "#c2dfff")


def _pine(d, x, y, h, col, lit):
    for p in (.4, .66, .9):
        r = int(h * p * .34)
        tip, hem = int(y-h+h*(p-.4)), int(y-h+h*p)
        d.polygon([(x-r, hem), (x, tip), (x+r, hem)], col)
        d.polygon([(x-r, hem), (x, tip), (x-1, hem-2)], lit)
    _box(d, x-1, y-h//3, 2, h//3+1, col)


@lru_cache(maxsize=1)
def _vista():
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    rng = Random(841)
    for x, y, w in [(1, 50, 78), (50, 58, 68), (130, 54, 76), (191, 44, 83)]:
        _peak(d, x, y, w, "#88cbf6", "#72ade9", False)
    for x, y, w in [(31, 39, 85), (81, 68, 63), (112, 48, 88), (207, 66, 78)]:
        _peak(d, x, y, w, "#629fe0", "#5985d4", True)
    # Distant tree lines. A turquoise waterfall shows through the gap.
    for k, (y, col, lit) in enumerate([(106, "#467ed0", "#529adc"),
                                        (116, "#2869b2", "#318fb8"),
                                        (127, "#175995", "#197e9b")]):
        for x in range(-4, W+8, 4):
            ridge = round(y - abs(x-111)*.15 + sin(.06*x+k)*5)
            h = rng.randint(5, 15) + (7 if k == 2 else 0)
            _box(d, x, ridge, 5, 137-ridge, col)
            _pine(d, x, ridge, h, col, lit)
    _box(d, 0, 123, W, 70, "#217ab1")
    _box(d, 0, 125, W, 70, "#1b5298")
    _box(d, 0, 136, W, 70, "#173b82")
    for x in range(80, 152):
        y = rng.randint(116, 122)
        color = rng.choice(["#228ad1", "#2092c5", "#1e80c6", "#1e84c5"])
        _box(d, x, y, 1, H-y, color)
    _box(d, 88, 117, 56, 76, "#48d0ee")
    _box(d, 89, 116, 54, 2, "#bef9ff")
    for x in range(89, 142, 3):
        _box(d, x, 118, rng.randint(1, 2), H-115,
             rng.choice(["#2ab0e4", "#5ce2ef", "#59dfef"]))
    for x in (-6, 9, 18, 39, 51, 176, 193, 211, 217):
        _pine(d, x, 124, rng.randint(26, 51), "#11546d", "#088e89")
    for x in range(-5, W+8, 5):
        if 69 < x < 158:
            continue
        r = rng.randint(4, 11)
        _disc(d, x, 120, r, "#0e445a")
        _disc(d, x-1, 118, r-1, "#169266")
        _box(d, x-3, 119-r, 4, 2, "#67cd63")
    return img

@lru_cache(maxsize=2)
def _ground(left):
    """Both banks use the same world grid. Move the right one to edit the jump."""
    width = EDGE if left else W - EDGE
    img = Image.new("RGBA", (width, H))
    d = ImageDraw.Draw(img)
    rng = Random(44+left)
    _box(d, 0, FLOOR+1, width, 72, "#332342")
    for row in range(6):
        top = FLOOR+8+row*11
        for x in range((row%2)*10-18, width, 20):
            w = rng.randint(15, 19)
            h = rng.randint(9, 11)
            pairs = [("#84425c", "#bb5c54"), ("#98475b", "#d87259"),
                     ("#73375d", "#a74c59"), ("#743c55", "#bb5c54")]
            if row > 2:
                pairs += [("#52315c", "#78445e")] * (row-1)
            color, top_color = rng.choice(pairs)
            _panel(d, x, top, w, h, 2, color)
            _box(d, x+2, top, w-4, 2, top_color)
            if rng.random() < .7:
                _box(d, x+3, top+5, 3, 2, "#653552")
    edge = width-1 if left else 0
    _box(d, edge, FLOOR, 1, H-FLOOR, "#211832")
    _box(d, edge-(2 if left else -1), FLOOR+10, 2, H-FLOOR, "#42254d")
    for _ in range(10):
        x = rng.randint(0, width-2)
        y = rng.randint(145, 189)
        _box(d, x, y, 2, 2, "#3e264f")
    # Vegetation breaks the rigid top line of the stone tiles.
    for x in range(2, width-2):
        if rng.random() < .08:
            h = rng.randint(6, 24)
            _box(d, x, FLOOR+4, 2, h, "#13434e")
            for y in range(FLOOR+5, FLOOR+h+3, 4):
                dx = rng.choice([-2, 1])
                _box(d, x+dx, y, 3, 3, "#219156")
                _box(d, x+dx, y, 2, 1, "#a6de38")
    for x in range(0, width, 3):
        h = rng.randint(8, 14)
        _box(d, x, FLOOR, 3, h, "#113d44")
        _box(d, x, FLOOR, 3, h-3, "#138148")
        _box(d, x, FLOOR, 3, h-6, "#6ece2d")
        if rng.random() < .45:
            _box(d, x, FLOOR+1, 2, 2, "#edff78")
    _box(d, 0, FLOOR-1, width, 1, "#285841")
    _box(d, 0, FLOOR, width, 2, "#c2f836")
    for x in range(4, width-3, 5):
        if rng.random() > .4:
            h = rng.randint(1, 4)
            _box(d, x, FLOOR-h, 2, h, "#75e437")
            _box(d, x+2, FLOOR-h//2-1, 1, h//2+1, "#afe838")
        if rng.random() < .26:
            y = FLOOR-rng.randint(5, 9)
            _box(d, x, y, 1, FLOOR-y, "#0c674f")
            color = rng.choice(("#ff6195", "#fdedcd", "#fff59b"))
            _disc(d, x, y, 2, color)
            _box(d, x, y, 1, 1, "#ffa431")
    return img


def _banner(d, t, finish):
    # Wind-rippled two-tone checkerboard above an orange breakaway ribbon.
    x = FLAG + 30
    _box(d, x-2, FLOOR-96, 5, 95, INK)
    _box(d, x-1, FLOOR-96, 3, 93, "#8b9ec8")
    _box(d, x-1, FLOOR-96, 1, 93, FROST)
    _disc(d, x, FLOOR-97, 4, INK)
    _disc(d, x, FLOOR-97, 3, SY)
    _disc(d, x-1, FLOOR-98, 1, "#fffaa4")
    for k in range(31):
        top = FLOOR-92 + round(2*sin(.19*k-t*6)*k/28)
        col = x-2-k
        _box(d, col, top-1, 1, 22, INK)
        for row in range(4):
            _box(d, col, top+row*5, 1, 5, "#fff5d2" if (row+k//5)%2 else INK)
    _panel(d, x-5, FLOOR-6, 11, 6, 1, INK)
    _box(d, x-3, FLOOR-5, 7, 3, STEEL)
    sag = round(2*sin(t*6))
    if finish < 0:
        d.line([(x, 102), (171, 104+sag), (161, 103)], WINE, 6)
        d.line([(x, 101), (171, 103+sag), (161, 102)], CORAL, 4)
        for k in range(161, x, 7):
            _box(d, k, 103+sag, 2, 2, "#fff2c9")
    else:
        lift = int(14*min(1, finish*5))
        d.line([(x, 102), (x+7, 104-lift), (x+12, 103-lift+sag)], CORAL, 4)
        d.line([(163, 103), (159, 106-lift), (151, 104-lift-sag)], CORAL, 4)
    _box(d, 159, 101, 3, 23, INK)
    _box(d, 159, 103, 1, 21, "#bec7ec")
    _disc(d, 160, 100, 2, SUN)


def _backdrop(t, width, finish):
    img = _sky().copy()
    d = ImageDraw.Draw(img)
    for x, y, s in ((6, 35, .77), (67, 53, .87), (209, 36, 1.06),
                    (155, 66, .74), (218, 52, .6)):
        _puff(d, x-round(3*t), y, s)
    for x, y in [(36, 17), (119, 30), (164, 15), (93, 12)]:
        _spark(d, x, y, round(1 + sin(3*t+x)), WHITE)
    _vista_img = _vista()
    img.paste(_vista_img, mask=_vista_img)
    for j in range(17):
        x = 89 + j*3
        y = 118 + int((101*t + j**3*17) % 102)
        _box(d, x, y, 1, 10 + j%7, "#aff8ff")
        _box(d, x-1, y, 2, 3, "#dcfff9")
    for i in range(25):
        x = 85 + i*2
        _disc(d, x, 193 + round(3*sin(t*7+i*8)), 4+i%4, "#cbf9ff")
    for left, x in ((True, 0), (False, EDGE+width)):
        rock = _ground(left)
        img.paste(rock, (x, 0), rock)
    _banner(d, t, finish)
    return img


def _fireworks(d, t):
    rng = Random(26)
    for _ in range(102):
        origin = rng.choice([138, 180])
        x = round(origin + t*rng.uniform(-200, 115))
        y = round(113 - t*rng.uniform(135, 435) + t*t*330)
        c = rng.choice([SUN, TEAL, "#fe3c66", WHITE, "#fb74ea", "#67f35c"])
        d.line((x, y, x+round(3*cos(t*20+origin)), y+2), c, 2)
    for n in range(8):
        pos = n*tau/8
        radius = 66*t+19
        x, y = round(170 + radius*cos(pos)), round(89 + radius*sin(pos))
        _spark(d, x, y, round(1.5+1.5*sin(t*13+n)), SUN if n%2 else WHITE)


def _physics(t, press, width):
    """Analytic motion in scene pixels. A jump lasts 1 s and moves 64 px."""
    x, y = START + SPEED*t, FLOOR
    edge_time = (EDGE-START)/SPEED
    jumping = press is not None and 0 <= press <= edge_time+.1 and t >= press
    if jumping:
        s = t-press
        if s < 1:
            return x, FLOOR-4*47*s*(1-s), "jump", -1
        if START + SPEED*(press+1) + 10 < EDGE+width:
            # A miss continues on the same ballistic path below the ledge.
            return min(x, EDGE+width-19), min(260, FLOOR+4*47*s*(s-1)), "fall", -1
    elif t > edge_time:
        return min(x, EDGE+width-19), min(260, FLOOR+188*(t-edge_time)**2), "fall", -1
    finish = t-(FLAG-START)/SPEED
    if finish >= 0:
        r = min(1, finish/.66)
        return min(x, 177), FLOOR-4*27*r*(1-r), "cheer", finish
    return x, y, "run", -1


def _render(t, press, width, *, wait=False, ambient=None):
    x, y, pose, finish = _physics(t, press, width)
    x, y = round(x), round(y)
    clock = ambient if ambient is not None else t
    img = _backdrop(clock, width, finish)
    d = ImageDraw.Draw(img)
    if wait:
        pose = "stand"
        y -= round(.75*(1-cos(clock*5)))
    if pose in ("run", "jump", "stand", "cheer") and (x < EDGE or x > EDGE+width):
        r = 6 if pose in ("jump", "cheer") else 11
        d.ellipse((x-r, FLOOR-1, x+r, FLOOR+1), "#305756")
    if pose == "run":
        for j in range(4):
            px = x - 6 - (int(90*t)+j*6) % 26
            if px < EDGE or px > EDGE+width:
                _disc(d, px, FLOOR-1-j%3, 1+j%2, "#f8ffce")
    elif pose == "jump":
        for j in range(1, 6):
            a = t - j*.05
            if a >= press:
                xx, yy, _, _ = _physics(a, press, width)
                _spark(d, round(xx-8), round(yy-7), 2-(j//2), SUN if j%2 else WHITE)
    if pose == "fall" and y > FLOOR+20:
        for j in (-1, 0, 1):
            px = x-3+j*8
            _box(d, px, y-55+j*2, 1, 8, FROST)
    bot = _bot(round(clock*2.5*16)%16, pose)
    img.paste(bot, (x-26, y-42), bot)
    if 0 <= finish < 1:
        _fireworks(d, finish)
    return img.resize((1080, 960), NEAREST)


def scene(phase: str, u: float) -> Image.Image:
    """RGB gameplay still. u from 0 to 1 selects elapsed time in each shot."""
    u = min(1.0, max(0.0, u))
    if phase == "idle":
        return _render(0, None, 80, wait=True, ambient=2.5*u)
    if phase == "fail":
        return _render(u*2.25, .5, 80)
    if phase == "shrink":
        f = min(1., max(0., (u-.1)/.7))
        return _render(0, None, round(80 - 40*f*f*(3-2*f)), wait=True, ambient=2*u)
    if phase == "win":
        return _render(u*3, .5, 40)
    raise ValueError("Choose idle, fail, shrink, or win")


def play():
    """Tk desktop game. No external assets, services, or sound needed."""
    import time
    import tkinter as tk
    from PIL import ImageTk

    root = tk.Tk()
    root.title("AIでスタートダッシュ！   Space で走る → もう一度でジャンプ  /  H で穴を半分に  /  R でやり直す")
    canvas = tk.Label(root, borderwidth=0)
    canvas.pack()
    width, started, pressed = 80, None, None
    tick = time.perf_counter
    start = tick()

    def keys(event):
        nonlocal width, started, pressed
        now = tick()
        key = event.keysym.lower()
        if key == "escape":
            root.destroy()
        elif key in ("r", "h", "w"):
            started = pressed = None
            if key in ("h", "w"):
                width = 40 if key == "h" else 80
        elif key == "space":
            if started is None or now-started > 3:
                started, pressed = now, None
            elif pressed is None and now-started > .1:
                pressed = now-started

    def draw():
        now = tick()
        waiting = started is None
        elapsed = 0 if waiting else min(3, now-started)
        im = _render(elapsed, pressed, width, wait=waiting, ambient=now-start)
        canvas.image = ImageTk.PhotoImage(im.resize((864, 768), NEAREST))
        canvas.configure(image=canvas.image)
        root.after(16, draw)

    root.bind("<KeyPress>", keys)
    draw()
    root.mainloop()


if __name__ == "__main__":
    play()
