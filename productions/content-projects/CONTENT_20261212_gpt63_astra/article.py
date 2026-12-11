"""Standalone article review, blog draft and associated diagram sources."""

from handoff import handoff, D, O, slug, asset_id, json, caption, topic
import re, html, markdown, shutil, hashlib, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

pack = O / "article/v01"
images = pack / "assets"
ink = "#1f2937"
mute = "#5b6b7b"
rust = "#b3543a"
border = "#d8dee4"


def svg(name, title, subtitle, content, alt):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" role="img" aria-label="{alt}">
<rect x="1" y="1" width="1198" height="628" rx="16" fill="#f4f6f8" stroke="{border}" stroke-width="2"/>
<g font-family="'Hiragino Sans','Noto Sans JP','Yu Gothic',sans-serif" font-size="28" fill="{ink}">
<text x="72" y="84" font-size="36" font-weight="700">{title}</text>
<text x="72" y="136" fill="{mute}" font-size="26">{subtitle}</text>
{content}
</g>
</svg>"""


def label(x, y, t, size=28, c=ink, anchor="middle", bold=False):
    return f'<text x="{x}" y="{y}" font-weight="{700 if bold else 500}" text-anchor="{anchor}" fill="{c}" font-size="{size}">{t}</text>\n'


def line(x, y, x2, y2, color=mute, width=4):
    return f'<path d="M{x} {y} L{x2} {y2}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>\n'


def circle(x, y, r, color):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" stroke="#f4f6f8" stroke-width="7"/>\n'


def diagrams():
    a = line(140, 330, 1060, 330)
    for x, t, s, c in [
        (140, "最初の打球", "1.337 秒", ink),
        (587, "バウンド", "2.017 秒", rust),
        (1060, "返球", "2.737 秒", ink),
    ]:
        a += (
            label(x, 241, t, 28, c, bold=True)
            + line(x, 269, x, 306, c, 3)
            + circle(x, 330, 19, c)
            + label(x, 408, s, 32, c, bold=True)
        )
    for x, t in [(364, "0.680 秒"), (824, "0.720 秒")]:
        a += label(x, 304, t, 26, mute)
    a += line(140, 470, 1060, 470, border, 3) + label(
        600, 550, "打球から返球まで　1.400 秒", 34, rust, bold=True
    )
    b = line(150, 322, 1050, 322, border, 10) + line(450, 322, 750, 322, rust, 10)
    for i in range(7):
        x = 150 + i * 150
        b += line(x, 306, x, 338, mute, 3) + label(x, 390, f"{i} 秒", 26, mute)
    for i, t, s, c in [
        (2, "通知音", "書き出し中　50％", rust),
        (4, "完了表示", "書き出し完了　100％", ink),
    ]:
        x = 150 + i * 150
        b += label(x, 222, t, 32, c, bold=True) + line(x, 246, x, 301, c, 4) + circle(x, 322, 18, c)
        xx = 318 if i == 2 else 884
        b += (
            line(x, 417, x, 455, c, 3)
            + line(x, 455, xx, 455, c, 3)
            + label(xx, 521, s, 30, c, bold=True)
        )
    for name, text in [
        (
            "rally",
            svg(
                "rally",
                "ラリーの三つの音",
                "公式デモの先頭を 0 秒とした時刻",
                a,
                "打球が1.337秒、バウンドが2.017秒、返球が2.737秒。間隔は0.680秒と0.720秒。",
            ),
        ),
        (
            "chime",
            svg(
                "chime",
                "音が鳴ってから、完了するまで",
                "練習用の録画では、通知音が完了表示より 2 秒早い",
                b,
                "2秒の通知音の時点では書き出し中で50％。4秒で完了表示の100％に変わる。",
            ),
        ),
    ]:
        ET.fromstring(text)
        (images / (name + ".svg")).write_text(text + "\n")


def build():
    images.mkdir(exist_ok=True, parents=True)
    src = D / "article-draft-v01.md"
    shot = f"{asset_id}.webp"
    shutil.copy2(handoff / "assets" / shot, images / shot)
    shutil.copy2(O / "release/v01/check-the-chime.mp4", pack / "check-the-chime.mp4")
    diagrams()
    raw = src.read_text()
    md = re.sub(r"図版候補　`(assets/[^\x60]+)`　([^\n]+)", r"![\2](\1)", raw)
    md = md.replace(
        "練習用の録画（`check-the-chime.mp4`）を開く", "[練習用の録画を開く](check-the-chime.mp4)"
    )
    (pack / "article.md").write_text(md)
    title = md.splitlines()[0][2:]
    body = markdown.markdown(md, extensions=["tables"])
    body = body.replace(
        "<h2>6秒の練習問題で、観察と推測を分ける</h2>",
        '<h2>6秒の練習問題で、観察と推測を分ける</h2><video aria-label="書き出しの練習問題" controls playsinline preload="metadata" src="check-the-chime.mp4"></video>',
    )
    body = re.sub(r"<table>", '<div class="table"><table>', body).replace("</table>", "</table></div>")
    style = """body{max-width:720px;margin:0 auto;padding:36px clamp(16px,4vw,42px) 60px;color:#1f2937;background:white;font:17px/1.95 'Hiragino Sans','Noto Sans JP','Yu Gothic',sans-serif;overflow-wrap:anywhere}header{display:flex;justify-content:space-between;color:#5b6b7b;font-size:14px;border-bottom:2px solid #d8dee4;padding-bottom:14px}header strong,a{color:#98472f;text-underline-offset:4px}h1,h2{text-wrap:balance}h1{font-size:clamp(28px,4vw,37px);line-height:1.5;margin:34px 0 24px}h2{font-size:clamp(23px,3vw,28px);line-height:1.55;margin:2em 0 20px;border-left:5px solid #b3543a;padding-left:14px}p{margin:1.3em 0}img,video{display:block;width:100%;height:auto;border-radius:8px}video{aspect-ratio:16/9}em{display:block;font-size:14px;font-style:normal;color:#5b6b7b}code{font-size:.9em;background:#f4f6f8;padding:3px}blockquote{background:#f4f6f8;padding:4px 22px;border-left:4px solid #5b6b7b;margin:20px 0}table{border-collapse:collapse;width:100%;font-size:clamp(13px,2.2vw,16px);line-height:1.6}td,th{padding:11px 6px;border-bottom:1px solid #d8dee4}th{background:#f4f6f8}ul{padding-left:22px}hr{border:0;border-bottom:1px solid #d8dee4;margin:44px 0 24px}.table{overflow-x:auto}"""
    (pack / "index.html").write_text(
        f'<!DOCTYPE html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><style>{style}</style><header><strong>記事草稿　／　v01</strong><span>2026.12.12</span></header><main>{body}</main></html>'
    )
    blog = pack / "blog"
    base = blog / "public/images/articles" / slug
    base.mkdir(parents=True, exist_ok=True)
    dest = blog / "content/articles"
    dest.mkdir(parents=True, exist_ok=True)
    front = f"""---
title: "{title}"
slug: "{slug}"
description: "GPT-6.3 Astraのテニスの事例から、録画で聞こえた音の時刻と表示内容を確かめる方法を解説。質問例、持続モード、利用枠とAPI料金の条件も紹介します。"
contentType: development
publishedAt: "2026-12-12"
updatedAt: "2026-12-12"
topics: ["ai-development"]
tags: ["GPT-6.3 Astra", "ChatGPT", "Codex"]
draft: true
---
"""

    def fig(m):
        name = m[2]
        alt = html.escape(m[1], quote=True)
        w, h = (1600, 598) if name == shot else (1200, 630)
        return f'<Figure src="/images/articles/{slug}/{name}" width="{w}" height="{h}" alt="{alt}" caption="{caption if name==shot else alt}" />'

    blogbody = re.sub(r"!\[([^\]]+)\]\(assets/([^)]+)\)", fig, md.split("\n", 1)[1])
    blogbody = blogbody.replace("*" + caption + "*\n", "").replace(
        "[練習用の録画を開く](check-the-chime.mp4)。", ""
    )
    blogbody = blogbody.replace("まずは巻き戻さずに一度、音を出して見てほしい。", "")
    (dest / (slug + ".mdx")).write_text(front + blogbody)
    for img in images.iterdir():
        shutil.copy2(img, base / img.name)
    manifest = json.loads((handoff / "asset-manifest.json").read_text())
    for name in ["rally", "chime"]:
        file = images / (name + ".svg")
        manifest["assets"].append(
            dict(
                asset_id=name,
                kind="diagram",
                width=1200,
                height=630,
                alt=ET.parse(file).getroot().get("aria-label"),
                bytes=file.stat().st_size,
                sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
                handoff_path="assets/" + file.name,
                source="公式デモの音声マーカーを作図" if name == "rally" else "自作の6秒の練習例を作図",
                user_approved_for_blog=False,
            )
        )
    manifest["assets_verified"] = len(manifest["assets"])
    (pack / "asset-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    shutil.copy2(D / "SOURCES_JA.md", pack / "SOURCES_JA.md")
    (pack / "README.txt").write_text(
        "解凍後、index.htmlから動画と図を確認できます。記事本文はarticle.md。blog配下はbenriworks/blog用の未公開MDX候補です。\n発表の画像は出典付き引用候補、図2点は自作。YouTube・記事の公開やブログ側のCI検証は未実施です。記事に練習用の公開リンクは付けていません。公開前に実際の提供条件と料金、出典・画像の扱い、表紙、導線を再確認してください。\n"
    )


if __name__ == "__main__":
    build()
