"""Retarget the first turn against the actual trousers and shoes of the new pose."""
from brace_contacts import *
def update(cache,pose,case,stock,material=76):
    # Keep the arms in bind coordinates. Only the legs have already moved.
    previous=np.load(D/f'brace_shapes_31_{case}.npz')
    fit=np.load(D/f'balance_fit_{pose}.npz')
    trousers=np.load(D/'balance_31_joint6.npz')
    groups=cache['groups'].tolist()
    x=cache['shapes'].copy()
    plus=[]
    for j,c in enumerate('LR'):
        mesh=previous['Thigh'+c][:,:792]
        for label,u,v in [('upper',0,8),('knee',7,23),('shin',22,33)]:
            x[:,groups.index(label+c)]=extreme(mesh[:,u*24:v*24],material)
        sole=trousers['shoe'+c]
        shoe=fit['feet'][:120,j]
        for channel,q in [('heel',sole[sole[:,1]>-66.]),('toe',sole[sole[:,1]<-49.])]:
            group=channel+c
            groups.append(group)
            plus.append(act(shoe,extreme(q,material)))
    old=x.shape[1]
    cache['groups']=np.array(groups)
    cache['shapes']=np.concatenate((x,np.stack(plus,1)),axis=1)
    cache['alpha']=np.concatenate((cache['alpha'],np.zeros((120,len(plus),material),'f')),axis=1)
    cache['mode']=np.r_[cache['mode'],np.zeros(len(plus),'i')]
    pair,margin=constraints(cache)
    # Add the shoes and protect the left cap. The leg slides behind her sleeve.
    app=[];terms=[]
    for i,g in enumerate(groups):
        if g in labels() or cache['mode'][i]>=2:
            for h in range(old,old+len(plus)):
                app.append([i,h]);terms.append([6.67,1.213])
    for end in ('kneeL','upperL','kneeR','upperR'):
        for start in ('capL','capR'):
            app.append([groups.index(start),groups.index(end)])
            terms.append([11.47,1.17])
    return np.concatenate((pair,np.int32(app))),np.concatenate((margin,np.array(terms)))
