"""Collect body-joint evidence from the original local master. No external inference."""
from config import *
import numpy as np
import mediapipe as mp
from mediapipe.tasks.python import vision
import cv2 as cv

MODEL=CACHE/'mp'/'pose_landmarker_heavy.task'
POSE=vision.PoseLandmarker
def landmarks(landmarks,w,h,x=0,y=0):
    return [[p.x*w+x,p.y*h+y,p.z*w,float(p.visibility),float(p.presence)] for p in landmarks]
def track(shots,crop=False):
    opt=vision.PoseLandmarkerOptions(base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL)),
        running_mode=vision.RunningMode.IMAGE,num_poses=1,min_pose_detection_confidence=.24,
        min_pose_presence_confidence=.33,min_tracking_confidence=.38)
    cv.setNumThreads(2)
    src=cv.VideoCapture(str(MASTER))
    with POSE.create_from_options(opt) as detector:
        for n in shots:
            where=ROOT/'qa/parapet'/(f'pose{n}-roof.npz' if crop else f'pose{n}.npz')
            if where.is_file():continue
            start,stop=limits(n)
            src.set(1,start)
            rows=[];world=[]
            for f in range(1,stop-start+1):
                ok,im=src.read();assert ok
                x,y,w,h=(0,0,1080,1920)
                if n==26:x,y,w,h=120,133,840,1352
                if n==8 and crop:x,y,w,h=319,439,454,741
                if n==23 and crop:x,y,w,h=434,802,646,1118
                target=cv.cvtColor(im[y:y+h,x:x+w],cv.COLOR_BGR2RGB)
                t=detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=target))
                if t.pose_landmarks:
                    rows.append(landmarks(t.pose_landmarks[0],w*.375,h*.375,x*.375,y*.375))
                    world.append(landmarks(t.pose_world_landmarks[0],1,1))
                else:
                    rows.append(np.full((33,5),np.nan))
                    world.append(np.full((33,5),np.nan))
            a=np.array(rows)
            np.savez_compressed(where,screen=a,world=np.array(world),model_hash=np.array(sha(MODEL)))
            print(n,len(a),len(a)-np.isnan(a[:,0,0]).sum(),'present',where.name,flush=True)
    src.release()
if __name__=='__main__':track([int(n) for n in sys.argv[1:] if n!='--roof'],'--roof' in sys.argv)
