"""Offline review folder. Package only finished media and accompanying editorial assets."""

import shutil, zipfile, html, json, hashlib
from pathlib import Path
from register import D, O
from verify import digest, release
from article import pack

out = O / "delivery/v01"


def cp(src, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        if digest(src) != digest(dest):
            raise FileExistsError(f"New version needed: {dest.name}")
    else:
        shutil.copyfile(src, dest)


def bundle(dest, items, base):
    with zipfile.ZipFile(dest, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p in sorted(items):
            assert p.suffix in {
                ".html",
                ".md",
                ".mdx",
                ".webp",
                ".svg",
                ".txt",
                ".jpg",
                ".mp4",
                ".srt",
                ".json",
            }
            z.write(
                p,
                p.relative_to(base),
                compress_type=(
                    zipfile.ZIP_STORED if p.suffix in {".jpg", ".webp", ".mp4"} else zipfile.ZIP_DEFLATED
                ),
            )
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None
        assert all(
            not i.startswith(("/", "..")) and "_private" not in i and ".asr" not in i
            for i in z.namelist()
        )
        print(dest.name, len(z.namelist()), dest.stat().st_size, digest(dest))


def build():
    out.mkdir(parents=True, exist_ok=True)
    cards = []
    for k, label, dims in [
        ("short", "ショート", "1080 × 1920　／　0:48"),
        ("full", "フル", "1920 × 1080　／　3:47"),
    ]:
        root = release(k)
        name = "gpt63-astra-" + k + "-v01"
        master = root / (name + ".mp4")
        qc = json.loads((root / "checks.json").read_text())
        assert digest(master) == qc["sha256"]
        cp(master, out / master.name)
        cp(root / "captions.srt", out / "youtube" / (name + ".srt"))
        for ext in ["title.txt", "description.txt", "cover.jpg"]:
            file = k + "-" + ext
            cp(O / "youtube/v01" / file, out / "youtube" / file)
        title = (out / "youtube" / f"{k}-title.txt").read_text().strip()
        body = (out / "youtube" / f"{k}-description.txt").read_text().strip()
        assert "VOICEVOX Nemo" in body
        cards.append(
            f"""<section class="{k}"><h2>{label}<small>{dims}</small></h2>
  <video poster="youtube/{k}-cover.jpg" controls playsinline preload="none" src="{master.name}"></video>
  <h3>{html.escape(title)}</h3>
  <nav><a href="{master.name}">MP4</a><a href="youtube/{k}-cover.jpg">サムネイル</a><a href="youtube/{name}.srt">SRT字幕</a></nav>
  <details><summary>投稿文を表示</summary><p>{html.escape(body)}</p><a href="youtube/{k}-description.txt">概要欄のテキスト</a></details></section>"""
        )
    for p in pack.rglob("*"):
        if p.is_file():
            cp(p, out / "article" / p.relative_to(pack))
    (out / "index.html").write_text(
        """<!DOCTYPE html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GPT-6.3 Astra ｜ 動画レビュー</title>
 <style>*{box-sizing:border-box}body{background:#071323;color:#f4f7fe;font:16px/1.65 'Hiragino Sans','Noto Sans JP','Yu Gothic',sans-serif;margin:0 auto;padding:32px 5vw 60px;max-width:1400px}header{font-size:14px;color:#83defb;letter-spacing:.04em}h1{line-height:1.25;font-size:clamp(26px,4vw,50px);margin:.4em 0 .6em}span{color:#defd5c}h1 b{display:inline-block;margin-inline-end:.45em}h1 strong{display:inline-block}h2{font-size:23px;display:flex;align-items:baseline;justify-content:space-between;border-top:1px solid #294261;padding-top:16px}small{font-size:13px;font-weight:500;color:#abc2d5}h3{font-size:18px;line-height:1.65}main{display:grid;grid-template-columns:minmax(260px, .8fr) minmax(360px,2fr);gap:38px;margin-top:20px}section{min-width:0}nav{display:flex;flex-wrap:wrap;gap:12px 20px}video{background:#030b15;width:100%;aspect-ratio:16/9;display:block;border-radius:12px}.short video{aspect-ratio:9/16;max-height:68vh}a{color:#83defb;text-decoration-thickness:1px;text-underline-offset:5px}details{margin:18px 0}summary{color:#defd5c;cursor:pointer}p{white-space:pre-wrap;overflow-wrap:anywhere}footer{color:#abc2d5;font-size:14px;border-top:1px solid #294261;padding-top:20px;margin-top:32px}@media(max-width:790px){main{display:block}.full{margin-top:32px}.short video{width: min(100%,310px);margin:auto}}</style>
 <header>動画レビュー　／　v01　　 2026.12.12</header>
 <h1><b>GPT-6.3 <span>Astra</span></b><strong>音と映像を読む</strong></h1>
 <nav><a href="article/check-the-chime.mp4">6秒の練習問題</a><a href="article/index.html">記事草稿と図解</a><a href="article/asset-manifest.json">記事の素材一覧</a></nav>
 <main>"""
        + "".join(cards)
        + """</main>
 <footer>音声　VOICEVOX Nemo　　／　　OpenAIのテニスの例に合わせ、打球音と軌道を再構成。練習用の録画は自作です。<br>2本とも字幕入り。公開前のレビュー候補です。</footer></html>"""
    )
    (out / "README.txt").write_text(
        "GPT-6.3 Astra ｜ v01\nZIPを展開し、index.htmlで2本と記事をまとめて確認できます。MP4はプレーヤーで直接再生できます。\n\nyoutube フォルダーに各動画のタイトル、概要欄、サムネイル、SRT字幕があります。字幕は映像にも表示しています。\narticle フォルダーには6秒の練習用動画、草稿、画像、公式資料の参照先、ブログ用の原稿があります。\n\n音声　VOICEVOX Nemo。投稿時も概要欄のクレジットを残してください。Content ID登録なし。公開前の候補です。\n"
    )
    allfiles = [p for p in out.rglob("*") if p.is_file() and p.name != "SHA256SUMS.txt"]
    (out / "SHA256SUMS.txt").write_text(
        "".join(f"{digest(p)}  {p.relative_to(out)}\n" for p in sorted(allfiles))
    )
    files = allfiles + [out / "SHA256SUMS.txt"]
    bundle(out.parent / "gpt63-astra-v01.zip", files, out)
    bundle(
        out.parent / "gpt63-astra-article-v01.zip",
        [p for p in files if (out / "article") in p.parents],
        out / "article",
    )


if __name__ == "__main__":
    build()
