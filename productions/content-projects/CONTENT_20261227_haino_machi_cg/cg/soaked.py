"""Soaked black jersey, folded hood and reflections in the shallow pool."""
from cvplayer import *
from atmos import variation,mathop,blend,ramp,vectorop

def wet(m,c,legging=False):
    if m.get('droplets'):return
    m['droplets']=True
    t=m.node_tree;bs=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED')
    coord=newnode(t,'ShaderNodeTexCoord',(-2351,1823))
    p=coord.outputs['Object']
    broad=variation(t,p,8.423,6.13,.649,(-2137,1783),.548)
    hair=variation(t,p,167.147,3.859,.621,(-2094,1227),.351)
    fine=variation(t,p,692.5,2.04,.67,(-2079,976),.184)
    thread=variation(t,vectorop(t,'MULTIPLY',p,(1.,2.1,.721),(-2471,1427)),287.,2.745,.677,(-1898,1381),.329)
    boundary=ramp(t,broad,[(.216,'0c1417'),(.399,'212d34'),(.507,'36414a'),(.668,'576368'),(.811,'697777')] if not legging else
        [(.261,'070c0d'),(.414,'111921'),(.617,'1d2529'),(.747,'363a39')],(-1782,1793))
    mottled=blend(t,boundary,c,.233,(-1457,1724))
    lint=ramp(t,thread,[(.31,'494f46'),(.574,'92988d'),(.711,'ece8d4')],(-1479,1367))
    worn=blend(t,mottled,lint,.49,(-1183,1573),'MULTIPLY')
    flakes=ramp(t,hair,[(.29,'000000'),(.624,'111111'),(.753,'d2dddb')],(-1579,1126))
    shaded=blend(t,worn,flakes,.068,(-774,1321),'ADD')
    t.links.new(shaded,bs.inputs['Base Color'])
    t.links.new(shaded,bs.inputs['Emission Color'])
    rough=ramp(t,broad,[(.231,(.347,)*3),(.398,(.486,)*3),(.509,(.558,)*3),(.644,(.737,)*3),(.816,(.931,)*3)],(-1281,2241))
    t.links.new(rough,bs.inputs['Roughness'])
    for title,val in [('Specular IOR Level',.191 if not legging else .124),('Sheen Weight',.063 if not legging else .013),
                  ('Sheen Roughness',.49),('Coat Roughness',.228),('Coat Weight',.044 if not legging else .019)]:
        socket(bs,title,val)
    for j,(sample,dist,power) in enumerate([(thread,.0007,.691),(hair,.00192,.473),(fine,.000247,.46)]):
        b=newnode(t,'ShaderNodeBump',(-1087+256*j,634-319*j))
        socket(b,'Distance',dist);socket(b,'Strength',power)
        t.links.new(sample,b.inputs['Height'])
        if bs.inputs['Normal'].links:t.links.new(bs.inputs['Normal'].links[0].from_socket,b.inputs['Normal'])
        t.links.new(b.outputs[0],bs.inputs['Normal'])

def hood(a,body,cloth):
    # Self-lined hood hanging behind the left shoulder. The drawstring tunnel
    # folds over the back instead of ending on an exposed strip.
    shade=mat('Hood • deep lining','141b20',.816,grain=.412,scale=914,bump=.00065)
    piping=mat('Hood • wet piping','3a4245',.621,grain=.233,scale=799,bump=.00047)
    rows=46;n=134
    points=[];ids=[]
    for j,v in enumerate(np.linspace(0,1,rows)):
        q=[]
        t=v*pi
        for g in np.linspace(-1.81,1.81,n):
            sn=sin(g);cs=cos(g);tip=ease(abs(g),1.07,1.818)
            bulge=(.032*sin(1.075*t)+.0045*cos(6.17*t)+.0053*sin(3.*g+t*4.))*sin(pi*v)**.61
            rx=.126+bulge+.019*sin(pi*v)-.011*v
            ry=.155+bulge*1.178+.008*cos(t*4+g*3.3)+.023*sin(pi*v)
            x=rx*sn+.005*cos(7*g+3*v)+.01
            y=.028+ry*.876*cs+.006*cos(7.*g+v*7)-tip*.079-.026*v-.016*(1-v)
            z=.527+.025*cs+.00511*cos(g*4.-.26)-.174*v+.013*sin(4.17*t)*cs+.0148*sin(4*g+v*7.11)
            z-=.074*tip+.018*t/(pi)+.0214*v+.023*sn*sn
            z+=.0121*sin(6*g+v*8)*sin(t)*cs-.038*sn*v
            k=ease(v,.64,1.)
            x*=1.-.62*k
            y-=.097*k
            y=mix(y,.0,tip*v*.57)
            z+=.068*tip*v
            q.append((x,y,z))
        if j:ids.extend([int(j<2)]*(n-1))
        points.extend(q)
    o=mesh('Hood • collapsed back',points,grid(n,rows),[cloth,shade],body,smooth=True,mid=ids)
    subdiv(o,1);thick(o,.00363)
    for j,r,m in [(0,.00457,cloth),(1,.00179,piping),(3,.000783,shade),(4,.00057,piping)]:
        line('Hood • rolled facing',points[j*n:(j+1)*n],r,m,body,1,bz=False)
