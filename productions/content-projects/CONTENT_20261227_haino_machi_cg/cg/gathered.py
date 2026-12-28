"""Knit compression from the swept knee surface of the two-camera performance."""
from config import *
from wet_fold import D,smooth,unit,dot
import numpy as np
import sys
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,maximum_filter

def envelope(cut,cloth,join,ease):
    d=np.load(D/f'shirt_{cut}_joint6.npz')
    base=d['rows']*1000.
    loops=np.linspace(0.,27.,109)
    p=CubicSpline(np.arange(len(base)),base)(loops)
    q=CubicSpline(np.arange(49),np.concatenate([p,p[:,:1]],1),axis=1,bc_type='periodic')(np.arange(96)*.5)
    z=q[...,2]
    v=q[...,:2]
    R=np.linalg.norm(v,axis=-1)
    x,y=v.transpose(2,0,1)
    a=np.arctan2(y,x)
    side=np.cos(a)
    around=np.sin(a)
    edge=smooth(z,-3.,84.)*smooth(z,442.,312.)
    flank=np.sin(3*a+.003*z)*.41+np.sin(a-.006*z)*.51
    width=smooth(z,467.,334.)*smooth(z,109.,.0)
    # Allow the lower knit to overlap the sewn waistband. Continue the
    # cloth grain under the flexed arm with a sequence of asymmetric tucks.
    d0=4.63*np.cos(5*a-.006*z)*smooth(z,74.,24.)+11.43*width
    d0+=edge*(5.47+2.387*np.cos(4*a-.017*z))
    for i,(where,tilt,reach,span,size) in enumerate([
        (37,6,7,6,4.6),(58,14,11,6.4,6.17),(88,-26,11,9.3,8.1),(117,-28,23,8.7,7.67),
        (137,41,26,10.3,8.27),(168,57,18,10.7,7.93),(197,-42,31,9.19,6.57),
        (238,-71,18,11.4,6.24),(289,-58,19,10.64,4.17),(334,72,18,9.7,3.85)]):
        t=(z-where-tilt*np.sin(a-.27*i)-reach*flank-6.1*np.cos(3*a+.74*i))/span
        weight=(.45+.466*np.cos(2*a+.82*i)+.223*np.sin(a-.311*i))
        d0+=size*(.73*np.exp(-((t-1.637)/1.726)**2)-1.03*np.exp(-t*t))*weight
    d0*=smooth(z,471.,301.)
    if join:
        # The rear of the prop grazes the front panel as she leans.
        pressure=smooth(-around,.03,.753)*smooth(z,187.,285.)*smooth(z,491.,429.)
        d0-=pressure*(join+.741*np.maximum(d0,0.))
    if ease:
        # Let the back and side seams fall away from the waist while
        # leaving clearance for the forearms at the front.
        spread=smooth(z,15.,94.)*smooth(z,418.,306.)
        drape=spread*(.81+.148*np.cos(2.314*a+.015*z))
        room=(.11+.891*smooth(around,-.44,.64))*(.671+.329*abs(side))
        d0+=ease*(drape*room+.51*width*smooth(around,-.379,.15))
        d0+=1.38*spread*np.sin(3*a-z*.016)
    r=R+d0
    fixed=np.stack([np.cos(a)*r,np.sin(a)*r,z],-1)
    m=np.linalg.inv(d['body'])
    lengths=cloth['rows']
    mid=np.transpose(np.array([cloth['p'+str(cut)+c][:,lengths>=219.] for c in 'LR']),(1,0,2,3,4))
    guide=mid.reshape(120,-1,3)*1000.
    cloud=guide@m[:,:3,:3].transpose(0,2,1)+m[:,None,:3,3]*1000.
    heights=np.repeat(lengths[lengths>=219.],mid.shape[3])
    heights=np.tile(heights,2)
    cost=np.maximum(255.-heights,0.)*.86
    return fixed,a,r,z,cloud,cost

def gather(cut,style,gap,join,ease):
    base,angle,r,z,other,cost=envelope(cut,style,join,ease)
    start=np.broadcast_to(base,(120,*base.shape)).copy()
    a=angle.reshape(-1)
    p=z.ravel()
    radius=r.ravel()
    search=unit(np.array([np.cos(a),np.sin(a)]).T)
    Q=np.array([search[:,0]*124.,search[:,1]*124.,p]).T
    threshold=np.zeros((120,len(a)))
    # In angle-height coordinates find the minimum radial room left by
    # the two legs. Convert the contacts to a softly padded drape.
    for i,u in enumerate(other):
        k=(u[:,2]>6.)&(u[:,2]<421.)&(np.linalg.norm(u[:,:2],axis=1)<226.)
        if k.sum()<8:continue
        axis=unit(u[k,:2])
        q=np.column_stack([axis*124.,u[k,2]])
        base_r=np.linalg.norm(u[k,:2],axis=1)+cost[k]
        tree=cKDTree(q)
        radius_limit=35.
        v,idx=tree.query(Q,k=13,distance_upper_bound=radius_limit)
        safe=np.r_[base_r,1000.]
        h=safe[idx]+np.minimum(v,radius_limit)**2*.023
        stop=np.maximum(h.min(1)-gap,radius*.552)
        limit=np.logaddexp(0.,(radius-stop)/2.71)*2.71
        threshold[i]=limit*smooth(p,15.,113.)*smooth(p,453.,380.)
    th=threshold.reshape(len(start),*angle.shape)
    guard=maximum_filter(th,size=(1,3,3),mode=('nearest','nearest','wrap'))
    g=gaussian_filter(.35*th+.65*guard,(1.14,1.566,1.873),mode=('nearest','nearest','wrap'))
    w=gaussian_filter(np.maximum(g,th),(0.64,.781,1.161),mode=('nearest','nearest','wrap'))
    end=np.minimum(r*.473,w*1.021)
    start[...,:2]*=(1.-end/r)[...,None]
    print('KNIT',cut,'compression',np.percentile(end,[50,85,98,100]).round(2),'min radius',np.min(r-end).round(2),flush=True)
    return start*.001

def solve(tag,fold,gap=12.6,join=0.,ease=0.):
    file=D/f'knit_{tag}.npz';s=D/f'trouser_{fold}.npz'
    if file.exists():raise FileExistsError(file)
    a=np.load(s)
    result=dict(fold=fold,sha=sha(s),source=a['source'],gap=gap)
    for cut in (31,32):
        result['v'+str(cut)]=np.float32(gather(cut,a,gap,join,ease))
    np.savez(file,**result)
if __name__=='__main__':solve(*sys.argv[1:3],*map(float,sys.argv[3:]))
