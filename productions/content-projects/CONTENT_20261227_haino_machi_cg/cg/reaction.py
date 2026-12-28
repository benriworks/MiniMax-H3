"""Closet reaction. Local facial rig detail and practical materials under the phone light."""
from detail import *
from atmos import *
from portrait import skey,EYES
def colour(a):
    # One UV texture from the reference at 105 s. The eyeballs, lips, lower lids and
    # hair are not projected; each moves separately in the close-up.
    m=a.head.rig['o']
    g=m.data
    pts=np.asarray(jget(ROOT/'qa/sorrow/reference.json')[0]['points'])
    coords=g.uv_layers.new(name='Cheek colour')
    for loop in g.loops:
        j=loop.vertex_index
        if j<468:coords.data[loop.index].uv=(pts[j][0]/1080,1-pts[j][1]/1920)
    g.uv_layers.active_index=0;g.uv_layers[0].active_render=True
    weights=g.attributes.new(name='Natural skin',type='FLOAT',domain='POINT')
    w=np.zeros(len(g.vertices),dtype='f')
    for i,v in enumerate(g.vertices[:468]):
        x,y,z=v.co
        cheeks=(1-ease(abs(x),.052,.067))*(1-ease(y,-.062,-.028))
        cheeks*=ease(z,-.055,-.027)*(1-ease(z,.061,.08))
        eye=ease(hypot((abs(x)-.031)/.017,(z-.045)/.006),1.06,1.86)
        lips=ease(hypot(x/.023,(z+.019)/.008),1.012,1.468)
        w[i]=.484*cheeks*eye*lips
    weights.data.foreach_set('value',w)
    t=g.materials[0].node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    old=bs.inputs['Base Color'].links[0].from_socket
    uv=newnode(t,'ShaderNodeUVMap',(-1806,-3624));uv.uv_map=coords.name
    shade=newnode(t,'ShaderNodeTexImage',(-1493,-3531))
    shade.image=bpy.data.images.load(str(SOURCE/'skin-22-0001.png'),check_existing=True)
    t.links.new(uv.outputs[0],shade.inputs[0])
    grade=newnode(t,'ShaderNodeHueSaturation',(-982,-3512))
    socket(grade,'Value',1.146);socket(grade,'Saturation',.355)
    t.links.new(shade.outputs[0],grade.inputs['Color'])
    tone=vectorop(t,'MULTIPLY',grade.outputs[0],(1.091,1.,.826),(-709,-3506))
    mask=newnode(t,'ShaderNodeAttribute',(-828,-3149));mask.attribute_name=weights.name
    patch=blend(t,old,tone,mask.outputs['Fac'],(-316,-3489))
    t.links.new(patch,bs.inputs['Base Color'])
    for name in ('Screen light','Display'):
        if name in bpy.data.lights:bpy.data.lights[name].color=color('9ac3ed')[:3]

def tension(a,held):
    """Cheek folds, two heads of the corrugator and the ridge under the lower lip."""
    o=a.head.rig['o']
    raw=np.array([v.co[:] for v in o.data.vertices])
    brow=a.head.rig['brow']
    neutral=face_surface(a,held,0)
    brow.value=.856;frown=face_surface(a,held,1)
    brow.value=0.;held.value=0.
    marks=[]
    for s in [-1,1]:
        for i in range(3):
            vs=[];ws=[]
            for j in range(15):
                t=j/14
                if i==0:
                    x=.008+.0071*t*t+.00081*cos(7*t)
                    z=.057+.019*t
                elif i==1:
                    x=.018+.015*t+.00275*sin(3.6*t)
                    z=.003-.031*t
                else:
                    x=.021*t;z=-.0316+.0027*t*t
                for k in [-1,1]:
                    q=(1-t)*t
                    xx=s*(x+k*.00253*q*(i!=2))
                    h=z+k*.0031*q*(i==2)
                    vs.append(neutral(xx,h,-.0014));ws.append(frown(xx,h,.000234))
            sh=mat('Furrow %d'%i,['431e18','411d1c','623427'][i],.907,alpha=[.431,.254,.343][i])
            fold=mesh('Worry',vs,grid(2,15),sh,a.face,smooth=True)
            fold.visible_shadow=False
            marks.append(skey(fold,'Subtle lines',ws))
    # Gather the soft tissue at the corner of the closed mouth. Displace a narrow
    # band under the lower lip. Keep all the teeth and vertices inside the lips fixed.
    co=raw.copy()
    for i,(x,y,z) in enumerate(raw[:468]):
        if y>-.046:continue
        lip=exp(-((z+.034)/.0045)**2-(x/.021)**2)
        dimple=exp(-((abs(x)-.029)/.00441)**2-((z+.023)/.013)**2)
        cheek=exp(-((abs(x)-.039)/.00747)**2-((z+.016)/.013)**2)
        co[i,1]+=.00431*lip+.00154*dimple-.00341*cheek
        co[i,1]-=.00321*exp(-((z+.047)/.007)**2-(x/.024)**2)
        co[i,2]+=.00346*cheek+.00581*exp(-((z+.055)/.0091)**2-(x/.021)**2)
    k=skey(o,'Mentalis',co)
    return marks,k