def trousers(a,root):
    for o in root.children:
        if o.name.startswith('Ankle') and a.n in (31,32):
            # A narrow flash of the ankle remains between the leg and the
            # sneaker. Darken the skin where it turns under the cuff.
            o.data.materials[0]=mat('Ankle • wet','925f4b',.589,grain=.436,scale=679,bump=.000214)
        if o.name.startswith(('R • instep','L • instep')):
            for p in o.children:
                if p.name.startswith('Sole piping'):hide(p)
        if o.name.startswith(('Stitch • leg','Stretch hem')):
            hide(o)
        if not o.name.startswith('Cargo trousers'):continue
        sign=1 if o.name.endswith('L') else -1
        # Break up the straight axial silhouette with transverse folds at the
        # top of the thigh, in the crook of the knee, above the ribbed cuff.
        for v in o.data.vertices:
            x,y,z=v.co
            angle=atan2(y,x)
            h=z+.021*sin(2.1*angle+.162*z+.24*sign)+.0041*cos(3.4*angle+z*13.2)
            k=ease(z,.085,.156)*ease(z,.493,.327)
            p=exp(-((z-.405)/.094)**2)
            g=exp(-((z-.637)/.109)**2)
            f=.036*sin(h*88.-1.43)*k+.016*cos(8*angle+73.*z)
            f+=.067*sin(133.*h+2.72)*p+.047*cos(87.141*h+3.271)*p
            f+=.062*sin(113.*h-1.454*sign)*g+.034*cos(119*h+.37*angle)*g
            f+=.057*ease(z,.094,.14)*ease(z,.717,.673)
            f-=.046*ease(z,.634,.71)
            v.co.x*=1.+f
            v.co.y*=1.+f
            v.co.z-=(.0103 if a.n==31 else .0163)*ease(z,.62,.739)
    body=a.head.parent
    o=next(q for q in body.children if q.name.startswith('Sweatshirt'))
    for v in o.data.vertices:
        x,y,z=v.co
        phase=atan2(y,x)
        h=z+.0317*sin(phase*1.822-z*11.)+.0042*sin(3*phase+34*z)
        w=ease(z,.397,.236)*ease(z,-.036,.011)
        f=(.061*cos(92.31*h+.364)+.023*sin(h*65.621)+.023*cos(phase*6.+h*47.))*w
        f+=.044*ease(z,.34,.046)
        v.co.x*=1.+f
        v.co.y*=1.+f
        # Keep the sweatshirt hem over the trousers while crouching.
        v.co.z+=.0204*ease(z,.123,.011)
        v.co.x*=1.-.058*ease(z,.162,.045)
        v.co.y*=1.-.037*ease(z,.171,.071)
def wet_floor(a):
    floor=bpy.data.materials.get('Oily floor')
    if floor:
        t=floor.node_tree;bs=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED')
        geo=newnode(t,'ShaderNodeNewGeometry',(-1754,4058))
        p=geo.outputs['Position']
        high=variation(t,p,10.12,4.2,.736,(-1431,4192),1.34)
        bubbles=variation(t,p,57.2,4.603,.686,(-1441,4576),.827)
        old=bs.inputs['Base Color'].links[0].from_socket
        stone=ramp(t,high,[(.16,'222420'),(.37,'343e37'),(.59,'777964'),(.77,'bdb99b')],(-1077,4369))
        gritty=blend(t,old,stone,.587 if a.n==31 else .39,(-839,4118),'MULTIPLY')
        t.links.new(gritty,bs.inputs['Base Color'])
        for name,val in [('Coat Weight',.569 if a.n==31 else .397),('Coat Roughness',.046 if a.n==31 else .096),('Specular IOR Level',.49)]:
            socket(bs,name,val)
        n=newnode(t,'ShaderNodeBump',(-688,4496));socket(n,'Strength',.548);socket(n,'Distance',.0021)
        t.links.new(bubbles,n.inputs['Height']);t.links.new(n.outputs[0],bs.inputs['Coat Normal'])
        if a.n==31:
            L=area('Reflected strip light',(-.072,2.247,1.019),(.312,-.318,.0),'c0e4ff',42,.284)
            L.data.shape='RECTANGLE';L.data.size=.132;L.data.size_y=1.871
            L.visible_camera=False
            L.data.diffuse_factor=.181
    # Pull the dark figure out of the blue valve bank with a grazing light.
    L=area('Opening in the pipe deck',(.394,.241,1.527),(-.031,-.269,.879),'9abecd',9.57 if a.n==31 else 7.46,.527)
    L.visible_camera=False
    if a.n==32:
        for o in a.s.objects:
            if o.name.startswith('Curl ') and o.type=='MESH':
                o.scale*=.827
def outfit(a,cloth):
    root=a.head.parent.parent
    wet(cloth,'353f45')
    denim=bpy.data.materials.get('Charcoal • brushed cotton')
    if denim:wet(denim,'13181a',True)
    trousers(a,root)
    hood(a,a.head.parent,cloth)
    if a.n!=33:wet_floor(a)
    from wet_lock import comb,harness
    comb(a.skull,a.n!=33)
    from temple import hairline
    hairline(a)
    if a.n==33:return
    harness(next(o for o in a.skull.children if o.name.startswith('Respirator')))
