"""YouTube copy, cover art, audit and a private delivery allowlist."""

from cut import *
from make import name, destination
from studio import *
import sys, shutil

PROMPT = "やっぱり夜の景色にしたい。空を紺色にして、太陽を白い三日月に変えて。家と丘はそのままにして。"
TITLE = {
    "short": "【ChatGPT】ペイントで描いてる途中に「夜にして」って頼んだら？｜Windows版Skydive #Shorts",
    "full": "【ChatGPT】昼の絵を頼んだのに、なぜ三日月？ Windows版Skydiveでペイントの指示を途中変更",
}
STORY = {
    "short": """ペイントで昼の風景を描いている途中で、夜に変えてほしいと文字で頼んでみました。緑の丘を残して空だけが変わる瞬間と、白い丸が三日月になるところに注目！

Windows版ChatGPTのSkydiveを使った1回の実演です。途中の指示から空の変化までは等速。前後に早送りやスロー再生を使っています。""",
    "full": """最初に頼んだのは、青い空と黄色い太陽がある昼の風景。ところが完成した絵には白い三日月が浮かんでいます。

Windows版ChatGPTのSkydiveがペイントの図形や塗りつぶしを使う様子を、二人で追ってみました。丘ができたところで、文字で夜景に変更。すでに描いた丘と、これから描く家はどうなるでしょうか。

00:00 昼の絵に、なぜ三日月？
00:10 ペイントの道具を使っている？
00:21 最初の注文と、空と丘の描き方
00:37 作業中に文字で追加の指示
00:49 空だけが紺色に。ここから家を描く
01:07 白い円を三日月にする方法
01:23 変える部分と残す部分の伝え方

準備と丘の作画は4倍速と2倍速。00:41から絵が仕上がるまでは左の作画を等速で流し、入力文を再掲しています。三日月の右側の拡大映像だけは途中から0.5倍速で見直します。""",
}


def description(k):
    hashtags = "#ChatGPT #Skydive #ペイント" + (" #Shorts" if k == "short" else " #Windows")
    return (
        STORY[k]
        + f"""

実際に送った追加の指示
「{PROMPT}」

最初も途中の変更も文字で入力しました。二人の会話は後から加えた解説です。空が変わるまでの約5秒と、最初の指示から完成までの約90秒は今回の録画での目安です。試す前に通知を切り、画面に見せたくない資料を閉じてください。

参考
OpenAI「Meet Skydive」
https://openai.com/index/meet-skydive/
ChatGPT Learn「Skydive」Windows向け
https://learn.chatgpt.com/ja-JP/docs/features/skydive?skydive-platform=windows

音楽　甘茶の音楽工房「日々是好日」
https://amachamusic.chagasi.com/music_nichinichikorekoujitsu.html

{hashtags}"""
    )


def cover(kind):
    v = kind == "short"
    im = background(v).copy()
    if v:
        pill(im, 97, 101, 879, 113, ICE, "Windows版 ChatGPT", INK, 70)
        center(im, "Skydive", 535, 359, 207, WHITE, 926, 1000)
        center(im, "描いてる途中で", 536, 561, 103, WHITE, 887, 1018)
        center(im, "夜にして！", 531, 759, 177, SUN, 925, 1038)
        paste(im, still(93), 34, 911, 1012, 589, 42)
        for x, key, w, y, n in [
            (34, "male-question", 718, 189, 50),
            (552, "female-guide", 568, 286, 42),
        ]:
            portrait(im, key, 0, 1, 0, None, (x, 1372, 494, 479), top=y, width=w, freeze=n)
            box(im, (x, 1372, x + 493, 1850), None, 28, WHITE, 7)
    else:
        center(im, "Skydive", 491, 150, 198, WHITE, 922, 971)
        pill(im, 1025, 78, 816, 132, ICE, "Windows版 ChatGPT", INK, 68)
        paste(im, still(93), 425, 303, 1070, 624, 27)
        for x, key, w, y, n in [
            (14, "male-question", 563, 190, 53),
            (1476, "female-guide", 555, 259, 42),
        ]:
            portrait(im, key, 0, 1, 0, None, (x, 303, 430, 586), top=y, width=w, freeze=n)
        box(im, (0, 838, 1919, 1079), INK, 0)
        left(im, "描画中に", 119, 955, 162, WHITE, 889, 670)
        left(im, "「夜にして」", 764, 954, 184, SUN, 930, 1144)
    return im


def pack(kind, build=False):
    folder = OUT / "youtube" / "winter-v02" / kind
    stem = name(kind, "v02")
    title = folder / (stem + "-title.txt")
    body = folder / (stem + "-description.txt")
    jpg = folder / (stem + "-thumb.jpg")
    m = destination(kind, "v02") / (stem + ".mp4")
    media = [m, m.with_suffix(".srt"), title, body, jpg]
    if build:
        folder.mkdir(parents=True, exist_ok=False)
        for p, txt in [(title, TITLE[kind]), (body, description(kind))]:
            p.write_bytes((txt + "\n").encode("utf8"))
            shutil.copyfile(p, HERE / p.name)
        cover(kind).save(jpg, "JPEG", quality=95, subsampling=0, optimize=True)
    for p, txt in [(title, TITLE[kind]), (body, description(kind))]:
        assert p.read_text(encoding="utf8").strip() == txt
        assert p.read_bytes() == (HERE / p.name).read_bytes()
    assert len(TITLE[kind]) <= 100 and len(description(kind)) < 5000
    assert PROMPT in (HERE / "article-v02.md").read_text(encoding="utf8")
    thumbs = []
    with Image.open(jpg) as im:
        assert im.size == ((1080, 1920) if kind == "short" else (1920, 1080))
        assert jpg.stat().st_size < 2000000
        for j, (w, h) in enumerate([(320, 180), (160, 90)]):
            thumb = folder / f"preview-{j}.png"
            size = (h, w) if kind == "short" else (w, h)
            if build:
                im.resize(size, Image.Resampling.LANCZOS).save(thumb)
            with Image.open(thumb) as t:
                assert t.size == size
            thumbs.append(info(thumb))
    files = [info(p) for p in media]
    proof = json.loads((HERE / f"qc-{kind}-v02.json").read_bytes())
    assert [proof["video"], proof["subtitle"]] == files[:2]
    data = dict(
        kind=kind,
        title=TITLE[kind],
        files=files,
        preview=thumbs,
        content_id_registration=False,
        published=False,
        approved=False,
    )
    record = HERE / f"youtube-{kind}-v02.json"
    if build:
        save(record, data)
    assert json.loads(record.read_bytes()) == data
    print(kind, [(p.name, p.stat().st_size) for p in media])


if __name__ == "__main__":
    assert sys.argv[1] in ("--build", "--check")
    for k in PLAN:
        pack(k, sys.argv[1] == "--build")
