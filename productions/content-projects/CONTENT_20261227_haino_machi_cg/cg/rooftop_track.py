"""The roof, C04/C07/C09. Local measurements of the original fictional character.
Missed measurements are recorded as gaps and never input as neutral poses.
"""
from faces import *
D=ROOT/'qa/parapet'

def landmarks(det,im,region):
    x0,y0,x1,y1=(np.array(region)*8/3).astype(int)
    a=im[y0:y1,x0:x1]
    r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(a,cv2.COLOR_BGR2RGB)))
    if not r.face_landmarks:return
    p=np.array([(x0+v.x*(x1-x0),y0+v.y*(y1-y0),v.z*(x1-x0)) for v in r.face_landmarks[0]])*.375
    blend={k.category_name:round(k.score,6) for k in r.face_blendshapes[0]}
    return dict(points=p.round(4).tolist(),blend=blend,T=r.facial_transformation_matrixes[0].tolist())

def region(n,j):
    if n==4:return (51,51 if j>34 else 187,365,492 if j<56 else 371)
    if n==7:return (5,17,405,529)
    if n==8:return (147,178,253,281)
    if n==9:return (28,27,374,406)
    if n==11:return (38,14,405,396)
    if n==13:return (146,148,281,295)
    if n==16:return (219,156,306,267)
    if n==19:return (50,252,160,369)
    if n==18:
        if j<18:return (137,240,287,394)
        if j<29:return (124,209,336,404)
        if j<39:return (127,136,405,411)
        return (94,0,405,542)
def record(det,n,cap):
    cap.set(cv2.CAP_PROP_POS_FRAMES,limits(n)[0]);frames=[]
    for j in range(1,121):
        ok,im=cap.read();assert ok
        sample=landmarks(det,im,region(n,j))
        if sample is None and n not in (13,16,18,19):
            sample=landmarks(det,im,(0,36,405,453))
        if sample is not None:frames.append(dict(frame=j,**sample))
    return frames

def main(shots):
    cv2.setNumThreads(2);D.mkdir(parents=True,exist_ok=True)
    source=cv2.VideoCapture(str(MASTER))
    with Face.create_from_options(options) as detector:
        for n in shots:
            p=D/f'track-{n}.json'
            if not p.exists():jput(p,record(detector,n,source))
            track=jget(p)
            print(n,len(track),'frames')
            rows=[]
            for r in track:
                v=np.array(r['points']);b=r['blend'];T=np.array(r['T'])
                norm=np.linalg.norm(v[33]-v[263])/.092
                gap=1000*np.linalg.norm(v[14]-v[13])/norm
                rows.append([r['frame'],*v[468,:2],*v[473,:2],*v[1,:2],*v[13,:2],*v[152,:2],
                    gap,(b['eyeBlinkLeft']+b['eyeBlinkRight'])*.5,b['jawOpen']])
            np.savetxt(D/f'track-{n}.csv',rows,fmt='%.5f',delimiter=',',header='frame,rx,ry,lx,ly,tipx,tipy,mx,my,cx,cy,gap,blink,jaw')
    source.release()
if __name__=='__main__':main(list(map(int,sys.argv[1:])) or [4,7,9])
