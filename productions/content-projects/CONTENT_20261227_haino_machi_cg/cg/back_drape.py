"""Tailoring visible against daylight. Pinch the hem at both ankles, let
the centre of the open hood sag under its own weight, ease the rear yoke."""
from cvplayer import *
from pullback import arm_rig

def unrolled(a,body,color):
    cloth,rib,seam,under=color
    # Dense control sections begin under the neck and return inside the
    # chest. Leave a gap between the lip and the inside of the hood.
    lines=np.array([
        [.087,.043,.457,.434],[.119,.073,.506,.483],
        [.131,.098,.515,.501],[.132,.103,.522,.51],
        [.135,.108,.521,.513],[.136,.114,.507,.516],
        [.135,.123,.448,.517],[.136,.139,.396,.515],
        [.131,.158,.363,.511],[.136,.178,.366,.509],
        [.14,.185,.393,.508],[.141,.189,.401,.508],
        [.142,.193,.397,.506],[.145,.198,.393,.503],
        [.146,.199,.388,.501],[.152,.197,.383,.497],
        [.156,.191,.366,.486],[.157,.198,.352,.482],
        [.153,.193,.331,.476],[.14,.182,.312,.459],
        [.135,.17,.309,.436],[.126,.155,.315,.42],
        [.118,.129,.323,.393],[.098,.063,.358,.404]])
    w,d,h,k=curve(lines[None],121)[0].T[:,:,None]
    v=np.linspace(-1,1,135)[None]
    u=np.linspace(0.,1.,len(h))[:,None]
    theta=1.823*v
    mid=cyc(abs(v),.991,.06)
    c=np.cos(theta);s=np.sin(theta)
    # Tension lines converge toward the low point of the pocket.
    z=h+(k-h)*np.power(abs(v),1.53)
    z+=.0076*np.sin(4.722*v+6.43*u)+.00416*np.cos(7.34*v+11.3*u)
    z+=.0083*np.sin(2.14*v-1.46)+.0063*np.sin(v*4.-9.22*u)*mid
    z-=.0112*cyc(abs(v),.713,.979)+.0168*cyc(abs(v),.889,1.)
    y=.003+(d-.003)*c
    y+=.00661*np.sin(8.11*v+2.47*u+.727*np.cos(11.*u))
    y+=.0033*np.cos(11.3*u+5.8*v)+.0024*np.sin(7.*v+26.*u)*cyc(u,.113,.213)*cyc(u,.923,.672)
    y-=.011*np.exp(-np.square((u-.681+.043*np.cos(5.4*v))/.053))*mid
    x=w*s
    x+=.0071*np.cos(5.4*u+3.04*v)+.00388*np.cos(14*v+7.442*u)
    x*=1.-.21*cyc(abs(v),.809,.995)
    if a.n==5:
        z-=.0327*mid+.0197
        y*=.841
        x*=.917
    z+=.0131*cyc(u,.448,.804)*mid
    z-=.0171*cyc(abs(v),.63,.959)
    x*=1.-.162*cyc(abs(v),.76,.98)
    y+=.011*mid*cyc(u,.561,.919)
    if a.n==36:
        # The camera can see the lining. Let the two sloping inside edges
        # clear the back panel and meet beneath the nape, out of the light.
        weight=cyc(u,.106,.218)*cyc(u,.843,.594)*cyc(abs(v),.886,.347)
        y+=weight*(.0163+.0135*cyc(u,.46,.227))
        z+=.019*weight*cyc(u,.493,.17)
        z+=.0111*cyc(u,.32,.11)*mid
        z-=.009*cyc(u,.887,.537)*cyc(u,.316,.419)*mid
        z+=.012*cyc(u,.21,.432)*cyc(u,.75,.501)*cyc(abs(v),.066,.73)
        z+=.0064*np.sin(4.*v+17.2*u)*cyc(u,.337,.163)
        x+=.0042*np.sin(6.21*v+6*u)*cyc(u,.479,.137)
        # Round the back of the neck. A small off-centre tuck makes the
        # inner facing curve into the sun rather than standing rigid.
        tongue=cyc(u,.43,.176)*cyc(abs(v),.91,.214)
        z-=tongue*(.0223+.0052*np.sin(10.1*v-2.81*u))
        z-=.0091*cyc(abs(v),.541,.191)*cyc(u,.557,.334)
        y+=tongue*(.00618*np.cos(5.3*v-6.21*u)+.00567*np.sin(15.7*v-4.2*u))
        y-=.0095*np.exp(-np.square((v-.027+.331*(u-.21))/.091))*cyc(u,.451,.222)
        y+=.0033*np.cos(14.3*v+16.8*u)*cyc(u,.485,.076)
        y+=.00371*np.cos(4.21*v-23.8*u)
        z+=.0071*np.sin(5.3*v+3.09*u)*cyc(u,.676,.289)
    skin=np.stack([x,y,z],2)
    ids=np.repeat(np.where(np.arange(len(u)-1)<46,1,0),v.size-1)
    if a.n==36:
        under=mat('Cowl facing • jersey','30373a',.843,grain=.471,scale=567,bump=.000286,luster=.04)
    o=mesh('Cowl • open drape',skin.reshape(-1,3),grid(v.size,len(u)),[cloth,under],body,smooth=True,mid=ids)
    thick(o,.0037);subdiv(o,1)
    for j,r in [(54,.00213),(56,.00111),(61,.00071),(63,.000761)]:
        path=skin[j].copy()+np.c_[s[0],c[0],np.ones(v.size)]*.00128
        line('Hood edge • turned',path,r,cloth if j<55 else seam,body,1,bz=False)
    for k in (-1,0,1):
        path=skin[52:,v.size//2].copy()
        path[:,0]+=k*.00187
        path[:,1]+=.00192
        line('Hood • centre seam',path,.00117 if k==0 else .000411,rib,body,1,bz=False)
    return o

def ease_back(a,body):
    # Drop the shoulder from the edge of the neckline into the existing
    # articulated sleeves. Use the first three pattern stations as a yoke.
    from yoke import panel
    rig=next(r for r in body.parent.children if r.type=='ARMATURE')
    times=[1,28,56,73,78,81,85,89,95,108,120] if a.n==5 else list(range(1,120,4))+[120]
    for side,sign in [('R',-1),('L',1)]:
        o=a.s.objects['Fleece • folds '+str(sign)]
        xyz=np.array([v.co[:] for v in o.data.vertices]).reshape(-1,48,3)
        o.shape_key_add(name='Cut pattern')
        for j,f in enumerate(times):
            a.s.frame_set(f)
            b=rig.pose.bones['Upper arm.'+side]
            m=body.matrix_world.inverted()@rig.matrix_world@b.matrix@b.bone.matrix_local.inverted()
            T=np.asarray(m);U=T[:3,:3]
            patch=panel(xyz,sign,T,.0)
            st=cyc(xyz[:,:,2],.142,-.027)
            co=patch@U.T+T[:3,3]
            co[:,:,2]+=.0081*st-.018*cyc(sign*co[:,:,0],.149,.206)
            co[:,:,0]*=1.-.114*st-.048*cyc(xyz[:,:,2],.166,.118)
            # Scale the panel into the lighter pullover of this costume.
            co[:,:,1]*=1.-.061*st
            patch=(co-T[:3,3])@np.linalg.inv(U).T
            m0=cyc(xyz[:,:,2],.189,.074)
            disp=(patch-xyz)*m0[:,:,None]
            v=xyz+disp*(.501 if a.n==5 else .352)
            k=o.shape_key_add(name=f'Yoke • {f:03d}',from_mix=False)
            k.data.foreach_set('co',np.float32(v).ravel())
            for t in times[max(0,j-1):j+2]:
                k.value=float(t==f)
                key(k,t,'value')
    a.s.frame_set(1)

def herringbone(a):
    body=a.head.parent
    root=body.parent
    rig=arm_rig(root)
    for ob in list(root.children):
        if ob.name.startswith(('Cargo trousers','Stitch • leg')):hide(ob)
    jeans=mat('Cotton • herringbone','16171b',.86,.019,grain=.493,scale=613,bump=.000284,luster=.034)
    edge=mat('Herringbone • topstitch','242528',.818,.022,grain=.627,scale=812,bump=.00011)
    for s,side in [(-1,'R'),(1,'L')]:
        v=np.linspace(-.059,.796,195)[:,None]
        angle=np.arange(52)[None]*pi2/52
        A=angle+.034*np.sin(angle*3.25)
        # Stack short folds above and below the knee and gather the hem at
        # the ankle. Reduce profile as the two trouser legs pass one another.
        h=np.interp(v,[-.059,-.03,.012,.062,.094,.148,.216,.28,.323,.363,.387,.401,.419,.451,.488,.559,.623,.683,.716,.733,.747,.753,.779,.787,.796],
                   [.02,.066,.079,.081,.08,.078,.074,.07,.068,.067,.065,.061,.06,.057,.058,.056,.051,.045,.043,.041,.043,.038,.037,.036,.029])
        t=v+.013*np.cos(2.*A+.36*s)+.0056*np.cos(3.*A+31.*v)
        active=cyc(v,.036,.141)*cyc(v,.769,.699)
        w=h+.00173*np.sin(8.*A+11.23*v+.441*s)*active
        wr=.00393*np.cos(132.*t+.31*np.sin(18.6*t)+.39*s)
        wr+=.0029*np.cos(91.*t-.681*np.sin(6.3*A-2*t))
        w+=wr*(np.exp(-((v-.379)/.077)**2)+.711*np.exp(-((v-.708)/.079)**2))
        w+=.00215*active*np.cos(5*A+13.14*v)
        w+=.00181*np.exp(-np.square(np.sin(A-.62*s)*21.))
        z=v+.00413*active*np.cos(A*2+v*29.+s)+.00311*np.sin(A+v*76)*cyc(v,.336,.397)*cyc(v,.72,.56)
        x=w*np.cos(A)
        y=w*np.sin(A)*(1.09+.113*cyc(v,.281,.142))
        pts=np.stack([x,y,z],2)
        ids=np.r_[np.tile(np.where(np.sin(A[0]-.62*s)**2<.00076,1,0),len(v)-1),[0,0]]
        o=mesh('Cargo trousers • '+side,pts.reshape(-1,3),walls(len(v),A.size),[jeans,edge],root,smooth=True,mid=ids)
        rig.bind(o,'leg',s);subdiv(o,1)