def sleeves(a):
    rib=mat('Knitted • cuff','323637',.91,grain=.429,scale=386,bump=.000242,luster=.097)
    cuff=mat('Bound seam','5a5f5d',.84,grain=.811,scale=339,bump=.000211,luster=.039)
    for s in (-1,1):
        cloth=a.rig.objects['arm',s]
        against=cloth.modifiers.new('Drape at the knee','SHRINKWRAP')
        against.target=a.rig.objects['leg',s]
        against.wrap_method='NEAREST_SURFACEPOINT';against.wrap_mode='OUTSIDE'
        against.offset=.00146
        def ribs(i,ang,p):
            w=1+.028*sin(39*ang)+.019*cos(5*ang+18*p.z)+.027*sin(115*p.z+3*ang)
            return V((p.x*w,p.y*w,p.z+.00273*cos(ang*3)))
        liner=lathe('Folded • ribbed cuff',[(.473,.032),(.478,.036),(.483,.039),(.487,.041),
                 (.491,.040),(.508,.0385),(.536,.036),(.543,.036),(.547,.035),(.548,.032),(.546,.03),(.541,.026)],
                  rib,a.root,n=156,fn=ribs,caps=False)
        a.rig.bind(liner,'arm',s);subdiv(liner,1)
        for z,r in [(.492,.041),(.498,.039),(.538,.037)]:
            edging=lathe('Seam • cuff',[(z-.002,r-.002),(z-.001,r),(z,r+.0005),
                        (z+.00078,r),(z+.00192,r-.002)],cuff,a.root,n=123,caps=False,fn=ribs)
            a.rig.bind(edging,'arm',s);subdiv(edging,1)
        # Perforations and a low contrast suede rand highlight the rounded toe.
        sole=a.shoes[s].root
        cloth=mat('Suede','222527',.765,grain=.71,scale=184,bump=.00046,luster=.075)
        for j in range(4):
            dl=j*.005
            line('Cross seam',[(.042*i,-.142-dl+.029*i*i,-.0044-.00188*j-.0081*i*i) for i in np.linspace(-1,1,22)],
                 .00127 if j==0 else .000741,cloth,sole,bz=False)
        for side in (-1,1):
            line('Binding',[(side*.024,-.176,-.012),(side*.038,-.154,-.004),(side*.046,-.128,-.002),
             (side*.042,-.093,.014),(side*.036,-.067,.029)],.0022,cloth,sole,roundness=2)
        hand=a.hands[s].root
        # Knuckle creases the width of a single stitch, moving with each finger.
        for j in range(4):
            first=next(k for k in hand.children if k.name.startswith(('Index','Middle','Ring','Little')[j]+' • 1'))
            second=next(k for k in first.children if k.name.endswith('2') and '•' in k.name or ' • 2.' in k.name)
            for k in range(2):
                radius=(.00957-.00047*j)*(.996-.031*k)
                pts=[(radius*v,-.0031+k*.00214+.00078*sin(v*2*pi),radius*sqrt(1.-v*v)) for v in np.linspace(-.651,.651,12)]
                line('Skin fold',pts,.000243,mat('Joint shade','724635',.814,alpha=.234),second,bz=False)
        for j in range(4):
            x=s*(j*.0193-.028)
            line('Extensor',[(x*.591,-.017,.0191),(x*.814,-.039,.0181),(x*.963,-.061,.01831),
                 (x,-.073,.0198)],.00122,mat('Veins','a98c78',.754,alpha=.365),hand,
                 radii=[.048,.521,1.,.131])
        if s<0:
            ball('Speck on wrist',(-.014,-.025,.0187),(.00191,.00234,.00161),mat('Dust • hand','5b4336',.91),hand)
    # A dark welt at the throat and a lace falling inside the folded fabric.
    jersey=a.torso.data.materials[0]
    for s in (-1,1):
        line('Shoulder seam',[(s*.126,-.098,.444),(s*.139,-.128,.412),(s*.148,-.143,.337),
             (s*.157,-.114,.241),(s*.166,-.065,.162)],.00174,rib,a.body)
        line('Drawstring • caught at knee',[(s*.042,-.162,.451),(s*.039,-.167,.389),(s*.045,-.178,.346),
              (s*.048,-.207,.25)],.00381,cuff,a.body)
    for s in (-1,1):
        line('Inside the cowl',[(s*.103,-.113,.491),(s*.083,-.108,.477),(s*.052,-.104,.466),
             (s*.016,-.109,.458),(0,-.11,.457)],.00615,jersey,a.body)
