"""Build the review-only YouTube materials and a local article proof from vetted images."""

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json, re, shutil, sys, tempfile
from markdown_it import MarkdownIt
from PIL import Image
from playwright.sync_api import sync_playwright
from art import hero, pic, still
from edit import CHAPTERS
from material import HERE, OUT, info, save, CANVAS, FOLLOW, clip
from voice import sha

POST = OUT / "youtube" / "paint-v02"
BLOG = OUT / "blog" / "paint-v01"
TMP = OUT / "_private" / "paint-review"
PROOF = TMP / "post-checks"
MOON = (2442, 462, 3082, 942)
ASSETS = [
    ("result", 93, CANVAS),
    ("day", 52, CANVAS),
    ("change", 54.5, FOLLOW),
    ("night", 61, CANVAS),
    ("circle", 80.6, MOON),
    ("moon", 82.3, MOON),
]
YOUTUBE = ["skydive-title-v02.txt", "skydive-description-v02.txt", "skydive-thumbnail-v02.jpg"]
BUNDLE = "skydive-article-v01.zip"
CREDIT = "日々是好日 / 甘茶の音楽工房"
SHEET = HERE / "posting-v02.json"


def posting(dest):
    dest.mkdir(parents=True, exist_ok=True)
    for src, name in zip(["title.txt", "description.txt"], YOUTUBE):
        shutil.copyfile(HERE / src, dest / name)
    hero("cover").save(dest / YOUTUBE[2], "JPEG", quality=96, subsampling=0, optimize=True)


def proof(dest):
    dest.mkdir(parents=True, exist_ok=True)
    md = HERE / "article-v01.md"
    shutil.copyfile(md, dest / md.name)
    a = md.read_text(encoding="utf8").strip()
    body = MarkdownIt("commonmark", {"html": False}).render(a)
    body = body.replace("「夜にして」と頼んでみた</h1>", "<span>「夜にして」と頼んでみた</span></h1>")
    body = body.replace(
        "Windows版Skydiveでペイントの描画中に",
        "<span>Windows版Skydiveで</span><span>ペイントの描画中に</span>",
    )
    css = """*{box-sizing:border-box}body{margin:0;color:#162638;background:#fff;font:17px/1.95 system-ui,'Yu Gothic UI',sans-serif;overflow-wrap:anywhere}
    main{max-width:776px;margin:0 auto;padding:34px 24px 85px}h1{font-size:clamp(1.6rem,4.2vw,2.25rem);line-height:1.52;letter-spacing:.015em}
    h1,h2{text-wrap:balance}h1 span{display:inline-block}h2{margin-top:2.25em;line-height:1.62;font-size:1.4em}img{display:block;max-width:100%;height:auto;margin:1.6em auto;border:1px solid #dde4ec;border-radius:5px}
    blockquote{border-left:4px solid #087460;background:#f1faf8;padding:.2em 1em;margin:1.4em 0}a,header{color:#006654;font-weight:650}
    header{font-size:.9em;padding-bottom:1em;border-bottom:1px solid #d6e6e1}li{margin-bottom:.85em}
    @media(max-width:500px){main{padding:20px 17px 50px}body{font-size:16px}ol{padding-left:1.55em}}"""
    html = f"""<!DOCTYPE html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>ペイントの描画中に「夜にして」｜Skydive 実演記録</title><style>{css}</style>
    <main><header>Windows版 Skydive　｜　記事草稿　2026.12.20</header>{body}</main></html>"""
    (dest / "index.html").write_text(html, encoding="utf8")
    assets = []
    for key, t, crop in ASSETS:
        path = dest / f"app-skydive-{key}.webp"
        if crop == FOLLOW:
            im = pic("input", round(t * 30)).copy()
        else:
            im = still(t).copy()
            if crop != CANVAS:
                x, y = CANVAS[:2]
                im = im.crop((crop[0] - x, crop[1] - y, crop[2] - x, crop[3] - y))
        im.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
        im.save(path, "WEBP", quality=82, method=6)
        alt = re.search(r"!\[([^\]]+)\]\(" + re.escape(path.name) + r"\)", a).group(1)
        assets.append(
            dict(**info(path, dest), alt=alt, size=im.size, clip_seconds=t, source_rectangle=crop)
        )
    save(dest / "assets.json", dict(source="Windows ペイント実演 2026-12-19", images=assets))
    with ZipFile(dest / BUNDLE, "x", ZIP_DEFLATED) as z:
        for name in ["index.html", md.name, "assets.json"] + [p["path"] for p in assets]:
            z.write(dest / name, name)


