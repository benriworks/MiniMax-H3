"""C26. The long dolly follows Nagi's approach. All keys are in metres."""
from pumps import *
def advance(a,detail,cam):
    data=jget(SOURCE/'approach.json')
    drape=TrouserDrape(a)
    cam.data.dof.aperture_fstop=5.15
    for f in range(1,121):
        t=timeat(f)
        q=data['pose'][f-1]
        pos=V((q[0],q[1],0))
        yaw=Q((0,0,q[3]));inv=yaw.inverted()
        chest=Q(q[4:7]);head=Q(q[7:10])
        def local(p):return inv@(V(p)-pos)
        feet={};arms={};a.shoulders={}
        for s in [-1,1]:
            foot=data['legs'+str(s)][f-1]
            hand=data['glove'+str(s)][f-1]
            a.shoulders[s]=local(hand[:3])
            flex=.252+.039*sin(2.613*t+s)
            grip=[flex,flex+.106,flex+.144,flex+.161,.527]
            palm=fingers_along((s*(.039+.038*sin(t*2.63+s)),-.121-.04*cos(t*2.31),-1),(s*.742,-1,-.006))
            arms[s]=(local(hand[6:9]),inv@palm,grip,.109,(.38*s,.67,-.41),local(hand[3:6]))
            feet[s]=(local(foot[:3]),inv@Q(foot[3:6]),(s*.102,-1,0),local(foot[6:9]))
        a.pose(f,pos,yaw,hip=(0,0,q[2]),torso=inv@chest,head=chest.inverted()@head,
               feet=feet,arms=arms,brow=.646+.075*cos(t*1.471),look=(1.32+.789*cos(t*1.678)-1.33*sin(t*1.77),2.17-.927*cos(t*1.934)),
               blink=blinkat(t,1.526,3.48))
        drape.apply(a,feet,f)
        for shape in detail:
            shape.value=.713+.166*ease(f,38,67);key(shape,f,'value')
        x,y,z,angle,fl,dx=data['cam'][f-1]
        p=V((x,y,z))
        shoot(cam,f,p,p+V((0,cos(angle),-sin(angle))),degrees(2*atan(360/fl)),a.wp())
        cam.data.shift_x=-dx/720
        key(cam.data,f,'shift_x')
    a.report()
    mark('Steam',.309);mark('Left foot',2.56);mark('Right foot',4.42)
    Set.scene.view_settings.exposure=-.684


def shield(a):
    m=a.head.mask;m.scale=(.847,1.038,.883)
    m.location.z+=.00079
    knit=bpy.data.materials['Heather • graphite']
    # Pool the knit at the nape and in front, leaving space for the moving chin.
    def wrinkle(i,t,p):
        z=p.z
        p.z+=.006*cos(4*t+z*36)+.0061*sin(3*t-z*41)
        p.z-=.013*max(0,-sin(t))*ease(z,.381,.528)
        p.y+=.0064*sin(t*7+z*67)+.0041*cos(t*3-z*94)
        p.x+=.0042*sin(t*5+z*23)+.0021*cos(t*7+z*126)
        return p
    lathe('Nape • gathered knit',[(.379,.115,.095,-.014),(.426,.126,.101,-.023),(.442,.134,.096,-.026),
        (.463,.122,.085,-.036),(.484,.117,.083,-.032),(.488,.113,.081,-.036),(.501,.112,.08,-.039),
        (.509,.104,.076,-.032),(.522,.105,.071,-.032),(.542,.083,.07,-.031),(.546,.072,.064,-.031),
        (.554,.069,.063,-.028),(.563,.061,.061,-.024),(.569,.066,.064,-.028),(.567,.046,.045,-.018)],
        knit,a.body,n=64,soft=2,fn=wrinkle)
    for s in (-1,1):
        line('Gathered collar',[(s*.106,.026,.549),(s*.104,-.054,.485),(s*.081,-.091,.461),(s*.029,-.116,.439),(0,-.121,.439)],
             .0117,knit,a.body,roundness=4,radii=[.046,.943,.957,.681,.016])
        # Ribbed ends turn into the cowl.
        hoop('Eyelet',(s*.071,-.117,.485),.0071,.0013,'323535',a.body,(115,0,0))


