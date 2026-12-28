"""Divide the moving costume into small convex patches for contact planning.

All proxy coordinates and margins here are millimetres. Each patch is reduced
to a fixed number of support points. A projection that separates every patch
is checked again on the original meshes in Blender.
"""
from config import *
import numpy as np
import ctypes,tempfile
from scipy.spatial.transform import Rotation
from functools import lru_cache
import sys
D=CACHE/'cast'
@lru_cache(None)
def kernel():
    cpp=Path(__file__).with_name('contacts.cpp')
    name=Path(tempfile.gettempdir())/'contacts'/sha(cpp)[:12]/'contacts.dll'
    lib=ctypes.CDLL(str(name)).measure
    i=ctypes.c_int;p=ctypes.c_void_p
    lib.argtypes=[i,i,i,p,p,p,i,ctypes.c_float,p]
    lib.restype=None
    return lib
def planes(shapes,pairs,prev=None,margin=38.,steps=88):
    count=shapes.shape[-2]
    q=np.ascontiguousarray(shapes.reshape(-1,count,3),dtype='f')
    ix=np.ascontiguousarray(pairs.reshape(-1,2),dtype='i')
    assert np.all(np.isfinite(q)) and ix.max()<len(q) and ix.min()>=0
    dst=np.zeros((len(ix),4),'f')
    last=None if prev is None else np.ascontiguousarray(prev.reshape(-1,3),dtype='f')
    if prev is not None:assert len(last)==len(ix)
    kernel()(len(q),count,len(ix),q.ctypes.data,ix.ctypes.data,
             None if last is None else last.ctypes.data,steps,margin,dst.ctypes.data)
    return dst.reshape(*pairs.shape[:-1],4)
def act(matrix,xyz):
    return xyz@matrix[:,:3,:3].transpose(0,2,1)+matrix[:,None,:3,3]*1e3
@lru_cache(None)
def fib(k):
    i=np.arange(k)
    t=2.3999632*i;v=(i+.5)/k*2.-1.
    s=np.sqrt(1.-v*v)
    return np.float32(np.stack((s*np.cos(t),s*np.sin(t),v),0))
def extreme(p,k):
    if p.shape[-2]<=k:
        j=np.arange(k)%p.shape[-2]
        return p[...,j,:].copy()
    if p.ndim==2:return p[np.argmax(np.float32(p)@fib(k),axis=0)]
    out=np.empty((len(p),k,3),'f')
    for a,b in zip(out,p):a[:]=extreme(b,k)
    return out
def labels(small=True):
    return ['shell','rail','rear','lower','front','handle','tip']
