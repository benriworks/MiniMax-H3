"""Transparent-looking, curved moving corneas with a fitted limbus and a wet eyelid."""
from cvplayer import *

def wire(t,a,b):
    if hasattr(a,'node'):t.links.new(a,b)
    else:b.default_value=a
def arithmetic(t,op,u,v,x,y):
    g=newnode(t,'ShaderNodeMath',(x,y));g.operation=op
    wire(t,u,g.inputs[0]);wire(t,v,g.inputs[1])
    return g.outputs[0]
def mixrgb(t,u,v,fac,x,y,op='MIX'):
    g=newnode(t,'ShaderNodeMixRGB',(x,y));g.blend_type=op
    for k,val in enumerate([fac,u,v]):wire(t,val,g.inputs[k])
    return g.outputs[0]
def shades(t,u,li,x,y):
    g=newnode(t,'ShaderNodeValToRGB',(x,y))
    c=g.color_ramp
    for j,(p,h) in enumerate(li):
        step=c.elements[j] if j<2 else c.elements.new(p)
        step.position=p
        step.color=color(h)
    wire(t,u,g.inputs[0]);return g.outputs[0]
def limbus(a,target,side):
    if 181<=a.n<=184:
        from fogbound import pale_orbit
        return pale_orbit(a,target,side)
    if a.n==29:
        from amber import coral
        return coral(a,target,side)
    m=mat('Iris • '+side,'211517',.255)
    t=m.node_tree;bs=next(k for k in t.nodes if k.type=='BSDF_PRINCIPLED')
    bs.location=(618,121)
    next(k for k in t.nodes if k.type=='OUTPUT_MATERIAL').location=(904,121)
    o=newnode(t,'ShaderNodeTexCoord',(-2225,116))
    o.object=target
    xy=newnode(t,'ShaderNodeVectorMath',(-2021,196));xy.operation='MULTIPLY'
    t.links.new(o.outputs['Object'],xy.inputs[0]);xy.inputs[1].default_value=(1,1,0)
    lens=newnode(t,'ShaderNodeVectorMath',(-1771,196));lens.operation='LENGTH'
    t.links.new(xy.outputs[0],lens.inputs[0])
    radius=lens.outputs[1]
    col=arithmetic(t,'MULTIPLY',radius,.544,-1557,146)
    wh='838693' if a.n==22 else '8d818b' if a.n==7 else '69585d' if a.n==35 else '776863'
    if a.n in (7,35):
        wh='8795a4' if a.n==7 else '928080'
    if a.n==29:wh='dcf393'
    if a.n==19:wh='c4b6af'
    if a.n==18:wh='51484a'
    iris=shades(t,col,[(.018,'010203'),(.247,'040509'),(.292,'080509'),(.374,'291d17' if a.doctor else '100a0c'),
       (.452,'0d080b'),(.496,'080911'),(.523,'0b0c12'),(.544,'343334'),(.587,'8e9084' if a.n==29 else '483b3e'),
       (.661,wh),(.927,'aba389' if a.n==29 else '6f696e' if a.n==7 else '574449' if a.n not in (18,22) else '373136' if a.n==18 else '52556a')],-1225,356)
    # A reflected soft box occupies only the upper portion of the corneal cap.
    node=newnode(t,'ShaderNodeSeparateXYZ',(-1769,-177));t.links.new(xy.outputs[0],node.inputs[0])
    def spot(cx,cy,dx,dy,x,y,loss=.0):
        u=arithmetic(t,'ADD',node.outputs[0],-cx,x,y)
        v=arithmetic(t,'ADD',node.outputs[1],-cy,x,y-193)
        u=arithmetic(t,'DIVIDE',u,dx,x+181,y)
        v=arithmetic(t,'DIVIDE',v,dy,x+181,y-193)
        i=arithmetic(t,'MULTIPLY',u,u,x+364,y)
        j=arithmetic(t,'MULTIPLY',v,v,x+364,y-193)
        m=arithmetic(t,'ADD',i,j,x+552,y)
        h=arithmetic(t,'SUBTRACT',1.,m,x+742,y);h.node.use_clamp=True
        return h
    wipe=spot(.097,.388,1.136,.394,-1551,-503)
    tint0='1a2d42' if a.n in (7,35) else '293341' if a.n==22 else '525651' if a.n==29 else '2c3232'
    iris=mixrgb(t,iris,color(tint0),wipe,-703,206,'ADD')
    attr=newnode(t,'ShaderNodeAttribute',(-901,697))
    attr.attribute_name='Shadow of eyelid'
    luma=attr.outputs['Fac']
    u=mixrgb(t,iris,luma,1.,-381,329,'MULTIPLY')
    if a.n==22:
        flash=spot(.338,-.077,.066,.177,-1554,-945)
        back=spot(-.407,-.102,.07,.142,-1553,-1378)
    elif a.n==19:
        flash=spot(-.344,.298,.168,.155,-1554,-945)
        back=spot(.393,.207,.183,.084,-1553,-1378)
    elif a.n==7:
        flash=spot(.391,.371,.397,.081,-1554,-945)
        back=spot(.576,.463,.087,.128,-1553,-1378)
    elif a.n==29:
        flash=spot(.041,.513,.642,.085,-1554,-945)
        back=spot(.421,.346,.12,.093,-1553,-1378)
    else:
        flash=spot(-.368,.328,.125,.103,-1554,-945)
        back=spot(.362,.194,.064,.076,-1553,-1378)
    highlight='635861' if a.n==18 else 'bad2e4' if a.n!=29 else 'd5e68d'
    u=mixrgb(t,u,tint(highlight,1.473),flash,-146,654,'ADD')
    u=mixrgb(t,u,tint(highlight,1.112),back,89,511,'ADD')
    dark=mixrgb(t,u,(.331,.392,.41,1),1.,258,348,'MULTIPLY')
    t.links.new(dark,bs.inputs['Base Color']);t.links.new(u,bs.inputs['Emission Color'])
    socket(bs,'Emission Strength',a.gain*(.231 if a.n==18 else .589 if a.n!=29 else .742))
    socket(bs,'Specular IOR Level',.045);socket(bs,'Roughness',.235)
    socket(bs,'Coat Weight',.041)
    socket(bs,'Coat Roughness',.141)
    return m