def check():
    PROOF.mkdir(exist_ok=True, parents=True)
    title, desc = [(POST / n).read_text(encoding="utf8").strip() for n in YOUTUBE[:2]]
    assert 8 < len(title) <= 100 and len(desc) < 5000
    assert all(f"{t//60:02d}:{t%60:02d} {name}" in desc for t, name in CHAPTERS)
    assert all(
        (b - a) >= 10 for a, b in zip([x[0] for x in CHAPTERS], [x[0] for x in CHAPTERS[1:]] + [114])
    )
    assert "文字" in title and "文字" in desc and "甘茶の音楽工房" in desc
    assert all(
        (POST / a).read_bytes() == (HERE / b).read_bytes()
        for a, b in zip(YOUTUBE, ["title.txt", "description.txt"])
    )
    thumbs = []
    with Image.open(POST / YOUTUBE[2]) as im:
        assert (
            im.size == (1920, 1080)
            and im.format == "JPEG"
            and (POST / YOUTUBE[2]).stat().st_size < 2_000_000
        )
        for w in [320, 160]:
            p = PROOF / f"cover-{w}.png"
            im.resize((w, w * 9 // 16), Image.Resampling.LANCZOS).save(p)
            thumbs.append(info(p))
    assets = json.loads((BLOG / "assets.json").read_bytes())["images"]
    assert (
        len(assets) == 6
        and (HERE / "article-v01.md").read_bytes() == (BLOG / "article-v01.md").read_bytes()
    )
    for item in assets:
        p = BLOG / item["path"]
        assert p.stat().st_size <= 200_000 and item["sha256"] == sha(p)
        with Image.open(p) as im:
            assert (
                im.format == "WEBP"
                and im.width <= 1600
                and im.width <= item["source_rectangle"][2] - item["source_rectangle"][0]
            )
            im.verify()
    widths = []
    with ZipFile(BLOG / BUNDLE) as z, tempfile.TemporaryDirectory(dir=PROOF) as tmp:
        names = ["index.html", "article-v01.md", "assets.json"] + [
            f"app-skydive-{k}.webp" for k, _, _ in ASSETS
        ]
        assert z.testzip() is None and z.namelist() == names
        for member in names:
            assert z.read(member) == (BLOG / member).read_bytes()
            z.extract(member, tmp)
        with sync_playwright() as pw:
            chrome = pw.chromium.launch(channel="chrome", headless=True)
            try:
                for width in [390, 1440]:
                    page = chrome.new_page(viewport={"width": width, "height": 844})
                    page.route("https://**/*", lambda r: r.abort())
                    page.goto((Path(tmp) / "index.html").as_uri())
                    status = page.evaluate(
                        """() => ({
                        width:innerWidth, scroll:document.documentElement.scrollWidth,
                        images:[...document.images].map(a=>[a.naturalWidth,a.width,a.alt.length]),
                        headings:document.querySelectorAll("h1,h2").length})"""
                    )
                    assert status["width"] == status["scroll"] and len(status["images"]) == 6
                    assert all(x >= y > 0 and alt > 8 for x, y, alt in status["images"])
                    widths.append(status)
                    page.screenshot(path=str(PROOF / f"article-{width}.png"))
                    page.close()
            finally:
                chrome.close()
    qc = json.loads((HERE / "qc-v02.json").read_bytes())
    for k in ["video", "srt", "timeline"]:
        assert info(OUT / qc[k]["path"]) == qc[k]
    files = [qc["video"], qc["srt"], *[info(POST / n) for n in YOUTUBE], info(BLOG / BUNDLE)]
    status = dict(
        title=title,
        files=files,
        thumbnail_previews=thumbs,
        credit=CREDIT,
        content_id_registration=False,
        article=dict(version="v01", archive_crc_ok=True, previews=widths, assets=assets),
        published=False,
        user_approved=False,
    )
    if SHEET.exists():
        assert status == json.loads(SHEET.read_bytes()), "Unexpected change to outputs"
    else:
        save(SHEET, status)
    print([(Path(k["path"]).name, k["bytes"]) for k in files], widths)


if __name__ == "__main__":
    clip()
    if sys.argv[1:] == ["--build"]:
        assert not POST.exists() and not BLOG.exists()
        posting(POST)
        proof(BLOG)
    elif sys.argv[1:] != ["--check"]:
        sys.exit("Use --build once or --check")
    check()
