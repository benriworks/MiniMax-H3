"""Contact patches for the free arm in the first 2.5 seconds of shot 31."""
from brace_contacts import D,fib,planes,transfer,patches,labels
from brace_fit import T,array
import numpy as np
def load(stage='stand6',prior='arc10',fit='step5',count=80):
    work=D/f'sweep_{stage}_{prior}_{fit}_{count}.npz'
    if work.is_file():return dict(np.load(work))
    profiles=np.load(D/f'brace_shapes_31_{stage}.npz')
    bones=np.load(D/f'balance_fit_{fit}.npz')
    points=np.load(D/'balance_31_joint6.npz')
    origin=np.load(D/'joints_31_joint6.npz')
    positions=patches(31,k=76,stock=.25)
    old=transfer(31,positions,prior)
    n=positions['groups'].tolist()
    direction=fib(count)
    coords=[];modes=[];group=[];weights=[]
    def add(tag,points,mode=0,alpha=None):
        assert points.ndim==3 and points.shape[0]==120 and points.shape[-1]==3
        group.append(tag)
        mask=np.stack([(v@direction).argmax(0) for v in np.float32(points)])
        coords.append(points[np.arange(len(points))[:,None],mask])
        modes.append(mode)
        weights.append(np.zeros((120,count)) if alpha is None else alpha[mask])
    metal=labels()
    for name in metal+['mask','band','hip']:
        add(name,old[:,n.index(name)])
    rr=np.linalg.inv(origin['body'][0])
    chest=profiles['Chest']
    h=chest[0]@rr[2,:3]+rr[2,3]*1000.
    for name,a,b in [('upper',350,620),('ribs',211,359),('waist',-70,222)]:
        add(name,chest[:,(h>=a)&(h<=b)][:,::2])
    legs=[]
    for j,c in enumerate('LR'):
        p=profiles['Thigh'+c][:,:7224]
        rows=np.repeat(np.load(D/'trouser_cuff1.npz')['rows'],56)
        for name,a,b in [('lap',-70,179),('leg',167,311),('knee',304,468),('calf',459,609),('end',600,752)]:
            add(name+c,p[:,(rows>=a)&(rows<=b)])
            legs.append(name+c)
        shoe=points['shoe'+c]
        trans=bones['feet'][:120,j]
        add('shoe'+c,shoe@trans[:,:3,:3].transpose(0,2,1)+trans[:,None,:3,3]*1000.)
        legs.append('shoe'+c)
    arm=profiles['ArmL']
    bands=np.interp(np.arange(212),[0,24,72,96,108,119,126,138,148,180,211],
             [-54.,11.,150.,225.,258.,285.,303.,337.,356.,457.,538.])
    t=np.clip((bands-211.)/148.,0.,1.)
    alpha=np.repeat(t*t*(3.-2.*t),48)
    links=['upper arm','arm','elbow','forearm','cuff']
    for label,start,stop in zip(links,[26,64,102,140,173],[65,103,141,174,212]):
        sl=slice(start*48,stop*48)
        add(label,arm[:,sl],1,alpha[sl])
    digits=['palmL','thumbL','digitsL']
    for name in digits:add(name,old[:,n.index(name)],3)
    pairs=[];margins=[];importance=[];until=[]
    def pair(name,others,bias,gain,last=61):
        for other in others:
            pairs.append((group.index(name),group.index(other)))
            margins.append(bias);importance.append(gain);until.append(last)
    for name in links+digits:
        pair(name,legs,6.41 if name not in digits else 5.47,1.13)
        pair(name,['mask','band'],6.71,1.)
        if name!='upper arm':pair(name,['hip'],6.14,1.)
        if name in digits+['cuff','forearm','elbow']:
            pair(name,['waist','ribs'],4.171,1.122)
        if name in digits+['cuff','forearm']:
            pair(name,['upper'],4.578,1.122)
        if name in digits:
            pair(name,metal,2.18,.64,last=54)
        else:pair(name,metal,4.1,1.04)
    result=dict(geometry=np.stack(coords,axis=1),groups=group,types=modes,alpha=np.stack(weights,axis=1),
               pairs=pairs,bias=margins,gain=importance,until=until)
    np.savez(work,**result)
    return dict(np.load(work))

class Contact:
    def __init__(self,data,N):
        self.N=N
        self.v=data['geometry'][:N]
        self.arm=data['types']
        self.lo=np.where(self.arm==1,2,self.arm)
        self.w=data['alpha'][:N,:,:,None]
        self.pair=data['pairs'];self.previous=None
        self.names=data['groups']
        self.idx=self.pair[None]+np.arange(N)[:,None,None]*self.v.shape[1]
        self.gain=data['gain'];self.bias=data['bias']
        self.mask=(np.arange(N)[:,None]<data['until'][None])
    def make(self,m,h,iteration):
        q=m.detach().numpy()
        t=h.detach().numpy()
        u=self.v@q[:,self.arm].transpose(0,1,3,2)+t[:,self.arm,None]
        ids=np.flatnonzero(self.arm==1)
        v=self.v[:,ids]@q[:,self.lo[ids]].transpose(0,1,3,2)+t[:,self.lo[ids],None]
        u[:,ids]+=(v-u[:,ids])*self.w[:,ids]
        gap=planes(u,self.idx,self.previous,margin=46.,steps=154)
        self.previous=gap[:,:,:3]
        g=np.where(self.mask,gap[:,:,3],90.)
        near=g<self.bias[None]+(26. if iteration<4 else 11.)
        minimum=g.min(0)
        bad={self.names[self.pair[j,0]]+' / '+self.names[self.pair[j,1]]:
             [round(float(minimum[j]),1),int(g[:,j].argmin())+1] for j in np.argsort(minimum)[:6] if minimum[j]<.7}
        row,ids=np.where(near)
        a,b=self.pair[ids].T
        points=array(self.v[row,a])
        mix=array(self.w[row,a])
        i=T.tensor(row*4+self.arm[a],dtype=T.long)
        ii=T.tensor(row*4+self.lo[a],dtype=T.long)
        norm=array(self.previous[row,ids])[:,None,:]
        bias=array(self.bias[ids])
        weight=array(self.gain[ids])
        def apply(M,V):
            R=M.reshape(-1,3,3)
            t=V.reshape(-1,3)
            x=points@R[i].transpose(1,2)+t[i,None,:]
            y=points@R[ii].transpose(1,2)+t[ii,None,:]
            plane=((x+mix*(y-x))*norm).sum(-1).amax(1)
            return other-plane,bias,weight
        other=(array(self.v[row,b])*norm).sum(-1).amin(1)
        return apply,bad,g
