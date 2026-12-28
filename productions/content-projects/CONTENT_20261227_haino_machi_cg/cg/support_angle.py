"""Support planes for the final mask and camera, in the close front view."""
from brace_contacts import D,act,extreme,constraints
import numpy as np

def fitted(hulls,d,tag='stand17'):
    q=np.load(D/f'return_hull_{tag}.npz')
    rim=np.load(D/f'rim_32_{tag}.npz')
    assert rim['source']==q['scene']
    head=q['head']
    lens=np.linalg.inv(np.array([[540.,0.,540.],[0.,-960.,960.],[0.,0.,1.]]))@rim['vp']@np.linalg.inv(head)
    assert np.max(np.abs(lens[:,2]-d['lens'][:,3]))<1.e-4
    d['lens'][:,[0,1,3]]=lens
    mask=q['mask'];x,y,z=mask.T
    headgear=[(x<=5.)&(y<=16.)&(z<=-1.),(x<=5.)&(y<=16.)&(z>=-4.),
              (x>=-5.)&(y<=16.),(x<=2.)&(y>=13.),(x>=-2.)&(y>=13.)]
    k=hulls['shapes'].shape[-2]
    support=[act(head,extreme(mask[j],k)) for j in headgear]+[extreme(q['skin'],k)]
    names=hulls['groups'].tolist()
    a=names.index('mask');b=names.index('band')
    assert b==a+1
    hulls['shapes'][:,a:b+1]=np.stack(support[:2],1)
    first=len(names)
    hulls['groups']=np.array(names+['nose2','elastic','tape','face skin'])
    def more(name,extra):
        hulls[name]=np.concatenate([hulls[name],extra],1)
    more('shapes',np.stack(support[2:],1).astype('f'))
    more('alpha',np.zeros((120,4,k),'f'))
    hulls['mode']=np.r_[hulls['mode'],np.zeros(4,'i')]
    pairs,terms=constraints(hulls)
    add=(pairs[:,1]==a)
    extra=[];prior=[]
    for i in range(4):
        x0=pairs[add].copy();x0[:,1]=first+i
        extra.append(x0)
        prior.append(terms[add])
    return np.concatenate([pairs,*extra]),np.concatenate([terms,*prior])
