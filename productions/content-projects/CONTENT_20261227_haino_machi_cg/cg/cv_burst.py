"""Detect the bright pulse at the start of C32 in the actual 24 fps stream.

Use source pixel colours and the warm reflection on the brow as two separate
evidence channels. These are photographed regions, not diffuse albedo values.
"""
from finish import *
import cv2 as cv, numpy as np
cv.setNumThreads(1)
def pulse(image):
    assert image.shape==(1920,1080,3)
    rgb=image[...,::-1].astype(np.float32)
    box=rgb[360:910,:202]
    r,g,b=box.transpose(2,0,1)
    face=rgb[344:512,399:584]
    patch=rgb[510:648,465:538]
    warm=(r>180)&(g>90)
    return dict(area=round(float(warm.mean()),5),
        face80=np.percentile(face,80,(0,1)).round(1).tolist(),mask=np.median(patch,(0,1)).round(1).tolist(),
        foreground=np.round(box.mean((0,1)).astype(float),2).tolist(),
        face=np.round(face.mean((0,1)).astype(float),2).tolist())
def read(file,offset):
    v=cv.VideoCapture(str(file))
    assert v.isOpened() and v.get(cv.CAP_PROP_FPS)==24
    v.set(cv.CAP_PROP_POS_FRAMES,offset)
    for i in range(1,121):
        ok,frame=v.read()
        assert ok and int(v.get(cv.CAP_PROP_POS_FRAMES))==offset+i
        yield i,pulse(frame)
    v.release()
def rehearsal(c):
    for q in sorted(c.preview.glob('????.png')):
        p=QC/'light'/c.tag/q.name
        p.parent.mkdir(parents=True,exist_ok=True)
        if not p.is_file():
            extra,g=graph(32,1)
            assert not extra
            g=g.replace('[out]',',scale=in_color_matrix=bt709:out_range=pc,format=rgb24[out]')
            ff('-i',q,'-filter_complex',g,'-map','[out]','-frames:v',1,'-update',1,p)
        yield int(q.stem),pulse(cv.imread(str(p)))
def analyse(name):
    folder=QC/'light'
    folder.mkdir(exist_ok=True,parents=True)
    label,_,mode=name.partition(':')
    if label in ['source','final']:
        path=MASTER if label=='source' else CG
        data=dict(read(path,CUTS[32].start))
        key=sha(path)
        if label=='source':assert key==SOURCE_SHA
    else:
        c=Cut(32,label,54)
        if mode=='test':
            data=dict(rehearsal(c))
            label+='_test'
            key=sha(c.scene)
        else:
            assert c.checked(True)
            path=clip(c)[0]
            data=dict(read(path,0));key=sha(path)
    assert data
    a=[i for i,x in data.items() if x['area']>.09]
    b=[i for i,x in data.items() if i<=10 and x['face'][0]-x['face'][2]>26]
    result=dict(version=label,sha256=key,bright=a,warm_first10=b,frames=data)
    print(label,a,b,[(i,data[i]['area'],data[i]['face80'],data[i]['mask']) for i in list(data)[:4]])
    if label in ['source','final']:assert a==b==[1,2]
    file=folder/(label+'.json')
    if file.exists():assert jget(file)==json.loads(json.dumps(result))
    else:jput(file,result)
if __name__=='__main__':
    for arg in sys.argv[1:]:analyse(arg)
