"""C23. Build the sleeve head as an extension of the back yoke.

At each pose the arm bone deforms the forearm. A curved transition between
chest and bicep is solved in local bone coordinates at the keyed poses.
This avoids a rigid cap turning independently of the shoulders.
"""
from cvplayer import *

def turn(points,a,b,weight):
    delta=V(a).rotation_difference(V(b))
    axis=np.array(delta.axis)
    theta=delta.angle*weight
    c=np.cos(theta)[:,:,None];s=np.sin(theta)[:,:,None]
    return points*c+np.cross(axis,points)*s+axis*(points@axis)[:,:,None]*(1.-c)

def panel(pts,side,transform,duck):
    R=transform[:3,:3]
    p0=transform[:3,3]
    d=R[:,2]
    right=np.array([side,0.,0.])
    z=pts[:,:,2]
    h=cyc(z,.122,.182)
    t=np.clip((z+.055)/.226,0.,1.)
    # Arclength from the neckline to the underarm notch. The tiny reduction
    # on the inside keeps the four cloth panels clear of each other.
    start=np.array([.021*side,.000,.389])
    free=p0+.171*d
    u=t[:,:,None]
    control=np.array([.132*side,.004,.406])
    centre=start*(1.-u)**3+3.*control*(1.-u)**2*u+3.*(p0+.038*d)*u*u*(1.-u)+free*u**3
    unit=pts@R.T
    unit-=z[:,:,None]*d
    radial=turn(unitv(unit),d,right,cyc(t,.802,.071))
    theta=np.arctan2(pts[:,:,1],pts[:,:,0])
    back=cyc(radial[:,:,1],-.52,.735)
    outside=cyc(radial[:,:,0]*side,-.537,.69)
    width=.1161-.0211*t
    width+=back*(.024-.0145*t)
    width+=outside*.0091
    width+=.011*cyc(radial[:,:,2],.063,.811)*cyc(t,.445,.16)
    # Narrow the wedge where the inner sleeve runs into the side seam.
    width-=.043*cyc(radial[:,:,0]*side,.15,-.822)*cyc(t,.742,.201)
    width-=.023*cyc(radial[:,:,2],-.08,-.734)*cyc(t,.893,.414)
    # The line of stitching drops away to the outside seam, crossing obliquely.
    band=z-.082-.023*np.sin(theta*side+1.47)
    width-=.00412*np.exp(-(band/.0048)**2)
    width+=.00167*np.exp(-((band+.006)/.004)**2)
    bias=z+.029*np.cos(2.*theta+.22)+.015*np.sin(theta*3.+1.1)
    width+=.00265*np.cos(6.*theta+6.4*side*t)
    width+=.0038*np.cos(76.*bias+theta*side+.757*np.cos(14.*bias))*cyc(t,.139,.65)
    width+=.00338*duck*np.cos(.61+49*bias-3.1*theta*side)
    wrinkle=np.cos(9.*theta+.18*np.sin(t*19.))
    width+=.00169*wrinkle
    base=cyc(t,.514,.052)
    width-=.0421*base
    xyz=centre+width[:,:,None]*radial
    xyz[:,:,2]-=.021*cyc(t,.57,.096)
    if side==1:
        # Pressure from the palm compresses the hidden edges of the seam.
        y=xyz[:,:,1]
        y+=.045*cyc(-y,.024,.11)*cyc(xyz[:,:,2],.264,.339)*duck
    local=(xyz-p0)@np.linalg.inv(R).T
    return pts+(local-pts)*(1.-h[:,:,None])

def sew(a,body):
    rig=next(r for r in body.parent.children if r.type=='ARMATURE')
    timeline=[1,26,42,48,51,53,55,57,59,61,63,65,67,70,74,80,90,100,110,120]
    parts={}
    for i,tag in enumerate('LR'):
        o=a.s.objects['Fleece • folds '+str(1-2*i)]
        pts=np.array([v.co[:] for v in o.data.vertices]).reshape(-1,48,3)
        parts[tag]=(o,pts,1-2*i)
        o.shape_key_add(name='Cut pattern')
    for j,f in enumerate(timeline):
        a.s.frame_set(f)
        for tag,(o,points,sign) in parts.items():
            bone=rig.pose.bones['Upper arm.'+tag]
            now=body.matrix_world.inverted()@rig.matrix_world@bone.matrix@bone.bone.matrix_local.inverted()
            xyz=panel(points,sign,np.array(now),ease(f,50,68))
            k=o.shape_key_add(name=f'Shoulder • {f:03}',from_mix=False)
            k.data.foreach_set('co',xyz.astype('f').ravel())
            for m in timeline[max(0,j-1):j+2]:
                k.value=float(m==f)
                key(k,m,'value')
    a.s.frame_set(1)
