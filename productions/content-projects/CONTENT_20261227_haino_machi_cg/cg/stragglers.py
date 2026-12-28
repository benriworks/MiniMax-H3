"""C18. The four recognisable pursuers stay on independent footfall schedules."""
from arcade import *
from mathutils import Vector as V
from functools import lru_cache

# Heel-strike times, measured on the plate. Alternate right and left.
# The extensions before and after the cut keep stride lengths at the boundary.
heel=[
[-76,-56,-36,-15,5,22,41,59,81,99,117,135,153,171],
[-79,-57,-36,-15,6,25,46,69,90,110,132,152,174,194],
[-51,-34,-17,1,19,36,52,68,84,105,124,146,164,184],
[-52,-34,-16,5,22,41,59,77,94,108,124,145,165,186]]
@lru_cache(None)
def track():return jget(SOURCE/'stragglers.json')
def walk_into_light(a,i,m):
    data=track()
    marks=data['marks'][i]
    c=V(data['camera']);focal=data['focal']
    # Dimensions remain fixed. Project lateral sway from each independently
    # observed eye ray, and solve vertical reach with the heel contacts.
    S=[1.138,1.225,1.22,1.129][i]
    a.scale=S
    a.root.scale=(S,)*3
    a.width=[.987,1.019,.988,1.034][i]
    a.face.scale=([1.07,1.057,1.027,1.135][i],1.01,[1.061,1.052,.985,1.106][i])
    a.torso.scale.x*=.93
    a.torso.scale.y*=1.039
    for s in [-1,1]:
        leg=a.rig.objects['leg',s]
        for v in leg.data.vertices:
            if v.co.z>.24:
                w=1.04+.113*ease(v.co.z,.18,.517)+.065*sin(v.co.z*92+2.*s)
                v.co.x*=w;v.co.y*=w
    for o in a.body.children:
        if o.name.startswith('Raincoat'):
            if i==1:o.hide_render=True;o.hide_viewport=True
            if i==3:o.scale.x=1.071;o.scale.z=1.077
        if o.name.startswith('Shirtfront'):
            o.scale.x=1.064
    if i==3:
        for h in (-1,1):
            pts=[]
            for v in np.linspace(0,1,19):
                for u in np.linspace(0,1,13):
                    b=-1.189+2.616*u
                    pts.append((h*(.174+.064*v)*cos(b),(.192+.012*v)*sin(b)+.062*v,
                        .326-.658*v+.017*v*cos(7*u)+.017*v*cos(14*u)))
            o=mesh('Open wool coat',pts,grid(13,19),m,a.body,smooth=True)
            thick(o,.006);subdiv(o,1)
    for o in a.face.children:
        if o.name.startswith(('Breeze','Short cut')):
            o.scale.x=[1.05,1.,.947,1.017][i]
            o.scale.z=[1.,.838,.796,.794][i]
            if i==3 and o.name.startswith('Short cut'):
                o.scale=(1.034,.984,.897);o.location.y+=.026
    if i==3:
        # Receding brow, close-cut grizzled temple.
        for s in [-1,1]:
            ball('Temple',(s*.063,.002,.068),(.022,.065,.057),'181e20',a.face,(16,-21*s,6))
    if i==1:
        for s in (-1,1):
            box('Worn patch',(s*.108,-.125,.306),(.072,.031,.061),m,a.body,.007,(0,s*7,s*29))
            box('Pocket flap',(s*.109,-.136,.336),(.087,.033,.021),m,a.body,.004,(-7,s*9,s*32))
            for o in a.body.children:
                if o.name.startswith('Coat pocket'):o.hide_render=True;o.hide_viewport=True
    # Weight at the neck and a shirt crushed by the coat. Different damage on every jacket.
    def pinch(j,phi,p):
        p.x+=.0034*sin(16*phi+j*.6)
        p.y+=.0046*cos(11*phi+j*1.43)
        p.z+=.00837*sin(7*phi+j*.77)
        return p
    lathe('High collar',[(.453,.141,.123),(.488,.139,.111),(.514,.116,.109),(.541,.097,.091,-.007),
        (.563,.084,.087,-.012),(.561,.066,.066)],m,a.body,n=36,soft=1,fn=pinch)
    murk=masonry('Ash on his coat '+str(i),['262b31','473930','424644','1e242a'][i],
            .812,.024,.978,29,.0053)
    fray=masonry('Shirt | '+str(i),['313636','36393c','555752','353938'][i],.81,.063,.948,41,.0021)
    for h in [-1,1]:
        row=[(.523,.051,-.088),(.488,.089,-.131),(.411,.101,-.18),(.357,.091,-.188),
             (.322,.078,-.195),(.297,.091,-.192),(.236,.084,-.173),(.196,.088,-.16),
             (.141,.104,-.172),(.093,.093,-.168),(.005,.104,-.183),(-.069,.129,-.18)]
        pts=[];pop=[]
        for j,(z,x,y) in enumerate(row):
            for f in np.linspace(0,1,15):
                rr=sin(91*z+6.81*f-2.913*i+.6*h);rr1=cos(147*z+12.71*f+5.721*h+.116*i)
                xx=h*x*(1-.37*int(i==0))+.0087*rr
                pts.append((xx*(1-f)+h*(.17+.039*cos(7.41*z))*f,y+.132*f*f+.009*rr+.004*rr1,z+.0049*rr+.0081*rr1))
                pop.append((xx*(1-f)-h*f*.008,y+.022-.009*sin(pi*f)+.0174*rr+.0071*rr1+.131*ease(z,.315,.49)*f,z-.011*f+.0078*rr1-.22*f*ease(z,.216,.521)))
        o=mesh('Lining',pts,grid(15,len(row)),murk,a.body,smooth=True)
        thick(o,.016);subdiv(o,1)
        line('Coat braid',pts[::15],.005,murk,a.body)
        o=mesh('Unbuttoned',pop,grid(15,len(row)),fray,a.body,smooth=True)
        thick(o,.005);subdiv(o,1)
        for v in a.body.children:
            if v.name.startswith(('Ragged collar','Placket wear','Shirtfront','Fold.','Lapel','Turned collar')):
                v.hide_render=True;v.hide_viewport=True
        line('Turnover',[(h*.047,-.109,.527),(h*.13,-.13,.451),(h*.077,-.203,.386),
            (h*.05,-.204,.335)],.028,fray,a.body,radii=[.36,1,.64,.047])
        line('Lining fold',[(h*.043,-.112,.492),(h*.035,-.189,.34),
             (h*.025,-.17,.277),(h*.01,-.193,.215),(h*.022,-.16,.093),
             (h*.037,-.187,-.005),(h*.049,-.18,-.078)],.0071,murk,a.body)
        for z in (.179,.308,.077):cyl('Rusty Stud',(.023*h,-.191,z),.0062,.023,'756453',a.body,n=8,rot=(90,0,0))
    # Set distance from the visible road plane, with lateral sway independently
    # measured in the plate. The foot and the eyes need not share a vertical plane.
    y0,y1=[(544.,611.),(523.,584.),(516.,566.),(542.,604.)][i]
    def depth(f):
        u=(f-1.)/119.
        return focal*c.z/(y0-360.+(y1-y0)*u)-.063
    def ray(f,u,v):
        d=depth(f)
        return c+V(((u-202.5)*d/focal,d,(360-v)*d/focal))
    def act(f):
        u,v,slope=marks[f-1]
        ph=np.interp(f,heel[i],np.arange(len(heel[i])))*.5
        p=cos(pi2*ph);q=sin(pi2*ph)
        roll=[-2.4,-4.8,5.6,-2.8][i]+.331*slope
        pitch=[7.9,5.2,4.7,7.9][i]+3.51*q-2.885*ease(f,24,1)
        yaw=[6.2,4.3,-3.,-5.16][i]+2.118*p
        rot=Q((0,0,yaw))
        chest=Q((pitch,roll,5.32*p))
        head=(rot@chest).inverted()@Q((6.37+3.26*q,slope+.971,2.805*sin(2*ph)+.636*yaw))
        at=ray(f,u,v)
        offset=chest@(V((0,-.021,.618))+head@V((0,-.0743*a.face.scale.y,.044*a.face.scale.z)))
        hip=at-S*(rot@offset)
        arms={}
        for s in (-1,1):
            k=p*s;lag=q*s
            spread=[.108,.072,.044,.053][i]
            reach=[.099,.037,.027,.059][i]-.115*k+.042*lag+.023*sin(2.7*ph+6.3*s)
            shoulder=chest@V((s*.175*a.width,0,.431))
            hand=unit((s*(spread+.026*cos(2.2*ph)), -reach, -.509+.024*lag))
            arms[s]=(shoulder+hand*(.526-.008*k),
                 fingers_along((s*.019,-.255-.16*k,-1),(s,-.28,.012)),
                 [.489,.413,.48,.576,.675],.281,(.409*s,1,-.47))
        return hip,rot,chest,head,arms
    acts=[act(f) for f in range(1,121)]
    feet={}
    # Mean motion follows the road center-line. Each support point is held on
    # the asphalt while the pelvis and sternum are free to shift above it.
    for k,F in enumerate(heel[i][:-1]):
        s=1 if k%2 else -1
        t=mix(F,heel[i][k+1],.612 if F<1 else .553)
        lo=max(0,round(t)-8);hi=min(120,round(t)+9)
        if hi<lo+1:lo,hi=(0,5) if t<0 else (115,120)
        x=np.mean([h[0].x for h in acts[lo:hi]])
        feet[k]=V((x+.097*s*S,c.y+depth(t)+.174*S,0))
    dg=bpy.context.evaluated_depsgraph_get()
    sole=next(o for o in a.shoes[-1].root.children if o.name.startswith('White midsole'))
    pts=np.asarray([q.co for q in sole.evaluated_get(dg).data.vertices])
    trace=[]
    for f,(hip,rot,chest,head,arms) in enumerate(acts,1):
        k=np.searchsorted(heel[i],f,side='right')-1
        support={};base=hip.z
        for j in (k,k-1):
            s=1 if j%2 else -1
            u=(f-heel[i][j])/(heel[i][j+2]-heel[i][j])
            split=(heel[i][j+1]-heel[i][j])/(heel[i][j+2]-heel[i][j])
            u=.5*u/split if u<split else .5+.5*(u-split)/(1.-split)
            v=ease(u,.564,1.)
            p=V((0.,0.,0.))
            pitch=path(u,(0,-9),(.103,0),(.427,0),(.562,15),(.67,28),(.83,7),(.934,-11),(1.,-9))
            yaw=[1.,3.,-4.,-2.][i]+s*7.3
            tilt=Q((pitch,0,yaw))
            p.z=(-np.min(pts@np.asarray(tilt.to_matrix()[2]))+.00073+.067*sin(pi*v)**1.214)*S
            p.y-=S*(.08*sin(R(pitch))+.067*(1-cos(R(pitch))))
            support[s]=(j,v,p,tilt,hip+rot@V((s*.079*S,0,0)))
        trace.append(support)
    # Project onto each feasible reach disk. In the swing phase a point is a
    # blend of two stationary footprints, so distribute its correction across them.
    prior={k:x.copy() for k,x in feet.items()}
    for it in range(52):
        delta=0.
        for support in (reversed(trace) if it%2 else trace):
            for s,(j,v,p,tilt,root) in support.items():
                offset=root-p-feet[j].lerp(feet[j+2],v)
                reach=sqrt(max(.0001,(.80462*S)**2-offset.z**2))
                offset.z=0.;excess=offset.length-reach
                if excess<=1e-5:continue
                step=offset.normalized()*excess/((1.-v)**2+v*v)
                delta=max(delta,excess)
                for key,w in [(j,1.-v),(j+2,v)]:
                    feet[key]+=step*w
                    for axis,limit in [(0,.037),(1,.097)]:
                        base=prior[key][axis]
                        feet[key][axis]=max(base-limit,min(base+limit,feet[key][axis]))
        if delta<.0001:break
    metrics=[]
    for f,(hip,rot,chest,head,arms) in enumerate(acts,1):
        support={};base=hip.z
        for s,(j,v,p0,tilt,root) in trace[f-1].items():
            p=p0+feet[j].lerp(feet[j+2],v)
            support[s]=(p,tilt)
            d=p-root
            hip.z=min(hip.z,p.z+sqrt(max(.01,(.80534*S)**2-d.x*d.x-d.y*d.y)))
        shoes={s:(rot.inverted()@(p-hip)/S,rot.inverted()@q,(.138*s,-1.,0)) for s,(p,q) in support.items()}
        a.pose(f,hip,rot,hip=(0,0,0),torso=chest,head=head,neck=(0,-.021,.618),feet=shoes,
               arms=arms,jaw=.66+.137*cos(f*.109+i),brow=.51,blink=.023,look=(1.61*cos(f*.24),-5.784))
        metrics.append((f,(base-hip.z)*focal/depth(f),hip.z/S))
    metrics=np.asarray(metrics)
    print('Front rank',i,'eye height correction(px) mean/max, hip height',
          np.round([np.mean(metrics[:,1]),np.max(metrics[:,1]),np.min(metrics[:,2]),np.max(metrics[:,2])],3))
    print('Adjusted at',metrics[metrics[:,1]>.14,:2].round(2))
    a.report()


