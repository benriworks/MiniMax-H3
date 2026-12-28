"""C17. The street goes quiet. Ten paths move under two failing lanterns."""
from streets import *
from fog_material import advection

def lanterns(ref):
    p=mat('Street post','302d2a',.69,.114,grain=.6,scale=49,bump=.003)
    cage=mat('Blued iron','171d23',.336,.741,grain=.273,scale=82,bump=.0009)
    glaze=mat('Porcelain','899593',.281,.165)
    wire=mat('Aluminium line','303536',.423,.672)
    for i,(s,x,y,z,px) in enumerate([(-1,-1.002,-.881,4.13,-1.763),(1,2.052,4.88,4.13,2.749),
                                    (-1,-.902,2.772,2.61,-1.586),(1,.594,10.17,4.13,1.601)]):
        b=Batch('Machiya lantern '+str(i+1))
        if i!=2:
            b.pipe((px,y,.017),(px,y,7.37),.075,p,14)
            b.pipe((px,y,.022),(px,y,1.832),.087,cage,14)
            b.pipe((px,y,1.247),(px,y,1.682),.091,'aba049',15)
            for sy in (-1,1):b.b((px+sy*.046,y-.081,1.476),(.019,.006,.454),'32342c')
            for u in [1.22,1.717,4.285,5.821,6.25,6.829,7.131]:
                b.pipe((px,y,u),(px,y,u+.061),.093,cage,14)
            for h in [5.898,6.294,7.134]:
                line('Cables',[(px,y,h),(px+.207*s,y+7.217,h-.593),(px+.243*s,y+16.21,h+.366)],.009,wire)
            for u in (-.412,.0,.411):
                b.pipe((px,y+u,6.781),(px,y+u,6.916),.043,glaze)
                b.pipe((px,y+u,6.814),(px,y+u,6.863),.062,glaze)
            b.b((px,y,6.807),(.057,1.117,.054),cage)
            b.pipe((px,y,z+.214),(x-s*.014,y,z+.214),.023,p)
            b.pipe((px,y,z+.38),(x+s*.233,y,z+.214),.019,p)
            if i==0:
                line('Power from below',[(px-.61,-16.117,6.597),(px-.22,-6.017,6.39),(px,y,6.922)],.014,wire)
                line('Drop line',[(px,y,6.812),(.281,1.657,5.924),(2.749,4.88,6.916)],.0097,wire)
        else:
            b.pipe((-2.513,y,z+.247),(x,y,z+.247),.027,cage)
            b.pipe((-2.434,y,z+.54),(x-.252,y,z+.247),.019,cage)
            b.pipe((x,y,z+.237),(x,y,z+.105),.019,cage)
        b.done(.0011)
        lamp=empty('Glass taper '+str(i+1),(x,y,z))
        bulb=mat('Lantern power '+str(i),'fff4c8' if i==2 else 'dceaff',.386,glow=10)
        lathe('Panels',[(-.159,.103),(-.151,.119),(.093,.151),(.114,.136)],bulb,lamp,n=6)
        lathe('Top',[(.117,.177),(.127,.178),(.189,.061),(.226,.036)],cage,lamp,n=6)
        for a in angles(6):
            tube('Frame',(.115*cos(a),.115*sin(a),-.166),(.158*cos(a),.158*sin(a),.128),.011,cage,lamp,7)
        lathe('Finial',[(-.251,.029),(-.17,.131),(-.15,.137)],cage,lamp,n=6)
        point1=point('Lantern light',(x,y,z-.234),'edf8ff' if i!=2 else 'faffd7',155,.228)
        point2=point('Frosted glow',(x-.036,y-.215,z-.026),'e8edff' if i!=2 else 'fff4da',24,.184)
        panel=next(v for v in bulb.node_tree.nodes if v.type=='BSDF_PRINCIPLED')
        for f,L in enumerate(ref['lighting'],start=1):
            power=L[i];q=.0026+power*.9974
            for o,level in ((point1,149),(point2,28)):
                o.data.energy=level*q;key(o.data,f,'energy')
            pin=panel.inputs['Emission Strength'];pin.default_value=12.089*power+.004;key(pin,f,'default_value')
            pin=panel.inputs['Base Color'];pin.default_value=color(mix((.046,.058,.067),(.616,.701,.778),q));key(pin,f,'default_value')

