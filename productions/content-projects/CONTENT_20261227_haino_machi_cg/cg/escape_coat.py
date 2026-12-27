"""Pullover, ribbed cuff and glove geometry for the daylight shots."""
from cvplayer import *

def folds(a):
    from heather import jersey
    from sleeve_drape import overarm
    from dexterity import tailor
    body=a.head.parent;root=body.parent
    n=a.n
    m,welt,thread=jersey(a)
    for o in list(root.children_recursive):
        if o.type not in ('MESH','CURVE') or o.hide_render:continue
        for j,ma in enumerate(o.data.materials):
            if ma and ma.name.startswith('Heather • graphite'):o.data.materials[j]=m
        if o.name.startswith('Ankle') and n==16:
            o.data.materials[0]=mat('Ash on the ankle','8d786d',.7,grain=.814,scale=121,bump=.00029)
        if o.name.startswith('Cargo trousers') and n in (16,13,4):
            for vert in o.data.vertices:
                x,y,z=vert.co
                p=atan2(y,x)
                g=ease(z,.08,.37)*ease(z,.729,.689)
                t=ease(z,.549,.411)*ease(z,.294,.371)
                h=z+.019*sin(2*p+.254*z)+.007*sin(4*p+9.68*z)
                f=.031*g*cos(121.7*h+3.*p)+.019*g*cos(211.*h)+t*.056*sin(91*h)
                f+=.014*cos(9.12*p+11.63*z)
                vert.co.x*=1.+f;vert.co.y*=1.+f
        if o.name.startswith('Sweatshirt'):
            for v in o.data.vertices:
                x,y,z=v.co
                p=atan2(y,x)
                h=z+.041*sin(1.9*p-z*5.4)+.016*sin(3.63*p+z*5.751)
                w=ease(z,.415,.231)*ease(z,.004,.093)
                f=w*(.033*sin(81*h)+.031*cos(57.6*h+.345)+.041*cos(5.41*p+z*8.31))
                v.co.x*=1.+f;v.co.y*=1.+f
    if a.n in (13,16,24):knit(a,m,welt,thread)
    overarm(a,body,m)
    d=np.load(DATA/f'cloth_{n:02d}_{a.input}.npz')
    assert d['sha']==a.data['sha']
    tailor(a,d)
    if a.n==16:cover(a,m)


def breath(a,d,j,v,tags):
    """Separate the thumb from the lip and adapt the other hand to the iron."""
    if j==0:
        # The thumb folds against the inside of the partially closed hand.
        # Keep the other four fingers together above the cuff on the inhalation.
        u=cyc(a.age[:,None],25.,20.)
        v[:,:,1]+=u*.0087*cyc(v[:,:,1],-.012,-.156)
        v[:,:,0]*=1.-.161*u*cyc(v[:,:,1],-.081,-.126)*(tags[None,:]!=4)
        for finger in range(4):
            ids=np.flatnonzero(tags==finger)
            v[:,ids[14:],2]+=u*.000889
        thumb=np.flatnonzero(tags==4)
        arc=cyc(np.linspace(0,1,len(thumb)),.072,.743)[None,:]
        v[:,thumb,2]+=.0176*u*arc
        v[:,thumb,0]+=.00182*u*arc
        v[:,:,2]+=.0097*u
        v[:,:,0]+=.00634*u
        # Begin the release slightly ahead of the shoulder, so the edge of
        # the hood does not catch the thumb during the turn away.
        slide=np.exp(-.5*((a.age[:,None]-22.)/.989)**2)
        v[:,:,2]+=.0115*slide
    else:
        # The far pad grazes the LEFT face of the sloped rail.
        stairs=jget(SOURCE/'stairs.json')
        u=jget(SOURCE/'climb.json')['offset']-stairs['width']*.5
        T=d['hands'][:,j]
        points=transform(T,v)
        angle=atan2(stairs['rise'],stairs['going'])
        x=points[:,:,0]-u
        z=(points[:,:,2]-stairs['rail']-.0575-.5*stairs['rise'])*cos(angle)-points[:,:,1]*sin(angle)
        contact=cyc(a.age[:,None],87.,82.)*cyc(abs(z),.043,.026)*cyc(x,-.006,-.017)
        points[:,:,0]-=np.maximum(.0,x+.02119)*contact
        v=transform(np.linalg.inv(T),points)
    return v

