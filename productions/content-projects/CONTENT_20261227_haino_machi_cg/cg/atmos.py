"""Weather, photographic distance falloff and fine suspended particles."""
from stage import *

def update_node(t,k,p):
    n=newnode(t,k);n.location=p;return n
def mathop(t,op,a,b,p=(0,0),clamp=False):
    n=newnode(t,'ShaderNodeMath',p);n.operation=op;n.use_clamp=clamp
    for i,v in enumerate([a,b]):
        if isinstance(v,(int,float)):n.inputs[i].default_value=v
        elif v is not None:t.links.new(v,n.inputs[i])
    return n.outputs[0]
def vectorop(t,op,a,b,p):
    n=newnode(t,'ShaderNodeVectorMath',p);n.operation=op
    t.links.new(a,n.inputs[0]);n.inputs[1].default_value=b
    return n.outputs['Value' if op in ('DOT_PRODUCT','LENGTH') else 'Vector']
def ramp(t,x,values,p,mode='LINEAR'):
    n=newnode(t,'ShaderNodeValToRGB',p)
    t.links.new(x,n.inputs[0])
    r=n.color_ramp;r.interpolation=mode
    for i,(u,c) in enumerate(values):
        e=r.elements[i] if i<2 else r.elements.new(u)
        e.position=u;e.color=color(c)
    return n.outputs[0]
def blend(t,a,b,ratio,p,mode='MIX'):
    n=newnode(t,'ShaderNodeMixRGB',p);n.blend_type=mode
    for i,v in enumerate([ratio,a,b]):
        if i==0 and isinstance(v,(float,int)):n.inputs[i].default_value=v
        elif isinstance(v,(tuple,list,str)):n.inputs[i].default_value=color(v)
        else:t.links.new(v,n.inputs[i])
    return n.outputs[0]
def variation(t,x,scale,detail,rough,p,distort=0):
    no=newnode(t,'ShaderNodeTexNoise',p)
    for k,v in [('Scale',scale),('Detail',detail),('Roughness',rough),('Distortion',distort)]:socket(no,k,v)
    t.links.new(x,no.inputs[0])
    return no.outputs[0]
def haze(m,c='95a7be',start=8,far=160,weight=.74):
    """An analytic filmic distance cue only on primary rays, avoiding a city-sized volume."""
    if m.get('haze'):return
    m['haze']=True
    t=m.node_tree
    out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
    prev=out.inputs['Surface'].links[0].from_socket
    out.location=(1280,253)
    lp=newnode(t,'ShaderNodeLightPath',(210,-235))
    n=newnode(t,'ShaderNodeMapRange',(427,-204))
    n.inputs['From Min'].default_value=start;n.inputs['From Max'].default_value=far
    n.inputs['To Min'].default_value=0;n.inputs['To Max'].default_value=weight
    t.links.new(lp.outputs['Ray Length'],n.inputs['Value'])
    fac=mathop(t,'MULTIPLY',n.outputs[0],lp.outputs['Is Camera Ray'],(659,-55))
    em=newnode(t,'ShaderNodeEmission',(665,100));em.inputs[0].default_value=color(c)
    mx=newnode(t,'ShaderNodeMixShader',(960,230));t.links.new(fac,mx.inputs[0])
    t.links.new(prev,mx.inputs[1]);t.links.new(em.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],out.inputs[0])
def aerial(c='8592ae',start=7,far=148,weight=.69):
    for m in bpy.data.materials:
        if m.node_tree is None or not m.use_nodes or m.name.startswith('Groom'):continue
        if not any(n.type=='BSDF_PRINCIPLED' for n in m.node_tree.nodes):continue
        haze(m,c,start,far,weight)
