"""Cuffs and double-needle armholes for the service hall and the corridor."""
from cvplayer import *

def piping(guide,width,cord,sleeve,label,offset=0.):
    """A two-layer tube bent around a closed, non-planar loop in pattern space."""
    p=guide.copy()
    radial=unitv(p*np.array([1.,1.,0.]))
    tangent=unitv(np.roll(p,-1,0)-np.roll(p,1,0))
    side=unitv(np.cross(tangent,radial))
    normal=unitv(np.cross(side,tangent))
    p=p+offset*normal
    a=np.arange(8)[None,:,None]*(pi/4)
    co=p[:,None,:]+(np.cos(a)*normal[:,None,:]+np.sin(a)*side[:,None,:])*width
    idx=np.arange(co.size//3).reshape(-1,8)
    fs=np.stack([idx,np.roll(idx,-1,0),np.roll(np.roll(idx,-1,0),-1,1),np.roll(idx,-1,1)],-1).reshape(-1,4)
    o=mesh('Fleece • '+label,co.reshape(-1,3),fs,cord,sleeve.parent,smooth=True)
    g=[o.vertex_groups.new(name=v.name) for v in sleeve.vertex_groups]
    for i,x in enumerate(co.reshape(-1,3)):
        w=ease(x[2],.211,.359)
        if w<.999999:g[0].add([i],1.-w,'REPLACE')
        if w>.000001:g[1].add([i],w,'REPLACE')
    m=o.modifiers.new('Stitch to elbow','ARMATURE')
    m.object=sleeve.modifiers[0].object
    m.use_deform_preserve_volume=True
    subdiv(o,1)

def tailor(s,n):
    rolled=mat('Grey piping • sleeve head','292c2e' if n==26 else '30353a',.782,grain=.61,scale=523,bump=.00021)
    edge=mat('Twin needle • faded cotton','3c4144' if n==26 else '505056',.777,grain=.638,scale=725,bump=.00014)
    rib=mat('Rib • cuff tape','25292c',.886,grain=.61,scale=831,bump=.000531,luster=.018)
    for j in [-1,1]:
        ob=s.objects['Fleece • folds '+str(j)]
        raw=np.empty((len(ob.data.vertices)//48,48,3),'f')
        ob.data.vertices.foreach_get('co',raw.ravel())
        x,y,z=raw.transpose(2,0,1)
        r=np.hypot(x,y)
        d=np.arctan2(y,x)
        # Spring from the high side of the arm hole to the points at which
        # the fabric compresses on the medial side of the bent elbow.
        phase=z+.0087*np.cos(3*d+2.34)+.0126*np.sin(2*d+7.83*z-.48*j)
        pull=np.zeros_like(r)
        for i,(mid,slope,k,amp,w) in enumerate([
            (.134,-.016,.038,.0057,.0084),(.177,.047,.012,.0053,.0097),(.203,.013,-.022,.00497,.00937),
            (.234,-.008,.032,.00568,.00688),(.272,.012,.039,.00633,.00776),(.311,.014,.031,.00598,.00768),
            (.346,-.006,.034,.00597,.00694),(.382,-.025,.029,.0042,.0086),(.405,-.027,.01,.00325,.00681)]):
            u=(phase-mid-k*np.cos(d-.273)-slope*np.sin(d+.194))/w
            f=.59+.371*np.sin(i*.759+j*.473-2.0*d)+.137*np.cos(3*d+i*2.01)
            pull+=amp*(.738*np.exp(-((u-1.437)/1.341)**2)-np.exp(-(u*u)))*f
        zz=cyc(z,.017,.074)*cyc(z,.481,.417)
        radial=r.copy()
        for _ in range(9):
            radial[1:-1]=.245*radial[:-2]+.51*radial[1:-1]+.245*radial[2:]
        seam=.084+.024*np.sin(d*j+1.47)+.0053*np.cos(d*2+.61)
        # A pair of narrow channels on either side of the rolled seam catches
        # the light as the sleeve turns. Taper before the hand leaves the cuff.
        v=1. if n==26 else 1.17
        add=zz*((radial-r)*.426+v*pull-.00165*np.cos(9*d+7.8*z)*cyc(z,.351,.071))
        add-=.00314*np.exp(-((z-seam)/.00354)**2)
        add+=.0036*np.exp(-((z-seam+.0061)/.00476)**2)
        add+=.00263*np.exp(-((z-.449)/.0037)**2)
        add-=.00168*np.exp(-((z-.455)/.0038)**2)
        add+=.00088*np.cos(23*d+.42)*cyc(z,.482,.511)*cyc(z,.537,.526)
        if n!=26:
            add+=.00324*cyc(z,-.009,.041)*cyc(z,.203,.096)
            add+=.00251*cyc(z,.341,.397)*cyc(z,.487,.459)
        else:add*=.634
        x+=np.cos(d)*add;y+=np.sin(d)*add
        ob.data.vertices.foreach_set('co',raw.ravel())
        ob.data.update()
        # Use the first intersection at each meridian. Very close rows can
        # have their z-order reversed after adding the compression folds.
        def at(zs):
            row=np.arange(48)
            ix=np.maximum((z>=zs).argmax(0),1)
            a,b=raw[ix-1,row],raw[ix,row]
            t=(zs-a[:,2])/np.maximum(.00001,b[:,2]-a[:,2])
            return a+(b-a)*t[:,None]
        seamline=np.median(seam,axis=0)
        for target,w,m,name,o in [(seamline-.0038,.001773,rolled,'armhole',.000483),
                      (seamline-.00816,.000727,edge,'lockstitch',.000673),
                      (seamline-.0112,.000439,edge,'backstitch',.000644),
                      (.4516,.001675,rib,'cuff top',.000742),(.4591,.001069,rolled,'cuff seam',.000692),
                      (.4642,.000584,edge,'double row',.000651),(.4961,.00121,rib,'ribbing',.000713),
                      (.5229,.001013,rib,'cuff bound edge',.000419)]:
            guide=at(target)
            assert np.all(np.isfinite(guide)) and np.abs(guide).max()<.6
            piping(guide,w,m,ob,name,o)