def orbit(a,j,up,down):
    N=a.N;side='RL'[j]
    v=a.live
    w=49 if a.n in (7,29,35,22) else 27
    top,bottom=[curve(v[:,ids],w) for ids in (up,down)]
    T=a.camera(top);B=a.camera(bottom)
    along=np.linspace(0,1,w)
    vertical=np.linspace(0,1,15)
    u=np.sin(pi*along)
    axis=unitv(T[:,[-1]]-T[:,[0]])
    curtain=T[:,-1,:2]-T[:,0,:2]
    # The lens and sclerotic occupy the depth between the opening and the back
    # of the socket. Surface normals follow a convex cornea, even on a blink.
    z=(T[:,:,2]+B[:,:,2])*.5
    gap=norm(T-B)
    opening=gap.max(1)
    q=vertical[None,:,None,None]
    scl=top[:,None]+q*(bottom-top)[:,None]
    tx=T[:,None]+q*(B-T)[:,None]
    cap=np.sqrt(np.clip(1.-(vertical*2-1)**2,0,1))
    bulge=(np.clip(gap/.010,0,1)*.00173)[:,None]*cap[None,:,None]
    # Mid-edges of the cornea are proud of the black skirt by ~0.25 mm.
    tx[:,:,:,2]+=(.00015-bulge*.62)*norm(a.proj[:,2,:3])[:,None,None]
    pts=transform(a.undone,tx.reshape(N,-1,3))
    target=empty('Corneal axis • '+side,parent=a.skull)
    current=a.iris[:,j]
    uv_pupil=current[:,:2].copy()
    if a.n==9:
        glance=cyc(a.age,15.,9.)+cyc(a.age,93.,96.)*cyc(a.age,109.,105.)
        uv_pupil[:,0]-=glance*current[:,2]*(.423 if j else .177)
        uv_pupil[:,1]+=glance*current[:,2]*(.152 if j else .142)
        shift=cyc(a.age,109.,113.)*cyc(a.age,120.,116.)
        uv_pupil[:,0]+=shift*current[:,2]*(.229 if j else .184)
        eyelids=.5*(a.project(top)[:,int(w//2)]+a.project(bottom)[:,int(w//2)])
        rest=cyc(a.shut[j],.25,.75)
        uv_pupil[:,1]+=(eyelids[:,1]+.283*current[:,2]-uv_pupil[:,1])*rest
    loc=a.unproject(uv_pupil[:,None],z.mean(1)[:,None])[:,0]
    plane=np.eye(4)[None].repeat(N,axis=0)
    magnification=norm(a.proj[:,2,:3])
    # A viewing-angle correction to the otherwise spherical iris is limited to
    # match the measured outside diameter of the limbus, including foreshortening.
    rmm=current[:,2]*z.mean(1)/a.lens/magnification
    rmm=np.clip(rmm,.00485,.00762)
    if a.n==22:rmm*=1.04
    if a.n==19:rmm*=.891
    if a.n==7:rmm*=1.055 if j==0 else 1.071
    if a.n==29:rmm*=1.002
    if a.n in (31,32):rmm*=.929
    if a.n==35:rmm*=.979
    if a.n==7:rmm*=.992
    if a.n==9:rmm*=1.-.054*glance
    wx=norm(a.project(top)[:,-1]-a.project(top)[:,0])
    aspect=np.clip(wx/np.maximum(current[:,2]*4.55,1),.81,1.)
    if a.n==9:aspect*=1.-.242*glance
    if a.n==29:
        center=.5*(a.project(top)[:,0,0]+a.project(top)[:,-1,0])
        aspect*=1.-.104*cyc(abs(current[:,0]-center),17.1,70.)
    for f in range(N):
        # local positive Y is up, positive Z towards the lens.
        xf=a.undone[f,:3,:3]@np.diag([aspect[f],-1,-1])*rmm[f]*magnification[f]
        plane[f,:3,:3]=xf
    plane[:,:3,3]=loc
    keypose(target,plane)
    iris=limbus(a,target,side)
    eye=surface('Sclera and cornea • '+side,pts,grid(w,len(vertical)),iris,a.skull,level=1)
    ap=eye.data.attributes.new(name='Shadow of eyelid',type='FLOAT',domain='POINT')
    shade=(.178+.822*cyc(vertical,.034,.612)-.353*cyc(vertical,.81,1))[:,None]
    shade=shade*(.369+.631*cyc(u,.02,.679))
    if a.n==35:
        shade*=.491+.508*cyc(u,.111,.792)
        shade*=1.-.24*cyc(vertical,.679,1.)[:,None]
    if a.n==7:
        shade*=.471+.529*cyc(u,.074,.619)
    if a.n==29:
        shade=(.018+1.021*cyc(vertical,.031,.49)-.728*cyc(vertical,.766,1.))[:,None]
        shade=shade*(.037+.963*cyc(u,.271,.822))
        shade*=.84+.16*np.cos(2*pi*vertical[:,None]+pi)
        shade*=.884+.117*cyc(u,.531,.847)
        ap.data.foreach_set('value',np.float32(shade).ravel())
        red=eye.data.attributes.new(name='Corneal redness',type='FLOAT',domain='POINT')
        redness=(1.-cyc(u,.163,.837))[None,:]*(.133+.761*vertical[:,None])
        red.data.foreach_set('value',np.float32(redness.ravel()))
        ap=eye.data.attributes['Shadow of eyelid']
    ap.data.foreach_set('value',np.float32(shade).ravel())
    # Two curved narrow rims follow actual blinks. Keep the line on the upper
    # lid dark, with just a filament of moisture in the lower lid.
    wet=mat('Lower lid • wet tissue','754648' if a.n!=29 else '937c75',.227,.063,glow=.091*a.gain if a.n==29 else .0)
    shade=mat('Eyelash root • umber','241717' if a.n!=29 else '2f221f',.411)
    border=mat('Tear meniscus','bcaaa3',.145,.093,glow=.309*a.gain,alpha=.57)
    rim=top.copy();rim[:,:,1]-=.00011
    r=.000235 if a.n==29 else .000328 if not a.doctor else .000308
    trace('Tarsal margin • '+side,rim,r*(.159+u**.669),shade,a.skull,k=6)
    rim=bottom.copy();rim[:,:,1]-=.000122
    trace('Tear lake • '+side,rim,(.000198 if a.n==29 else .000194)*(.397+u)*(1.-.821*a.shut[j][:,None]),wet,a.skull)
    rim[:,:,2]+=.00017;rim[:,:,1]-=.00021
    trace('Lower glint • '+side,rim,(.0000482 if a.n==29 else .000082)*(.063+u)*(1.-.927*a.shut[j][:,None]),border,a.skull,k=5)
    if a.n in (7,29,35):
        # Warm, slightly uneven lacrimal papilla, attached to the inside of the
        # moving lid. A wet dot appears where it catches the overhead light.
        mucosa=mat('Tear duct • fibrous','926755' if a.n==29 else '73423e',.273,.09,.112*a.gain,grain=.44,scale=794,bump=.000421)
        glint=mat('Tear duct • glint','b6b69a',.112,.31,.774*a.gain,alpha=.72)
        u=np.linspace(.764 if a.n==29 else .796,1.,18)
        t=np.linspace(0.,1.,12)
        A,B=[curve(z,101)[:,np.rint(100*u).astype(int)] for z in (top,bottom)]
        scale=.985-.987*cyc(u,.801 if a.n==29 else .848,.981)
        scale+=.111*np.exp(-((u-.913)/.035)**2)
        block=B[:,None]+(A-B)[:,None]*t[None,:,None,None]*(1-scale)[None,None,:,None]
        z=np.sin(t[:,None]*pi)*np.sin((u[None,:]-.764)*pi/.236)
        block[:,:,:,1]-=.000409+.00139*z
        duct=surface('Medial canthus',block,grid(len(u),len(t)),mucosa,a.skull,level=1)
        rim=block[:,8,6:14].copy()
        rim[:,:,1]-=.000192;rim[:,:,2]+=.000131
        trace('Tear duct • point glint',rim,.000082*np.sin(np.linspace(0.,pi,8)),glint,a.skull)
    return top,bottom,opening
def eyes(a):
    a.eyes=[]
    for j,links in enumerate(EYES):a.eyes.append(orbit(a,j,*links))
