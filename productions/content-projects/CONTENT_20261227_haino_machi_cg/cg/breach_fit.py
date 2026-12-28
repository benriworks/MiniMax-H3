"""Estimate the reveal lens, head paths and the sizes of each stairwell return.
The perpendicular view and oblique pickup use different hinge sides in the source.
This is an art-direction fit. It need not describe a single real location.
"""
import numpy as np
from scipy.optimize import least_squares
from config import *

def proj(p,cp,keep=False):
    x,y,z,a,t,l=cp
    a,t=np.radians([a,t])
    dx,dy,dz=np.asarray(p).T-np.array([x,y,z])[:,None]
    u,v=dx*np.cos(a)-dy*np.sin(a),dx*np.sin(a)+dy*np.cos(a)
    h,d=dz*np.cos(t)-v*np.sin(t),v*np.cos(t)+dz*np.sin(t)
    pts=np.column_stack([135+u*l/d,240-h*l/d])
    return (pts,d) if keep else pts
def report():
    ref=np.array([
      [(22,58),(205,101),(62,125),(143,140),(222,131),(119,164),(107,327),(3,307),(264,304),(81,197),(185,201)],
      [(1,21),(215,85),(47,106),(141,125),(238,114),(118,158),(93,359),(-4,337),(260,325),(77,177),(197,184)]])
    weights=np.array([1,1,1,1,1,1,.7,.39,.44,1,1])
    def err(p,full=False):
        c0,c1=p[:6],p[6:12]
        left,right,H,ang,xbulb,ybulb,zbulb,xwall,ywall,zwall=p[12:22]
        vals=[]
        for i,c in enumerate((c0,c1)):
            a=np.radians(ang)
            xa,ya,xb,yb=p[22+i*4:26+i*4]
            geometry=[(-left,-.137,H),(right,-.137,H),(-.516,-.025,2.14),(.516,-.025,2.14),
                    (.516-np.cos(a)*1.032,-.046-np.sin(a)*1.032,2.129),
                    (xbulb,ybulb,zbulb),(xwall,ywall,zwall),(xwall,ywall+1,zwall),
                    (xwall+1,ywall,zwall),(xa,ya,1.628),(xb,yb,1.633)]
            pts,d=proj(geometry,c,True)
            out=pts-ref[i]
            # Undistorted parapet edges determine their own intersection with the frame.
            for j in (7,8):
                out[j,0]=0
                out[j,1]=pts[6,1]+(ref[i,j,0]-pts[6,0])*(pts[j,1]-pts[6,1])/(pts[j,0]-pts[6,0])-ref[i,j,1]
            W=c[5]*.255/d[-2:]
            if full:print(pts.round(1),'width',W.round(2))
            vals.extend((out*weights[:,None]).ravel())
            vals.extend((W-np.array([[43,37],[64,51]])[i])*1.03)
            vals.append((240+c[5]*np.tan(np.radians(c[4]))-231)*.44)
        vals.extend((p[6:12]-p[:6]-[.17,.24,0,0,0,0])*[12,12,36,4,1,.047])
        vals.extend(((p[12:22]-[.826,.987,2.774,109,.418,.324,1.842,-1.13,-2.16,.886])*[12,13,9,.209,18,9,12,4,5,11]))
        vals.extend(((p[22:26]-[-.243,-1.08,.298,-.734])*[5,5,5,5]))
        vals.extend(((p[26:30]-p[22:26]+[.153,.24,.153,.24])*[4,5,4,5]))
        return np.array(vals)
    init=np.array([-3.44,-3.98,1.416,44,-1,604,-3.3,-3.76,1.422,44,-1,634,.961,.962,2.8,111,.374,.428,1.866,-1.53,-2.38,.911,-.53,-1.56,.076,-1.02,-.85,-2.,-.264,-1.45])
    lo=np.array([-np.inf]*30);lo[15]=80;lo[17]=.23
    v=least_squares(err,init,max_nfev=3000,bounds=(lo,np.inf)).x
    print(v.round(5));print(np.std(err(v,True)))
    return v
if __name__=='__main__':report()
