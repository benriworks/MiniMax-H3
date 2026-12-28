"""Compare Blender's first and last composited frames with each separately graded part."""
from edit_bin import bin_path
from reel import *
import numpy as np
import cv2
import sys

def check(label):
    base=bin_path(label)
    meta=jget(base/'Edit.json')
    qc=QC/('edit-'+label)
    status=jget(qc/'structure.json')
    assert status['metadata']==sha(base/'Edit.json') and status['edit']==sha(base/('Hai-no-Machi_Timeline_'+JOB+'.blend'))
    seen=[]
    rows=[]
    if meta['complete']:
        whole=inspect(CG)
        assert len(whole['streams'])==2 and whole['streams'][0]['nb_frames']==str(TOTAL)
    for part in meta['clips']:
        src=base/'Media'/part['file']
        assert sha(src)==part['sha256']
        # Decode to RGB with the video's declared matrix. Blender VSE also
        # handles tv -> full range, but chroma resampling may differ.
        proc=ff('-i',src,'-vf','select=eq(n\\,0)+eq(n\\,%d),format=rgb24'%(part['frames']-1),
                '-pix_fmt','rgb24','-fps_mode','passthrough','-f','rawvideo','-',stdout=sp.PIPE)
        pics=np.frombuffer(proc.stdout,np.uint8).reshape(2,1920,1080,3)
        for a,k in zip(pics,[part['start'],part['stop']-1]):
            seen.append(k)
            b=cv2.imread(str(qc/f'{k:04d}.png'),cv2.IMREAD_COLOR)
            assert b is not None and b.shape==a.shape
            delta=cv2.absdiff(a,b[:,:,::-1])
            y=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)
            z=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY)
            deltaY=cv2.absdiff(y,z)
            sample=dict(frame=k,rgb_mae=round(float(delta.mean()),5),y_mae=round(float(deltaY.mean()),5),
                y_p99=int(np.percentile(deltaY,99)),max_error=int(delta.max()),luma_mean=round(float(y.mean()),3))
            rows.append(sample)
            print(k,sample['rgb_mae'],sample['y_mae'],sample['y_p99'],flush=True)
    assert status['checked_frames']==seen
    jput(qc/'edges.json',dict(shots=len(meta['clips']),checks=rows))
    print('Max mean error per edge',max(d['rgb_mae'] for d in rows),max(d['y_mae'] for d in rows),max(d['y_p99'] for d in rows))
    assert all(q['y_mae']<2. and q['rgb_mae']<3. and q['y_p99']<=7 for q in rows)
if __name__=='__main__':
    cv2.setNumThreads(2)
    check(sys.argv[1] if len(sys.argv)>1 else 'all')