def clothing(a,i):
    a.face.scale=(1.051,1.088,1.089)
    m=texcloth('Sodden wool '+str(i),['313533','3f4a46','1f2328','44433e','1f272b','2b3538','1b2326','353732','2e3637','343637'][i])
    sh=texcloth('Linen '+str(i),['7f867e','666964','77776d','888b7e','8a8a83','63645e','82817d','666559','5b645a','4b4b47'][i])
    if i in (0,2,3,4,6,9):
        # A light shirt front underneath the dark coat gives the shoulders an orientation.
        grid1=[];edge=.06 if i not in (0,3,9) else .031
        for h,y in [(-.036,-.149),(.054,-.146),(.21,-.136),(.35,-.156),(.414,-.14),(.497,-.104)]:
            for k in [-1.,0,1]:grid1.append((edge*k*(.733+.68*h),y+.016*k*k,h))
        obj0=mesh('Shirt opening',grid1,grid(3,6),sh,a.body,smooth=True)
        subdiv(obj0,1)
        for s in [-1,1]:
            line('Coat opening',[(edge*s*.689,-.138,-.038),(.043*s,-.141,.041),(.061*s,-.127,.226),
                  (.086*s,-.148,.376),(.119*s,-.093,.452),(.07*s,-.08,.517)],.024,m,a.body)
            ball('Collar',(.049*s,-.108,.476),(.044,.029,.053),sh,a.body,(2,11*s,-27*s),n=12,k=7)
        if i in (2,4):
            line('Tie',[(.01,-.114,.487),(0,-.159,.346),(-.01,-.148,.174),(.024,-.146,.031)],
                .013,'202329',a.body,radii=[1.21,.869,1.714,.75])
    if i in (3,7,9):
        for s in [-1,1]:
            line('Loose hair',[(s*.053,-.041,.122),(s*.081,-.039,.055),(s*.095,.003,-.037),
                (s*.093,.008,-.114),(s*.112,.036,-.153)],.032,'17191b',a.face,radii=[.858,1,1.211,.787,.286])

