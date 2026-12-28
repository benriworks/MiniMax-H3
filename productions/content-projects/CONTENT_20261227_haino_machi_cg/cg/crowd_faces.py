"""Face measurements of two secondary characters from the user's arcade master artwork."""
from faces import *
def additional():
    cast={}
    pic=MEDIA/'plates/s3-v01/3-6-silhouettes-b.png'
    rgb=cv2.cvtColor(cv2.imread(str(pic)),cv2.COLOR_BGR2RGB)
    h,w=rgb.shape[:2]
    settings=vision.FaceLandmarkerOptions(base_options=mp.tasks.BaseOptions(model_asset_path=str(model)),
        num_faces=1,min_face_detection_confidence=.17,min_face_presence_confidence=.27,output_facial_transformation_matrixes=True)
    with Face.create_from_options(settings) as detector:
        for row in [('runner',166,271,62),('sick',66,278,53),('sick2',282,280,58)]:
            tag,x,y,d=row
            x=x*w/344;y=y*h/616
            for fac in [1.,.84,1.25,.72,1.45]:
                rad=.5*d*fac*w/344
                a,b,c,e=map(round,[x-rad,y-rad,x+rad,y+rad])
                crop=rgb[b:e,a:c].copy()
                r=detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=crop))
                if not r.face_landmarks:continue
                pts=np.array([(a+v.x*(c-a),b+v.y*(e-b),v.z*(c-a)) for v in r.face_landmarks[0]])
                ratio=np.linalg.norm(pts[10]-pts[152])/np.linalg.norm(pts[473]-pts[468])
                print(tag,fac,ratio,pts[[468,473,10,152],:2])
                if not 1.87<ratio<3.45 or abs(pts[[468,473],0].mean()-x)>d*.22*w/344:continue
                cast[tag]=dict(file=pic.relative_to(MEDIA).as_posix(),width=w,height=h,pts=pts.tolist(),sha=sha(pic),
                    T=r.facial_transformation_matrixes[0].tolist());break
    jput(SOURCE/'extra_faces.json',cast)
    print(list(cast))
if __name__=='__main__':additional()