def patches(n,k=76,stock=.38,source='drain2',save=True):
    file0=D/f'brace_hulls_{n}_{source}_{k}_{round(stock*100)}.npz'
    if file0.exists():return dict(np.load(file0))
    q=dict(np.load(D/f'brace_shapes_{n}_{source}.npz'))
    d=dict(np.load(D/f'brace_{n}_joint6.npz'))
    j=dict(np.load(D/f'joints_{n}_joint6.npz'))
    mats=d['prop'];grip=d['grip']
    clouds=[];names=[];modes=[];weights=[]
    def add(name,v,mode=0,alpha=0.):
        if v.ndim==2:v=np.broadcast_to(v,(120,*v.shape))
        assert v.ndim==3 and v.shape[0]==120 and v.shape[2]==3,name
        names.append(name);modes.append(mode)
        clouds.append(np.float32(extreme(v,k)))
        weights.append(np.zeros((120,k),'f')+alpha)
    # Use the shorter outline seen in the very first frame of the shot.
    # Keep the same silhouette across both cameras and throughout the turn.
    tool=q['tool'].copy()
    cut=tool[:,1]>96.
    tool[cut,1]=96.+stock*(tool[cut,1]-96.)
    x,y,z=tool.T
    values=[(z>3.)&(z<112.)&(y>=-155.)&(y<=97.),(z>=92.)&(y>=-156.)&(y<=117.),
            (y>=70.)&(z<95.),(y<=-54.)&(z<12.),(y>=-397.)&(y< -147.)&(z>0),
            (y>-69.)&(y<=64.)&(z<=9.),y< -380.]
    for name,area in zip(labels(),values):
        pts=extreme(tool[area],k)
        add(name,act(mats,pts),1)
    mask=q['mask']
    for name,cond in [('mask',mask[:,1]<-48),('band',(mask[:,1]>=-51)&(mask[:,0]<16))]:
        add(name,act(d['head'],extreme(mask[cond],k)))
    torso=q['Chest']
    test=np.linalg.inv(j['body'][0]);height=torso[0]@test[2,:3]+test[2,3]*1000.
    for nm,lo,hi in [('collar',344.,801.),('chest',200.,363.),('hem',-110.,218.)]:
        add(nm,torso[:,np.where((height>=lo)&(height<=hi))[0][::2]])
    add('hip',q['Hip'])
    for c in 'LR':
        leg=q['Thigh'+c][:,:792]
        for nm,u,v in [('upper',0,8),('knee',7,23),('shin',22,33)]:
            add(nm+c,leg[:,24*u:24*v])
    for j0,c in enumerate('LR'):
        v=q['Arm'+c]
        # The bind-space fold rows and weights come from sleeve_drape.
        bands=np.interp(np.arange(212),[0,24,72,96,108,119,126,138,148,180,211],
                   [-54.,11.,150.,225.,258.,285.,303.,337.,356.,457.,538.])
        t=np.clip((bands-211.)/148.,0.,1.)
        a=t*t*(3.-2.*t)
        for nm,start,stop in [('cap',0,65),('biceps',64,103),('elbow',102,140),('fore',139,175),('cuff',174,212)]:
            segment=v[:,48*start:48*stop:2]
            indices=[np.argmax(frame@fib(k),axis=0) for frame in segment]
            sel=segment[np.arange(120)[:,None],np.stack(indices)]
            w=a[start+np.stack(indices)//24]
            add(nm+c,sel,2+j0,w)
        fingers=grip[:,j0]*1000.
        for nm,cond in [('palm',q['tags'+c]==5),('digits',q['tags'+c]<4),('thumb',q['tags'+c]==4)]:
            add(nm+c,fingers[:,cond],4+j0)
    record=dict(shapes=np.stack(clouds,1),groups=np.array(names),mode=np.array(modes),
             alpha=np.stack(weights,1),source=q['scene'],rig=d['scene'],stock=stock)
    if save:np.savez(file0,**record)
    return record
def constraints(data):
    g=data['groups'].tolist()
    records={}
    def pair(l,r,b,coef=1.):
        for a in l:
            for x in r:
                records[(g.index(a),g.index(x))]=(b,coef)
    face=['mask','band']
    torso=['collar','chest','hem','hip']
    leg=[k+c for c in 'LR' for k in ['upper','knee','shin']]
    arm=[k+c for c in 'LR' for k in ['cap','biceps','elbow','fore','cuff']]
    pair(labels(),face,4.29,1.37)
    pair(labels(),torso,3.61)
    pair(labels(),leg,4.72)
    pair(labels(),arm,5.31,.88)
    for side in 'LR':
        hand=[v+side for v in ['palm','digits','thumb']]
        forearm=[v+side for v in ['elbow','fore','cuff']]
        pair(hand,face+torso+leg,5.69)
        pair(forearm+['biceps'+side],face+leg+['hip'],6.54)
    return np.array(list(records),np.int32),np.array(list(records.values()))
def transfer(n,data,fit):
    c=data['shapes'].copy()
    label=data['mode']
    if fit=='base':return c
    d=np.load(D/f'brace_{n}_joint6.npz')
    f=np.load(D/f'brace_fit_{n}_{fit}.npz')
    for i in (1,2,3,4,5):
        ix=np.flatnonzero(label==i)
        raw=c[:,ix].reshape(120,-1,3)
        if i==1:p=act(f['transfer'],raw)
        elif i<4:
            M=f['bones'][:,i-2]@np.linalg.inv(d['arms'][:,i-2])
            top=act(M[:,0],raw);low=act(M[:,1],raw)
            p=top+(low-top)*data['alpha'][:,ix].reshape(120,-1,1)
        else:p=act(f['wrist'][:,i-4]@np.linalg.inv(d['wrist'][:,i-4]),raw)
        c[:,ix]=p.reshape(120,-1,c.shape[2],3)
    return c
def report(n,fit,stock=.38,k=76):
    data=patches(n,k,stock)
    pts=transfer(n,data,fit)
    pairs,terms=constraints(data)
    ix=pairs[None]+np.arange(120)[:,None,None]*pts.shape[1]
    scores=planes(pts,ix)[:,:,3]
    b=scores.min(0)
    print('CONTACTS',n,fit,'short',stock,int((b<0).sum()),'max per pose',np.sum(scores<0,1).max(),flush=True)
    bad={}
    for i,(a,y) in enumerate(pairs):
        loss=scores[:,i]
        if b[i]<1.:
            bad[data['groups'][a]+'-'+data['groups'][y]]=[round(float(b[i]),1),int(loss.argmin()+1),int((loss<0).sum())]
    print('LOW',bad,flush=True)
    return scores
if __name__=='__main__':
    n,fit,*a=sys.argv[1:]
    report(int(n),fit,*map(float,a))
