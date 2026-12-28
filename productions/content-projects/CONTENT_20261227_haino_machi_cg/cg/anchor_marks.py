"""C19. Derive acting beats and rounded speech shapes from the 120 observed poses."""
from config import *
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d
import numpy as np
def measure():
    track=jget(ROOT/'qa/parapet/track-19.json')
    assert [k['frame'] for k in track]==list(range(1,121))
    matrix=np.array([k['T'] for k in track])[:,:3,:3]
    coords=np.array([[1,0,0],[0,0,-1],[0,1,0]])
    diff=Rotation.from_matrix(coords@(matrix@matrix[0].T)@coords.T).as_euler('xyz',degrees=True)
    pts=np.array([k['points'] for k in track])[:,:,:2]
    eye=pts[:,[468,473]].mean(axis=1)
    width=np.linalg.norm(pts[:,61]-pts[:,291],axis=1)
    gap=np.linalg.norm(pts[:,13]-pts[:,14],axis=1)
    blink=np.array([.5*(k['blend']['eyeBlinkLeft']+k['blend']['eyeBlinkRight']) for k in track])
    lift=np.interp(np.arange(1,121),[1,109,110,111,112,113,114,115,116,117,118,119,120],[0,0,.013,.047,.148,.307,.509,.68,.823,.943,1.,1.,.941])
    crease=pts[:,[13,14]].mean(axis=1)
    smile=pts[:,[61,291],1].mean(axis=1)-crease[:,1]
    smooth=lambda a,r:gaussian_filter1d(a,r,axis=0,mode='nearest')
    # Camera centre and jaw landmarks contain the tiny nod and the final return.
    poses=smooth(np.c_[diff,eye],.845)
    poses[:,0]*=1.085
    blink=np.clip((blink-.051)*1.42,0,1)
    keys=np.c_[poses,smooth(np.c_[gap,width,smile,blink],.468),lift]
    path=SOURCE/'bulletin.json'
    jput(path,dict(source='19',keys=keys.round(6).tolist()))
    print('Ranges',np.round([keys.min(axis=0),keys.max(axis=0)],2))
    print('Blinks at',np.nonzero(blink>.43)[0]+1)
    print('Lift begins',1+int(np.nonzero(lift>.01)[0][0]))
if __name__=='__main__':measure()
