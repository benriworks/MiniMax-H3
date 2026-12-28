"""Uprights, pilot motion and lens used by the compound entrance."""
from report import *
GAP=.673
H=2.201
def gridwork(light=False):
    pole=corroded('Post • enamel','597d90','434f54',4.496)
    steel=mat('Tension ring','4c626d',.46,.621)
    stone=aged('Post foot','707476','3e4643',scale=9.471)
    for s in range(-3,10):
        y=2.138*s if s<=0 else GAP+2.026*min(1,s-1)+2.402*max(0,s-2)
        if light and s not in [0,1,2]:continue
        b=cyl('Upright • '+str(s),(0,y,H*.5),.0195,H,pole,n=24,bev=.0018)
        cyl('Rain plug',(0,y,H),.0228,.016,pole,n=20,bev=.0031)
        for zz in [.1,.478,.719,1.192,1.654,2.094,2.166]:
            cyl('Clamp',(0,y,zz),.024,.013,steel,n=20,bev=.0017)
        box('Fence • footing',(0,y,.006),(.141,.105,.045),stone,bev=.0064)
    maille(pole,steel,light)
def animate(a,cam,data):
    for f in range(1,121):
        t=timeat(f)
        x,y,z,theta,v,fl=data['cp'][f-1]
        hip=data['pose'][f-1]
        pos=V((*hip[:2],0));yaw=Q((0,0,hip[3]));inv=yaw.inverted()
        chest=Q(hip[4:7]);head=Q(hip[7:10])@Q((5.483*(1-ease(f,48,63)),.0,-.432))
        def local(p):return inv@(V(p)-pos)
        arms={};feet={}
        a.shoulders={}
        for s,which in [(1,'left'),(-1,'right')]:
            ft=data[which][f-1]
            feet[s]=(local(ft[:3]),inv@Q(ft[3:]),(.135*s,-1,.01))
            sh=data['glove'+str(s)][f-1]
            a.shoulders[s]=local(sh[:3])
            mat=Matrix([sh[9:12],sh[12:15],sh[15:18]])
            arms[s]=(local(sh[6:9]),inv@mat.to_quaternion(),sh[18:23],.063,(.56*s,.74,-.58),local(sh[3:6]))
        a.pose(f,pos,yaw,torso=inv@chest,head=chest.inverted()@head,hip=(0,0,hip[2]),
               arms=arms,feet=feet,look=(-3.8+1.17*sin(2.6*t),-2+3.7*cos(t*3.221)),brow=.471,
               blink=blinkat(t,.746,1.72,2.866,4.077))
        cp=V((x,y,z))
        shoot(cam,f,cp,cp+V((-sin(theta),cos(theta),0)),degrees(2*atan(360/fl)),a.wp())
        cam.data.shift_y=(v-360)/720
        cam.data.dof.aperture_fstop=8.913-6.116*ease(f,90,111)
        key(cam.data,f,'shift_y');key(cam.data.dof,f,'aperture_fstop')
    a.report()
def through(data,light=True):
    with group('The gate'):
        gridwork(light)
        if light:
            box('Test surface',(0,2,-.05),(9,22,.10),'4c5557')
            sky('a1d3ff',1.108,'b8ddfc','5a99d1')
            sun((.581,-.913,1.069),'c2e2f8',1.241,27.56)
    with group('Nagi • dropping the harness'):
        a=Actor('nagi',mask=True,wind=.538)
        a.face.scale=(1.091,1.114,1.051)
        # Elastic outside the upper hairline. The short lower strap follows the jaw.
        m=texcloth('Upper elastic','637679',.529,232)
        for s in (-1,1):
            path=[(.055,-.079,.003),(.072,-.054,.023),(.082,-.029,.046),(.092,.001,.065),
                (.093,.027,.082),(.082,.067,.109),(.064,.088,.116),(.046,.104,.126),(.026,.111,.13),(0,.112,.131)]
            v=[(x*s,y+.0018*k,z+.0069*k) for x,y,z in path for k in [-1,1]]
            band=mesh('Mask • head strap',v,grid(2,len(path)),m,a.face,smooth=True)
            thick(band,.0022);subdiv(band,2)
        a.torso.scale=(1.021,1.064,1.008)
        area('Sky light',(2.918,-.915,3.829),(.411,.222,1.471),'d9ecfc',91,2.614)
        area('In the grass',(.751,-2.132,.751),(.611,.361,1.2),'c5d8da',22.8,1.131)
        area('From the yard',(-2.438,1.576,2.939),(.1,.09,1.04),'8fbbf5',178.5,1.493)
        cam=camera((1.96,-3.34,1.07),(.23,.74,.98),41.7,fstop=7.1)
        animate(a,cam,data)
    if not light:
        with group('Cut loose'):
            from lost_chute import drop
            drop(data)
    mark('Unclip the harness',.208);mark('Canopy on the grass',1.816)
    mark('Post',2.558);mark('Through',3.553);mark('Run',4.357)
    Set.scene.view_settings.exposure=-.548