def storeroom():
    from mobile import crate
    crease=mat('Box crease','817664',.773,grain=.872,scale=325,bump=.00016)
    lining=mat('Foam tape','4a4433',.723,grain=.52,scale=63,bump=.000765)
    stainless=mat('Galvanized • rail','969d9a',.618,.577,grain=.161,scale=127,bump=.000126)
    painted=mat('Coated frame','394748',.623,.152,grain=.543,scale=51,bump=.000266)
    b=Batch('Tracks and seals')
    for s in (-1,1):
        b.b((s*.298,-.678,.662),(.031,.037,1.39),painted)
        b.b((s*.287,-.687,.664),(.009,.01,1.39),stainless)
        b.b((s*.292,-.69,.661),(.004,.021,1.381),lining)
        for z in [.113,.479,.885,1.173]:
            b.pipe((s*.291,-.711,z),(s*.291,-.715,z),.004,stainless)
    b.b((0,-.691,.006),(.641,.124,.017),stainless)
    for y in [-.656,-.693,-.735]:b.b((0,y,.016),(.651,.009,.004),painted)
    for x in (-.19,-.202,.177,.193):
        b.b((x,.443,.822),(.014,.031,1.669),painted)
    b.done(.00131)
    # Old tape catches the light along the folded lids at the left.
    crate((-.339,.214,.678),(.216,.311,.236),4,True,1)
    box('Torn flap',(-.303,.033,.947),(.232,.007,.083),crease,rot=(24,8,-2))
    box('Tear',(-.196,.069,.831),(.004,.18,.097),crease,rot=(2,-24,6))
    box('Torn tab',(-.244,-.023,.86),(.022,.007,.124),lining,rot=(21,-31,7))
    for z in [.41,.43,.44]:
        box('Files',(-.28,.093,z),(.154,.267,.008),lining,rot=(3,4.1,7))
    for i in range(2):
        cyl('Spare hose',(-.206,.118,.803+i*.028),.021,.098,painted,rot=(3,7,1))
    rng=random.Random(1981)
    for j in range(13):
        p=(rng.uniform(-.23,.21),rng.uniform(-.598,-.221),.00031)
        v=V(p);d=V((.014,.098,.00011))*rng.random()
        line('Scuff',[v,v+d*.45+V((-.0027,.0,.0002)),v+d],rng.uniform(.00014,.00071),lining)