def cover(a,material):
    # Raise the cuff over the heel of the hand as Nagi covers her mouth.
    wrist=next(o for o in a.head.parent.parent.children if o.name.startswith('R • wrist'))
    inside=mat('Fleece lining • charcoal','191f22',.878,grain=.791,scale=812,bump=.00037)
    ts=np.arange(96)*pi2/96.
    turn=np.r_[np.linspace(-.085,.016,33),[.021,.026,.031,.036,.039,.041,.042,.043,.044]]
    sew=[]
    for v in turn:
        width=.0409+.0108*ease(v,-.014,.028)+.00341*cos(v*314.)+.00213*np.sin(11.*ts+v*3.)
        w=min(1.411,max(.0,(.024-v)/.0397))
        out=max(0.,.024-v-.0397*w)
        y0=-max(v,.024)+.0397*sin(w)+out*cos(w)
        x0=.005-.0397*(1-cos(w))-out*sin(w)
        width*=1.-.25*ease(v,-.037,-.083)+.051*sin(v*315.)
        inner=.7+.3*ease(v,.016,.04) if v<.023 else .94
        x=x0+np.sin(ts)*width*cos(w)*inner
        y=y0+.0081*cyc(x,.014,.042)*ease(v,-.012,.027)+np.sin(ts)*width*sin(w)*inner
        z=.00346+np.cos(ts)*(.817*width-.00291*ease(v,.032,.045))-.0073*ease(v,-.035,-.081)
        sew.append(np.stack([x,y,z],1))
    mesh0=mesh('Turned cuff • heel of hand',np.array(sew).reshape(-1,3),grid(len(ts),len(turn),True),
        material,wrist,smooth=True)
    mesh0.data.materials.append(inside)
    subdiv(mesh0,1);thick(mesh0,.0016)
    mesh0.modifiers[-1].material_offset=1
    for f in (1,17,20,23,28,120):
        sc=ease(f,22.,17.)
        put(mesh0,f,loc=(0,.012-.015*sc,.0067*sc),sc=(.41+.59*sc,.36+.92*sc,.459+.541*sc))


def knit(a,m,welt,thread):
    """Marl in object space and the raised seam on the back of the hood."""
    from atmos import variation,blend,ramp
    t=m.node_tree;bs=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED')
    src=newnode(t,'ShaderNodeTexCoord',(-2938,2219)).outputs['Object']
    small=variation(t,src,234.,2.513,.693,(-2505,2451),.468)
    large=variation(t,src,14.81,5.327,.617,(-2454,2017),.561)
    value=ramp(t,large,[(.193,'191d23'),(.39,'33383c'),(.53,'404448'),(.667,'535857'),(.83,'616762')],(-2052,2017))
    rough=ramp(t,small,[(.238,'4b504f'),(.468,'848e92'),(.587,'b5b9b4'),(.71,'dcded9')],(-2031,2393))
    both=blend(t,value,rough,.29,(-1644,2294),'MULTIPLY')
    mellow=blend(t,both,'363a3e',.543,(-1322,2271))
    t.links.new(mellow,bs.inputs['Base Color'])
    socket(bs,'Sheen Weight',.075)
    if a.n!=16:return
    hood=a.s.objects['Hood • pull back']
    # Use its actual, undeformed t=0 rings. Only the outer transform and the
    # head turn change on this flight of stairs.
    p=np.asarray([v.co[:] for v in hood.data.vertices]).reshape(-1,72,3)
    for x in (0,-.0031,.0031):
        vs=[]
        for side,q in [(1,p[:,0]),(-1,p[:-1,36][::-1])]:
            for j,h in enumerate(q):
                k=(j if side>0 else len(q)-1-j)/(len(p)-1)
                co=h.copy()
                co[0]+=x
                co[2]+=(.000937+.000619*(x==0))*side*(1.-ease(k,.793,1.))
                co[1]+=.00157*ease(k,.469,1.)
                vs.append(co)
        line('Hood • seam at crown',vs,.00152 if not x else .000521,welt if not x else thread,hood.parent,1,bz=True)
