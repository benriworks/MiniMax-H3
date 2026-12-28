"""A single rigid transform for the switch and his grip when he raises it."""
from cv_pendant import *
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
from itertools import product

def cyc(x,a,b):
    r=np.clip((x-a)/(b-a),0.,1.);return r*r*(3.-2.*r)

def fit(label,version,slant=1.):
    dst=CAST/f'controller_pose_{version}.npz'
    if not version.isalnum() or dst.exists():raise ValueError(dst)
    p=CAST/'controller_chemE.npz'
    a=np.load(p);data=np.load(future(label))
    assert str(a['scene'])==sha(BUILD/'chemE'/'30.blend')
    first=61
    C=a['projection']
    body=a['frames'][:,0];palm=a['frames'][:,1]
    desk=a['table']
    frame=np.arange(1,121)
    f=frame[first:]
    N=len(f)
    plate=project(C@body,PLATE)
    mark=np.zeros((120,2))
    mark[data['frames']-1]=data['centres']
    # Observed turning points of the dark end plate, in degrees. The final
    # long edge falls to the right of the screw as the hand turns inward.
    ang=np.deg2rad(PchipInterpolator([89,93,96,100,104,108,112,117,120],[9.,5.,1.16,2.3,4.27,8.1,7.86,6.68,6.83])(np.clip(frame,89,120)))
    across=np.c_[np.cos(ang),np.sin(ang)]
    back=plate[:,5]-plate[:,0]
    t=cyc(frame,98,114)[:,None]*slant
    target=back*(1-t)+t*[78.7,155.9]
    # During pickup the box lies on the metal desk. Keep it rigid and at the
    # same height. Sliding starts only after the fingers have closed around it.
    floor=np.array(list(product([-.036,.036],[-.063,.063],[-.017])))
    case=np.array(list(product([-.038875,.03854],[-.0675,.0675],[-.0145,.0165])))
    vv=np.vstack([floor,case])
    red=data['red']
    wrist=(np.linalg.inv(body)@palm)[:,:3,3]
    f0=np.array([.00641,-.00714,.0,.0,.0,.0])
    norm=np.array([.016,.024,.017,.077,.095,.078])
    def motion(x):
        u=np.vstack([np.tile(f0,(first,1)),x.reshape(-1,6)*norm])
        u[:,2]*=cyc(frame,80.,84.)
        u[:,3:]*=cyc(frame,80.,90.)[:,None]
        mat=body.copy()
        mat[:,:3,:3]=Rotation.from_rotvec(u[:,3:]).as_matrix()@body[:,:3,:3]
        mat[:,:3,3]+=u[:,:3]
        return mat
    def score(x,pattern=False):
        mat=motion(x)
        proj=project(C@mat,PLATE)
        shift=proj[:,0]-mark
        screw=cyc(frame,88.,91.)[:,None]
        residual=shift*screw/1.79
        q=proj[:,3]-proj[:,4];q=q/np.linalg.norm(q,axis=1,keepdims=True)
        angle=(q-across)*cyc(frame,84.,97.)[:,None]/.0136
        body_px=(proj[:,5]-proj[:,0]-target)*cyc(frame,86.,104.)[:,None]/6.71
        key=(proj[:,6]-red[:,:2])*(red[:,2:]>0)*cyc(frame,102.,98.)[:,None]*cyc(frame,68.,80.)[:,None]/3.66
        dx=mat-body
        move=(np.einsum('nij,nj->ni',dx[:,:3,:3],wrist)+dx[:,:3,3])/[.041,.044,.041]
        z=desk@mat
        ground=np.min(vv@z[:,2,:3].T+z[:,2,3],0)
        floor_violation=np.minimum(ground-a['size'][2]-.00006,0.)/.000034
        slip=np.maximum(z[:,0,3]-.318,0.)/.007
        raw=np.vstack([np.tile(f0/norm,(first,1)),x.reshape(-1,6)])
        vel=np.diff(raw,axis=0)
        accel=np.diff(raw,n=2,axis=0)
        jerk=np.diff(raw,n=3,axis=0)
        values=np.c_[residual[first:],angle[first:],body_px[first:],key[first:],move[first:],
                     floor_violation[first:],slip[first:],raw[first:]*.337,vel[first-1:]*1.23,
                     accel[first-2:]*14.841,jerk[first-3:]*12.4]
        if pattern:
            h=values.shape[1]
            J=lil_matrix((N*h,N*6),dtype=np.int8)
            for i in range(N):J[i*h:i*h+h,max(i-3,0)*6:(i+1)*6]=1
            return J.tocsr()
        return values.ravel()
    x=np.tile(f0/norm,(N,1))
    for j in (0,1):
        x[:,j]+=cyc(f,61,82)*(.635 if j==0 else -.864)
    res=least_squares(score,x.ravel(),jac_sparsity=score(x,True),method='trf',max_nfev=86,ftol=1.e-7,
                     tr_options=dict(atol=5.e-7,btol=5.e-7,regularize=True),verbose=1)
    box=motion(res.x)
    table=desk@box
    ground=np.min(vv@table[:,2,:3].T+table[:,2,3],0)
    # Retain the original desk contact to micrometres. Reject fall-through.
    for i in np.flatnonzero(ground<a['size'][2]):
        if abs(desk[i,2,2]-1.)>.002:raise ValueError('board axis')
        box[i,2,3]+=a['size'][2]-ground[i]+.000003
    table=desk@box
    clearance=np.min(vv@table[:,2,:3].T+table[:,2,3],0)-a['size'][2]
    delta=box@np.linalg.inv(body)
    grip=delta@palm
    proj=project(C@box,PLATE)
    print('Motion',np.round((box-body)[:,:3,3].min(0)*1000,2),np.round((box-body)[:,:3,3].max(0)*1000,2),
          'wrist mm',round(np.linalg.norm((grip-palm)[:,:3,3],axis=1).max()*1000,3),flush=True)
    print('screw px',np.percentile(np.linalg.norm(proj[88:,0]-mark[88:],axis=1),[50,95,100]).round(3))
    for i in [1,38,64,78,83,87,89,93,98,102,106,112,117,120]:
        k=i-1
        print(i,np.int32(proj[k,[0,6]]).tolist(),np.round((grip[k]-palm[k])[:3,3]*1000.,1),
              'floor',round(clearance[k]*1000,4))
    assert clearance.min()>-1.e-6
    assert np.linalg.norm((grip-palm)[:,:3,3],axis=1).max()<.108
    assert np.linalg.norm(np.diff(box[:,:3,3],axis=0),axis=1).max()<.063
    np.savez_compressed(dst,source=sha(p),observations=sha(future(label)),matrix=box,grip=grip,
                        delta=delta,floor=clearance,cost=res.cost)
if __name__=='__main__':fit(sys.argv[1],sys.argv[2],*map(float,sys.argv[3:]))
