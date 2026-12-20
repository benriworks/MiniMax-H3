"""Build the Skydive dialogue article proof offline from the six verified review crops."""
import argparse
import hashlib
import html
import io
import json
import os
import re
import tempfile
import zipfile
from pathlib import Path

from markdown_it import MarkdownIt
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("SKY_MEDIA_ROOT", HERE.parents[3])).resolve()
MEDIA = ROOT / "outputs/content-projects" / HERE.parent.name
PAINT = HERE.parent / "paint"
IMAGES = MEDIA / "blog/paint-v01"
ARCHIVE = MEDIA / "blog/duo-v02/skydive-article-v02.zip"
SOURCE = HERE / "article-v02.md"
RECORD = HERE / "article-v02.json"
KEYS = ("result", "change", "day", "night", "circle", "moon")
PAIR = {
    "sky": (("day", "変更前"), ("night", "変更後")),
    "moon": (("circle", "白い円"), ("moon", "三日月")),
}
LINKS = [
    "https://openai.com/index/meet-skydive/",
    "https://learn.chatgpt.com/ja-JP/docs/features/skydive?skydive-platform=windows",
]

STYLE = """
*{box-sizing:border-box}
:root{color-scheme:light;--ink:#132644;--teal:#00665f;--sand:#f6f7fa}
body{margin:0;color:var(--ink);background:#fff;font:17px/1.95 system-ui,"Yu Gothic UI",sans-serif}
main{max-width:780px;margin:auto;padding:34px 26px 60px;overflow-wrap:anywhere}
header{display:flex;justify-content:space-between;align-items:center;gap:.8em;flex-wrap:wrap;
  padding-bottom:14px;border-bottom:2px solid #dbede9;color:var(--teal);font-size:14px;font-weight:700}
h1,h2{line-height:1.5;text-wrap:balance;letter-spacing:.01em}
h1{font-size:clamp(1.6rem,4.4vw,2.3rem);margin:.9em 0 .7em}
h1 span,h2 span{display:inline-block}
h2{font-size:1.4em;margin:2.2em 0 .85em;border-top:1px solid #c7ddd9;padding-top:.7em}
a{color:var(--teal);text-underline-offset:.2em}
ol{padding-left:1.55em}li{padding-left:.3em;margin:.85em 0}li::marker{color:var(--teal);font-weight:700}
blockquote{border-left:4px solid var(--teal);background:#eff9f6;padding:.15em 1.1em;margin:1.2em 0}
figure{display:block;margin:1.3em auto 1.8em}
img{display:block;max-width:100%;height:auto;margin:auto;border-radius:6px}
figcaption{font-size:14px;letter-spacing:.02em;color:#425872;margin-top:.3em}
.compare{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin:1.4em auto;padding:12px;background:var(--sand);border-radius:12px}
.compare h3{grid-column:1/-1;margin:0;font-size:1rem;font-weight:650}
.compare input{position:absolute;opacity:0;width:1px;height:1px}
label{display:flex;align-items:center;justify-content:center;line-height:1.45;text-align:center;
  border-radius:6px;border:1px solid #a6b9be;color:#23486a;background:#fff;cursor:pointer;font-weight:650;min-height:46px}
input:focus-visible+label{outline:3px solid #c76d00;outline-offset:2px}
input:checked+label{background:var(--teal);color:white;border-color:var(--teal)}
.compare figure{grid-column:1/-1;margin:0;display:none}
.first:checked~.before,.second:checked~.after{display:block}
main>p:last-child{margin:2.4em 0 0;padding-top:1em;border-top:1px solid #c7ddd9;color:#415269;font-size:14px}
@media(max-width:500px){main{padding:20px 16px 48px}body{font-size:16px}h2{font-size:1.24em}.compare{padding:8px}header{font-size:13px}}
@media print{.compare label,.compare input,.compare h3{display:none}.compare figure{display:block}figure{break-inside:avoid}}
"""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(record):
    return (json.dumps(record, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def load_crops(md):
    rows = json.loads((PAINT / "posting-v02.json").read_bytes())["article"]["assets"]
    lookup = {r["path"]: r for r in rows}
    crops, images = {}, {}
    for key in KEYS:
        name = f"app-skydive-{key}.webp"
        raw = (IMAGES / name).read_bytes()
        rec = lookup[name].copy()
        assert len(raw) == rec["bytes"] <= 200_000 and digest(raw) == rec["sha256"]
        with Image.open(io.BytesIO(raw)) as im:
            assert list(im.size) == rec["size"] and im.width <= 1600 and im.format == "WEBP"
            im.verify()
        alt, = re.findall(r"!\[([^\]]+)\]\(" + re.escape(name) + r"\)", md)
        assert len(alt) >= 15
        rec.update(alt=alt, channels={"video": "shared_source", "blog": "draft"})
        crops[key] = rec
        images[name] = raw
    for (left, _), (right, _) in PAIR.values():
        assert crops[left]["source_rectangle"] == crops[right]["source_rectangle"]
        assert crops[left]["size"] == crops[right]["size"]
    return crops, images


def page_html(md, crops):
    body = MarkdownIt("commonmark", {"html": False}).render(md)
    title = md.splitlines()[0].removeprefix("# ")
    assert re.findall(r'<a href="([^"]+)"', body) == LINKS
    assert re.findall(r"^> .+$", md, re.M) == re.findall(
        r"^> .+$", (PAINT / "article-v01.md").read_text(encoding="utf-8"), re.M
    )
    assert not re.search(r"[—―・]|次は|緊張台帳|要するに|あなた|TODO", md)
    for heading in ["Windows版Skydiveで", "ペイントの絵を", "途中から夜景に",
                    "ペイントに描いてほしかった", "昼の風景"]:
        body = re.sub(r"(<h[12]>[^\n]*?)" + heading, r"\1<span>" + heading + "</span>", body)

    def figure(key, klass=""):
        rec = crops[key]
        w, h = rec["size"]
        alt = html.escape(rec["alt"])
        return (
            f'<figure class="{klass}"><img src="{rec["path"]}" alt="{alt}" width="{w}" height="{h}">'
            f'<figcaption>実演録画の{rec["clip_seconds"]}秒地点</figcaption></figure>'
        )

    def markdown_picture(key):
        path = re.escape(crops[key]["path"])
        return rf'<p><img src="{path}" alt="[^"]+" /></p>'

    for key in ("result", "change"):
        body, count = re.subn(markdown_picture(key), figure(key), body)
        assert count == 1
    for tag, ((a, left), (b, right)) in PAIR.items():
        controls = (
            f'<section class="compare" aria-labelledby="{tag}-heading">'
            f'<h3 id="{tag}-heading">ボタンで同じ場所を見比べる</h3>'
            f'<input id="{tag}-a" class="first" name="{tag}" type="radio" checked>'
            f'<label for="{tag}-a">{left}</label>'
            f'<input id="{tag}-b" class="second" name="{tag}" type="radio">'
            f'<label for="{tag}-b">{right}</label>'
            f'{figure(a,"before")}{figure(b,"after")}</section>'
        )
        body, count = re.subn(markdown_picture(a) + r"\s*" + markdown_picture(b), controls, body)
        assert count == 1
    return f"""<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><style>{STYLE}</style></head><body>
<main><header><span>ChatGPT　/　Windows</span><span>記事草稿　2026.12.20</span></header>
{body}</main></body></html>""".encode("utf-8")


def package():
    markdown = SOURCE.read_text(encoding="utf-8")
    crops, images = load_crops(markdown)
    assets = dict(source="2026-12-19 Windows ペイント実演の95秒抜粋", images=list(crops.values()))
    members = {
        "index.html": page_html(markdown, crops),
        SOURCE.name: markdown.encode("utf-8"),
        "assets.json": encode(assets),
        **images,
    }
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as archive:
        for name, data in members.items():
            item = zipfile.ZipInfo(name, date_time=(2026, 12, 20, 0, 0, 0))
            item.create_system = 0
            archive.writestr(item, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return buf.getvalue(), members, assets


def inspect(blob, members, preview=None):
    reports = []
    with tempfile.TemporaryDirectory() as folder, zipfile.ZipFile(io.BytesIO(blob)) as archive:
        assert archive.testzip() is None and archive.namelist() == list(members)
        for name, data in members.items():
            assert archive.read(name) == data
            archive.extract(name, folder)
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel="chrome", headless=True)
            try:
                for width in (360, 390, 768, 1440):
                    page = browser.new_page(viewport={"width": width, "height": 844})
                    page.route("https://**/*", lambda r: r.abort())
                    page.goto((Path(folder) / "index.html").as_uri())
                    assert page.locator("blockquote").count() == 2
                    assert page.locator("img").count() == 6
                    assert page.locator("img").evaluate_all(
                        "(xs) => xs.every(x=>x.complete && x.naturalWidth>0 && x.alt.length>=15)"
                    )
                    if preview:
                        preview(page, width, "start")
                    for tag in PAIR:
                        before = page.locator(f"section:has(#{tag}-a) .before img")
                        after = page.locator(f"section:has(#{tag}-a) .after img")
                        assert before.is_visible() and not after.is_visible()
                        first = before.bounding_box()
                        first_y = first["y"] + page.evaluate("scrollY")
                        page.locator(f'label[for="{tag}-b"]').click()
                        assert after.is_visible() and not before.is_visible()
                        second = after.bounding_box()
                        assert all(first[k] == second[k] for k in ("width", "height", "x"))
                        assert abs(first_y - second["y"] - page.evaluate("scrollY")) < 1
                        assert page.evaluate("document.documentElement.scrollWidth") == width
                        if preview:
                            preview(page, width, tag)
                        page.locator(f'label[for="{tag}-a"]').click()
                        assert before.is_visible() and not after.is_visible()
                    assert page.evaluate("document.documentElement.scrollWidth") == width
                    reports.append(dict(width=width, images=6, switches=4, overflow=False))
                    page.close()
            finally:
                browser.close()
    return reports


def main():
    args = argparse.ArgumentParser(description=__doc__)
    mode = args.add_mutually_exclusive_group()
    mode.add_argument("--build", action="store_true", help="Create the bundle and record if absent.")
    mode.add_argument("--check", action="store_true", help="Read back and verify the existing bundle.")
    build = args.parse_args().build
    blob, members, assets = package()
    if not build:
        assert ARCHIVE.read_bytes() == blob
    checks = inspect(blob, members)
    result = dict(
        article="duo-v02", published=False, approved=False, target="benriworks/blog",
        scope="Markdown, HTML proof and six reused crops. No MDX publication.",
        checked_on="2026-12-20", sources=LINKS,
        archive=dict(path=ARCHIVE.relative_to(MEDIA).as_posix(), bytes=len(blob), sha256=digest(blob)),
        markdown=dict(path=SOURCE.name, sha256=digest(members[SOURCE.name])),
        assets=assets, previews=checks, crc_ok=True,
    )
    if build:
        assert not ARCHIVE.exists() and not RECORD.exists()
        ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
        with ARCHIVE.open("xb") as f:
            f.write(blob)
        with RECORD.open("xb") as f:
            f.write(encode(result))
    assert json.loads(RECORD.read_bytes()) == result and ARCHIVE.read_bytes() == blob
    print(result["archive"], checks)


if __name__ == "__main__":
    main()
