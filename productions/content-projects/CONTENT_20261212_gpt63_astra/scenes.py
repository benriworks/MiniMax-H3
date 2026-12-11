"""Two native compositions, with framing chosen per scene rather than cropping one into the other."""

from design import *
from tennis import orbit, stage, ball
from example import progress
from cast import show

CITE = "出典　OpenAI「GPT-6.3 Astra のご紹介」"


@cache(24)
def progress_snap(t):
    f = Frame()
    progress(f, t)
    return f.snap()


class Board(Frame):
    def tag(self, idx, total, t, final=False):
        v = self.v
        xx = 76 if v else 94
        yy = 156 if v else 64
        if not final:
            self.grad(0, 0, self.w, 260 if v else 128, BLACK, BLACK, 0.78, 0, True)
            for i, h in enumerate((14, 30, 47, 24, 37, 14)):
                hh = h * (0.85 + 0.15 * sin(4 * t + i))
                self.seg(xx + 7 * i, yy - hh / 2, xx + 7 * i, yy + hh / 2, LIME, 4.1)
            self.num(xx + 61, yy, "GPT-6.3 Astra", 40 if v else 36, WHITE, 680)
            self.text(
                932 if v else 1822,
                yy,
                ["01   音と映像", "02   録画の見方", "03   持続モード", "04   利用条件"][idx],
                34 if v else 31,
                ICE,
                640,
                "r",
            )
        y = 1695 if v else 1068
        x = 76 if v else 0
        w = 855 if v else self.w
        self.box(x, y, w, 4, ICE, 0, 0.19)
        self.box(x, y, w * cl(t / total), 4, LIME)

    def cap(self, r, t):
        v = self.v
        active = t <= r["lead"] / 24 + r["samples"] / 24000 + 0.40
        if not active or not r["text"]:
            return
        c = ICE if r["speaker"] == "m" else LIME
        x = 503 if v else 960
        y = 1514 if v else 972
        rows = r["text"].split("\n")
        size = 60 if v else 48
        self.grad(0, 1295 if v else 862, self.w, 160 if v else 63, BLACK, BLACK, 0, 0.94, True)
        self.box(0, 1455 if v else 925, self.w, 470 if v else 155, BLACK, 0, 0.94)
        for j, line in enumerate(rows):
            self.center(
                x,
                y + (j - (len(rows) - 1) * 0.5) * (86 if v else 65),
                line,
                size,
                WHITE,
                690,
                limit=865 if v else 1650,
            )
        if v:
            self.box(54, y - 51, 7, 102, c, 4)
        else:
            for j in range(5):
                d = 6 + abs(sin(10 * t + j * 1.2)) * (18 if j in [1, 2, 3] else 7)
                self.seg(65 + j * 9, y - d, 65 + j * 9, y + d, c, 4)

    def cite(self, msg=CITE):
        v = self.v
        self.center(
            506 if v else 960,
            1316 if v else 846,
            msg,
            31 if v else 27,
            MUTED,
            500,
            limit=880 if v else 1640,
        )

    def top(self, msg, accent=WHITE):
        self.center(
            510 if self.v else 960,
            301 if self.v else 170,
            msg,
            69 if self.v else 68,
            accent,
            840,
            limit=910 if self.v else 1700,
        )

    def still(self, name, x, y, w, h, box=None, rad=17):
        im = asset(name + ".png", box)
        self.box(x - 2, y - 2, w + 4, h + 4, MUTED, rad, 0.33)
        self.box(x, y, w, h, "#000000", rad)
        self.blit(im, x, y, w, h, rad, fit="contain")

    def intro(self, u, t, cover=False):
        v = self.v
        if v:
            stage(
                self,
                539,
                1004,
                1050,
                664,
                0.71 - 0.42 * u,
                0.62,
                1.4,
                showall=True,
                bright=0.82,
                radius=16,
            )
            self.grad(0, 0, self.w, 830, INK, INK, 1, 0, True)
            orbit(self, 626 + 48 * cos(t * 1.6), 978 + 25 * sin(t * 2), 243 + 20 * sin(t * 1.25), t)
            self.num(74, 242, "GPT-6.3", 145, WHITE, 840)
            self.num(68, 435, "Astra", 243, LIME, 820)
            self.text(78, 631, "打球音で軌道を読む", 75, WHITE, 900, limit=900)
            if cover:
                self.box(0, 1330, 1080, 590, INK)
                show(self, "pair", (36, 1342, 1008, 660), 0.45)
                self.grad(0, 1270, 1080, 90, INK, INK, 0, 1, True)
        else:
            stage(
                self,
                1328,
                492,
                1150,
                742,
                0.58 - 0.34 * u,
                0.55,
                1.4,
                showall=True,
                bright=0.74,
                radius=16,
            )
            self.grad(0, 0, 1160, self.h, INK, INK, 0.95, 0)
            orbit(self, 1407 + 55 * cos(t * 1.2), 440 + 29 * sin(t * 1.5), 286 + 12 * cos(t * 1.8), t)
            self.wave(106, 114, 134, 54, t, LIME, 21)
            self.text(270, 114, "ChatGPT   /   新モデル", 32, MUTED, 640)
            self.num(98, 298, "GPT-6.3", 176, WHITE, 820)
            self.num(87, 537, "Astra", 319, LIME, 825)
            self.text(104, 778, "打球音で軌道を読む", 84, WHITE, 860)

    def pair(self, u):
        if self.v:
            self.top("カメラは1台。", LIME)
            show(self, "pair", (40, 438, 987, 734), u, 0.11, 0.49)
            self.wave(304, 1251, 415, 72, u * 2)
        else:
            show(self, "pair", (326, 121, 1268, 739), u, 0.11, 0.49)

    def launch(self, u, t):
        v = self.v
        if v:
            self.top("音と動きを一緒に読む")
            self.still("title", 53, 438, 914, 518, (32, 152, 2848, 1748))
            self.num(510, 1076, "GPT-6.3 Astra", 105, LIME, 760, "c")
            self.wave(204, 1217, 607, 120, t)
        else:
            self.still("title", 85, 148, 1110, 630, (32, 152, 2848, 1748))
            show(self, "her", (1232, 148, 598, 630), u, 0.06, 0.91)
        self.cite()

    def source(self, key, u, t):
        v = self.v
        if v:
            self.top("元はAI生成のラリー")
            self.still("demo-shot", 57, 452, 907, 511, (64, 327, 1616, 1201))
            self.wave(208, 1075, 600, 82, t)
            self.center(505, 1190, "サーブ側の後ろから撮った構図", 46, WHITE, 690)
        elif key == "source":
            self.top("元はAI生成のラリー")
            self.still("demo-shot", 256, 237, 1408, 570, (61, 324, 2402, 1275))
        else:
            self.still("demo-shot", 86, 141, 1178, 665, (64, 327, 1616, 1201))
            if key == "court":
                self.num(1326, 229, "01", 54, ICE)
                self.text(1326, 375, "サーブ側の", 69)
                self.text(1326, 473, "後方から", 69, LIME, 860)
                self.seg(1326, 580, 1770, 580, ICE, 2, 0.33)
                self.text(1326, 659, "1台のカメラ", 45, MUTED)
            else:
                self.num(1326, 229, "02", 54, ICE)
                self.text(1326, 375, "ネットとの", 69)
                self.text(1326, 473, "距離は？", 72, LIME, 860)
                self.dot(697, 364, 64 + 10 * sin(t * 3), LIME, 0.92, 5)
                self.seg(770, 356, 1132, 250, LIME, 3)
                self.seg(1132, 250, 1248, 250, LIME, 3)
                self.wave(1330, 674, 420, 104, t)
        self.cite()

    def timing(self, key, u, t):
        v = self.v
        cx = 506 if v else 960
        if key == "mark":
            if not v and u < 0.47:
                self.top("音声タイムラインに注目")
                self.still("demo-shot", 126, 253, 1668, 547, (75, 1412, 2386, 2170))
                self.cite()
                return
            self.center(cx, 321 if v else 207, "最初の打球から返球まで", 54, WHITE, 730)
            self.num(cx - 30, 595 if v else 416, "1.40", 252 if v else 263, LIME, 820, "c")
            self.text(cx + 267 if v else cx + 288, 653 if v else 483, "秒", 65, LIME, 800)
            self.wave(114 if v else 373, 884 if v else 648, 787 if v else 1174, 194 if v else 134, t)
            self.center(cx, 1118 if v else 781, "音の間隔を再現", 52 if v else 40, ICE, 720)
            self.cite()
            return
        if key in ("play", "beats"):
            self.top("打球、バウンド、返球" if key == "beats" else "音で追う 1.40秒", LIME)
            q = cl((t - 0.34) / 1.4) * 1.4 if key == "play" else 1.4 * cl(u * 1.16)
            stage(
                self,
                cx,
                750 if v else 446,
                878 if v else 1310,
                592 if v else 433,
                0.51 if v else 1.05,
                0.65 if v else 0.37,
                q,
                showall=False,
                radius=17,
            )
            elapsed = t - 0.34 if key == "play" else u * 1.4 * 1.16
            x = 145 if v else 470
            y = 1120 if v else 708
            w = 717 if v else 980
            self.seg(x, y, x + w, y, ICE, 4, 0.25)
            if v and key == "play":
                self.wave(224, 1497, 564, 132, t * 3, LIME)
            self.seg(x, y, x + w * q / 1.4, y, LIME, 5)
            for j, (at, s) in enumerate(zip([0, 0.68, 1.4], ["打球", "バウンド", "返球"])):
                xx = x + at * w / 1.4
                c = LIME if elapsed >= at else MUTED
                self.dot(xx, y, 14, c)
                if 0 <= elapsed - at < 0.33:
                    self.dot(xx, y, 14 + (elapsed - at) * 167, LIME, 1 - (elapsed - at) * 3, 4)
                self.center(xx, y + 73, s, 48 if v else 44, c)
            self.cite(
                "OpenAIの音声タイムラインを基に再構成"
                if v
                else "出典　OpenAI  「テニスのラリーの再構成」　／　音と軌道は解説用に再構成"
            )
            return
        focus = {"diff": 0, "diff2": 1, "elapsed": 0, "elapsed2": 1, "where": 2}[key]
        x = 166 if v else 276
        w = 675 if v else 1368
        y = 879 if v else 521
        if v:
            self.top("打球から弾むまで" if focus == 0 else "弾んでから返すまで")
            self.num(464, 550, "0.68" if focus == 0 else "0.72", 234, LIME, 810, "c")
            self.text(776, 597, "秒", 62, LIME, 830)
        else:
            self.top(["最初の打球", "打球と打球の間隔", "バウンドはいつ？"][focus])
            if focus == 0:
                self.num(cx, 331, "1.337 s", 140, LIME, 760, "c")
            elif focus == 1:
                self.num(cx, 331, "2.737 − 1.337 = 1.400 s", 107, LIME, 770, "c")
            else:
                self.num(cx, 331, "2.017 s", 140, CORAL, 760, "c")
        self.seg(x, y, x + w, y, ICE, 4, 0.35)
        for i in range(71):
            xx = x + w * i / 70
            h = 8 if i % 5 else 20
            self.seg(xx, y - h, xx, y + h, ICE, 2, 0.60)
        left = [0, 0.68 / 1.4, 0][focus] if v else 0
        right = [0.68 / 1.4, 1, 1][focus] if v else [0, 1, 0.68 / 1.4][focus]
        self.seg(x + left * w, y, x + w * blend(left, right, ease(u * 1.6)), y, LIME, 8)
        for j, (label, at) in enumerate(zip(["打球", "バウンド", "返球"], [0, 0.68, 1.4])):
            xx = x + at / 1.4 * w
            c = [LIME, CORAL, LIME][j]
            self.dot(xx, y, 14, c)
            self.dot(xx, y, 27 + 3 * cos(t * 4 + j), c, 0.56, 3)
            self.center(xx, y + 89, label, 45 if v else 49, c, 790)
            self.num(xx, y + 170, f"{1.337+at:.3f} s", 48 if v else 55, WHITE, 715, "c")
        if v:
            self.center(cx, 1207, "公式デモの再生時刻", 40, MUTED)
        self.cite()

    def orbitcourt(self, key, u, t):
        v = self.v
        cx = 509 if v else 960
        self.top(
            {
                "tilt": "音と動きから3Dへ",
                "net": "横から見ると、高さが分かる",
                "above": "真上から見ると、落ちた場所が分かる" if not v else "高さから落下点へ",
            }[key]
        )
        if key == "tilt":
            az, el, q = 0.22 + 0.90 * smooth(u), 0.94 - 0.65 * smooth(u), 1.4 * cl(u * 1.23)
        if key == "net":
            az, el, q = 1.13 + 0.44 * smooth(u), 0.29 - 0.18 * smooth(u), 1.4 * cl(u * 1.4)
        if key == "above":
            az, el, q = (
                (1.12 * (1 - smooth(u * 1.38)), 0.29 + 1.28 * smooth(u * 1.38), 0.68 * cl(u * 1.45))
                if v
                else (pi / 2, 0.11 + 1.46 * smooth(u * 1.5), 0.68 * cl(u * 1.42))
            )
        p = stage(
            self, cx, 785 if v else 514, 855 if v else 1420, 808 if v else 548, az, el, q, showall=True
        )
        if key == "above" and u > 0.64:
            x, y = p(-2.49, 5.76, 0)
            self.dot(x, y, 38 + 12 * sin(t * 7), CORAL, 0.97, 5)
            dx = 110
            dy = 111
            self.seg(x + 25, y + 26, x + dx, y + dy, CORAL, 3)
            self.box(x + dx - 10, y + dy - 31, 170, 67, BLACK, 8, 0.95)
            self.center(x + dx + 75, y + dy + 2, "落下点", 43, CORAL)
        self.cite("OpenAIの事例を基にした軌道の説明")

    def talk(self, key, u, t):
        v = self.v
        name, title, note, sub, vs, ve = {
            "guy": ("man", "仕事の録画なら？", "通知音", "何が起きた？", 0.06, 0.73),
            "woman": ("she", "6秒の練習問題", "動画の書き出し", "音と表示を比べよう", 0.04, 1),
            "guess": ("he", "音のあとも…", "まだ動いていた？", "もう一度、ゆっくり", 0.1, 0.87),
            "gap": ("her", "通知の原因は？", "分かるのは時刻", "音の出どころは不明", 0.36, 0.97),
            "think": ("man", "開発中のアプリ", "保存したはずが…", "ときどき反応しない", 0, 1),
            "bench": ("he", "時間をかけると？", "精度の変化", "社内評価で確認", 0.25, 0.97),
            "plans": ("he", "誰が使える？", "ChatGPT", "Codex", 0, 0.52),
            "price": ("man", "利用枠と料金", "APIは？", "標準単価を確認", 0.25, 1),
            "back": ("pair", "まずは短い録画で", "音が鳴った瞬間", "何が見えた？", 0, 0.92),
            "stail": ("pair", "次は、6秒の録画", "通知音で完了？", "フル版で答え合わせ", 0.26, 1),
        }[key]
        if v:
            self.top(title)
            show(self, name, (80, 437, 850, 657) if name == "pair" else (151, 414, 716, 731), u, vs, ve)
            if key == "guy":
                self.wave(249, 1260, 519, 112, t)
            else:
                self.center(505, 1220, sub, 63, LIME, 770, limit=890)
        else:
            left = name in ("he", "man")
            xx = 881 if left else 108
            if name == "pair":
                show(self, name, (853, 158, 970, 645), u, vs, ve)
            else:
                show(self, name, (97 if left else 1150, 129, 664, 688), u, vs, ve)
            self.text(xx, 259, title, 53, ICE, 740)
            self.seg(xx, 337, xx + 135 * ease(3 * u), 337, ICE, 5)
            size = 78 if name == "pair" else 88
            self.text(xx, 468, note, size, LIME, 850, limit=870 if name != "pair" else 720)
            self.text(xx, 614, sub, 57, WHITE, 770)
            self.wave(xx, 748, 549, 72, t, ICE)

    def prompt(self, key, u, t):
        v = self.v
        if v:
            self.top("録画に添える質問")
            screen = progress_snap(2 if key == "ask" else 4)
            self.blit(screen, 67, 415, 880, 495, 18)
            self.wave(249, 1002, 507, 83, t)
            self.center(
                507,
                1164,
                "この瞬間、何が出てた？" if key == "ask" else "何秒のところ？",
                70,
                LIME,
                830,
                limit=920,
            )
            self.center(506, 1287, "練習用の録画", 36, MUTED, 640)
        else:
            self.top("録画に添える質問")
            self.box(126, 275, 1668, 478, "#122942", 35)
            self.box(126, 275, 1668, 478, ICE, 35, 0.32, 2)
            self.text(213, 355, "練習用の録画.mp4", 38, ICE, 620)
            self.wave(1406, 351, 275, 64, t, LIME, 34)
            self.seg(213, 419, 1690, 419, MUTED, 2, 0.32)
            self.text(212, 519, "音が鳴った時刻と、そのときの画面表示は？", 60, WHITE, 690)
            if key == "ask2":
                self.text(
                    212, 644, "完了に変わった時刻は？　推測は分けて。", 60, LIME, 720, a=ease(u * 5)
                )
            else:
                self.box(1508, 490, 4, 60, LIME, 0, 0.58 + 0.42 * cos(t * 9))
            self.cite("ChatGPT  /  Codex　　入力例")

    def seek(self, key, u, t):
        if key == "demo":
            progress(self, t)
            return
        if key == "quiz":
            self.center(960, 224, "音が鳴ったとき、", 84)
            self.center(960, 358, "書き出しは終わってる？", 96, LIME, 840)
            self.wave(391, 575, 1138, 194, t * 1.85, ICE, 130)
            self.center(960, 770, "練習問題　／　6秒", 44, MUTED)
            return
        if key in ("replay", "half", "done"):
            x = cl(t) * 2 if key == "replay" else 2 if key == "half" else 2 + 2 * cl(t / 2)
            self.num(119, 322, f"{x:04.2f}", 188, LIME, 780)
            self.text(120, 483, "秒", 71, WHITE, 770)
            if key == "done":
                self.text(120, 662, "音から2秒後", 50, ICE, 730, a=ease((t - 2) * 3))
            else:
                self.text(120, 662, "通知音", 52, ICE, 730, a=ease((x - 1.72) * 7))
            clock = Frame()
            progress(clock, x)
            self.blit(clock.snap(), 640, 144, 1178, 580, 26)
            self.box(640, 144, 1178, 580, WHITE, 26, 0.52, 2)
            self.rail(130, 805, 1650, x)
            return
        if key == "drop":
            self.top("動画を添えて、Astraに質問")
            self.text(119, 318, "ChatGPT  /  Codex", 59, ICE, 800)
            self.text(120, 439, "「何秒？」まで聞く", 81, LIME, 820)
            self.still("notice", 116, 561, 1003, 213)
            show(self, "her", (1204, 174, 614, 601), u, 0.04, 0.99)
            self.cite()
            return
        self.top(
            {
                "strip": "答えの時刻から見直す",
                "detail": "気になる数秒を細かく見る",
                "listen": "短い会話を聞き直す",
            }[key]
        )
        if key == "listen":
            self.wave(215, 427, 1490, 224, t, ICE, 182)
            xx = blend(520, 1400, u)
            self.box(520, 284, 880, 294, LIME, 18, 0.067)
            self.seg(xx, 265, xx, 590, LIME, 4)
            self.text(572, 679, "会話の一部を再確認", 57, LIME)
        else:
            n = 5 if key == "strip" else 7
            w = 1690 / n
            start = 0 if key == "strip" else 1.67
            stop = 5 if key == "strip" else 2.33
            for i in range(n):
                z = start + i * (stop - start) / (n - 1)
                x = 115 + i * w
                zimg = progress_snap(z)
                alpha = ease((u - 0.065 * i) * 6)
                self.blit(zimg, x, 353 + 16 * (1 - alpha), w - 11, (w - 11) * 0.5625, 10, alpha)
                self.num(
                    x + (w - 11) / 2,
                    605,
                    f"{z:0.2f} s",
                    41 if n == 5 else 34,
                    LIME if i == n // 2 else MUTED,
                    670,
                    "c",
                    alpha,
                )
            if key == "strip":
                self.rail(128, 741, 1652, 4.5 - 2.5 * smooth(u * 1.8))
                self.center(970, 264, "再生位置を戻す", 40, ICE, 670)
            else:
                self.seg(183, 683, 1737, 683, ICE, 2, 0.38)
                self.dot(183 + 1554 * cl(u * 1.1), 683, 11, LIME)
                self.center(960, 758, "0.66秒の区間を拡大", 45, ICE, 730)
        self.cite("練習用の録画で説明　／　機能の出典　OpenAI「GPT-6.3 Astra のご紹介」")

    def rail(self, x, y, w, q):
        self.seg(x, y, x + w, y, ICE, 5, 0.27)
        self.seg(x, y, x + w * q / 6, y, LIME, 5)
        for k in range(7):
            xx = x + w * k / 6
            self.seg(xx, y - 10, xx, y + 10, WHITE, 3, 0.65)
            self.num(xx, y + 42, f"{k} s", 28, MUTED, 620, "c")
        self.dot(x + w * q / 6, y, 13, LIME)

    def development(self, key, u, t):
        if key == "persist":
            self.top("1件の依頼に、もっと時間を")
            self.num(960, 294, "Codex   /   Responses API", 60, ICE, 700, "c")
            self.center(960, 458, "持続モード", 161, LIME, 890)
            self.still("persist", 263, 585, 1394, 290)
            self.center(960, 898, CITE, 24, MUTED, 530)
            return
        if key in ("repro", "loop", "tests", "guard"):
            self.top(
                {
                    "repro": "保存できない原因を探す",
                    "loop": "試した結果を次の手に",
                    "tests": "同じ条件でもう一度",
                    "guard": "公開前に人が確認",
                }[key]
            )
            if key == "repro":
                self.box(133, 310, 951, 394, "#ECF2F8", 24)
                self.text(218, 396, "下書きの編集", 49, INK, 780)
                self.box(222, 477, 755, 3, "#C6D4E3")
                self.text(219, 579, "6秒の動画を作る", 42, "#344856", 680)
                drop = sin(cl((t - 1.2) * 3.6) * pi)
                self.box(735 + drop * 5, 540 + drop * 6, 250 - drop * 10, 100 - drop * 10, "#265BD2", 18)
                self.center(860, 590, "保存", 45, WHITE)
                x = 992 - 85 * ease(u * 4)
                y = 718 - 98 * ease(u * 4)
                self.path(
                    [(x, y), (x + 52, y + 23), (x + 28, y + 29), (x + 19, y + 53)], BLACK, 0, 1, True
                )
                for j, txt in enumerate(("条件を探す", "修正する", "再テスト")):
                    a = ease((u - 0.26 * j) * 6)
                    yy = 342 + 155 * j
                    self.num(1215, yy, f"0{j+1}", 43, ICE, 710, a=a)
                    self.text(1307, yy, txt, 65, WHITE, 760, a=a)
            if key == "loop":
                centers = [(461, 383), (965, 647), (1459, 383)]

                def curve(p):
                    return (960 - 624 * cos(2 * pi * p), 500 - 174 * sin(2 * pi * p))

                self.path([curve(i / 180) for i in range(181)], ICE, 5, 0.37)
                h = u * 1.30
                self.path([curve(h - 0.29 + i * 0.29 / 70) for i in range(71)], LIME, 8)
                self.glow(*curve(h), 65, LIME, 0.65)
                self.dot(*curve(h), 16, LIME)
                self.center(960, 495, "試行 → 検証 → 改善", 75, WHITE, 820)
                self.center(960, 761, "数時間にわたる作業にも", 42, ICE)
            if key == "tests":
                self.text(173, 304, "例　／　保存処理のテスト", 45, MUTED, 650)
                for i, (lab, out, color, delay) in enumerate(
                    [("修正前", "失敗", CORAL, 0.02), ("修正後", "成功", LIME, 0.51)]
                ):
                    y = 454 + i * 188
                    alpha = ease((u - delay) * 6)
                    self.box(159, y - 71, 1600, 141, "#152D49", 19, alpha)
                    self.text(216, y, lab, 52, WHITE, 800, a=alpha)
                    self.text(640, y, "保存後にデータを読み直す", 48, MUTED, 650, a=alpha)
                    self.text(1534, y, out, 58, color, 850, a=alpha)
                self.center(960, 791, "直す前と同じテストを使う", 50, LIME, 720)
            if key == "guard":
                show(self, "she", (1196, 199, 573, 597), u, 0.06, 0.99)
                for i, (hint, title) in enumerate(
                    [("01", "変更点を見せて"), ("02", "テスト結果を添えて"), ("03", "公開の前に止めて")]
                ):
                    a = ease((u - 0.24 * i) * 7)
                    y = 342 + i * 171
                    self.num(152, y, hint, 52, ICE, 740, a=a)
                    self.text(287, y, title, 70, LIME if i == 2 else WHITE, 810, a=a)
                    if i < 2:
                        self.seg(158, y + 87, 1060, y + 87, MUTED, 2, 0.38 * a)
            self.cite("開発での依頼例" if key != "loop" else CITE)
            return
        self.top("数学の研究問題でのスコア")
        if key == "score" and u < 0.47:
            self.center(960, 300, "OpenAIの社内評価", 58, ICE, 690)
            self.still("score", 208, 377, 1504, 378)
            self.cite()
            return
        for i in range(6):
            x = 506 + i * 235
            self.seg(x, 311, x, 727, MUTED, 2, 0.21)
            self.num(x, 273, str(i * 20) + "%", 33, MUTED, 580, "c")
        for i, (label, frac) in enumerate([("推論を最大に", 0.673), ("持続モード", 0.785)]):
            y = 432 + i * 198
            self.text(121, y, label, 48, WHITE, 740)
            p = (
                (ease((u - 0.46) * 3.2) if key == "score" else 1)
                if i == 0
                else (0 if key == "score" else ease(u * 2.25) if key == "score2" else 1)
            )
            w = 1175 * frac * p
            self.box(506, y - 48, w, 96, ICE if not i else LIME, 5)
            if p > 0.985:
                self.num(535 + w, y, ("67.3%" if i == 0 else "78.5%"), 72, WHITE, 780)
        self.center(
            960,
            774,
            "差は 11.2 ポイント" if key == "delta" else "持続モードは1問あたり最大24時間",
            51,
            LIME,
            755,
        )
        self.cite("出典　OpenAI 社内評価　／　難しい数学の研究問題")

    def conditions(self, key, u, t):
        if key in ("list", "triple"):
            self.top("ChatGPTとCodexで順次提供" if key == "list" else "利用枠が増える3プラン")
            names = ["Plus", "Pro", "Business", "Edu", "Enterprise"]
            if key == "list":
                for i, txt in enumerate(names):
                    a = ease((u - i * 0.075) * 6)
                    xx = [226, 513, 847, 1226, 1556][i]
                    self.num(xx, 380 + (1 - a) * 20, txt, 72, LIME if i < 3 else WHITE, 730, "c", a)
                self.still("notice", 227, 471, 1466, 310)
            else:
                self.text(147, 323, "ChatGPT Plus・Pro・Business", 51, WHITE, 750)
                self.num(141, 531, "3", 321, LIME, 835)
                self.text(389, 575, "倍", 127, LIME, 880)
                for j, s in enumerate(["GPT-6.2 Astra", "GPT-6.3 Astra"]):
                    y = 387 + j * 184
                    self.num(863, y - 60, s, 44, WHITE, 660)
                    for i in range(1 if j == 0 else 3):
                        w = 265 * (ease((u - 0.11 * i) * 3) if j else 1)
                        self.box(865 + i * 278, y, w, 75, LIME if j else MUTED, 7)
                self.center(960, 763, "各プランの従来枠を1とした比較", 43, MUTED, 580)
            self.cite()
            return
        if key == "rates":
            self.top("APIの標準料金は据え置き")
            self.center(960, 299, "GPT-6.3 Astra　／　テキスト100万トークンあたり", 42, ICE, 670)
            for i, (name, price) in enumerate(
                [("入力", "$8"), ("キャッシュ入力", "$0.40"), ("出力", "$40")]
            ):
                x = [389, 960, 1531][i]
                a = ease((u - 0.17 * i) * 4.8)
                self.center(x, 446, name, 52, WHITE, 740, a=a)
                self.num(x, 605, price, 137, LIME, 765, "c", a)
                if i <= 1:
                    self.seg(x + 285, 403, x + 285, 674, ICE, 2, 0.31)
            self.center(
                960,
                770,
                "入力が272,000トークンを超えると、リクエスト全体に長文料金を適用",
                38,
                MUTED,
                590,
            )
        if key == "calc":
            self.top("1回の依頼はいくら？")
            self.center(960, 278, "標準料金　／　テキストのみ・キャッシュなし", 42, MUTED, 640)
            for j, (label, num) in enumerate(
                [
                    ("入力　10,000 トークン", "$0.08"),
                    ("出力　  1,000 トークン", "$0.04"),
                    ("合計", "$0.12"),
                ]
            ):
                y = 399 + 157 * j
                a = ease((u - 0.246 * j) * 6)
                c = LIME if j == 2 else WHITE
                self.text(316, y, label, 60, c, 750, a=a)
                self.num(1593, y, num, 94 if j == 2 else 75, c, 755, "r", a)
            self.seg(308, 636, 1602, 636, ICE, 2, 0.63)
        if key == "cost":
            self.top("動画は、読み取った分も課金")
            for j in range(5):
                screen = progress_snap(j)
                self.blit(
                    screen, 132 + j * 333, 297, 318, 179, 10, 0.39 + 0.61 * ease((u - j * 0.08) * 4)
                )
            self.wave(181, 553, 1531, 98, t, ICE, 154)
            self.center(960, 690, "フレーム ＋ 音声 ＋ 入出力テキスト", 65, LIME, 760)
            self.center(960, 785, "同じ区間を2回読むと、2回分を計上", 38, MUTED, 600)
        self.cite(
            "出典　OpenAI API  /  " + ("Video understanding" if key == "cost" else "GPT-6.3 Astra Model")
        )

    def explain(self, key, u, t):
        if key == "compare":
            self.top("同じラリーを別の角度から")
            self.still("demo-shot", 260, 234, 1400, 568, (61, 324, 2402, 1275))
            self.cite("出典　OpenAI「テニスのラリーの再構成」　／　別視点はモデルの推定")
        elif key in ("quiz", "demo", "replay", "half", "done", "drop", "strip", "detail", "listen"):
            self.seek(key, u, t)
        elif key in ("repro", "persist", "loop", "tests", "guard", "score", "score2", "delta"):
            self.development(key, u, t)
        elif key in ("list", "triple", "rates", "calc", "cost"):
            self.conditions(key, u, t)
        elif key == "out":
            self.num(110, 197, "GPT-6.3 Astra", 77, ICE, 720)
            self.text(105, 395, "「何秒？」と聞く。", 96, WHITE, 850)
            self.text(105, 561, "元の録画で確かめる。", 89, LIME, 855)
            self.wave(117, 749, 779, 80, t, ICE)
            orbit(self, 1475, 473 + 16 * sin(t * 1.7), 226, t * 0.68)
        else:
            raise ValueError(key)
