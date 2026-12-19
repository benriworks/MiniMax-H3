"""Manually placed phrase cues, anchored to the retained real-time paint segment."""

from voice import ROOT, LINES, verified
from material import FPS, info
import sys

sys.path.insert(0, str(ROOT))
from tools.studio.editorial_captions import caption_pages, PROTECTED

FONT = ROOT / "studio/public/template-assets/NotoSansJP-Variable.ttf"
PROTECT = (
    *PROTECTED,
    "Skydive",
    "Windows",
    "ペイント",
    "三日月",
    "約90秒",
    "12月18日",
    "テキスト",
    "デスクトップ",
    "マウス",
    "キーボード",
)
SIZE = 56
# Seconds relative to the untrimmed take. Match spoken clause boundaries.
CUES = [
    (
        "a_hook",
        0.26,
        [
            (0, "ChatGPTのWindowsアプリに来た"),
            (2.65, "Skydiveに、ペイントで風景画を\\描かせてみました。"),
            (6.1, "描いている途中で「夜にして」と頼んだら、\\どうなるでしょう。"),
        ],
    ),
    (
        "b_intro",
        10.55,
        [
            (0, "Skydiveは、12月18日に"),
            (2.75, "Windows版ChatGPTアプリで\\使えるようになった機能です。"),
            (6.6, "画面全体を見ながら、\\マウスとキーボードを操作します。"),
            (10.7, "今回は声ではなく、文字で指示を送りました。"),
        ],
    ),
    (
        "c_task",
        25.25,
        [
            (0, "最初の指示はこれです。"),
            (1.62, "青い空、緑の丘、"),
            (3.78, "赤い屋根の白い家、右上に黄色い太陽。"),
            (7.52, "図形と塗りつぶしの道具だけで描いてもらいます。"),
        ],
    ),
    (
        "d_run1",
        36.38,
        [
            (0, "送信すると、スタートメニューから\\ペイントを開き、"),
            (3.31, "空を水色で塗って、"),
            (5.05, "丘を2段の曲線で描いていきます。"),
        ],
    ),
    (
        "hills",
        44.64,
        [
            (0, "丘の色を選び直していますね。"),
            (2.36, "まだ家も太陽も見えません。"),
            (4.68, "今、予定を変えてみます。"),
        ],
    ),
    (
        "e_change",
        53.67,
        [
            (0, "ここで、作業の途中に"),
            (2.3, "「夜の景色にして」と送りました。"),
            (5, "約5秒後、空が紺色に塗り替わりました。"),
        ],
    ),
    (
        "house",
        64.72,
        [
            (0, "緑の丘はそのままです。"),
            (1.79, "ここに、白い壁ができて、"),
            (3.91, "赤い三角の屋根がのりました。"),
        ],
    ),
    ("windows", 75.46, [(0, "ドアと窓がついたら、右上に注目してください。")]),
    (
        "moon",
        80.02,
        [(0, "白い丸が、三日月に！"), (2.35, "空と同じ色の丸を、\\少しずらして重ねているんです。")],
    ),
    (
        "stars",
        87.72,
        [(0, "頼んでいなかった星も加わりました。"), (2.4, "最初の指示から、完成までは約90秒です。")],
    ),
    (
        "method",
        94.50,
        [
            (0, "途中で変更するときは、"),
            (1.68, "もう一度Skydiveの入力欄を選びます。"),
            (4.67, "今回は、変えたい空の色と、\\残したい丘を分けて伝えました。"),
        ],
    ),
    (
        "safe",
        104.20,
        [
            (0, "Skydiveにはデスクトップ全体の映像が\\送られます。"),
            (3.55, "試す前に、通知や見せたくない資料は\\閉じておきましょう。"),
        ],
    ),
]
CHAPTERS = [
    (0, "ペイントで描いている途中に「夜にして」"),
    (10, "Windows版Skydiveと文字入力"),
    (25, "最初の依頼は青空と黄色い太陽"),
    (36, "図形と塗りつぶしで描く"),
    (52, "夜景への変更を等速で確認"),
    (64, "白い家と三日月の描き方"),
    (87, "完成までの時間と追加指示のコツ"),
    (104, "使う前に画面を確認"),
]


def timeline(version):
    turns = []
    caps = []
    for key, start, pages in CUES:
        path, duration = verified(key)
        assert start >= (turns[-1]["end"] if turns else 0)
        assert "".join(s.replace("\\", "") for off, s in pages) == LINES[key]["text"].replace(
            "　", ""
        ), key
        end = start + duration
        turns.append(dict(id=key, start=start, end=end, voice_path=str(path), audio=info(path)))
        for i, (off, s) in enumerate(pages):
            s = s.replace("\\", "\n")
            checked = caption_pages(s, 1730, SIZE, protected=PROTECT)
            assert len(checked) == 1 and checked[0] == s, (key, checked)
            f = round((start + off) * FPS)
            last = (
                round((start + pages[i + 1][0]) * FPS)
                if i + 1 < len(pages)
                else round((end + 0.15) * FPS)
            )
            assert (not caps or f >= caps[-1]["b"]) and last - f >= 40
            caps.append(dict(a=f, b=last, text=s, key=key))
    return dict(
        version=version,
        seconds=114,
        fps=FPS,
        frames=114 * FPS,
        chapters=[dict(turns=turns)],
        markers=[list(m) for m in CHAPTERS],
        subs=caps,
    )


def public(tl):
    from copy import deepcopy

    t = deepcopy(tl)
    for item in t["chapters"][0]["turns"]:
        del item["voice_path"]
    return t


def timestamp(n):
    seconds, ms = divmod(round(n * 1000 / FPS), 1000)
    return f"00:{seconds//60:02}:{seconds%60:02},{ms:03}"


def write_subs(tl, path):
    captions = tl["subs"]
    blocks = [
        f"{i}\n{timestamp(s['a'])} --> {timestamp(s['b'])}\n{s['text']}\n"
        for i, s in enumerate(captions, 1)
    ]
    path.write_bytes(("\n".join(blocks)).encode("utf8"))


if __name__ == "__main__":
    tl = timeline("v01")
    print(len(tl["subs"]), len(tl["chapters"][0]["turns"]), tl["seconds"])
