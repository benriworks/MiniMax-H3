"""Time the two independent winter cuts against the verified 95-second demo."""

from talk import HERE, OUT, BASE, ROOT, MOTIONS, TEXT, take, info, sha, save, clip
from retake import TAKES
from material import MUSIC_HASH, CACHE
from edit import timestamp
from tools.studio.editorial_captions import caption_pages, PROTECTED
from tools.studio.dialogue_avatar import DialogueDriver
from pathlib import Path
import numpy as np
import json, wave

FPS = 30
FOLDER = OUT / "_private" / "winter-lines-r1"
DURATION = {"short": 36.8, "full": 102.5}
# Each caption starts at the corresponding phrase. A slash specifies the intended line break.
CUES = {
    "wonder": (0, 2.81, [(0, "絵を描いてる途中で、/昼を夜に変えられるの？")]),
    "short": (
        0,
        6.02,
        [
            (0, "Windows版ChatGPTの/Skydive。"),
            (2.94, "ペイントで描いてる途中に、/文字で指示を変えたの。"),
        ],
    ),
    "check": (6.095, 6.97, [(0, "ここを見て。")]),
    "hook": (0, None, [(0, "あれ？"), (0.72, "昼の絵を頼んだのに、/なんで三日月が出てるの？")]),
    "generated": (0, 2.97, [(0, "それって、画像を一枚、/生成しただけじゃないの？")]),
    "see": (0, 1.10, [(0, "よく見て。")]),
    "tools": (
        0.81,
        None,
        [(0, "ペイントの図形と塗りつぶしを使って、"), (2.38, "って文字で送ったんだ。")],
    ),
    "app": (3.49, None, [(0, "画面を見ながら、/マウスやキーボードを操作してくれるの。")]),
    "brief": (0, None, [(0, "青い空に緑の丘。"), (1.91, "赤い屋根の白い家と、/右上には黄色い太陽。")]),
    "start": (
        0,
        None,
        [(0, "ほら、ペイントが開いた。"), (1.86, "空を水色に塗って、/曲線で丘を描いていくよ。")],
    ),
    "when": (0, None, [(0, "まだ太陽は描いてないね。"), (2.17, "ここで、声をかけるの？")]),
    "key": (0, 4.25, [(0, "文字で送るよ。"), (1.34, "作業中にもう一度、入力欄を選ぶの。")]),
    "prompt": (
        0,
        5.72,
        [(0, "空は紺色に、"), (1.64, "太陽は白い三日月に。"), (3.57, "家と丘はそのままで、って。")],
    ),
    "blue": (0, 2.87, [(0, "あっ、空だけ変わった！"), (1.72, "丘はそのままだ！")]),
    "five": (0, 2.08, [(0, "うん、送ってから約5秒。")]),
    "house": (0, 3.64, [(0, "赤い屋根がついた！"), (1.37, "家は、ここから描き始めたんだね。")]),
    "look": (0, None, [(0, "そう。"), (0.62, "ドアと窓がついたら、/次は右上に注目してみて。")]),
    "round": (0, 2.14, [(0, "あれ？"), (0.66, "これじゃ満月だよ。")]),
    "trick": (0, None, [(0, "そこに、空と同じ色の丸を、"), (2.35, "少しずらして重ねると？")]),
    "moon": (0, None, [(0, "あっ、三日月だ！"), (1.44, "星まで描いてくれた。")]),
    "time": (0, None, [(0, "最初の指示から、/ここまでおよそ90秒。")]),
    "recap": (
        0,
        None,
        [
            (0, "そっか。"),
            (0.97, "変えたいのは空の色で、/残したいのは丘。"),
            (4.21, "両方書いたんだね。"),
        ],
    ),
    "safe": (
        0,
        None,
        [
            (0, "うん。"),
            (0.84, "それと、試す前にひとつだけ。"),
            (3.35, "Skydiveには、/デスクトップ全体の映像が送られるの。"),
        ],
    ),
    "close": (0, None, [(0, "じゃあ、通知を切って、/見せたくない資料は閉じてからだね。")]),
}
PLAN = {
    "short": [
        (0.02, "wonder"),
        (2.90, "short"),
        (8.98, "check"),
        (10, "prompt"),
        (15.86, "blue"),
        (18.96, "five"),
        (21.92, "round"),
        (24.28, "trick"),
        (29.07, "moon"),
        (32.5, "time"),
    ],
    "full": [
        (0.04, "hook"),
        (4.02, "short"),
        (10.18, "generated"),
        (13.27, "see"),
        (14.42, "tools"),
        (18.38, "app"),
        (21.70, "brief"),
        (27.49, "start"),
        (33.53, "when"),
        (37.81, "key"),
        (42.20, "check"),
        (43.32, "prompt"),
        (49.53, "blue"),
        (52.65, "five"),
        (58.42, "house"),
        (62.31, "look"),
        (69.13, "round"),
        (71.42, "trick"),
        (76.3, "moon"),
        (79.65, "time"),
        (83.05, "recap"),
        (88.89, "safe"),
        (96.39, "close"),
    ],
}


