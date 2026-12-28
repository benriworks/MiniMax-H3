"""One mould, two cameras. Solve the rigid movement of the rubber seal on the face."""
from config import *
import numpy as np
import torch as t
import sys
t.set_num_threads(3)
t.set_default_dtype(t.float64)
OUT=CACHE/'cast'
def solve(tag,penalty=1.,rscale=1.,beta=1.,shape=None):
    data=[];casts=[];digests=[]
    for n in [31,32]:
        f=OUT/f'rim_{n}_stand9.npz'
        q=OUT/f'rim_take_{n}.npz'
        v=np.load(q)
        d=np.load(f)
        assert d['source']==sha(BUILD/'stand9'/f'{n}.blend')
        assert v['original']==sha(MASTER)
        data.append(dict(v));casts.append(dict(d));digests.append((sha(f),sha(q)))
    T=lambda a:t.as_tensor(np.asarray(a),dtype=t.float64)
    targets=T([c['points'] for c in data])
    mat=T([c['vp'] for c in casts])
    w=T([(.43+.57*q['strength'])*q['used'] for q in data])
    mag=t.linalg.vector_norm(mat[:,:,0,:3],dim=2)/mat[:,:,2,3]*.001
    w*=T([1.89,1.39,1.12,.71,1.16,1.57,.91,.98,.77])/mag[:,:,None]**1.23
    weights=T([[.93,2.,1.36],[2.71,2.27,1.77],[3.23,3.14,2.73],[3.53,3.3,2.72],[3.31,4.76,3.27],
               [3.36,3.31,3.04],[2.267,3.28,3.53],[2.2,5.5,4.47],[3.47,4.6,3.43]])
    prior=T([[0.,-15.5,47.8],[1.56,-40.9,38.],[32.4,-30.,24.74],[-21.6,-33.69,24.94],
            [60.,-19.7,-8.33],[40.38,-53.71,-20.57],[2.27,-58.49,.28],[1.6,-22.71,-71.2],[-30.58,-55.7,-20.77]])
    if shape:prior=T(np.load(OUT/f'casting_{shape}.npz')['marks'])
    centre=prior[0].clone()
    # Unit quaternions with a small vector part are well conditioned at rest.
    def projection(v,p):
        raw=v[:,:,3:]*.009
        x,y,z=raw.unbind(-1)
        zero=t.zeros_like(x)
        r=t.stack([zero,-z,y,z,zero,-x,-y,x,zero],-1).reshape(2,120,3,3)
        rot=t.eye(3)+(2./(1.+(raw**2).sum(-1)))[:,:,None,None]*(r+r@r)
        loc=v[:,:,:3]+centre-(rot@centre)
        transformed=(p@rot.transpose(2,3)+loc[:,:,None,:])*.001
        h=transformed@mat[:,:,:,:3].transpose(2,3)+mat[:,:,:,3,None].transpose(2,3)
        diff=h[:,:,:,:2]/h[:,:,:,2,None]-targets
        return rot,loc,(diff**2).sum(-1)
    v=t.zeros((2,120,6),requires_grad=True)
    l=t.zeros_like(prior,requires_grad=(shape is None))
    regular=T([3.18,2.23,3.73,5.7*rscale,5.04*rscale,6.1*rscale])
    strong=T([1.,.714,1.,.76,.72,.963])
    history=[]
    opt=t.optim.LBFGS([v,l] if shape is None else [v],max_iter=193,line_search_fn='strong_wolfe',history_size=27,
        tolerance_grad=2.e-7,tolerance_change=5.e-10)
    def loss():
        opt.zero_grad()
        p=prior+l*.112
        rot,loc,e=projection(v,p)
        robust=2.*36.*(t.sqrt(1.+e/36.)-1.)
        fidelity=t.sum(w*robust)
        speed=t.diff(v,dim=1)
        accel=t.diff(speed,dim=1)
        motion=t.sum((v/regular)**2)*penalty*1.71
        motion+=beta*(4.9*t.sum((speed*strong)**2)+32.4*t.sum((accel*strong)**2))
        # Loose retention of the lower elastic, and equal radii of the two cups.
        strap=(T([[68.,20.,3.],[-68.,20.,3.]])@rot.transpose(2,3)+loc[:,:,None,:])-T([[68.,20.,3.],[-68.,20.,3.]])
        tension=t.sum((strap/T([12.4,11.4,13.2]))**2)*.463
        shell=t.sum(((p-prior)/weights)**2)*48.87*penalty
        shell+=16.*(p[5,2]-p[8,2])**2+37.*(p[1,0]-p[6,0])**2
        shell+=17.*(p[2,2]-p[3,2])**2+12.*(p[5,1]-p[8,1])**2
        value=(fidelity+motion+shell+tension)/1000.
        history.append(float(value.detach()))
        value.backward()
        return value
    for _ in range(3):opt.step(loss)
    with t.no_grad():
        p=prior+l*.112
        r,z,e=projection(v,p)
        g=t.rad2deg(2.*t.atan(.009*t.linalg.vector_norm(v[:,:,3:],dim=-1)))
        print('Shape',np.round(p.numpy(),3),'objective',len(history),history[-1])
        for i in range(2):
            err=t.sqrt(e[i])[w[i]>0].numpy()
            print('Cut',31+i,'errors',np.percentile(err,[50,95,100]).round(2),
              'motion',np.percentile(v[i].numpy(),[0,100],0).round(2),'rotation',np.percentile(g[i].numpy(),[0,100]).round(2))
        path=OUT/f'casting_{tag}.npz'
        if path.exists():raise FileExistsError(path)
        np.savez_compressed(path,marks=p.numpy(),rotation=r.numpy(),translation=z.numpy(),source=digests,
                            notes=[penalty,rscale,beta],error=t.sqrt(e).numpy(),valid=(w>0).numpy())
if __name__=='__main__':
    solve(sys.argv[1],*map(float,sys.argv[2:5]),shape=sys.argv[5] if len(sys.argv)>5 else None)
