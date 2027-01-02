"""Illustrations for the draft. Crop out the QR code, number plates and reflections."""
from pathlib import Path
import json,sys,cv2 as cv,hashlib
base=Path(sys.argv[1]); dest=base/'Frames'/sys.argv[2]/'article'
dest.mkdir(exist_ok=False,parents=True)
rows={}
for output,name,t,xywh in [('key','box',5.89,(396,305,2272,1278)),('return','back',2.22,(538,306,1936,1089)),('sign','out',5.29,(0,0,2880,1620))]:
    cap=cv.VideoCapture(str(base/'Cache/v001'/(name+'.avi')))
    frame=round(t*30)
    cap.set(1,frame);ok,img=cap.read();cap.release();assert ok
    x,y,w,h=xywh; assert w*9==h*16 and x+w<=img.shape[1] and y+h<=img.shape[0]
    img=cv.resize(img[y:y+h,x:x+w],(1600,900),interpolation=cv.INTER_AREA)
    file=dest/(output+'.jpg')
    assert cv.imwrite(str(file),img,[1,93])
    rows[output]=dict(frame=frame,source=name,rect=xywh,bytes=file.stat().st_size,sha256=hashlib.sha256(file.read_bytes()).hexdigest())
(dest/'stills.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
