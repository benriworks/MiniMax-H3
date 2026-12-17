"""Capture public release evidence in local Chrome. Match each ChangeLog ID to its advisory."""
from base import OUT,HERE,write,record
from datetime import datetime, timezone
from playwright.sync_api import sync_playwright
import subprocess,re,json,collections
from PIL import Image
from concurrent.futures import ThreadPoolExecutor

PHP="https://www.php.net/"
ADVISORY="https://github.com/php/php-src/security/advisories/"
SOURCES={
 "release":("PHP 12月17日付セキュリティリリース",PHP+"archive/2026.php#2026-12-17-1"),
 "remi":("Remiの12月17日付RPM配布案内","https://blog.remirepo.net/post/2026/12/17/PHP-version-8.2.37-8.3.38-8.4.29-8.5.14-8.6.1"),
 "november":("PHP 11月の8.4.28",PHP+"releases/8_4_28.php"),
 "changes":("PHP 8 ChangeLog",PHP+"ChangeLog-8.php"),
 "apache":("PHP Apacheモジュールと内部リダイレクト", ADVISORY+"GHSA-6mvj-rw88-vq2q"),
 "include":("PHP Apacheモジュールでの取り込み中断",ADVISORY+"GHSA-q3c8-9r63-7m6r"),
 "jit":("OPcacheのJIT",ADVISORY+"GHSA-72xx-jh52-448m"),
 "storage":("異常終了後の一時ファイル",ADVISORY+"GHSA-626f-5vcj-8h2p"),
 "mysql":("mysqlndの文字コード",ADVISORY+"GHSA-2pc2-jj6q-5rph"),
 "shell":("シェルのエスケープ",ADVISORY+"GHSA-8w5p-3fr7-83xp"),
 "manual":("PHPマニュアル 実行方式",PHP+"manual/ja/function.php-sapi-name.php"),
 "support":("PHP サポート期間",PHP+"supported-versions.php"),
 "backport":("Red Hatのバックポート方針","https://access.redhat.com/security/updates/backporting"),
}
# In 3000 x 1920 Chrome originals. Keep the cited line intact, without overlays.
CROPS={
 "remi":(34,346,1010,413), "release":(95,532,2172,628),"apache":(275,480,2010,562),
 "backport":(343,389,1045,483),"manual":(95,1637,2172,1790),
}
V=["8.2.37","8.3.38","8.4.29","8.5.14","8.6.1"]
def verify(text):
    versions={}
    for v in V:
        sec=text.split("Version "+v+"\n",1)[1].split("Version 8.",1)[0]
        assert "17 Dec 2026" in sec[:40]
        versions[v]=sorted(set(re.findall(r"(GHSA-[\w-]+) .*?\((CVE-\d+-\d+)\)",sec)))
    pairs=versions[V[0]]
    assert all(x==pairs for x in versions.values()) and len(pairs)==len(set(y for x,y in pairs))==15
    def resolve(pair):
        ghsa,cve=pair
        proc=subprocess.run(["gh","api","repos/php/php-src/security-advisories/"+ghsa,
          "--jq","{ghsa_id,cve_id,html_url,published_at,severity,summary}"],capture_output=True,check=True)
        row=json.loads(proc.stdout)
        assert row["cve_id"]==cve and row["ghsa_id"]==ghsa and row["published_at"][:10]=="2026-12-17"
        return row
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows=list(pool.map(resolve,pairs))
    counts=collections.Counter(x["severity"] for x in rows)
    assert counts=={"critical":5,"high":3,"medium":7},counts
    write(HERE/"advisories.json",dict(checked=datetime.now(timezone.utc).isoformat(),versions_with_same_ids=V,
                                     method="Unique CVE IDs per release, joined with php/php-src advisory metadata by GHSA",counts=counts,rows=rows))
    print(len(rows),counts)
def main():
    write(HERE/"sources.json",{k:dict(title=v[0],url=v[1]) for k,v in SOURCES.items()})
    out=OUT/"captures";out.mkdir(exist_ok=True)
    entries=[]
    with sync_playwright() as dr:
        b=dr.chromium.launch(channel="chrome",headless=True)
        page=b.new_page(viewport={"width":1500,"height":960},locale="en-US",device_scale_factor=2)
        for k in [*CROPS,"changes"]:
            file=out/(k+".png")
            if file.exists():
                continue
            url=SOURCES[k][1]
            resp=page.goto(url.split("#")[0],wait_until="domcontentloaded",timeout=60000)
            assert resp.status==200
            page.evaluate("document.fonts.ready")
            page.evaluate("scrollTo(0,0)")
            txt=page.inner_text("body")
            assert dict(release="8.4.29",apache="sapi-apache2handler",manual="apache2handler",
                        backport="Backporting Security Fixes",remi="8.4.29",changes="CVE-2026-150691")[k] in txt
            if k=="changes": verify(txt)
            page.screenshot(path=str(file),animations="disabled")
            write(file.with_suffix(".json"),dict(id=k,url=url,checked=datetime.now().astimezone().isoformat(),
                   title=page.title(),chrome=b.version,pixels=[3000,1920],original=record(file)))
        b.close()
    for k,rect in CROPS.items():
        im=Image.open(out/(k+".png"))
        assert im.size==(3000,1920)
        pub=out/"quotes"/(k+".png");pub.parent.mkdir(exist_ok=True)
        im.crop(rect).save(pub)
        crop=Image.open(pub)
        assert crop.tobytes()==im.crop(rect).tobytes()
        entries.append(dict(**json.loads((out/(k+".json")).read_bytes()),rect=rect,quote=record(pub),size=crop.size))
        crop.thumbnail((760,210));crop.save(out/(k+"-check.png"))
    write(HERE/"captures.json",entries)
if __name__=="__main__":main()