def valve_mask(m):
    """The low profile valve and two oval filter holders on the corridor respirator."""
    silicone=mat('Graphite • rubber','262e31',.551,grain=.171,scale=326,bump=.000163)
    strap=mat('Woven webbing','435257',.862,grain=.631,scale=293,bump=.000417)
    main=mat('Brushed nickel • nose shield','89999d',.368,.291,grain=.188,scale=319,bump=.000107)
    trim=mat('Edge of the seal','ccdad5',.274,.421,grain=.261,scale=488,bump=.000079)
    wall=mat('Breathing valve','171f27',.455,.156,grain=.278,scale=332,bump=.000086)
    lathe('Face seal',[(-.058,.027,.017,.004),(-.053,.045,.029,.005),(-.034,.054,.046,.001),
          (-.018,.058,.052,.002),(.002,.061,.046,.004),(.014,.047,.039,.006),
          (.032,.022,.024,-.003),(.039,.012,.012,-.008)],silicone,m,n=64,soft=2)
    # Bridge is moulded in one piece. The underside rises above the intake.
    def bridge(x,t):
        u=abs(x)/.057
        upper=.041-.043*u**1.097
        lower=-.001-.031*min(u/.576,1.)**1.123-.004*u
        z=upper*(1-t)+lower*t
        y=(-.042+.027*u**1.416)*(1-t)+(-.071+.042*u**1.464)*t
        y+=-.0029*exp(-(x/.0031)**2)-.0022*sin(pi*t)
        return (x,y,z)
    rail=np.linspace(-.057,.057,69)
    v=[bridge(x,u) for x in rail for u in np.linspace(0,1,13)]
    o=mesh('Brushed nickel • chevron',v,grid(13,len(rail)),main,m,smooth=True)
    thick(o,.0041);subdiv(o,1)
    line('Mask • rolled edge',[bridge(x,.011) for x in rail],.00131,trim,m,bz=False)
    line('Mask • inside edge',[bridge(x,.99) for x in rail],.0018,silicone,m,bz=False)
    for s in (-1,1):
        for h in (-1,1):
            path0=[(.05,-.025,.004),(.059,-.013,.009),(.071,.018,.021+h*.024),
                (.074,.046,.036+h*.035),(.067,.088,.041+h*.052),(.048,.135,.048+h*.051),(.0,.16,.053+h*.047)]
            vv=[(s*x,y,z+k*.0056) for x,y,z in path0 for k in (-1,1)]
            o=mesh('Elastic strap',vv,grid(2,len(path0)),strap,m,smooth=True)
            thick(o,.0019);subdiv(o,2)
        block=empty('Tapered side casing',(s*.045,-.031,-.018),m,(17,s*26,s*62))
        for i,(r,y,h,k) in enumerate([(.031,0,.015,silicone),(.029,-.007,.004,main),(.025,-.009,.005,strap),(.022,-.012,.001,silicone)]):
            b=cyl('Filter pad',(0,y,0),r,h,k,block,56,(90,0,0),.00103)
            b.scale.y*=1.021
        for r,y,ma in [(.024,-.013,main),(.022,-.013,wall),(.02,-.0135,wall)]:
            hoop('Seal',(0,y,0),r,.00112,ma,block,(90,0,0),40)
        tab=empty('Strap clip',(s*.046,-.055,-.002),m,(16,s*31,s*38))
        box('Moulding',(0,0,0),(.016,.008,.047),main,tab,.003)
        for j in range(3):
            box('Slot',(0,-.004,.011*(j-1)),(.012,.005,.008),strap,tab,.0011)
            box('Clip',(0,-.006,.011*(j-1)+.004),(.015,.002,.0027),trim,tab,.00057)
    intake=empty('Intake',(0,-.058,-.022),m,(18,0,0))
    def shape(i,t,p):
        if p.y>0:
            p.y-=.0032*max(.0,1-p.z/.03)*max(0,sin(t))**3
        return p
    lathe('Tapered cartridge',[(-.009,.024,.033),(-.004,.025,.032),(.004,.024,.024),(.015,.021,.018),
             (.022,.019,.019),(.025,.019,.019),(.027,.0175,.0175),(.032,.0169,.0169)],silicone,intake,n=64,rot=(90,0,0),fn=shape,soft=1)
    cyl('Filter',(0,-.031,0),.0167,.006,wall,intake,52,(90,0,0),.00073)
    for j in range(3):
        hoop('Filter • rolled edge',(0,-.025-j*.004,0),.0189-j*.00074,.00151,main if j==0 else silicone,intake,(90,0,0))
    for j in range(9):
        z=(j-4)*.0032;r=sqrt(.015**2-z*z)
        tube('Screen',(-r,-.034,z),(r,-.034,z),.00041,'273030',intake)


