"""Regression for our own offline preview, no network, cookies or user browser profile."""
import argparse
import json
from pathlib import Path
import re
from time import monotonic

from playwright.sync_api import sync_playwright


def wait_player(page, predicate, arg=None):
    """Poll the local player without requiring eval in the page CSP."""
    deadline = monotonic() + 4
    while not page.evaluate(predicate, arg):
        if monotonic() > deadline:
            raise RuntimeError(f"Preview player timed out: {predicate}")
        page.wait_for_timeout(25)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("root",type=Path)
    parser.add_argument("--edition",choices=['v001','v002'],default='v002')
    parser.add_argument("--folder",default="final")
    args=parser.parse_args()
    assert re.fullmatch("final|proof-[0-9]{2}",args.folder)
    source=args.root/"Frames"/args.edition/"article"/args.folder
    review=source/"article"/"review.html"
    report={"page":review.name,"layout":{},"listeners":[]}
    out=source/"review-check"
    out.mkdir(exist_ok=False)
    errors=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge",headless=True,args=["--mute-audio","--disable-background-networking"])
        report["browser"]=browser.version
        for width in [360,820]:
            page=browser.new_page(viewport={"width":width,"height":880},offline=True)
            page.on("pageerror",lambda ex:errors.append(str(ex)))
            page.goto(review.as_uri(),wait_until="load")
            page.locator("summary").click()
            layout=page.evaluate("""() => ({
                scrollWidth: document.documentElement.scrollWidth,
                images: Array.from(document.images, i=>[i.naturalWidth,i.naturalHeight]),
                buttons: Array.from(document.querySelectorAll('button'), b=>b.scrollWidth <= b.clientWidth+1),
                height:document.body.scrollHeight
            })""")
            assert layout["scrollWidth"]==width and all(layout["buttons"]),layout
            assert sorted(layout["images"])==[[1200,660],[1200,660],[1440,854]],layout
            report["layout"][width]=layout
            page.screenshot(path=out/f"layout-{width}.jpg",full_page=True,quality=88)
            if width==360:
                for button in page.locator("[data-play]").all():
                    button.click()
                    wait_player(page, "() => state !== null && !state.mix && ctx.currentTime > state.start")
                    status=page.evaluate("({name:document.querySelector('.on').dataset.play,seconds:state.nodes[0].buffer.duration,channels:state.nodes[0].buffer.numberOfChannels})")
                    assert status["channels"]==2 and status["seconds"]>0
                    report["listeners"].append(status)
                    page.locator(".stop").click()
                assert len(set(s["name"] for s in report["listeners"]))==6
                page.locator("#mix").click()
                wait_player(page, "() => state?.mix && state.nodes.length===3 && state.nodes.every(n=>n.buffer.duration===9)")
                for field in ["charge","lock","launch"]:
                    page.locator("input[data-layer="+field+"]").uncheck()
                    wait_player(page, "key=>state.gains[key].gain.value<.01",field)
                page.locator("#mix").click()
                assert page.locator("#mix").is_disabled()
                for field in page.locator("input[type=checkbox]").all():field.check()
                report["live_mutes"]=True
            else:
                page.locator("#mix").click()
                page.get_by_text("再生が終わりました。",exact=True).wait_for(timeout=13000)
                report["complete_mix"]=page.locator("#time").inner_text()
            assert not errors,errors
            page.close()
        browser.close()
    report["errors"]=errors
    (out/"browser.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),"utf-8")
    print(report)


if __name__=="__main__":
    main()
