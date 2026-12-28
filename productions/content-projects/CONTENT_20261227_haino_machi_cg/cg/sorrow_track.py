"""Measure the timing of a reaction. Store photogrammetry on the production volume only.
Use the face measurement interpreter. Only the proportions of the inner face drive controls.
"""
from faces import *
def sample(cap,detector):
    s=[]
    roi=(215,206,864,946)
    for f in range(1,121):
        if hasattr(cap,'read'):
            valid,im=cap.read()
            assert valid
        else:im=cv2.imread(str(cap/f'{f:04}.png'))
        x,y,right,bot=roi
        rgb=cv2.cvtColor(im[y:bot,x:right],cv2.COLOR_BGR2RGB)
        r=detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb))
        if not r.face_landmarks:
            print('no measurement',f);continue
        pts=np.array([(x+v.x*(right-x),y+v.y*(bot-y),v.z*(right-x)) for v in r.face_landmarks[0]])
        T=r.facial_transformation_matrixes[0]
        bm={k.category_name:k.score for k in r.face_blendshapes[0]}
        s.append(dict(frame=f,points=pts.tolist(),blend=bm,T=T.tolist()))
    return s

def numerical(data):
    rows=[]
    for el in data:
        p=np.array(el['points']);b=el['blend']
        eye=np.mean(p[[33,133,362,263]],axis=0)[:2]
        xs=np.linalg.norm((p[33]-p[263])[:2])/.092
        def z(a,b):
            return round(1000*(p[a,1]-p[b,1])/xs,2)
        rows.append([el['frame'],*eye,p[13,1],p[152,1],xs,
                z(14,13),.5*(z(145,159)+z(374,386)),(p[291,0]-p[61,0])*1000/xs,
                .5*(z(13,61)+z(14,291)),.5*(z(133,107)+z(362,336)),
                .5*(z(468,133)+z(473,362)),*[(b[k+'Left']+b[k+'Right'])*.5 for k in ['eyeLookDown','eyeBlink','browDown','mouthPress']],
                b['browInnerUp'],b['jawOpen']])
    return np.array(rows)
def main(args):
    src=ROOT/'qa/sorrow';src.mkdir(exist_ok=True,parents=True)
    cv2.setNumThreads(2)
    for tag in args:
        print(tag,flush=True)
        path=src/(tag+'.json')
        if not path.is_file():
            if tag=='reference':
                cap=cv2.VideoCapture(str(MASTER))
                cap.set(cv2.CAP_PROP_POS_FRAMES,limits(22)[0])
            else:
                cap=FRAMES/tag/'22'
            with Face.create_from_options(options) as detector:measures=sample(cap,detector)
            if hasattr(cap,'release'):cap.release()
            jput(path,measures)
        a=numerical(jget(path))
        header='frame,ex,ey,mouth,chin,scale,lipGap,eyeGap,lipSpan,lipCurl,innerBrow,gaze,lookDown,blink,browDown,mouthPress,browUp,jaw'
        np.savetxt(src/(tag+'.csv'),a,fmt='%.5f',delimiter=',',header=header)
        print(header,len(a))
        print(a[::11].round(2))
if __name__=='__main__':main(sys.argv[1:] or ['reference'])
