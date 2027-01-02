"""Extract the time ranges chosen from the user's edit and original 4K camera takes."""
import sys,subprocess,math,hashlib,json,itertools
from pathlib import Path
import numpy as np
import cv2 as cv
# one image every 1/30s. No source titles, app, GPS metadata or source sound in proxies.
selection={
 'car':('0001',56,69),'inspect':('0001',34,40),'tail':('0001',45,50),
 'door':('0002',28,37),'box':('0002',60,71),'button':('0002',94,102),
 'stop':('0019',16,24),'back':('0019',37,51),'out':('MOV_8471',8,17),
 'park':('MOV_8477',3,10),'sign':('0020',31,40),'empty':('0020',58,66),
 'hood':('0021',9,20),'lock':('0021',29,39),
 'aerial':('cut',272,278),'reverse':('cut',336.3,340.7)
}
def ingest(src,cut,base):
    target=base/'Cache/v001'
    target.mkdir(exist_ok=True,parents=True)
    cv.setNumThreads(2)
    records={}
    for key,(ident,start,end) in selection.items():
        paths=[cut] if ident=='cut' else list(src.glob((ident if ident.startswith('MOV') else '*_'+ident+'_D')+'.mp4'))
        assert len(paths)==1,(key,paths)
        source=paths[0]
        frames=round((end-start)*30)
        mov=target/(key+'.avi')
        if not mov.exists():
            cmd=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-n','-hwaccel','cuda','-threads','3','-ss',str(start),'-i',str(source),'-map','0:v:0','-an','-sn','-dn','-map_metadata','-1','-vf','fps=30,scale=2880:1620:flags=bicubic,format=yuvj420p','-frames:v',str(frames),'-threads','5','-c:v','mjpeg','-q:v','2',str(mov)]
            subprocess.run(cmd,check=True)
        cap=cv.VideoCapture(str(mov)); assert abs(int(cap.get(7))-frames)<=1,(key,cap.get(7),frames)
        rows=[]
        for i in range(0,frames,15):
            cap.set(1,i); ok,x=cap.read();assert ok
            img=cv.resize(x,(320,180),interpolation=cv.INTER_AREA)
            cv.putText(img,f'{key} {start+i/30:.1f}',(5,172),0,.53,(12,12,12),3,cv.LINE_AA)
            cv.putText(img,f'{key} {start+i/30:.1f}',(5,172),0,.53,(30,244,252),1,cv.LINE_AA)
            rows.append(img)
        cap.release()
        while len(rows)%4:rows.append(rows[0]*0)
        sheet=np.vstack([np.hstack(rows[j:j+4]) for j in range(0,len(rows),4)])
        pic=target/(key+'.jpg')
        if not pic.exists():cv.imwrite(str(pic),sheet)
        print(key,frames,mov.stat().st_size,flush=True)
        records[key]=dict(id=ident,source_start=start,source_end=end,frames=frames,bytes=mov.stat().st_size)
    with (target/'selection.json').open('x') as fd:json.dump(records,fd,indent=2)
    info={}
    for ident in set(item[0] for item in selection.values()):
        source=cut if ident=='cut' else next(src.glob((ident if ident.startswith('MOV') else '*_'+ident+'_D')+'.mp4'))
        with source.open('rb') as f:info[ident]=dict(source=str(source),bytes=source.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
    with (base/'Source/v001/camera.json').open('x',encoding='utf8') as f:json.dump(info,f,indent=2,ensure_ascii=False)
if __name__=='__main__':ingest(*map(Path,sys.argv[1:]))
