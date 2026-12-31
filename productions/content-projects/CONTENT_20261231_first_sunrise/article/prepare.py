"""Extract two article illustrations from the local MP4 and verify the archive."""
import argparse
import hashlib
from html import escape
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED

import cv2
from PIL import Image

HERE = Path(__file__).resolve().parent
SOURCE_HASH = '6e8b8287b894cf3efec2d75b8168d7d376b37a729c303132d9eaa539ad04f965'
MDX = 'first-sunrise.mdx'
STYLE = """
body{margin:0 auto;max-width:800px;background:#fffefa;color:#112434;font:17px/1.95 "Yu Gothic UI",Meiryo,sans-serif;padding:32px 16px 100px}
h1,h2{line-height:1.5;text-wrap:balance}h1{font-size:clamp(28px,5vw,40px)}h2{font-size:1.35em;margin:2.25em 0 .6em}
header{color:#9d3f24;font-weight:700;letter-spacing:.1em}p{margin:.8em 0}a{color:#135772;text-underline-offset:3px}
figure{margin:1.75em auto}figcaption{font-size:15px;color:#364c63;line-height:1.7;margin-top:8px}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:3px}
img{display:block;width:100%;height:auto;border-radius:8px}.pair img{aspect-ratio:3/4;object-fit:cover;object-position:left center}
.pair img+img{object-position:right center}.single{max-width:480px}
@media(max-width:600px){.pair{grid-template-columns:1fr;gap:12px}}
"""

def digest(data):
    return hashlib.sha256(data).hexdigest()

def inline(s):
    s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', escape(s))
    return re.sub(r'\[([^]]+)\]\((https://[^)]+)\)', r'<a target="_blank" rel="noreferrer" href="\2">\1</a>', s)

def page(mdx, root):
    title = re.search(r'^title: "(.+)"', mdx, re.M).group(1)
    html = ['<!DOCTYPE html><html lang="ja"><meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width, initial-scale=1">',
            f'<title>{escape(title)}</title><style>{STYLE}</style><body>',
            f'<header>BenriWorks Lab　科学・教育　草稿</header><h1>{escape(title)}</h1>']
    for s in mdx.split('---\n', 2)[2].strip().split('\n\n'):
        if s.startswith('<Figure '):
            src, w, h, alt, caption = re.fullmatch(
                r'<Figure src="([^"]+)" width=\{(\d+)\} height=\{(\d+)\} zoom alt="([^"]+)" caption="([^"]+)" />', s).groups()
            src = 'public'+src
            with Image.open(root/src) as image:
                image.load()
                assert image.size == (int(w), int(h))
            variant = 'pair' if src.endswith('paths.jpg') else 'single'
            tags = f'<img src="{src}" alt="{escape(alt)}">'
            if variant == 'pair':
                tags += f'<img src="{src}" alt="">'
            html.append(f'<figure class="{variant}-figure"><a class="{variant}" target="_blank" rel="noopener" href="{src}">{tags}</a>'
                        f'<figcaption>{escape(caption)}</figcaption></figure>')
        elif s.startswith('## '):
            html.append(f'<h2>{inline(s[3:])}</h2>')
        elif s.startswith('- '):
            html.append('<ul>'+''.join(f'<li>{inline(v[2:])}</li>' for v in s.splitlines())+'</ul>')
        else:
            html.append(f'<p>{inline(s)}</p>')
    return '\n'.join(html+['</body></html>'])

def build(media, output):
    assert re.fullmatch(r'v\d{3}',output)
    movie = media/'Exports/v002/sunrise-v02.mp4'
    root = media/'Frames'/output/'article'
    package = media/'Exports'/output/'article.zip'
    assert digest(movie.read_bytes()) == SOURCE_HASH
    if root.exists() or package.exists():
        raise FileExistsError('Pick an unused output version.')
    cam = cv2.VideoCapture(str(movie))
    assert cam.isOpened() and cam.get(cv2.CAP_PROP_FRAME_COUNT)==870 and cam.get(cv2.CAP_PROP_FPS)==30
    pictures={}
    for i in range(534):
        assert cam.grab()
        if i in (235,362,533):
            ok, pixels = cam.retrieve()
            assert ok and pixels.shape == (1920,1080,3)
            pictures[i] = Image.fromarray(cv2.cvtColor(pixels[180:1620],cv2.COLOR_BGR2RGB))
    cam.release()
    joined = Image.new('RGB',(2160,1440))
    joined.paste(pictures[235],(0,0))
    joined.paste(pictures[362],(1080,0))
    assets = root/'public/images/articles/first-sunrise'
    assets.mkdir(parents=True)
    for name, picture in [('paths',joined),('scattering',pictures[533])]:
        picture.save(assets/f'{name}.jpg',quality=96,subsampling=0)
    articles = root/'content/articles'
    articles.mkdir(parents=True)
    (articles/MDX).write_bytes((HERE/MDX).read_bytes())
    markup = page((articles/MDX).read_text('utf8'),root)
    assert markup.count('<figure ')==2 and markup.count('href="https://')==2
    (root/'review.html').write_text(markup,'utf8')
    data = {p.relative_to(root).as_posix():p.read_bytes() for p in sorted(root.rglob('*')) if p.is_file()}
    ledger = dict(master=movie.name, sha256=SOURCE_HASH, frames=[235,362,533], crop_xywh=[0,180,1080,1440],
                  outputs={k:dict(bytes=len(v),sha256=digest(v)) for k,v in data.items()})
    data['files.json']=(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n').encode()
    (root/'files.json').write_bytes(data['files.json'])
    package.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(package,'x',compression=ZIP_DEFLATED) as z:
        for k,v in data.items():
            z.writestr(k,v)
    with ZipFile(package) as z:
        assert z.testzip() is None and set(z.namelist())==set(data)
        for k in data:
            assert z.read(k)==data[k]==(root/k).read_bytes()
    print(package,len(data),package.stat().st_size,digest(package.read_bytes()))

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('output')
    args=cli.parse_args()
    build(args.root, args.output)
