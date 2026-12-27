"""Kneeling figure. Use the measured upper-thigh sections to support the
hem of a short knitted pullover during the webbing swing. Units here are mm.
The ease of the waist and the fold inside the hip are in the pattern space
of each thigh, before the armature. Nothing is evaluated at playback.
"""
from pathlib import Path
import sys
import numpy as np
from config import CACHE

def ease(v,a,b):
    u=np.clip((v-a)/(b-a),0.,1.)
    return u*u*(3.-2.*u)

def pattern(matrix,material,j):
    """Return the pattern in both bone and chest coordinates."""
    u=material*1e3
    # Knit joggers. Put a few small creases under the turn of the knee.
    t=u[:,2]
    w=ease(t,107.,179.)*ease(t,319.,269.)
    angle=np.arctan2(u[:,1],u[:,0])
    corrugation=.039*np.sin(96.e-3*t+angle*3.6)+.038*np.cos(173.e-3*t+np.sin(3.*angle+.3*j))
    u[:,:2]*=(1.+w*corrugation)[:,None]
    R=matrix[:,:3,:3];T=matrix[:,None,:3,3]*1e3
    p=u@R.transpose(0,2,1)+T
    x,y,z=p.transpose(2,0,1)
    # Smooth tuck below the waist, fading as the textile passes
    # the raised leg. The loaded left thigh compresses at the hip.
    r=np.linalg.norm(p[:,:,:2]/[165.,132.],axis=2)
    inside=1.-np.logaddexp(0.,22.*(1.-r))/22.
    weight=ease(z,-113.,-21.)*ease(t,166. if j else 153.,43.)
    p[:,:,:2]*=(1.+weight*(inside/np.maximum(1.e-5,r)-1.))[:,:,None]
    z-=ease(t,324.,143.)*ease(z,-5.,139.)*(43. if j else 25.)
    return ((p-T)@np.linalg.inv(R).transpose(0,2,1))*.001,p

def load():
    archive=np.load(CACHE/'cast'/'waist_09_r51f.npz')
    co=[];support=[]
    for j,u in enumerate(archive['pattern']):
        flat,x=pattern(archive['mat'][:,j],u,j)
        co.append(flat);support.append(x)
    return archive,np.array(co),np.stack(support,axis=1)

def loft(x):
    """Uniform cubic patch samples for the subdivided mesh between the
    hip and the middle of the thigh. Subdivide in both directions so a
    mesh edge cannot straddle two sides of the hem unnoticed."""
    from scipy.ndimage import map_coordinates
    v,u=np.mgrid[1.:11.:.2,0.:24.:.25]
    pts=x[:,:,:14*24].reshape(len(x),2,14,24,3)
    vals=np.transpose(pts,(0,1,4,2,3)).reshape(-1,14,24)
    vals=np.concatenate((vals[:,:,-3:],vals,vals[:,:,:3]),axis=2)
    q=np.array([map_coordinates(a,[v,u+3],order=3,prefilter=False) for a in vals])
    return q.reshape(len(x),2,3,-1).transpose(0,1,3,2).reshape(len(x),-1,3)
def ridge(x):
    # Unwrap the foot of the pullover about an ellipse. Treat a vertex as
    # supporting the hem in proportion to its proximity to the surface.
    from scipy.ndimage import gaussian_filter
    p=loft(x)
    xy=p[:,:,:2]/[189.,157.]
    z=p[:,:,2]
    theta=np.arctan2(xy[:,:,1],xy[:,:,0])
    r=np.linalg.norm(xy,axis=2)
    value=z-3.08*np.maximum(0.,.921-r)*162.-1.83*np.maximum(0.,r-1.044)*162.
    value-=1.e3*(r>1.68)
    a=np.arange(48)*np.pi/24.
    support=np.full((len(x),192),-150.)
    idx=np.rint(theta*(96./np.pi)).astype(int)%192
    np.maximum.at(support,(np.arange(len(x))[:,None],idx),value)
    delta=(np.arange(192)[None,:]*np.pi/96.-a[:,None]+np.pi)%(2*np.pi)-np.pi
    pull=118.*np.log(np.cosh(2.18*delta))
    h=np.maximum(-61.,np.max(support[:,None,:]-pull[None],axis=2)+9.4)
    rounded=gaussian_filter(h,(1.41,.825),mode=('nearest','wrap'))
    return rounded+.616*np.maximum(h-rounded,0.)

def pullover(h,raw):
    n=len(h)
    rings=len(raw)
    a=np.arange(48)*np.pi/24.
    co=np.broadcast_to(raw*1e3,(n,rings,48,3)).copy()
    gain=ease(h,-24.,196.)
    # Ribbed, doubled edge. Fold allowance compresses on the raised side.
    for k,(x,y,z) in enumerate(((180.,149.,3.),(187.,155.,0.),(188.,157.,27.),(189.,158.,33.),
                              (187.,155.,36.),(196.,161.,44.),(191.,153.,63.))):
        sx=(1.2+.41*k)*np.sin(a*6-.29*k)+2.1*np.cos(3.*a-.36)
        sy=(1.1+.3*k)*np.sin(a*6-.29*k)+2.4*np.sin(a*3-.18)
        co[:,k,:,0]=(x+sx-gain*5.)*np.cos(a)
        co[:,k,:,1]=(y+sy-gain*4.)*np.sin(a)
        co[:,k,:,2]=h+z*(1.-.531*gain)+1.24*np.cos(5.*a)+1.19*np.sin(3.*a+.018*h)
    # A bending fold travelling up the side of the hip. Ease the lift off
    # towards the ribcage so that the shoulder rig still meets the neckline.
    for k in range(7,17):
        mild=[91.,108.,129.,168.,190.,209.,228.,268.,301.,336.][k-7]
        r=(mild-63.)/(336.-63.)
        z0=co[:,k,:,2].copy()
        z1=h+63.*(1.-.531*gain)
        dz=(z0-mild)
        co[:,k,:,2]=z1+r*(336.-z1)+dz*(1.-.65*gain*(1.-r))*(.456+.544*r)
        support=(1.-r)**2
        x0=co[:,k,:,0].copy()
        y0=co[:,k,:,1].copy()
        fold=2.8*np.cos(4.83*a+3.*r+.0043*h)+4.7*np.sin(2.*a+12.*r+.024*h)
        grid=(184.-r*25.+fold)*np.cos(a)
        co[:,k,:,0]=(1.-support*.801)*x0+support*.801*grid
        grid=(148.-r*29.+fold)*np.sin(a)
        co[:,k,:,1]=(1.-support*.801)*y0+support*.801*grid
    return co*.001

def save(tag):
    archive,flat,x=load()
    h=ridge(x)
    co=pullover(h,archive['shirt'])
    print('Arc',h.min(),h.max(),'time',np.max(np.abs(np.diff(h,axis=0))),'step',np.max(np.abs(np.diff(h,axis=1))))
    print('Height check',np.diff(co[:,:15,:,2],axis=1).min((0,2))*1e3)
    path=CACHE/'cast'/f'hem09_{tag}.npz'
    assert not path.exists()
    np.savez_compressed(path,uid=archive['uid'],chest=co.reshape(len(x),-1,3).astype('f'),
                        height=h.astype('f'),pants=flat.astype('f'))

if __name__=='__main__':save(sys.argv[1])