def dome(mood='dusk',lightfrom=(.5,1,.133),strength=1):
    """Streaks of cloud on a continuous sky, with a localised warm horizon."""
    table={
      'neighbourhood':('9daecc',.665,[(0,'626b7c'),(.108,'807f89'),(.148,'998f94'),(.199,'7793ae'),(.316,'3b6ba1'),(.525,'285980'),(.789,'234672'),(1,'1b3459')],'ffb566',3.45),
      'dusk':('a3bcdf',1.21,[(0,'59618b'),(.104,'ab7969'),(.133,'c3a38e'),(.201,'577eb0'),(.353,'265792'),(.65,'1f4173'),(1,'162948')],'ff982d',4.8),
      'gold':('7091b9',.43,[(0,'6e6274'),(.105,'cb8469'),(.125,'edab74'),(.21,'a47e82'),(.44,'545a84'),(1,'272f5e')],'ffc478',2.92),
      'overcast':('b6c7d6',.574,[(0,'8191a2'),(.099,'8fafe1'),(.213,'89b5dd'),(.311,'8db4e1'),(.58,'8ca9c8'),(1,'7fa5c6')],'f9fafd',.082),
      'noon':('a9bace',.80,[(0,'9d9faa'),(.125,'d2d5d9'),(.27,'b3c6d6'),(.49,'87b7d9'),(.72,'5288b9'),(1,'416ea7')],'fff1c6',2.36),
      'cool':('809cad',.45,[(0,'808893'),(.15,'ced1c7'),(.29,'9fb0b5'),(.54,'678498'),(.91,'486374')],'def0df',1.69),
      'night':('586781',.23,[(0,'3f4e6a'),(.15,'926868'),(.25,'40526c'),(.52,'243450'),(1,'0f172c')],'d88973',1.06)}
    base,power,marks,hot,bright=table[mood]
    if mood=='neighbourhood' and Set.shot in (2,3):
        marks=[(0,'626b7c'),(.112,'898893'),(.131,'908e97'),(.169,'778fa8'),(.237,'386495'),(.32,'224976'),(1,'1b3459')]
        hot='ffc167';bright=2.54
    if mood=='neighbourhood' and Set.shot in (4,7,9,11):
        marks=[(0,'445073'),(.115,'cdb6ac'),(.131,'b9b0a9'),(.163,'889baf'),(.206,'6890a8'),(.31,'3c6b90'),(.636,'284972'),(1,'204364')]
        hot='ff9b41';bright=3.24
    if mood=='neighbourhood' and Set.shot==9:
        marks=[(0,'334465'),(.115,'c38142'),(.135,'b78c53'),(.157,'989399'),(.201,'5c7b97'),(.314,'285375'),(.636,'18416c'),(1,'163863')]
        hot='ff9635';bright=2.326
    if mood=='neighbourhood' and Set.shot==11:
        marks=[(0,'323548'),(.067,'574958'),(.089,'834d45'),(.105,'b55c43'),(.117,'b2836a'),(.148,'c4876b'),(.207,'967682'),(.324,'777191'),(.493,'52658c'),(.674,'374f76'),(1,'1e3159')]
        base='7185a0';power=.521;hot='ffa345';bright=1.341
    if mood=='neighbourhood' and Set.shot==10:
        marks=[(0,'2d3851'),(.117,'c58358'),(.155,'cd9c68'),(.193,'968f89'),(.253,'5b759b'),(.34,'34619b'),(.527,'093d6b'),(1,'102849')]
        hot='ffa741';bright=1.941
    if mood=='neighbourhood' and Set.shot==8:
        marks=[(0,'626b7c'),(.170,'97939d'),(.193,'888c9e'),(.25,'637da7'),(.352,'345f91'),(.49,'376395'),(1,'1b3459')]
        hot='ffa145';bright=3.44
    if mood=='neighbourhood' and Set.shot==5:
        marks=[(0,'3f485a'),(.118,'8b7772'),(.133,'a58d80'),(.209,'978486'),(.282,'928e9c'),(.411,'657595'),(.62,'314978'),(1,'1c3052')]
        base='8c9cc0';hot='ff8d44';bright=1.021
    if mood=='night' and Set.shot==21:
        marks=[(0,'22304a'),(.098,'58667b'),(.13,'67718e'),(.177,'454e6a'),(.22,'3a475d'),(.55,'30425a'),(1,'233148')]
        hot='c0b0bc';bright=.091
        base='95aed9';power=.296
    if mood=='dusk' and Set.shot==20:
        marks=[(0,'45506b'),(.115,'c1998a'),(.137,'e59d82'),(.165,'e8ab80'),(.225,'ac967e'),(.364,'5a668b'),(1,'344376')]
        hot='ff852a';bright=5.81
    if mood=='dusk' and Set.shot==6:
        marks=[(0,'66454b'),(.117,'ca4b20'),(.141,'cd5320'),(.163,'c1733e'),(.231,'656779'),(.343,'375f8d'),(.51,'133d6a'),(.697,'03294d'),(1,'043966')]
        base='94accb';power=.738;hot='ff580b';bright=.558
    w=Set.scene.world;w.use_nodes=True;t=w.node_tree
    b=next(n for n in t.nodes if n.type=='BACKGROUND')
    b.inputs['Strength'].default_value=strength
    b.location=(1030,0)
    next(n for n in t.nodes if n.type=='OUTPUT_WORLD').location=(1280,0)
    tc=newnode(t,'ShaderNodeTexCoord',(-1450,200))
    dr=vectorop(t,'MULTIPLY',tc.outputs['Normal'],(-1,-1,-1),(-1220,200))
    z=vectorop(t,'DOT_PRODUCT',dr,(0,0,1),(-983,516))
    h=mathop(t,'ADD',z,.117,(-772,584),True)
    x=vectorop(t,'DOT_PRODUCT',dr,tuple(unit(lightfrom)),(-933,128))
    warm=mathop(t,'POWER',mathop(t,'MAXIMUM',x,0,(-665,170)),31 if mood=='neighbourhood' and Set.shot in (4,7,9,11) else 13 if mood=='neighbourhood' and Set.shot in (2,3) else 8,(-433,68))
    decay=mathop(t,'MULTIPLY',mathop(t,'ABSOLUTE',z,0,(-580,817)),5.23,(-309,832))
    falloff=mathop(t,'SUBTRACT',1,decay,(-70,712),True)
    falloff=mathop(t,'POWER',falloff,2.03,(34,780))
    warm=mathop(t,'MULTIPLY',warm,falloff,(-12,119))
    g=ramp(t,h,[(k,tint(c,1.55)) for k,c in marks],(-486,520))
    tc2=vectorop(t,'MULTIPLY',dr,(1.7,1.4,10),(-1020,-326))
    no=variation(t,tc2,2.92,6,.545,(-757,-442),.29)
    shade=ramp(t,no,[(.31,(.94,1.,1.)),(.53,(.98,.99,1)),(.69,(.64,.69,.79))],(-409,-375))
    combined=blend(t,g,shade,.66,(-5,328),'MULTIPLY')
    sunlit=blend(t,combined,tint(hot,bright),warm,(224,211),'ADD')
    lp=newnode(t,'ShaderNodeLightPath',(283,-160))
    result=blend(t,tint(base,power),sunlit,lp.outputs['Is Camera Ray'],(705,120))
    t.links.new(result,b.inputs[0])