class TrouserDrape:
    """Compress the inner upper thigh against a shared medial surface in a deep crouch.
    Rig-space corrective shapes can be adjusted in the delivered scene, without drivers."""
    def __init__(self,a):
        self.pts={};self.active={};self.ob={}
        self.f=sorted(set(list(range(1,121,4))+list(range(36,64,2))+list(range(87,108,2))+[120]))
        for s in (-1,1):
            o=a.rig.objects['leg',s]
            o.shape_key_add(name='Rest')
            xyz=np.array([tuple(v.co) for v in o.data.vertices],dtype=np.float64)
            self.pts[s]=xyz;self.active[s]=xyz[:,2]<.304
            self.ob[s]=o
    def apply(self,a,feet,f):
        if f not in self.f:return
        k=self.f.index(f)
        tip={s:np.array(feet[s][3]) for s in (-1,1)}
        hip={s:np.array(a.hip)+[.079*s,0,0] for s in (-1,1)}
        def bone(q,s):
            p=hip[s];v=tip[s]-p
            return p+np.clip(((q-p)@v)/v.dot(v),0,1)[:,None]*v
        for s in (-1,1):
            r=np.asarray(a.rig.prev['leg',s].to_matrix(),dtype=np.float64)
            r[:,2]*=np.linalg.norm(tip[s]-hip[s])/.402
            pts=self.pts[s].copy();ix=self.active[s]
            q=pts[ix]@r.T+hip[s]
            # The plane equidistant from opposing centre lines bends with both legs.
            for _ in range(4):
                u=bone(q,s);v=bone(q,-s)
                n=u-v;n/=np.linalg.norm(n,axis=1)[:,None]
                gap=((q-.5*(u+v))*n).sum(axis=1)
                shift=np.where(gap<.00117,.00117-gap,0.)
                if _==0:
                    shift+=.00292*np.exp(-((gap-.00117)/.00921)**2)
                q+=n*shift[:,None]
            pts[ix]=(q-hip[s])@np.linalg.inv(r).T
            obj=self.ob[s].shape_key_add(name='Seat • %03d'%f,from_mix=False)
            obj.data.foreach_set('co',pts.astype('f').ravel())
            for j in range(max(0,k-1),min(len(self.f),k+2)):
                obj.value=float(k==j);key(obj,self.f[j],'value')
            obj.value=0.
            action=self.ob[s].data.shape_keys.animation_data.action
            for layer in action.layers:
                for sec in layer.strips:
                    for bag in sec.channelbags:
                        for curve in list(bag.fcurves)[-1:]:
                            for point in curve.keyframe_points:point.interpolation='LINEAR'


def grime(head,fallen):
    t=head.rig['o'].data.materials[0].node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    tc=newnode(t,'ShaderNodeTexCoord',(-1663,1981)).outputs['Object']
    a=variation(t,tc,86 if fallen else 136,5.38,.724,(-1424,1984),.372)
    pat=ramp(t,a,[(.241,'31231d'),(.388,'824941'),(.481,'b8957a'),(.581,'e8d0ba'),(.692,'f3f1ed')],(-1114,1948))
    col=blend(t,bs.inputs['Base Color'].links[0].from_socket,pat,.473 if fallen else .317,(-706,1975),'MULTIPLY')
    t.links.new(col,bs.inputs['Base Color'])
    if fallen:
        b=newnode(t,'ShaderNodeBump',(-352,1845))
        socket(b,'Strength',.334);socket(b,'Distance',.00196)
        t.links.new(a,b.inputs['Height']);t.links.new(b.outputs['Normal'],bs.inputs['Normal'])
def raglan(a):
    # Follow the actual shoulder slope including all the displaced fabric folds.
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    o=a.torso.evaluated_get(dg)
    m=texcloth('Seam • raglan','393d40',.874,171)
    for s in (-1,1):
        for side in (-1,1):
            path0=[]
            for u in np.linspace(.0,1.,57):
                x=s*(.073+.095*u)+side*.0027
                z=.497-.124*u-.01*u*u
                ok,p,n,k=o.ray_cast(V((x,-.298,z)),V((0,1,0)))
                if ok:path0.append(p+n*.00032)
            if len(path0)>7:
                r=[.1+.89*max(0,sin(pi*i/(len(path0)-1)))**.53 for i in range(len(path0))]
                line('Raglan • piping',path0,.00123,m,a.torso,bz=False,radii=r)
