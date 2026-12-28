"""Corrective sleeve folds around the right elbow in the hood release."""
import numpy as np
from scipy.ndimage import gaussian_filter1d,gaussian_filter

def unit(x):return x/max(np.linalg.norm(x),1e-8)
def proj(x,k):return (x*k).sum(-1)
def ramp(a,b,x):
    h=np.clip((x-a)/(b-a),0.,1.)
    return h*h*(3.-2.*h)
def elbow(p,frame):
    if frame<40:return
    k=np.arange(202)[:,None]
    # During the first upward sweep, the small underarm pleat can fold
    # through itself. Smooth only its interior, never the sewn perimeter.
    if 40<frame<51:
        fall=ramp(40.,45.,frame)*ramp(51.,46.,frame)
        weight=ramp(2.,8.,k)*ramp(24.,14.,k)
        angle=np.arange(48)[None,:]
        dist=np.abs((angle-42+24)%48-24)
        core=ramp(11.,4.,dist)
        target=gaussian_filter1d(p,2.8,axis=0,mode='nearest')
        p+=(target-p)*(fall*weight*core)[...,None]
    c=p.mean(1)
    # The bend plane bisects the two limb axes. A garment tucked between
    # the arm and forearm can approach the crease but cannot double through it.
    upper=unit(c[76]-c[39]);lower=unit(c[151]-c[106])
    axis=unit(upper+lower)
    bisector=unit(upper-lower)
    bend=proj(upper,bisector)
    gain=ramp(.58,.823,bend)*ramp(39,43,frame)
    if gain<1.e-4:return
    mid=c[85]
    t=proj(p-mid,axis)
    u=proj(p-mid,bisector)
    index=k-85.
    # Blend gathered cloth on both sides of the crease. The slope stays
    # positive even for a very tight angle. Keep the outside elbow round.
    q=np.abs(index)
    side=np.sign(index)
    longitudinal=q*.000085
    surface=np.tanh(q/8.)
    d=t*side-longitudinal
    limit=.5*(d+np.sqrt(d*d+(.0052*surface)**2))+longitudinal
    diff=(side*limit-t)
    diff*=ramp(.044,.001,u)*ramp(84.,60.,q)
    delta=gaussian_filter(diff,(2.45,.9),mode=['nearest','wrap'])
    p+=axis*delta[...,None]*gain
    # Compress across the inside instead of forming a sharp, dark V.
    # Preserve a shallow ridge on the lateral border.
    k1=ramp(.031,-.014,u)*ramp(61.,42.,q)
    z=gaussian_filter1d(p,7.,axis=0,mode='nearest')
    p+=(z-p)*gain*k1[...,None]*.97