def glitter(parent,center,span,count=170,r=.004,wind=(.42,-.26,.18),c='d1cebb',lum=.87,seed=18):
    rng=random.Random(seed)
    m=mat('Drifting motes '+c,c,glow=lum)
    for j in range(4):
        origin=empty('Wind %d'%j,center,parent)
        b=Batch('Dust',origin)
        for i in range(count//4):
            p=V(tuple(rng.uniform(-.5,.5)*a for a in span));q=r*rng.uniform(.18,1.26)
            b.geo([p+V(v)*q for v in ((-1,0,0),(.7,.68,.09),(.25,-1,.06),(.34,.0,1.34))],[(0,1,2),(0,2,3),(1,3,2),(0,3,1)],m)
        d=b.done()
        if d:d.visible_shadow=False
        for f in Set.frames(10):
            t=timeat(f)
            put(origin,f,V(center)+V(wind)*((t-2.5)*(.4+.25*j))+V((.044*sin(t*3+j),.088*sin(t+j),.04*cos(3*t+j))),
                (j*.55*sin(t),.77*cos(2*t+j),2*t))
def softpanel(name,p,sz,c,power,normal=(0,0,-1),parent=None):
    """Visible practical with a nearly matching real light."""
    obj=empty(name,p,parent);obj.rotation_mode='QUATERNION'
    obj.rotation_quaternion=unit(normal).to_track_quat('-Z','Y')
    box('Diffuser',(0,0,.015),(*sz,.025),mat('Lit '+c,c,.2,glow=4.1),obj,.012)
    o=area(name+' • flux',(0,0,-.011),(0,0,-1),c,power,sz[0],parent=obj)
    o.data.shape='RECTANGLE';o.data.size_y=sz[1]
    return obj