def maille(pole,steel,light):
    zinc=mat('Woven zinc','6e7c87',.416,.574,grain=.197,scale=116,bump=.00028)
    dark=mat('Zinc • tarnish','485968',.604,.333)
    b=Batch('Tie wires')
    for ya,yb in [(-6.414,0),(GAP,20.117)]:
        if light:
            ya=max(ya,-2.138);yb=min(yb,GAP+2.026)
        for z in (.049,H-.034):
            b.pipe((0,ya,z),(0,yb,z),.0156,pole,13)
        for z in (.734,1.193):
            b.pipe((0,ya,z),(0,yb,z),.0018,steel,6)
    for y,s in [(0,-1),(GAP,1)]:
        for i,z in enumerate([.132,.281,.442,.559,.713,1.069,1.172,1.374,1.539,1.773,1.962,2.088]):
            pt=V((0,y,z))
            if i in (4,6,8):
                b.pipe(pt,pt+V((0,0,.019)),.022,steel,18)
                b.pipe(pt+V((.003,-s*.011,.012)),pt+V((.018,-s*.043,-.003)),.0064,dark,9)
                b.b(pt+V((.019,-s*.039,.0)),(.014,.029,.013),dark,(28*s,-5,19))
            b.pipe(pt+V((0,s*.014,0)),pt+V((0,s*.063,.024)),.0013,zinc,4)
            b.pipe(pt+V((0,s*.014,.009)),pt+V((0,s*.06,-.026)),.00148,zinc,4)
    b.done()
    def cut(y):
        a=-y
        edge=.043
        if y<0:
            edge=max(.043,.059+.714*ease(a,.198,.621)+.086*sin(a*11)
                     +.834*ease(a,.957,1.288)-1.58*ease(a,1.463,2.101))
            if a>2.122:edge=.043
        return edge
    def weave(x0,x1,label,close):
        b=Batch(label)
        dx=.08377;dz=.10362
        for i in range(-2,24):
            z0=.047+i*dz
            for j in range(-2+floor(x0/dx),2+ceil(x1/dx)):
                y0=j*dx
                for s in (-1,1):
                    k=y0+s*.5*dx
                    top=z0+dz*.5
                    if min(k,y0)>x1 or max(k,y0)<x0 or top<max(.05,cut(y0)) or z0>H-.037:continue
                    ylo=0 if y0>=x0 and y0<=x1 else ((x0 if y0<x0 else x1)-y0)/(k-y0)
                    yhi=1 if k>=x0 and k<=x1 else ((x0 if k<x0 else x1)-y0)/(k-y0)
                    lo=max((.054-z0)/(.5*dz),ylo,0)
                    hi=min((H-.035-z0)/(.5*dz),yhi,1)
                    if lo<hi-.005:
                        def c(t):
                            y=y0+(k-y0)*t;z=z0+dz*.5*t
                            return (.00159*s*cos(pi*t),y,z)
                        c1=c(lo);c2=c(hi)
                        b.pipe(c1,c2,.00179 if close else .00156,zinc if (i+j)%5 else dark,5 if close else 4)
                    # Lower vertex to the adjacent vertex of the preceding row.
                    k=y0+s*.5*dx
                    zprev=z0-dz*.5
                    if zprev<cut(y0) or z0<.05:continue
                    lo=max((z0-H+.035)/(.5*dz),ylo,0)
                    hi=min((z0-.054)/(.5*dz),yhi,1.)
                    if lo<hi-.005:
                        def c(t):
                            y=y0+(k-y0)*t;z=z0-dz*.5*t
                            return (-.00159*s*cos(pi*t),y,z)
                        b.pipe(c(lo),c(hi),.00171 if close else .00151,zinc if (i+j+1)%5 else dark,5 if close else 4)
        return b.done()
    # The loose bottom edge is not rectangular. Maintain the attachments at the
    # upper bar and the first post. Leave clearance around both sets of fingers.
    panels=[weave(-2.138,-.059,'Maille • torn',True),
            weave(GAP+.017,GAP+2.026,'Maille • behind the gap',True)]
    if not light:
        weave(-6.412,-2.138,'Woven zinc • return',False)
        weave(GAP+2.026,20.115,'Woven zinc • service lane',False)
    panel=panels[0]
    coord=np.zeros(len(panel.data.vertices)*3,np.float32)
    panel.data.vertices.foreach_get('co',coord)
    basis=coord.reshape(-1,3)
    x,y,z=basis.T
    t=np.clip(-y/2.138,0,1)
    w=np.maximum(0,np.sin(pi*t))**.863*np.clip((H-z)*.781,0,1)
    basis[:,0]+=.018*w*np.sin(t*6.25+z*2.344)
    basis[:,2]-=.046*w*(.83+.15*np.cos(2.61*y))
    panel.data.vertices.foreach_set('co',basis.ravel())
    panel.shape_key_add(name='Tension')
    from portrait import skey
    for j,delta in enumerate([.121,.054]):
        v=basis.copy()
        if j==0:v[:,0]+=delta*w;v[:,1]-=.0256*w
        else:v[:,0]+=w*delta*np.sin(7.636*t+1.611*z);v[:,1]+=.018*w
        a=skey(panel,'Bow' if j==0 else 'Flutter',v)
        a.slider_min=-1
        for f in range(1,121):
            u=ease(f,59,81)*(1-ease(f,92,116))
            a.value=.131*sin(f*.12)+.645*u+.121*sin(f*.552)*u if j==0 else (.211+.573*u)*cos(f*.313-.7)
            key(a,f,'value')
