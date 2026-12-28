"""Pose both rubber gloves against the container, then fix hand-to-drum coordinates."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from anatomy import *
from pail import PROFILE,SCALE
from switch_probe import samples
from config import SOURCE,jput
Set.start(27)
bpy.context.scene.frame_set(1)
out={}
for side in (-1,1):
    upper=side<0
    hand=Hand(side,None,'doctor',True)
    size=1.049 if upper else 1.073
    hand.root.scale=(SCALE*size,)*3
    q=fingers_along((-.084,.021,1),(-1,0,0)) if upper else fingers_along((-.061,-.411,1),(.98,.161,-.036))
    curl=[.632,.634,.62,.594,.459] if upper else [.088,.096,.101,.113,.193]
    origin=np.array([-.282,-.017,.108] if upper else [.251,.031,-.107])
    hand.pose(1,origin,q,curl,.086)
    bpy.context.scene.frame_set(1)
    dg=bpy.context.evaluated_depsgraph_get()
    def pts(o):
        return np.concatenate([samples(u,dg,Matrix.Identity(4))*.001 for u in o.children_recursive if u.type=='MESH'])
    a=pts(hand.root)
    middle=pts(hand.fingers[1][0])
    co=np.array(PROFILE)
    def clearance(dx):
        x,y,z=a.T
        r=np.interp(z,*co.T,right=0)
        return np.maximum(np.hypot(x+dx,y)-r,-z).min()
    low=-.11;high=.11
    for step in range(42):
        u=.5*(low+high)
        if clearance(u*side)<(.0043 if upper else .00068):low=u
        else:high=u
    dx=high*side
    origin[0]+=dx
    a[:,0]+=dx;middle[:,0]+=dx
    spec=dict(size=size,wrist=origin.tolist(),quat=list(q),curl=curl,spread=.086,knuckles=middle.mean(0).tolist())
    if upper:
        # Pass a transverse oval-section handle through the grip.
        core=a[np.abs(a[:,1])<.087][:,[0,2]]
        options=[]
        for x in np.linspace(-.263,-.215,33):
            for z in np.linspace(.142,.23,57):
                d=np.sqrt(((core-[x,z])**2).sum(axis=1)).min()
                value=min(.017,d)-2.41*max(.0,d-.017)-.531*abs(x+.235)-.271*abs(z-.197)
                options.append((value,x,z,d))
        _,x,z,d=max(options)
        spec['handle']=[x,z,min(.019,d-.00057)]
    print('SIDE',side,spec,'surface mm',round(clearance(0)*1000,4))
    print('tip bounds',np.round(a.min(0),4),np.round(a.max(0),4))
    out[str(side)]=spec
jput(SOURCE/'grip27.json',out)
