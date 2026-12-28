"""Fit a fixed scalar pigment layer to the respirator of C29.

Run under Blender to project the bridge patch at several head angles. Run
under the OpenCV host to reject occlusions and estimate its diffuse falloff.
Texture coordinates are material-space vertices, not a video plate. The
animated reflection on both corneas is handled separately by amber.py.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
import numpy as np

def slew(x,start,end):
    p=np.clip((x-start)/(end-start),0.,1.)
    return p*p*(3.-2.*p)
CAST=CACHE/'cast'


def read(tag):
    import bpy
    scene=BUILD/tag/'29.blend'
    bpy.ops.wm.open_mainfile(filepath=str(scene),use_scripts=False,load_ui=False)
    s=bpy.context.scene
    cam=s.camera
    shell=s.objects['Compressed silicone • bridge']
    co=np.asarray([v.co[:] for v in shell.data.vertices]).reshape(-1,122,3)
    frames=[1,7,15,23,27,33,40,48,52,57,61,68,73,79,86,92,99,103,107,114,120]
    uv=[]
    for frame in frames:
        s.frame_set(frame)
        camera=np.asarray(cam.matrix_world.inverted()@shell.matrix_world)
        xyz=co@camera[:3,:3].T+camera[:3,3]
        ray=xyz[:,:,:2]/(-xyz[:,:,2:])
        fr=np.asarray([tuple(q) for q in cam.data.view_frame(scene=s)])
        fr=fr[:,:2]/-fr[:,2:3]
        fraction=(ray-fr.min(0))/(fr.max(0)-fr.min(0))
        xy=fraction*[1080.,-1920.]+[0.,1920.]
        uv.append(xy)
    out=CAST/f'{tag}_projection.npz'
    if out.exists():raise FileExistsError(out)
    np.savez_compressed(out,co=co,f=frames,uv=np.float32(uv),sha=sha(scene))
    print('Projected',co.shape,len(frames),'frames',flush=True)


def tone(tag):
    import cv2 as cv
    maps=np.load(CAST/f'{tag}_projection.npz')
    co=maps['co']
    x,y,z=co.transpose(2,0,1)
    cap=cv.VideoCapture(str(MASTER))
    count=limits(29)[0]
    assert cap.set(cv.CAP_PROP_POS_FRAMES,count)
    pixels=[]
    for n in range(1,121):
        assert cap.grab()
        if n not in maps['f']:continue
        ok,im=cap.retrieve()
        assert ok and im.shape[:2]==(1920,1080)
        index=len(pixels)
        uv=maps['uv'][index]
        smooth=cv.GaussianBlur(im,(9,9),2.17)
        rgb=cv.remap(smooth,uv,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        pixels.append(rgb)
    cap.release()
    bgr=np.float32(pixels)
    gray=bgr@np.float32([.111,.682,.207])
    chroma=bgr[:,:,:,0]-bgr[:,:,:,2]
    # Ignore the far half, skin and straps. Roll the projection out at
    # the perimeter of the shell, well before the break at the filter seat.
    brightness=np.median(gray,axis=0)
    spread=np.median(abs(gray-brightness),axis=0)
    depth=slew(-y,.006,.031)
    rim=np.hypot((abs(x)-.024)/.01391,(z+.02341)/.0156)
    valid=slew(np.median(chroma,axis=0),6.,21.)*slew(spread,12.,3.)*depth
    valid*=slew(z,-.024,-.011)*slew(z,.04861,.0464)*slew(rim,1.,1.227)
    valid*=slew(abs(x),.045,.036)
    field=np.interp(brightness,[3,18,33,47,67,90,113,135,167,225],
                    [.02,.116,.161,.244,.369,.539,.748,.899,.982,1.])
    # Keep individual material variations, remove high-frequency codec noise.
    field=.703*field+.297*cv.GaussianBlur(field,(3,3),.821)
    valid=cv.GaussianBlur(valid,(3,3),.811)
    print('Used',len(pixels),'samples,',int((valid>.5).sum()),'vertices, spread',
          round(float(np.median(spread[valid>.5])),2),'levels')
    assert (valid>.5).sum()>510
    out=CAST/f'{tag}_pigment.npz'
    if out.exists():raise FileExistsError(out)
    np.savez_compressed(out,w=np.float32(valid),value=np.float32(field),co=np.float32(co),
                        footage=sha(MASTER),scene=maps['sha'],cv=cv.__version__)


def tint(a,Q,mix):
    pigment=np.load(CAST/'signal4_pigment.npz')
    assert np.max(np.abs(Q-pigment['co']))<.000001
    fac=.847*pigment['w']
    result=mix+(pigment['value']-mix)*fac
    if a.edition not in ('signal3','signal4','signal5'):
        x,y,z=Q.transpose(2,0,1)
        result-=.057*np.exp(-(x/.00465)**2)*slew(z,.0,.018)*slew(-y,.006,.031)
        result+=.032*np.exp(-((abs(x)-.00649)/.00481)**2)*slew(z,.006,.017)*slew(-y,.006,.031)
        result-=.042*np.exp(-((z+.009)/.0068)**2)*np.exp(-(x/.00811)**2)
    return result

if __name__=='__main__':
    if '--' in sys.argv:read(sys.argv[-1])
    else:tone(sys.argv[-1])
