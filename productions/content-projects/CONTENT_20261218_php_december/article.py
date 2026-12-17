"""Prepare a self-contained review article. Exclude source footage and private captures."""
from base import OUT,HERE,record,write,read,data,digest
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
from markdown_it import MarkdownIt
import zipfile,shutil,hashlib,cv2,re
from importlib.metadata import version

HAND=OUT/"blog-handoff"/"review-v01"
ASSETS=HAND/"assets"
def still(video,sec):
    video.set(cv2.CAP_PROP_POS_FRAMES,round(24*sec))
    ok,a=video.read()
    assert ok
    return Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGR2RGB))
def main():
    ASSETS.mkdir(parents=True,exist_ok=True)
    source=OUT/"v02/php-december-v02.mp4"
    film=cv2.VideoCapture(str(source))
    rect=(58,147,1862,836)
    still(film,48.0).crop(rect).save(ASSETS/"paths.png")
    im=Image.new("RGB",(1804,1392),"#dbe6f6")
    for top,sec in [(0,67),(703,81)]:
        im.paste(still(film,sec).crop(rect),(0,top))
    im.save(ASSETS/"order.png");film.release()
    provenance=dict(paths=dict(seconds=[48],crop=rect),order=dict(seconds=[67,81],crop=rect))
    rows=[]
    for key in ("release","paths","order","remi"):
        image=ASSETS/(key+".png")
        if key in provenance:
            origin=dict(kind="video_diagram",source=record(source),**provenance[key])
        else:
            item=next(s for s in data(HERE/"captures.json") if s["id"]==key)
            src=OUT/item["quote"]["path"]
            assert digest(src)==item["quote"]["sha256"]
            shutil.copyfile(src,image)
            origin=dict(kind="official_capture",url=item["url"],checked=item["checked"],rect=item["rect"])
        rows.append(dict(id=key,**record(image,HAND),size=Image.open(image).size,origin=origin,
                          channels=dict(video="review-v02",blog="draft-v01"),userApproved=False))
    write(HAND/"asset-manifest.json",rows)
    for f in ("article-draft-v01.md","advisories.json","sources.json","captures.json"):
        shutil.copyfile(HERE/f,HAND/f)
    md=read(HERE/"article-draft-v01.md")
    html=MarkdownIt("commonmark",{"html":False}).enable("table").render(md)
    css="""
    *{box-sizing:border-box}body{margin:auto;color:#172440;background:#f9fbff;font:18px/1.88 "Yu Gothic Medium",Meiryo,sans-serif}
    article{max-width:825px;margin:auto;padding:40px 26px 100px;overflow-wrap:anywhere}
    header{color:#2c51bd;letter-spacing:.06em;font-weight:bold}
    h1,h2,h3{line-height:1.47;font-family:"Yu Gothic",Meiryo,sans-serif;text-wrap:pretty}
    h1{font-size:2.1em}h2{font-size:1.5em;margin-top:2.2em;border-top:3px solid #2450d8;padding-top:.6em}
    a{color:#1046be;text-underline-offset:.2em}strong{color:#073690}img{max-width:100%;height:auto;display:block;margin:1.7em auto}
    table{width:100%;border-collapse:collapse}td,th{border:1px solid #becce2;padding:.35em .9em}
    th{background:#112443;color:white}td{background:white}li{margin:.6em 0}
    blockquote{background:#e4ecfc;margin:1.4em 0;padding:.3em 1.2em;border-left:5px solid #224ccd}
    @media(max-width:580px){article{padding:24px 18px 60px}body{font-size:16px}h1{font-size:1.65em}h2{font-size:1.33em}ul{padding-left:1.35em}}
    """
    doc='<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>PHP 12月分の修正を確認する</title><style>'+css+'</style><article><header>PHP　／　2026.12.18　記事草稿</header>'+html+'</article></html>'
    path=HAND/"index.html";path.write_text(doc,encoding="utf8")
    verify={}
    with sync_playwright() as driver:
        b=driver.chromium.launch(channel="chrome",headless=True)
        for w in [390,1440]:
            p=b.new_page(viewport=dict(width=w,height=900))
            p.goto(path.as_uri())
            info=p.evaluate("""() => ({width:document.documentElement.scrollWidth,assets:[...document.images].map(i=>[i.naturalWidth,i.width,i.alt.length]),rows:document.querySelectorAll('tr').length})""")
            assert info["width"]<=w and len(info["assets"])==4 and all(x[0]>0 and x[2]>0 for x in info["assets"]) and info["rows"]==6
            verify[w]=info
            p.screenshot(path=str(OUT/f"article-{w}.png"))
            p.locator('img').nth(2).scroll_into_view_if_needed()
            p.screenshot(path=str(OUT/f"compare-{w}.png"))
            p.close()
        b.close()
    write(HAND/"verification.json",verify)
    paths=sorted(p for p in HAND.rglob("*") if p.is_file() and p.name!="files.json")
    assert len(paths)==11,len(paths)
    write(HAND/"files.json",[record(p,HAND) for p in paths])
    z=OUT/"php-december-article-v01.zip"
    if not z.exists():
        with zipfile.ZipFile(z,"x",compression=zipfile.ZIP_DEFLATED) as a:
            for p in paths+[HAND/"files.json"]:a.write(p,p.relative_to(HAND).as_posix())
    with zipfile.ZipFile(z) as a:
        assert a.testzip() is None and len(a.namelist())==12
        for p in paths+[HAND/"files.json"]:assert hashlib.sha256(a.read(p.relative_to(HAND).as_posix())).hexdigest()==digest(p)
    write(HERE/"article-qc.json",dict(files=len(paths)+1,archive=record(z),viewports=verify,assets=rows))
    print(record(z),verify)
if __name__=="__main__":main()
