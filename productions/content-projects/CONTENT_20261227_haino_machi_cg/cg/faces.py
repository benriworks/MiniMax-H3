"""Local landmark measurement of the original fictional cast. No network services."""
from config import *
import numpy as np
import mediapipe as mp
from mediapipe.tasks.python import vision
import cv2
Face=vision.FaceLandmarker
C=vision.FaceLandmarksConnections
model=Path(sys.prefix)/'models/face_landmarker.task'
options=vision.FaceLandmarkerOptions(base_options=mp.tasks.BaseOptions(model_asset_path=str(model)),
    num_faces=1,min_face_detection_confidence=.32,min_face_presence_confidence=.38,
    output_face_blendshapes=True,output_facial_transformation_matrixes=True)
paths={'nagi':('character/v01/nagi-face-adopted.png',0,0,1,1),
       'doctor':('plates/s4-v01/sheet-scientist.png',.669,0,1,.81),
       'anchor':('plates/s3-v01/3-7-anchor.png',.066,.319,.537,.60)}
def measure():
    edges=C.FACE_LANDMARKS_TESSELATION
    faces=[]
    for i in range(0,len(edges),3):
        tri=edges[i:i+3]
        assert len({a.start for a in tri})==3
        faces.append([a.start for a in tri])
    eids=lambda l:[s.start for s in l]+[s.end for s in l]
    out={'faces':faces,'rim':sorted(set(eids(C.FACE_LANDMARKS_FACE_OVAL))),
        'eyes':sorted(set(eids(C.FACE_LANDMARKS_RIGHT_EYE+C.FACE_LANDMARKS_LEFT_EYE))),
        'lips':sorted(set(eids(C.FACE_LANDMARKS_LIPS))),'model_sha':sha(model)}
    with Face.create_from_options(options) as detector:
        for person,(name,x0,y0,x1,y1) in paths.items():
            p=MEDIA/name
            rgb=cv2.cvtColor(cv2.imread(str(p)),cv2.COLOR_BGR2RGB)
            h,w=rgb.shape[:2]
            a,b,c,d=map(int,(x0*w,y0*h,x1*w,y1*h))
            r=detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb[b:d,a:c].copy()))
            if not r.face_landmarks:
                print('no face',person);continue
            pts=np.array([(a+v.x*(c-a),b+v.y*(d-b),v.z*(c-a)) for v in r.face_landmarks[0]])
            print(person,w,h,'\n',[(i,pts[i].round(1).tolist()) for i in (1,10,33,263,152,234,454,468,473,13,14,61,291)])
            out[person]={'file':name,'width':w,'height':h,'pts':pts.tolist(),'sha':sha(p),
                'T':r.facial_transformation_matrixes[0].tolist()}
    jput(SOURCE/'faces.json',out)
    assert all(k in out for k in paths)
if __name__=='__main__':measure()