def make_person(i,ref):
    female=i in [3,7,9]
    colors=['373d39','474d47','1d252a','55554e','24282d','43463f','242627','68634e','242b2c','353836']
    a=Walker(20+i,'sick','f' if female else 'm',coat=texcloth('Jacket | '+str(i),colors[i],.661,78),scale=ref['sizes'][i])
    clothing(a,i)
    sole=next(q for q in a.shoes[-1].root.children if q.type=='MESH')
    dg=bpy.context.evaluated_depsgraph_get()
    sole=np.asarray([q.co for q in sole.evaluated_get(dg).data.vertices])
    uv=np.array(ref['heads'])[:,i]
    c=V(ref['eye']);y=unit(V(ref['at'])-c)
    X=unit(y.cross(V((0,0,1))));Z=X.cross(y)
    rays=[unit(y+(X*(u-202.5)+Z*(360.-v))*tan(R(ref['fov']*.5))/360.) for u,v in uv]
    def place(f,h):
        v=rays[f-1];return c+v*((h-c.z)/v.z)
    start=place(1,1.537*a.scale);end=place(120,1.537*a.scale)
    vel=end-start;dist=vel.length
    heading=degrees(atan2(vel.x,-vel.y))
    facing=.48*heading+[8,10,7,-4,13,-7,-3,3.5,1.2,7][i]
    seed=i*.409
    rate=[.334,.388,.347,.352,.296,.337,.35,.318,.296,.289][i]
    stride=dist/(a.scale*rate*4.958)
    # First pass reconstructs the screen point at the current orientation.
    anim=[]
    for f in Set.frames(1):
        t=timeat(f);ph=seed+t*rate
        q=sin(ph*pi2);w=cos(ph*pi2+1.329*i);w2=cos(ph*pi2+2.211)
        m=gait(ph,False,stride,.603,3.)
        m['hip']=V((.014*q,0,.846+.012*cos(ph*2*pi2+.4)))
        pitch=[12.,8.,3.,5.,8.,7.,4.,9.,14.,6.][i]
        roll=[8.,-9.,4.,8.,-7.,11.,-2.,-8.,8.,5.3][i]
        body=Q((pitch+3.761*w,roll*.621+3.834*q,4.87*w2))@m['torso']
        head=Q((-42.+7*w+2.8*q,roll+4.*w2,7.3*w+2.14*q))
        m['torso']=body
        m['head']=head
        yaw=facing+5.413*cos(ph*pi2-.214)
        rot=Q((0,0,yaw))
        # Centre of the cranium. Source measurement is a head landmark, not an eye.
        h=rot@((m['hip']+body@(V((0,-.019,.621))+head@V((0,-.026,.046))))*a.scale)
        ground=place(f,h.z)-h
        for s in [-1,1]:
            shoulder=m['hip']+body@V((.175*a.width*s,0,.431))
            reach=[.351,.158,.239,.191,.065,.078,.087,.053,.427,.059][i]
            armspread=[.239,.068,.194,.119,.033,.084,.078,.043,.211,.047][i]
            reach+=.081*vary(i,s,w,q)+(.092 if i in (0,2) and s==-1 else 0.)
            forward=V((s*(armspread+.034*q),-reach,-.519+(1.038 if i in (0,8) else .497)*reach+.049*s*w2))
            target=shoulder+forward.normalized()*(.51+.014*w)
            m['arms'][s]=(target,fingers_along((.15*s,-.39,-1.),(s,-.214,0)),.189,.649,(s*(.416 if i in (0,2,8) else .037),1.,-.691))
        anim.append([ph,rot,ground,m])
    # Leave a footprint for the entire stance phase, regardless of the head sway.
    stamps={}
    for s in [-1,1]:
        offset=.5 if s<0 else 0.
        for j in range(-1,7):
            cf=(j+.227-seed-offset)*24./rate
            a0=anim[round(np.clip(cf,0,119))]
            root=(V(a0[2])+vel*(cf-np.clip(cf,0,119))/119.).lerp(anim[0][2]+vel*(cf/119.),.697)
            q=Q((0,0,facing+s*7))
            stamps[s,j]=root+q@V((s*.091,0,0))*a.scale
    for f,(ph,rot,g,m) in enumerate(anim,start=1):
        for s in [-1,1]:
            h=ph+(.5 if s<0 else 0.);j=floor(h);u=h-j
            v=ease(u,.601,1.)
            p=stamps[s,j].lerp(stamps[s,j+1],v)
            ang=path(u,(0,-6),(.07,0),(.423,0),(.582,8),(.693,17),(.836,4),(1,-6))
            tilt=Q((ang,0,facing+s*7))
            base=-np.min(sole@np.asarray(tilt.to_matrix()[2]))
            p.z=a.scale*(.00067+base+.038*sin(pi*v)**2)
            local=rot.inverted()@(p-g)/a.scale
            m['feet'][s]=(local,rot.inverted()@tilt,(s*.116,-.969,0))
            v1=m['hip']+V((s*.079,0,0))-local
            m['hip'].z=min(m['hip'].z,local.z+sqrt(max(.014,.8054**2-v1.x*v1.x-v1.y*v1.y)))
        a.pose(f,g,rot,jaw=.611,blink=.137,**m)

def vary(i,s,w,q):
    return (q*s+.73*w) if i not in (4,6,8) else (.51*q*s+.51*w)