def read(k):
    source = dict(check="short", see="paint").get(k, k)
    if source in TAKES:
        who, words = TAKES[source]
        folder = OUT / "voice" / "duo-v04" / source
        path = folder / "voice.wav"
        proof = json.loads((folder / "verified.json").read_bytes())
        assert proof["speaker"] == who and proof["voice"] == dict(male="Charon", female="Aoede")[who]
        assert (
            json.loads((folder / "request.json").read_bytes())["contents"][0]["parts"][0]["text"]
            .strip()
            .endswith(words)
        )
        for p in proof["files"]:
            f = folder / Path(p["path"]).name
            assert sha(f) == p["sha256"].lower() and f.stat().st_size == p["bytes"]
    else:
        path, proof = take(source)
        who, words = TEXT[source]["speaker"], TEXT[source]["reading"]
    return path, who, words


def prepare():
    FOLDER.mkdir(exist_ok=True, parents=True)
    records = {}
    for k, (a, b, cues) in CUES.items():
        path, who, words = read(k)
        with wave.open(str(path), "rb") as src:
            assert src.getparams()[:3] == (1, 2, 24000)
            x = np.frombuffer(src.readframes(src.getnframes()), dtype="<i2")[
                round(a * 24000) : None if b is None else round(b * 24000)
            ].astype(float)
        x[:144] *= np.linspace(0, 1, 144)
        x[-144:] *= np.linspace(1, 0, 144)
        cut = FOLDER / (k + ".wav")
        data = x.astype("<i2").tobytes()
        if not cut.exists():
            with wave.open(str(cut), "wb") as w:
                w.setparams((1, 2, 24000, 0, "NONE", ""))
                w.writeframes(data)
        else:
            with wave.open(str(cut), "rb") as w:
                assert w.readframes(w.getnframes()) == data
        records[k] = dict(
            source=info(path),
            speaker=who,
            original_reading=words,
            seconds=[a, b],
            trimmed=info(cut),
            duration=len(x) / 24000,
        )
    save(HERE / "takes.json", records)
    return records


def plan(kind, ver):
    short = kind == "short"
    metadata = json.loads((HERE / "takes.json").read_bytes())
    turns = []
    caps = []
    for start, k in PLAN[kind]:
        rec = metadata[k]
        end = start + rec["duration"]
        who = rec["speaker"]
        assert not turns or start >= turns[-1]["end"], (k, start)
        cut = FOLDER / (k + ".wav")
        assert info(cut) == rec["trimmed"]
        turns.append(dict(id=k, start=start, end=end, voice_path=str(cut), speaker=who))
        cues = CUES[k][2]
        for i, (at, text) in enumerate(cues):
            s = text.replace("/", "\n" if short or k not in ("short", "hook", "brief") else "")
            pages = caption_pages(
                s,
                875 if short else 1740,
                62 if short else 57,
                protected=(
                    *PROTECTED,
                    "Skydive",
                    "Windows版ChatGPT",
                    "三日月",
                    "約5秒",
                    "90秒",
                    "ペイント",
                    "塗りつぶし",
                    "デスクトップ",
                ),
            )
            assert len(pages) == 1, (k, pages)
            f = round((start + at) * 30)
            g = round((start + cues[i + 1][0]) * 30) if i + 1 < len(cues) else round((end + 0.03) * 30)
            assert g > f and (not caps or f >= caps[-1]["b"]), k
            caps.append(dict(a=f, b=g, key=k, speaker=who, text=pages[0]))
    return dict(
        kind=kind,
        version=ver,
        seconds=DURATION[kind],
        frames=round(30 * DURATION[kind]),
        size=[1080, 1920] if short else [1920, 1080],
        chapters=[dict(turns=turns)],
        subs=caps,
    )


def public(tl):
    from copy import deepcopy

    out = deepcopy(tl)
    for t in out["chapters"][0]["turns"]:
        del t["voice_path"]
    return out


def subtitles(tl):
    return "\n".join(
        f"{i}\n{timestamp(c['a'])} --> {timestamp(c['b'])}\n{c['text']}\n"
        for i, c in enumerate(tl["subs"], 1)
    )


if __name__ == "__main__":
    clip()
    prepare()
    for k in PLAN:
        tl = plan(k, "v01")
        print(k, len(tl["subs"]), [s["text"] for s in tl["subs"] if "\n" in s["text"]])
