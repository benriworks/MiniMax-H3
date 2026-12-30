"""Review samples of locally saved moving images. Leaves originals intact."""
import sys,json,cv2
from pathlib import Path
import numpy as np

def sheet(src, out, count=8, width=168, times=None):
    cap=cv2.VideoCapture(str(src))
    frames=int(cap.get(7))
    rate=cap.get(5)
    width=int(width)
    height=round(width*16/9)
    points=np.linspace(1,frames-2,count).round().astype(int).tolist() if times is None else [min(frames-1,round(rate*s)) for s in times]
    tiles=[]
    print(src.parent.name,src.name,frames,rate,cap.get(3),cap.get(4))
    j=0
    for k in points:
        while j<k:
            if not cap.grab(): raise IOError((src,j))
            j+=1
        ok,p=cap.read()
        j+=1
        if not ok:raise IOError(src)
        p=cv2.resize(p,(width,height),interpolation=cv2.INTER_AREA)
        p=cv2.copyMakeBorder(p,0,20,0,0,cv2.BORDER_CONSTANT)
        cv2.putText(p,'%.2f'%(k/rate),(4,height+16),cv2.FONT_HERSHEY_SIMPLEX,.47,(215,215,215))
        tiles.append(p)
    cap.release()
    c=min(8,len(tiles))
    while len(tiles)%c:tiles.append(np.zeros_like(tiles[0]))
    grid=np.vstack([np.hstack(tiles[i:i+c]) for i in range(0,len(tiles),c)])
    if not cv2.imwrite(str(out),grid):raise IOError(out)

if __name__=='__main__':
    b=Path(sys.argv[1])
    for m in sorted((b/'Source/v001').glob('*/generation.json')):
        p=m.parent
        dest=b/'Frames/v001'/f'{p.name}.jpg'
        if not dest.exists() and json.loads(m.read_text())['state']=='saved':
            sheet(p/'source.mp4',dest)