def low_cloud():
    primary=vapor_material('Sulphur under the windows','dce69a',1.473,.348,5.729,.43,(.071,-.091,.127))
    haze=vapor_material('Smoke and rain','c8c999',1.188,.236,4.352,.46,(.11,-.073,.129))
    grey=vapor_material('Suspended before the lamp','c8ca9f',1.126,.248,4.928,.431,(-.11,-.12,.146))
    cloud('Left lantern',(-1.675,-3.196,.594),(6.447,7.459,2.742),primary,(.881,-.752,.15),.94)
    cloud('Front',(1.56,-3.384,.536),(5.718,7.466,2.675),haze,(-.339,-.792,.037),.896)
    cloud('Creeping fog',(1.071,-5.148,.355),(6.783,5.61,2.71),primary,(.111,-.627,.261),.731)
    cloud('Between the shingles',(-1.132,-3.738,.551),(4.267,4.812,2.61),primary,(.457,-.614,.071),.865)
    cloud('Right wall',(2.141,.788,.351),(4.739,6.291,3.617),primary,(-.739,-.537,.072),.779)
    cloud('Middle',(.12,1.927,.467),(9.416,7.691,2.667),grey,(-.17,-.796,.149),.896)
    cloud('A lane in the distance',(.617,10.017,.736),(13.481,7.024,2.773),primary,(.48,-.553,.139),.854)
    gas=advection('sm02',(0,0,0),12.926,.688,place=(-3.354,-2.075,-.077),shape=(10.242,7.31,17.718),spin=-91)
    for f in Set.frames(6):
        t=timeat(f)
        put(gas,f,(-3.179-.119*t,-1.881-.067*t,-.023+.037*sin(t*1.538)),(0,0,-98.191+2.919*t))
    area('Doorway',(-1.866,-3.081,1.231),(-.438,-3.241,.351),'fffcd7',132,1.13)
    point('Through the boards',(-2.111,-2.041,.696),'f1f3c9',47,.26)
    area('Lantern near eaves',(-2.117,10.71,2.608),(-.43,12.864,.344),'ebefd4',107,2.127)
    area('The shuttered house',(-1.693,3.311,3.881),(.993,1.735,1.53),'edf7e9',86,2.771)
    area('Light from a window',(.01,-2.736,6.547),(.318,1.786,1.023),'bfd1e1',215,3.672)
    area('Window light • faces',(-1.809,-3.779,3.794),(.431,-1.812,1.49),'e9f1dc',94,1.781)
    area('Street wall',(-1.011,7.845,2.434),(.786,4.816,.346),'d6eddc',67,3.43)
    area('Soft fill',(.016,3.207,3.23),(-.143,1.449,1.163),'e7efe6',36,1.46)
    # Inside faces of the pitched roofs, beyond the plane of the camera.
    area('A doorway across the street',(-1.469,6.418,1.734),(.211,5.564,0),'e4f7df',61,.959)
    area('Grazing sun',(-2.022,.449,6.641),(.73,-2.813,1.187),'ebefdf',158,1.778)
    area('The pale faces',(.823,-5.417,5.621),(.531,-2.144,.79),'cadbea',190,1.171)
    sky('93adba',.368)
    Set.scene.cycles.volume_max_steps=173
    Set.scene.cycles.volume_step_rate=1.476
    area('Over the canopy',(-1.619,1.843,12.719),(.163,-1.68,2.643),'cadff5',611,4.23)
    area('Roof rain',(.32,.776,10.185),(3.617,-7.954,6.62),'afcfdf',39,4.99)

def alley():
    r=jget(SOURCE/'watchers.json')
    with group('Lamps, transformers, wire'):
        lanterns(r)
    with group('Citizens'):
        for i in range(10):make_person(i,r)
    with group('Smoke and light'):
        low_cloud()
    camera(r['eye'],r['at'],r['fov'],(0,0,.8),fstop=11.1)
    aerial('6b7479',11.499,32.189,.337)
    mark('The far light fails first',36/24);mark('The left lamp goes dark',72/24)
    mark('The right lamp follows',74/24)
    Set.scene.view_settings.exposure=-.519
