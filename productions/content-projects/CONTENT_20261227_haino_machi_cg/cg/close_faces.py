"""Measure the original fleeing man's features closer to camera than the crowd plate."""
from faces import *
import subprocess
def measure_runner():
    pic=SOURCE/'run_near.png'
    if not pic.exists():
        subprocess.run(['ffmpeg','-v','error','-ss','86.35','-i',str(MASTER),'-frames:v','1','-an',str(pic)],check=True)
    rgb=cv2.cvtColor(cv2.imread(str(pic)),cv2.COLOR_BGR2RGB)
    h,w=rgb.shape[:2]
    x0,y0,x1,y1=410,553,837,1018
    with Face.create_from_options(options) as detector:
        r=detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb[y0:y1,x0:x1].copy()))
        if not r.face_landmarks:raise RuntimeError('missing eyes')
        pts=np.array([(x0+v.x*(x1-x0),y0+v.y*(y1-y0),v.z*(x1-x0)) for v in r.face_landmarks[0]])
        print(pts[[10,468,473,1,33,152,13,14],:])
        jput(SOURCE/'near_face.json',dict(runner=dict(file=pic.name,cache=True,pts=pts.tolist(),sha=sha(pic),
            width=w,height=h,T=r.facial_transformation_matrixes[0].tolist())))
if __name__=='__main__':measure_runner()
