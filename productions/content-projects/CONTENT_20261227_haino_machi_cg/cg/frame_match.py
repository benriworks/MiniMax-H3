"""Compare every full-size decoded Y, Cb and Cr plane in the ordered cut and film.

The audio and VSE renderer have their own tests. This covers only the edit bin
input and H.264 delivery. Nothing is transcoded to disk.
"""
from reel import *
import re,hashlib

REPORT=QC/'presentation.json'
INDEX=PROJ/'Edit'/'Edit.json'

def decode(path,count):
    v=inspect(path)['streams'][0]
    assert (v['width'],v['height'],v['pix_fmt'],v['time_base'])==(1080,1920,'yuv420p','1/12288')
    assert int(v['nb_frames'])==count and v['start_pts']==0 and int(v['duration_ts'])==count*512
    report=ff('-xerror','-err_detect','explode','-i',path,'-map','0:v:0',
        '-fps_mode','passthrough','-pix_fmt','yuv420p','-c:v','rawvideo','-threads','1',
        '-f','framehash','-hash','sha256','-',stdout=sp.PIPE).stdout.decode('ascii').splitlines()
    for attr in ['#hash: SHA256','#tb 0: 1/24','#dimensions 0: 1080x1920','#codec_id 0: rawvideo']:
        assert attr in report,attr
    hashes=[]
    for line in report:
        if not line or line.startswith('#'):continue
        stream,dts,pts,step,size,key=(q.strip() for q in line.split(','))
        i=len(hashes)
        assert tuple(map(int,[stream,dts,pts,step,size]))==(0,i,i,1,3110400),(path,i,line)
        assert re.fullmatch('[0-9a-f]{64}',key)
        hashes.append(bytes.fromhex(key))
    assert len(hashes)==count
    return hashes

def verify(c,actual,expected):
    assert len(actual)==c.length==len(expected)
    for i,(left,right) in enumerate(zip(actual,expected,strict=True),1):
        if left!=right:raise ValueError(f'{c.ident} frame {i}, movie frame {c.start+i}')
    return hashlib.sha256(b''.join(actual)).hexdigest()

def inputs():
    edit=jget(INDEX)
    assembled=jget(EDIT/'conform.json')
    assert edit['complete'] and edit['frames']==TOTAL and edit['fps']==FPS
    assert assembled['sha256']==sha(CG)
    assert len(edit['clips'])==len(CUTS)==36
    for c,row,source in zip(CUTS.values(),edit['clips'],assembled['parts'],strict=True):
        assert (row['id'],row['tag'],row['start'],row['stop'],row['frames'])==(c.n,c.tag,c.start+1,c.stop+1,c.length)
        assert row['file']==f'C{c.code}_{c.tag}.mp4'
        f=INDEX.parent/'Media'/row['file']
        assert sha(f)==row['sha256']==source['sha256']
        yield c,f,source['sha256']

def run_check():
    stamp=sha(CG)
    manifest=sha(INDEX)
    movie=decode(CG,TOTAL)
    print('Decoded',len(movie),'frames',flush=True)
    cuts=[]
    for c,p,sig in inputs():
        digest=verify(c,movie[c.start:c.stop],decode(p,c.length))
        cuts.append(dict(take=c.ident,part=sig,frames=c.length,digest=digest))
        print(c.ident,c.length,digest[:12],flush=True)
    assert stamp==sha(CG) and manifest==sha(INDEX)
    result=dict(movie=stamp,edit=manifest,frames=TOTAL,bytes_per_frame=3110400,
                ordered_sha256=hashlib.sha256(b''.join(movie)).hexdigest(),cuts=cuts)
    if REPORT.exists():assert jget(REPORT)==result
    else:jput(REPORT,result)
    print(summary(),flush=True)

def summary():
    out=jget(REPORT)
    assert out['movie']==sha(CG) and out['edit']==sha(INDEX)
    assert out['frames']==TOTAL and out['bytes_per_frame']==3110400
    for (c,p,sig),r in zip(inputs(),out['cuts'],strict=True):
        assert r['take']==c.ident and r['part']==sig and r['frames']==c.length
        assert re.fullmatch('[0-9a-f]{64}',r['digest'])
    assert re.fullmatch('[0-9a-f]{64}',out['ordered_sha256'])
    return dict(edit_inputs=len(out['cuts']),decoded_frames=out['frames'],format='1080x1920 yuv420p',
                ordered_frame_hashes_sha256=out['ordered_sha256'])
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Use Python with assertions enabled')
    run_check()
