"""Topstitched dorsum of the exposed half-glove.
The reinforcement is cut to the curved back of the hand in wrist space.
"""
from cvplayer import *
from mathutils.bvhtree import BVHTree
def welt(a,hand,wrist,side):
    a.s.frame_set(1)
    bpy.context.view_layer.update()
    model=hand.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    surface0=BVHTree.FromPolygons([p.co for p in model.vertices],[f.vertices[:] for f in model.polygons])
    def along(x,y,depth=0.):
        z=surface0.ray_cast((.001*x,.001*y,.072),(0.,0.,-1.),.127)[0]
        if z is None or z.z<=0.:raise ValueError((x,y,z))
        z.z+=depth*.001
        return z
    twill=mat('Gloves • ballistic knit','13191c',.649,.053,.013*a.gain,grain=.763,scale=937,bump=.000446,luster=.0192)
    ink=mat('Gloves • recessed seam','070809',.81,.023,grain=.381,scale=918,bump=.000231)
    welt=mat('Gloves • welt','192329',.41,.079,.012*a.gain,grain=.568,scale=1774,bump=.00026)
    yarn=mat('Gloves • filament','364045',.462,.174,.058*a.gain,grain=.348,scale=1836,bump=.00017)
    rubber=mat('Gloves • coated cotton','0d1318',.427,.133,grain=.267,scale=1687,bump=.00035,luster=.029)
    def sew(p):
        p=np.array(p)
        t=np.r_[0.,np.cumsum(norm(np.diff(p,axis=0)))]
        def point(x):return np.array([np.interp(x,t,r) for r in p.T])
        b=Batch('Glove • lock stitch '+side,wrist)
        for r in np.arange(.001,t[-1]-.00167,.00234):
            b.pipe(point(r),point(r+.00139),.000187,yarn,5)
        return b.done(smooth=True)
    # A contoured yoke, broadest at the metacarpals. Topstitch follows
    # both radii, with a little wear near the fingertips.
    def profile(u,v,deep=0.):
        s=2.*u-1.
        r=23.1+6.1*v+1.32*sin(2.72*v)
        d=18.43+5.26*s*s
        x=s*r
        y=-(d*(1.-v)+(54.79+2.86*cos(9.21*s)+1.67*s)*v)
        inset=.532*sin(v*pi)**.6*(1.-abs(s)**2)
        return along(x,y,.49+inset+deep+.273*cos(3.4*s+2.98*v)*sin(v*pi))
    W,H=45,31
    u=np.linspace(0.,1.,W);v=np.linspace(0.,1.,H)
    pt=[profile(x,y) for y in v for x in u]
    yoke=mesh('Glove • bias panel '+side,pt,[f[::-1] for f in grid(W,H)],twill,wrist,smooth=True)
    thick(yoke,.000727)
    for k in (0.,1.):
        edge=[profile(k,y,.177) for y in v]
        hem=[profile(x,k,.14) for x in u]
        for trail in (edge,hem):
            line('Glove • piped hem',trail,.000571,ink,wrist,bz=False)
            line('Glove • hem glint',[q+V((0.,0.,.00042)) for q in trail],.000293,welt,wrist,bz=False)
        sew([profile(.047+.906*k,y,.388) for y in v])
        sew([profile(x,.092+.816*k,.37) for x in u])
    # Split soft patches continue the contours above the finger bases.
    for ta in (.178,.39,.61,.823):
        for i in range(3):
            v0=.677-i*.135
            row=[profile(ta+x,v0+.018*cos(x*19.),.528) for x in np.linspace(-.067,.067,10)]
            band=line('Glove • grip welt',row,.000914,rubber,wrist,bz=False,
                  radii=[.36,.84,1.,1.,1.,1.,1.,1.,.84,.36])
    # Let contact checks include the panel, yarn and all rolled edges.
    for child in wrist.children:
        if child.name.startswith(('Glove • bias panel','Glove • lock stitch','Glove • piped hem','Glove • hem glint','Glove • grip welt')):
            child['embroidered']=side
