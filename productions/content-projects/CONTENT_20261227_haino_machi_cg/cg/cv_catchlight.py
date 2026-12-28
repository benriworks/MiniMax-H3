"""Measure the small high-contrast feature on each cornea, and light on the lower lid.
Track the same neighbourhood in the original and in C32 after grading.
"""
from cv_flare import *
from cv_glints import find_spots
from scipy.ndimage import gaussian_filter1d,gaussian_filter

def analyze(tag):
    source=tag=='source'
    p=np.load(CAST/'lucas_32.npz')
    iris=p['iris'].copy()
    if source:
        uv=p['uv'];path=MASTER
    else:
        uv=np.load(CAST/f'eyelid_32_{tag}.npz')['uv']
        iris[:,:,:2]+=np.stack([np.mean(uv[:,top+bot]-p['uv'][:,top+bot],1) for top,bot in EYES],1)
        path=clip(Cut(32,tag,54))[0]
    v=cv.VideoCapture(str(path))
    if source:assert v.set(cv.CAP_PROP_POS_FRAMES,CUTS[32].start)
    points=[];rim=[]
    for f in range(120):
        ok,img=v.read();assert ok
        gray=cv.cvtColor(img,cv.COLOR_BGR2GRAY)
        points.append(find_spots(gray,iris[f],uv[f]))
        both=[]
        for j,(top,bottom) in enumerate(EYES):
            # Sample parallel to the nine points of the tracked lower lid.
            x,y=uv[f,bottom].T
            u=np.linspace(0.,8.,27)
            m=np.interp(u,np.arange(9),x)
            z=np.interp(u,np.arange(9),y)
            r=iris[f,j,2]
            dy=np.linspace(-.196,.459,17)[:,None]*r
            a,b=np.broadcast_arrays(m,z+dy)
            grid=np.float32(np.stack([a,b],-1))
            stripe=cv.remap(gray,grid,None,cv.INTER_LINEAR).astype('f')
            light=stripe[2:11].max(0)-np.median(stripe[-5:],axis=0)
            both.append(np.maximum(light-12.,0.))
        rim.append(both)
    v.release()
    points=np.array(points);rim=np.array(rim)
    spec=np.zeros((120,2,3,5))
    for i in range(2):
        candidates=points[:,i]
        glint=(candidates[:,:,1]>.026)&(candidates[:,:,1]<.721)&(abs(candidates[:,:,0])<.545)&(candidates[:,:,4]>0)
        good=glint.any(1)
        stats=candidates[good,np.argmax(glint[good],axis=1),:5]
        print(tag,i,len(stats),np.round(np.median(stats,0),3))
        if not source:continue
        assert len(stats)>=55
        t=np.arange(120)
        pos=np.stack([np.interp(t,t[good],a) for a in stats.T],1)
        pos[:,4]*=.47+.53*good
        pos=gaussian_filter1d(pos,1.477,axis=0)
        pos[7:13,4]=0.
        spec[:,i,0]=pos
        # The second reflection is elongated by the edge of the window.
        spec[:,i,1]=pos*np.array([1.,.721,.547,.391,.324])+[.319,.062,0.,0.,0.]
        spec[:,i,2]=pos*np.array([1.,.852,.419,.374,.239])+[-.246,-.056,0.,0.,0.]
    strength=gaussian_filter(rim,[1.07,0,.73])
    if source:
        dst=CAST/'window_track_32.npz'
        if dst.is_file():
            result=np.load(dst)
            assert np.allclose(result['reflections'],spec) and np.allclose(result['rim'],strength)
        else:np.savez_compressed(dst,reflections=spec,rim=strength,source=sha(path),points=points)
    else:
        np.savez_compressed(OUT/(tag+'-eyes.npz'),reflections=points,rim=strength)
        ref=np.load(CAST/'window_track_32.npz')
        print('Rim brightness above cheek',np.percentile(ref['rim'],[50,90,99]).round(2),np.percentile(strength,[50,90,99]).round(2))
if __name__=='__main__':
    for name in sys.argv[1:]:analyze(name)
