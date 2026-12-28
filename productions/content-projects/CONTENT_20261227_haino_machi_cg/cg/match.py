"""Frame-exact sample pairs for editorial review. Frame 1 in a shot starts at t=0."""
from reel import *
import argparse
import numpy as np
import cv2
cv2.setNumThreads(1)
def stills(source,times,tmp,width=270):
    tmp.mkdir(exist_ok=True,parents=True)
    assert sorted(set(times))==times
    frames=[tmp/f'{i:04d}.png' for i in range(1,len(times)+1)]
    if not all(p.exists() for p in frames):
        cond='+'.join('('+'+'.join('eq(n\\,%d)'%f for f in times[j:j+9])+')' for j in range(0,len(times),9))
        ff('-i',source,'-an','-vf',f'select={cond},scale={width}:-2:flags=lanczos','-fps_mode','passthrough','-threads','2',tmp/'%04d.png')
    assert len(list(tmp.glob('????.png')))==len(times)
    return frames
def tile(files,out,cols=6,rows=4,w=180,h=320):
    assert len(files)==cols*rows
    args=[]
    for p in files:args+=['-i',p]
    graph=';'.join(f'[{k}:v]scale={w}:{h}:flags=lanczos,setsar=1,format=yuvj444p[v{k}]' for k in range(len(files)))
    graph+=';'+''.join(f'[v{i}]' for i in range(len(files)))+f'concat=n={len(files)}:a=0:v=1,tile={cols}x{rows}:padding=2:margin=2:color=0x272b2f[v]'
    ff(*args,'-filter_complex',graph,'-map','[v]','-frames:v','1','-update','1','-q:v','2','-threads','2',out)
def stats(p):
    img=cv2.imread(str(p),cv2.IMREAD_COLOR)
    a=img[::3,::3].reshape(-1,3).astype('float32')[:,::-1]
    y=a@np.array([.2126,.7152,.0722],dtype='float32')
    return np.r_[a.mean(0),np.percentile(y,[2,50,98]),y.std()]
def review(label,full=False,proof=None):
    if full and proof:raise ValueError('Choose one comparison source')
    dst=QC/label
    dst.mkdir(exist_ok=True,parents=True)
    rows={}
    for n,c in CUTS.items():
        if full:samples=[1,c.length//2,c.length]
        elif proof:
            samples=sorted(int(x.stem) for x in (QC/proof/c.code).glob('????.png'))
            if len(samples)!=3 or not (1<=samples[0]<samples[1]<samples[2]<=c.length):raise ValueError((proof,n,samples))
        else:samples=c.samples(3,True)
        rows[n]=[f for f in samples]
    times=[CUTS[n].start+i-1 for n,idx in rows.items() for i in idx]
    print('Selecting %d unique frames per source'%len(times),flush=True)
    # A previously used label may be resumed only with the exact same inputs.
    recipe=dict(shots=[c.ident for c in CUTS.values()],reference=SOURCE_SHA,
                samples=times,comparison=sha(CG) if full else ('proof/'+proof if proof else 'dailies'))
    key=dst/'identity.json'
    if key.is_file() and jget(key)!=recipe:raise ValueError('Choose a new unused label')
    if not key.is_file():
        if any(dst.iterdir()):raise FileExistsError(dst)
        jput(key,recipe)
    a=stills(MASTER,times,dst/'source')
    if full:b=stills(CG,times,dst/'new')
    elif proof:b=[QC/proof/CUTS[n].code/f'{i:04d}.png' for n,idx in rows.items() for i in idx]
    else:b=[CUTS[n].path(i,True) for n,idx in rows.items() for i in idx]
    data=[]
    for i in range(0,len(times),3):
        x=np.median([stats(p) for p in a[i:i+3]],axis=0)
        y=np.median([stats(p) for p in b[i:i+3]],axis=0)
        data.append(dict(cut=i//3+1,index=times[i:i+3],source=x.round(2).tolist(),new=y.round(2).tolist(),delta=(x-y).round(2).tolist()))
        print(f'{i//3+1:2d}',*(f'{int(k):4d}' for k in x-y),flush=True)
    jput(dst/'comparison.json',data)
    for i in range(0,len(times),12):
        out=dst/f'group-{i//12+1:02d}.jpg'
        if not out.exists():
            files=[p for pair in zip(a[i:i+12],b[i:i+12]) for p in pair]
            tile(files,out,w=162,h=288)
            print(out.name,flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('label')
    parser.add_argument('--full',action='store_true')
    parser.add_argument('--proof',help='Label from finish.py proof with three images per shot')
    args=parser.parse_args()
    review(args.label,args.full,args.proof)