class Performance:
    """Local corrective shapes from the performance, never a moving image on the face.

    Remove head translation, scale, yaw, pitch and roll with corresponding landmarks.
    Keep the artist's eyes, eyelids, hair and jaw controls. Apply a smoothed residual
    for the mouth, nostrils, lower cheek and chin at selected changes in the action.
    """
    def __init__(self,a):
        from portrait import UP,DOWN
        self.rim=UP+DOWN[-2:0:-1]
        self.o=a.head.rig['o']
        self.basis=np.array([v.co[:] for v in self.o.data.vertices])
        track=jget(ROOT/'qa/sorrow/reference.json')
        assert [row['frame'] for row in track]==list(range(1,121))
        pts=np.array([v['points'][:468] for v in track])*[1,-1,-1]
        ref=pts[:4].mean(axis=0)
        anchors=[10,33,133,263,362,168,1,234,454,4,97,326,127,356,148,377]
        base=ref[anchors].mean(axis=0)
        a0=ref[anchors]-base
        scale=.092/np.linalg.norm(ref[33]-ref[263])
        delta=[]
        for frame in pts:
            mid=frame[anchors].mean(axis=0)
            b=frame[anchors]-mid
            u,v,vt=np.linalg.svd(b.T@a0)
            rot=u@vt
            assert np.linalg.det(rot)>.999
            moved=(frame-mid)@rot*sum(v)/np.sum(b*b)+base
            delta.append(((moved-ref)[:,[0,2,1]]*[1,-1,1])*scale)
        # Translation residual at the commissures is exaggerated by the source camera perspective.
        self.delta=np.clip(np.array(delta),-.012,.012)
        self.art=[]
        self.times=[1,18,31,37,41,44,47,52,57,61,66,70,73,75,77,79,84,89,95,99,102,104,107,109,111,114,117,120]
        self.weights=np.zeros((468,1))
        for i,(x,y,z) in enumerate(self.basis[:468]):
            self.weights[i,0]=(.62+.177*ease(-z,.011,.03))*(1-ease(abs(x),.043,.066))*(1-ease(z,.001,.031))*(1-ease(y,-.065,-.033))*ease(z,-.066,-.047)
    def record(self,f):
        if f not in self.times:return
        shift=np.zeros_like(self.basis)
        for k in list(self.o.data.shape_keys.key_blocks)[1:]:
            if abs(k.value)<.0001:continue
            static=np.array([v.co[:] for v in k.data])
            shift+=(static-self.basis)*k.value
        self.art.append(shift)
    def bake(self):
        assert len(self.art)==len(self.times)
        for index,(f,art) in enumerate(zip(self.times,self.art)):
            w=np.exp(-((np.arange(1,121)-f)/1.669)**2)
            residual=np.average(self.delta,axis=0,weights=w)
            correction=np.zeros_like(self.basis)
            diff=residual-(art[:468]-self.art[0][:468])
            correction[:468]=np.clip(diff,-.0077,.0077)*self.weights*[.812,.412,.638]
            t=ease(f,67,81)*(.421+.579*ease(f,93,111))
            for j,(x,y,z) in enumerate(self.basis[:468]):
                if y>-.043:continue
                # Push out the mentalis, with a crease directly below the compressed lip.
                corner=exp(-((abs(x)-.0231)/.0087)**2-((z+.026)/.009)**2)
                correction[j,2]-=t*(.00311*corner+.00085*exp(-(x/.008)**2-((z+.026)/.008)**2))
                correction[j,1]+=t*(.00428*exp(-((z+.0416)/.0037)**2-(x/.022)**2)-.00429*exp(-((z+.05)/.0067)**2-(x/.02)**2))
                correction[j,1]+=t*.00287*exp(-((abs(x)-.0113)/.0047)**2-((z-.065)/.016)**2)
                correction[j,1]-=t*.00312*exp(-((abs(x)-.0157)/.0059)**2-((z-.064)/.011)**2)
                correction[j,2]+=t*.00717*exp(-((z+.059)/.011)**2-(x/.025)**2)

            for j,k in enumerate(self.rim):correction[-2*len(self.rim)+j]=correction[k]
            shape=skey(self.o,'Performance %03d'%f,self.basis+correction)
            for i in range(max(0,index-1),min(len(self.times),index+2)):
                shape.value=1. if index==i else 0.
                key(shape,self.times[i],'value')
