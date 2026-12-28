"""Frame correspondence for the left and right panels and their two labels.

Decode the compressed film, re-project the two sources separately into the
expected panels, compare Y at 1/4 scale. Check labels by changes of glyphs.
A still picture cannot reveal a sub-frame shift. The edit list, timestamps
and numbered frames are checked separately in finish, timeline and audit.
"""
from parallel_edit import *
import numpy as np
import re

def build(base,count,version,directory):
    final=version=='final'
    left=(['-ss',f'{base/24:.10f}'] if base else [])+['-i',MASTER]
    right=['-i',CG] if final else ['-f','concat','-safe','1','-i',EDIT/f'pair-{version}.ffconcat']
    movie=AB if final else directory/'layout.mp4'
    fx=['[0:v]split=4[la][ra][lt][rt]']
    length=f'trim=end_frame={count},setpts=N/(24*TB)'
    for i,side,x,mtx,legend in [(1,'l',W,'bt601',30),(2,'r',W+ACTIVE+GUTTER,'bt709',1606)]:
        fx.append(f'[{i}:v]{length},scale={ACTIVE}:1080:in_range=tv:out_range=tv:'
                  f'in_color_matrix={mtx}:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,'
                  f'setsar=1,format=yuv420p,extractplanes=y,scale=152:270:flags=area,setsar=1[{side}ref]')
        fx.append(f'[{side}a]{length},crop={ACTIVE}:1080:{x}:0,extractplanes=y,scale=152:270:flags=area,setsar=1[{side}act]')
        # The progress rail at y972 is excluded on the right.
        y=884 if side=='l' else 862
        rows=114 if side=='l' else 100
        fx.append(f'[{side}t]{length},crop=284:{rows}:{legend}:{y},extractplanes=y,scale=152:60:flags=area,setsar=1[{side}s]')
    fx+=['[lref][rref]hstack=shortest=1[ref]','[lact][ract]hstack=shortest=1[act]',
         '[ls][rs]hstack=shortest=1[labels]','[ref][act][labels]vstack=inputs=3:shortest=1,format=gray[out]']
    return ['ffmpeg','-v','error','-xerror','-nostdin','-filter_complex_threads','2','-threads','3','-i',movie,
            '-threads','3',*left,'-threads','3',*right,'-filter_complex',';'.join(fx),'-map','[out]','-an','-c:v',
            'rawvideo','-threads','1','-pix_fmt','gray','-fps_mode','passthrough','-f','rawvideo','-']

def metrics(a,b):return np.abs(a-b).reshape(len(a),2,-1).mean(axis=2)
def frames(p):
    while True:
        buff=p.stdout.read(304*600)
        if not buff:return
        raw=np.frombuffer(buff,dtype='u1').reshape(600,2,152).transpose(1,0,2).astype(np.int16)
        yield raw[:,:270],raw[:,270:540],raw[:,540:]

def inspect_panels(version):
    assert re.fullmatch('[a-zA-Z0-9_-]+',version)
    directory=QC/f'compare-{version}'
    b=jget(directory/'layout.json')
    movie=AB if version=='final' else directory/'layout.mp4'
    base,count=b['start'],b['frames']
    assert sha(movie)==b['sha256'] and sha(MASTER)==SOURCE_SHA
    assert int(inspect(movie)['streams'][0]['nb_frames'])==count
    if version=='final':assert jget(EDIT/'conform.json')['sha256']==sha(CG)
    cmd=build(base,count,version,directory)
    prior=None
    rows=[]
    with sp.Popen([str(p) for p in cmd],stdout=sp.PIPE) as p:
        for i,(ref,act,label) in enumerate(frames(p)):
            err=np.abs(ref-act)
            mae=err.mean(axis=(1,2))
            p99=[int(np.searchsorted(np.bincount(e.ravel(),minlength=256).cumsum(),.99*e.size)) for e in err]
            row=dict(frame=i+base,mae=mae.tolist(),p99=p99)
            if prior is not None:
                pref,pact,plab=prior
                row['label']=np.abs(label-plab).mean(axis=(1,2)).tolist()
                row['lag']=np.abs(act-pref).mean(axis=(1,2)).tolist()
                rows[-1]['lead']=np.abs(ref-pact).mean(axis=(1,2)).tolist()
            rows.append(row)
            prior=(ref,act,label)
            if (i+1)%480==0:print('A/B',i+1,'of',count,flush=True)
        if p.wait():raise RuntimeError('panel extraction')
    if len(rows)!=count:raise ValueError(len(rows))
    jput(directory/'frames.json',rows)
    results=report(base,count,rows)
    jput(directory/'checks.json',dict(frames=count,base=base,sha256=b['sha256'],panels=results,
          note='Y comparison at 152x270, absolute digital code difference. Label timing is checked by change, not OCR.'))
    return results
def report(base,count,rows):
    marks={c.start for c in CUTS.values()}
    info={}
    for side,name in enumerate(['original','CG']):
        mae=np.array([r['mae'][side] for r in rows])
        q=np.array([r['p99'][side] for r in rows])
        # An adjacent frame with a significantly smaller error indicates a possible offset.
        earlier=[r['frame'] for r in rows[1:] if r['lag'][side]+.13<r['mae'][side]]
        later=[r['frame'] for r in rows[:-1] if r['lead'][side]+.13<r['mae'][side]]
        on,off=[],[]
        for r in rows[1:]:
            n=r['frame']
            target=n in marks if not side else n%24==0
            (on if target else off).append((r['label'][side],n))
        min_on,before=min(on,default=(1000,None))
        max_off,other=max(off,default=(0,None))
        good=not (earlier or later) and min_on>max(.31,max_off*1.5) and mae.max()<1.58 and q.max()<=6
        info[name]=dict(mean_abs=round(mae.mean(),5),worst_mean=round(mae.max(),5),worst_frame=int(np.argmax(mae))+base,
                 max_p99=int(q.max()),closer_previous=earlier,closer_next=later,mark_count=len(on),
                 min_mark=round(min_on,5),weakest_update=before,max_between=round(max_off,5),max_between_frame=other,
                 passed=bool(good))
        print(name,info[name])
    return info
if __name__=='__main__':
    version=sys.argv[1] if len(sys.argv)>1 else 'final'
    r=inspect_panels(version)
    if not all(x['passed'] for x in r.values()):raise SystemExit(1)
