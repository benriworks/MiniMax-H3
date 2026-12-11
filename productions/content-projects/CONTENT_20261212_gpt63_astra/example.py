"""Six second clocked test clip with one chime. No fabricated product UI."""

from design import *


def progress(f, t):
    a = cl(t / 4)
    done = t >= 4
    ink = "#0A2432"
    accent = "#097C70" if done else "#2359E1"
    f.c.clear(col("#ECF2F7"))
    f.text(108, 92, "映像編集室", 37, ink, 840)
    f.text(1810, 92, "練習用の録画", 32, "#526A7A", 630, "r")
    f.seg(110, 157, 1810, 157, "#CAD7E1", 2)
    f.box(118, 245, 1684, 592, "#BACCDD", 48, 0.44)
    f.box(118, 235, 1684, 586, "#FFFFFF", 48)
    f.box(185, 312, 551, 431, "#0D3A52", 22)
    f.c.save()
    f.c.clipRRect(sk.RRect.MakeRectXY(rect(185, 312, 551, 431), 22, 22), doAntiAlias=True)
    f.grad(184, 311, 553, 432, "#8EBCD9", "#FBC9A3", 1, 1, True)
    f.dot(557, 449, 76, "#FFF1CB")
    for j, clr in enumerate(["#87A7BC", "#4F819A", "#265A77", "#103D55"]):
        pts = [
            (
                x,
                508
                + 63 * j
                + 48 * sin(x / 89 + j * 5)
                + 16 * cos(x / 52 + j * 7)
                + 11 * sin(x / 19 + j),
            )
            for x in range(180, 751, 6)
        ]
        f.path(pts + [(750, 750), (180, 750)], clr, close=True)
    f.c.restore()
    f.text(812, 374, "山の朝.mp4", 44, "#506175", 660)
    f.text(810, 520, "書き出し完了" if done else "書き出し中", 80, ink, 840)
    f.num(1724, 520, f"{int(a*100)}%", 100, accent, 760, "r")
    f.box(814, 627, 910, 28, "#DFE9F0", 14)
    if a > 0:
        f.box(814, 627, max(28, 910 * a), 28, accent, 14)
    f.text(815, 723, "ファイルを保存しました" if done else "動画を処理しています", 34, "#526678", 570)
    f.center(960, 949, "朝の風景　／　プロジェクト 01", 32, "#587082", 550)


if __name__ == "__main__":
    f = Frame()
    e = encode(O / "release/v01/check-the-chime.mp4", O / "stems/test.wav", crf=14)
    for i in range(144):
        progress(f, i / 24)
        if i in (24, 48, 96):
            f.write(O / f"refs/clock{i}.png")
        e.stdin.write(f.data)
    e.stdin.close()
    assert not e.wait()
