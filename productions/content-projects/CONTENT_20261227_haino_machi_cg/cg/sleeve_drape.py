"""Longitudinal cloth gathers in local bone space. Retain both old attachment lines."""
from cvplayer import *

def cubic(a,b,c,d,t):
    return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))

def overarm(a,body):
    rig=next(r for r in body.parent.children if r.type=='ARMATURE')
    outer=bpy.data.materials['Stained lab coat']
    if a.n==28:
        a.s.objects['Rubber gauntlet.001'].scale.z*=.789
    for ob in list(body.parent.children):
        if ob.hide_render:continue
        if ob.name.startswith('Stitch • arm'):
            hide(ob);continue
        if not ob.name.startswith('Sleeve • '):continue
        s=-1 if ob.vertex_groups[0].name.endswith('.R') else 1
        # Fit a smooth pattern through sleeve control sections, then corrugate
        # the white cotton near the contracted side and the rim of the glove.
        ns=24
        data=np.array([v.co[:] for v in ob.data.vertices]).reshape(-1,ns,3)
        assert len(data)==30
        zbar=data[:,:,2].mean(1)
        Q=np.arange(48)*.5
        j=np.int32(Q)
        loops=cubic(*[data[:,(j+k)%ns] for k in (-1,0,1,2)],(Q-j)[None,:,None])
        fine=np.interp(np.linspace(-.055,.538,184),zbar,np.arange(len(data)))
        fine=np.unique(np.r_[np.arange(0.,30.),fine])
        i=np.minimum(len(data)-2,np.int32(fine))
        points=cubic(*[loops[np.clip(i+k,0,len(data)-1)] for k in (-1,0,1,2)],(fine-i)[:,None,None])
        A=Q[None,:]*pi2/ns
        Z=points[:,:,2]
        phi=A*s
        stretch=cyc(Z,.024,.133)*cyc(Z,.398,.321)
        scale=.0112 if a.n==28 else .0095 if a.n in (33,34) else .00678
        rate=29.6+4.83*np.sin(phi*2.)*.337
        T=Z+.0088*np.sin(2*phi+.188)+.00623*np.sin(phi*3.0-24.6*Z)+.0033*np.sin(phi+Z*77.)
        crease=pi2*rate*T+.71*np.sin(3*phi-11.*Z)+.637*s
        folding=.6*np.cos(crease)-.294*np.cos(2.*crease-.178)-.089*np.sin(3.*crease+.871)
        gathered=np.exp(-((Z-.285)/.127)**2)*(.717+.223*np.cos(phi+.15)+.219*np.cos(phi*3.0+Z*12))
        ripple=stretch*(gathered*scale*folding+.00238*np.sin(13.*phi+Z*84.)+.00124*np.sin(5*phi-112.*Z))
        ripple+=.00332*np.cos(11.*phi-12.9*Z+.9*np.sin(Z*47+phi*3.))*cyc(Z,-.036,.016)*cyc(Z,.224,.161)
        # A pair of raised seams at the underarm edge. Keep the seam attached
        # to the cloth in the fully posed mesh.
        ripple+=.00156*np.cos(A)**358*cyc(Z,-.028,.031)*cyc(Z,.399,.34)
        points[:,:,0]+=ripple*np.cos(A)
        points[:,:,1]+=ripple*np.sin(A)
        points[:,:,2]+=.00212*stretch*np.cos(crease+1.536)*gathered
        # The white under-sleeve tapers as it enters the latex bell.
        lead=.328 if a.n==28 and s<0 else .247 if a.n==28 else .271
        taper=(1.-.311*cyc(Z,lead,lead+.068)-.352*cyc(Z,lead+.05,lead+.138))
        if a.n==28 and s<0:taper=1.-.349*cyc(Z,.382,.458)
        elif a.n!=28:taper*=1.-.091*cyc(Z,.244,.301)
        elif s>0:taper*=1.-.381*cyc(Z,.253,.307)
        points[:,:,:2]*=taper[:,:,None]
        hide(ob)
        vertices=points.reshape(-1,3)
        o=mesh('White sleeve • elbow gathers '+str(s),vertices,walls(len(points),len(Q),True),outer,body.parent,smooth=True)
        groups=[o.vertex_groups.new(name=v.name) for v in ob.vertex_groups]
        for j,pt in enumerate(vertices):
            w=ease(pt[2],.211,.359)
            if w<.999999:groups[0].add([j],1.-w,'REPLACE')
            if w>.000001:groups[1].add([j],w,'REPLACE')
        mod=o.modifiers.new('Sleeve • preserved elbow','ARMATURE')
        mod.object=rig;mod.use_deform_preserve_volume=True
        subdiv(o,1)