def back_row(i):
    x0,y0,sx,sy,S,female=[(-.672,7.68,-.648,4.741,1.087,True),
        (1.056,7.964,.993,4.788,1.111,True),(.275,8.12,.164,4.893,1.169,False),
        (-.084,9.357,-.148,6.634,1.122,False),(.813,9.492,.735,6.319,1.126,False),
        (-.827,10.863,-.67,7.886,1.155,False)][i-4]
    a=Walker(123+i,'sick','f' if female else 'm',scale=S)
    for o in a.face.children:
        if o.name.startswith('Eyes'):
            o.material_slots[0].material=mat('Colourless','8c978e',.494,glow=.512)
            o.location.y-=.0025
    if female:
        for h in [-1,1]:
            line('Long locks',[(h*.073,-.049,.092),(h*.088,-.045,.03),(h*.1,-.012,-.047),
                 (h*.128,-.014,-.126),(h*.146,-.025,-.194)],.026,'1c1e1f',a.face,radii=[.66,1,1.31,1.61,.531])
    start=V((x0,y0,0));travel=V((sx-x0,sy-y0,0))
    seed=.166*i;cycle=[2.711,2.868,3.03,2.821,3.088,2.444][i-4]
    stride=travel.length/(S*cycle)
    dg=bpy.context.evaluated_depsgraph_get()
    sole=next(k for k in a.shoes[-1].root.children if k.type=='MESH')
    verts=np.asarray([v.co for v in sole.evaluated_get(dg).data.vertices])
    for f in Set.frames(2):
        ratio=(f-1)/119.
        p=start+travel*ratio;ph=seed+ratio*cycle
        w=sin(pi2*ph);q=cos(pi2*ph)
        m=gait(ph,False,stride,.696,0.)
        m['hip']=V((.023*w,0,.813+.012*cos(pi2*ph*2)))
        rot=Q((0,0,3.84*w))
        body=Q((7.2+5.11*w,4.87*q,4.23*w))
        m['torso']=body
        for side in (-1,1):
            u0=ph+(.5 if side<0 else 0.)
            step=floor(u0);u=u0-step
            v=ease(u,.559,1.)
            at=(step+v+.267-seed-(.5 if side<0 else 0.))/cycle
            pos=start+at*travel+V((.094*side*S,0,0))
            pitch=path(u,(0,-7),(.11,0),(.458,0),(.684,18),(.853,2),(1.,-7))
            shoe=Q((pitch,0,side*7))
            pos.z=(-np.min(verts@np.asarray(shoe.to_matrix()[2]))+.0007+sin(pi*v)*.041)*S
            foot=rot.inverted()@(pos-p)/S
            m['feet'][side]=(foot,rot.inverted()@shoe,(.103*side,-1,0))
            d=foot-(m['hip']+V((side*.079,0,0)))
            m['hip'].z=min(m['hip'].z,foot.z+sqrt(max(.002,.804**2-d.x**2-d.y**2)))
        for side in (-1,1):
            shoulder=m['hip']+body@V((.175*side*a.width,0,.431))
            hand=unit((side*(.07+.071*w),-.064-.115*q*side,-.477))
            m['arms'][side]=(shoulder+.518*hand,relaxed(side),.38,.37,(.6*side,1,-.4))
        a.pose(f,p,rot,head=(-3.63+3.711*w,5.29*q+7*sin(i*3.927),4.716*w),**m)
