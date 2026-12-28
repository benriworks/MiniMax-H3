"""Constraints on knee, heel and trouser clearance across the two cameras.
Use a local linear blend for planning and the full evaluated mesh for QA.
"""
from brace_contacts import D,patches,transfer,planes,extreme,labels,fib
from brace_fit import T,array
import numpy as np

def pieces(n,costume,take,k=66):
    # Use the 76-point arm sweep to reproduce the already fitted reach.
    tx=patches(n,k=76,stock=.25)
    done=transfer(n,tx,take)
    org=np.load(D/f'brace_shapes_{n}_drain2.npz')
    vec=tx['groups'].tolist()
    data=[];names=[];first=[];second=[];alpha=[]
    dirs=fib(k)
    def add(label,v,j=0,h=None,t=None):
        if v.ndim==2:v=np.broadcast_to(v,(120,*v.shape))
        ids=np.stack([(frame@dirs).argmax(axis=0) for frame in np.float32(v)])
        data.append(v[np.arange(120)[:,None],ids])
        names.append(label)
        first.append(j);second.append(j if h is None else h)
        alpha.append(np.zeros((120,k),'f') if t is None else t[ids])
    others=[]
    for i,name in enumerate(vec):
        if name in labels() or tx['mode'][i] or name in ('mask','band','collar','chest'):
            add(name,done[:,i,:,:]);others.append(name)
    for j,c in enumerate('LR'):
        cloth=org['Thigh'+c][:,:792]
        height=costume['jeans'+c][:,2]
        for part,u,v in [('leg',0,6),('lap',5,12),('knee',11,20),('uppercalf',19,26),('cuffleg',25,33)]:
            a=24*u;b=24*v
            blend=np.clip((height[a:b]-315.)/174.,0,1)
            blend=blend*blend*(3.-2.*blend)
            add(part+c,cloth[:,a:b],1+2*j,2+2*j,blend)
        v=costume['shoe'+c]
        for prefix,cond in [('heel',v[:,1]>-71.),('toe',v[:,1]<-64.)]:
            add(prefix+c,v[cond],5+j)
    pairs=[];bias=[];loss=[]
    def register(l,r,d,w):
        pairs.append([names.index(l),names.index(r)])
        bias.append(d)
        loss.append(w)
    pieces=['leg','lap','knee','uppercalf','cuffleg','heel','toe']
    for c in 'LR':
        for part in pieces:
            for target in others:
                if target in ('collar','chest') and part=='leg':continue
                if target in ('chest',) and part=='lap':continue
                if target in ['capL','capR','bicepsL','bicepsR'] and part=='leg':continue
                upper=target in ['chest','collar','capL','capR','bicepsL','bicepsR']
                register(part+c,target,(-2.25 if upper else 8.94 if target in labels() else 9.273),.43 if upper else 1.42)
    for l in pieces:
        for r in pieces:
            if l=='leg' and r=='leg':continue
            gap=2.82 if l in ('leg','lap') or r in ('leg','lap') else 6.314
            register(l+'L',r+'R',gap,.957)
    return np.stack(data,1),first,second,np.stack(alpha,1),np.array(pairs),names,bias,loss

class Guard:
    def __init__(self,records,takes):
        a,b=[pieces(n,r,shot) for r,n,shot in zip(records,[31,32],takes)]
        self.shapes=np.array(np.concatenate([a[0],b[0]]),dtype='f')
        self.j=np.array(a[1]);self.k=np.array(a[2]);self.alpha=np.concatenate([a[3],b[3]])[...,None]
        self.pairs=a[4];self.groups=a[5]
        self.bias=np.array(a[6])
        self.weight=np.array(a[7])
        self.previous=None
        self.eye=T.eye(3).expand(240,1,3,3)
        self.zero=T.zeros((240,1,3))
        self.idx=self.pairs[None]+np.arange(240)[:,None,None]*self.shapes.shape[1]
    def full(self,m,r,p,q):
        return (T.cat((self.eye,m.flatten(1,2),q),1),T.cat((self.zero,r.flatten(1,2),p),1))
    def pose(self,m,r,p,q):
        B,H=self.full(m,r,p,q)
        A=B.detach().numpy();t=H.detach().numpy()
        x=self.shapes@A[:,self.j].transpose(0,1,3,2)+t[:,self.j,None]
        i=np.flatnonzero(self.j!=self.k)
        y=self.shapes[:,i]@A[:,self.k[i]].transpose(0,1,3,2)+t[:,self.k[i],None]
        x[:,i]+=(y-x[:,i])*self.alpha[:,i]
        return x
    def plan(self,m,r,p,q,step):
        v=self.pose(m,r,p,q)
        g=planes(v,self.idx,self.previous,margin=35.,steps=132 if step>5 else 79)
        self.previous=g[:,:,:3]
        mins=g[:,:,3].min(0)
        order=np.argsort(mins)
        bad={self.groups[self.pairs[j,0]]+'-'+self.groups[self.pairs[j,1]]:
              [round(float(mins[j]),1),int(np.argmin(g[:,j,3])+1)] for j in order[:12] if mins[j]<.1}
        row,rel=np.where(g[:,:,3]<self.bias[None]+(24. if step<2 else 11.))
        hit=self.pairs[rel].ravel()
        pos=np.repeat(row,2)
        local=array(self.shapes[pos,hit])
        base=self.j[hit];tilt=self.k[hit]
        index=T.as_tensor(base+pos*7,dtype=T.long)
        bend=np.flatnonzero((base!=tilt)&(self.alpha[pos,hit,:,0].max(-1)>0.))
        frac=array(self.alpha[pos[bend],hit[bend]])
        t1=T.as_tensor((tilt+pos*7)[bend],dtype=T.long)
        ii=T.as_tensor(bend,dtype=T.long)
        plane=array(g[row,rel,:3])
        dir=T.stack([plane,-plane],1).reshape(-1,1,3)
        margin=array(self.bias[rel])
        weights=array(self.weight[rel])
        def update(m,r,p,q):
            A,t=self.full(m,r,p,q)
            A=A.reshape(-1,3,3);t=t.reshape(-1,3)
            x=local@A[index].transpose(1,2)+t[index,None]
            if len(bend):
                y=local[ii]@A[t1].transpose(1,2)+t[t1,None]
                x=x.index_add(0,ii,(y-x[ii])*frac)
            distance=-(x*dir).sum(-1).max(-1).values.reshape(-1,2).sum(-1)
            return distance,margin,weights
        return update,bad
