"""Public evidence omits cloud identifiers, signed locations and private control records."""
import hashlib,json,sys,platform,subprocess
from pathlib import Path

def read(p):
    return json.loads(p.read_text(encoding='utf-8'))
def fact(p):
    with p.open('rb') as f:
        return dict(bytes=p.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def collect(root):
    source=root/'Source/v001'
    rend=root/'Renders/v002'
    out=root/'Exports/v002'
    gen={}
    for receipt in sorted(source.glob('*/generation.json')):
        meta=read(receipt)
        assert meta['state']=='saved'
        info={k:meta[k] for k in ('model','image','image_sha256','seconds','resolution','requested','provider_seconds','usage','ratio','bytes','sha256')}
        assert fact(receipt.parent/'source.mp4')['sha256']==info['sha256']
        assert fact(source/info['image'])['sha256']==info['image_sha256']
        gen[receipt.parent.name]=info
    assert len(gen)==9 and sum(t['usage']['output_seconds'] for t in gen.values())==70
    def group(p,expr):
        return {t.relative_to(root).as_posix():fact(t) for t in sorted(p.glob(expr)) if t.is_file()}
    return dict(project='CONTENT_20261230_year_turn',date='2026-12-31',version='v002',
        approval='review_pending',published=False,previewOnly=True,
        python=platform.python_version(),ffmpeg=subprocess.check_output(['ffmpeg','-version']).decode().splitlines()[0],
        yumin=fact(Path('C:/Windows/Fonts/yumin.ttf')),images=group(source,'*.png'),shots=gen,
        raw_seconds=70,estimated_h3_usd=9.1,charge_verified=False,
        reference_price='https://platform.minimax.io/docs/pricing/overview',
        drafts=group(root/'Exports/v001','*.mp4'),
        master=read(rend/'master-qc-4k.json'),driveEdition=read(rend/'screening-qc-4k.json'),
        package={**group(out,'*.txt'),**group(out,'*.jpg'),**group(out,'article.zip')},
        programs={p.name:fact(p) for p in sorted(Path(__file__).parent.glob('*.py'))},
        edit=[dict(video=read(rend/(part+'-cut.json')),audio=read(rend/(part+'-events.json'))) for part in ('night','morning')])
if __name__=='__main__':
    with Path(sys.argv[2]).open('x',encoding='utf-8') as f:
        json.dump(collect(Path(sys.argv[1])),f,ensure_ascii=False,indent=2)
        f.write('\n')
