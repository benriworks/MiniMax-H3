"""Waterwork floor. Nagi's rain-soaked clothes, the wet shoe and the respirator."""
from atmos import *
from anatomy import Q,texcloth
from resolve import respirator,complexion,waterline

def facepiece(m,rubber,metal,black):
    # Use the same sculpted nose and filters as in the close shot. Add the straps behind.
    respirator(m,rubber,metal,black)
    m.scale=(1.072,1.026,.968)
    steel=mat('Steel nose clip','c5d2d6',.277,.56,.214)
    rubber=mat('Elastic • mask','253039',.673,grain=.447,scale=227,bump=.00054)
    for s in [-1,1]:
        for h in [-1,1]:
            path0=[(s*.045,-.025,.004),(s*.054,-.011,.003),(s*.061,.006,.009+.012*h),(s*.064,.021,.016+h*.018),
                   (s*.066,.042,.031+h*.028),(s*.067,.057,.039+h*.036),(s*.069,.077,.046+h*.049),
                   (s*.072,.097,.052+h*.051),(s*.062,.121,.056+h*.054),(s*.041,.146,.056+h*.059),(0,.162,.061+h*.053)]
            v=[V(p)+V((0,0,k*.0051)) for p in path0 for k in [-1,1]]
            o=mesh('Mask elastic',v,grid(2,len(path0)),rubber,m,smooth=True)
            thick(o,.002);subdiv(o,2)
        for i in range(3):
            hoop('Steel detail',(s*(.051+.003*i),-.021+.003*i,.007),.00147,.00039,metal,m,(90,0,s*27))
    # Contact the curved silicone bridge, following the raised central ridge.
    v=[]
    for x in np.linspace(-.0201,.0201,39):
        for a in (-1,-.72,.72,1):
            z=.0301+.00358*a-.0031*(x/.0201)**2
            y=-.0441+.00136*a+.00621*(x/.0201)**2-.00397*exp(-(x/.00873)**2)
            v.append((x,y,z))
    o=mesh('Metal bridge',v,grid(4,39),steel,m,smooth=True);thick(o,.0016);subdiv(o,2)
    for s in [-1,1]:
        for i in range(2):ball('Rivet',(s*(.014+.002*i),-.040+.00089*i,.028-.001*i),(.00066,.00059,.00066),metal,m,n=9,k=5)

def sleeve_seams(a):
    # Darken the fabric in broad patches and let the wet edges glint.
    complexion(a);waterline(a);strain(a)
    for s in [-1,1]:
        shoe=a.shoes[s].root
        # Lace knot and free end at the instep.
        line('Lace bow',[(s*.017,-.057,.055),(s*.021,-.076,.049),(s*.036,-.067,.029),(s*.032,-.042,.036),(s*.014,-.048,.056)],.0023,'1c1e1e',shoe)
    for name,c in [('Heather • graphite','3e4847'),('Black cotton','151d25')]:
        m=bpy.data.materials[name]
        if m.get('soaked'):continue
        m['soaked']=True
        t=m.node_tree;bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        p=newnode(t,'ShaderNodeTexCoord',(-1861,1413)).outputs['Object']
        clouds=variation(t,p,11.671,6.417,.682,(-1581,1517),.43)
        fuzz=variation(t,p,257,4.173,.681,(-1581,1193),.38)
        broad=ramp(t,clouds,[(.288,'343330'),(.397,'737776'),(.531,'918d88'),(.731,'eee7db')],(-1341,1581))
        wear=blend(t,bs.inputs['Base Color'].links[0].from_socket,broad,.517,(-886,1529),'MULTIPLY')
        fine=ramp(t,fuzz,[(.306,'6e6b65'),(.421,'746f65'),(.521,c),(.678,'727678')],(-1301,1214))
        wear=blend(t,wear,fine,.091 if name.startswith('Heather') else .022,(-625,1496))
        t.links.new(wear,bs.inputs['Base Color'])
        water=ramp(t,clouds,[(.291,(.834,)*3),(.513,(.648,)*3),(.554,(.505,)*3),(.729,(.416,)*3)],(-856,1842))
        t.links.new(water,bs.inputs['Roughness'])
        socket(bs,'Specular IOR Level',.142 if name.startswith('Heather') else .081)
        socket(bs,'Sheen Weight',.067 if name.startswith('Heather') else .019);socket(bs,'Sheen Roughness',.473)
        socket(bs,'Coat Weight',.015 if name.startswith('Heather') else 0)
        b=newnode(t,'ShaderNodeBump',(-412,-846));socket(b,'Distance',.00233);socket(b,'Strength',.519)
        t.links.new(fuzz,b.inputs['Height'])
        if bs.inputs['Normal'].is_linked:t.links.new(bs.inputs['Normal'].links[0].from_socket,b.inputs['Normal'])
        t.links.new(b.outputs[0],bs.inputs['Normal'])

def water_surface(m):
    """A wet floor has a rough porous base and a moving reflective skin above it."""
    t=m.node_tree;bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    p=newnode(t,'ShaderNodeTexCoord',(-1983,2314)).outputs['Object']
    # Wind ripples are strongest in front of Nagi.
    q=newnode(t,'ShaderNodeVectorMath',(-1727,2348));q.operation='ADD';t.links.new(p,q.inputs[0])
    for f in (1,Set.N):
        q.inputs[1].default_value=(.028*timeat(f),.083*timeat(f),.054*timeat(f))
        q.inputs[1].keyframe_insert(data_path='default_value',frame=f)
    p1=vectorop(t,'MULTIPLY',q.outputs[0],(.77,2.14,1),(-1516,2423))
    ripple=variation(t,p1,11.816,5.51,.642,(-1261,2326),.676)
    grit=variation(t,p,119.178,5.712,.744,(-1358,1734),.516)
    b=newnode(t,'ShaderNodeBump',(-454,-693))
    socket(b,'Strength',.443);socket(b,'Distance',.00948)
    t.links.new(ripple,b.inputs['Height'])
    t.links.new(bs.inputs['Normal'].links[0].from_socket,b.inputs['Normal']);t.links.new(b.outputs[0],bs.inputs['Normal'])
    n=newnode(t,'ShaderNodeBump',(-193,-743))
    socket(n,'Strength',.46);socket(n,'Distance',.00291)
    t.links.new(grit,n.inputs['Height']);t.links.new(b.outputs[0],n.inputs['Normal'])
    t.links.new(n.outputs[0],bs.inputs['Normal'])
    patch=variation(t,p,2.316,4.618,.716,(-1331,1331),.817)
    wet=ramp(t,patch,[(.253,(.19,)*3),(.439,(.078,)*3),(.483,(.22,)*3),(.618,(.146,)*3),(.811,(.529,)*3)],(-1047,2312))
    t.links.new(wet,bs.inputs['Roughness'])
    socket(bs,'Coat Weight',.182);socket(bs,'Coat Roughness',.113)
    tint=ramp(t,grit,[(.131,'171910'),(.364,'514936'),(.533,'7c7257'),(.691,'877d60'),(.821,'aa977b')],(-753,1933))
    tint=blend(t,bs.inputs['Base Color'].links[0].from_socket,tint,.238,(-491,1833),'MULTIPLY')
    t.links.new(tint,bs.inputs['Base Color'])


def residue(m,wide):
    """Chemicals break up into thin edges and islands in the damp concrete."""
    t=m.node_tree;bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    p=newnode(t,'ShaderNodeNewGeometry',(-2114,3331)).outputs['Position']
    n=variation(t,p,2.827,7.314,.687,(-1541,3542),1.237)
    def term(op,a,b,xy):
        q=newnode(t,'ShaderNodeMath',xy);q.operation=op
        for j,v in enumerate((a,b)):
            if isinstance(v,float):q.inputs[j].default_value=v
            else:t.links.new(v,q.inputs[j])
        return q.outputs[0]
    def pool(c,r,h):
        v=vectorop(t,'SUBTRACT',p,c,(-1913,h))
        v=vectorop(t,'MULTIPLY',v,r,(-1712,h))
        ln=newnode(t,'ShaderNodeVectorMath',(-1488,h));ln.operation='LENGTH'
        t.links.new(v,ln.inputs[0]);return ln.outputs['Value']
    if wide:
        d0=pool((-.711,-.451,0),(.363,.176,.002),3030)
        d1=pool((.794,1.56,0),(.288,.06,.013),2659)
        d=term('MINIMUM',d0,d1,(-1329,2771))
    else:
        d=pool((-.686,1.398,0),(.255,.246,.013),3142)
    k=term('SUBTRACT',n,d,(-1119,3368))
    w=ramp(t,k,[(.379,'000000'),(.389,'bdbdbd'),(.392,'e7e7e7'),(.414,'787878'),(.515,'c5c5c5'),(.625,'f4f4f4')],(-883,3421))
    col=ramp(t,n,[(.35,'62672c'),(.496,'b6c341'),(.61,'d2ce70'),(.741,'87892e')],(-934,3783))
    gs=variation(t,p,142,5.731,.704,(-1049,2552),.691)
    tone=ramp(t,gs,[(.264,'212627'),(.451,'545f57'),(.5,'939385'),(.559,'66726c'),(.656,'413e32')],(-811,2726))
    base=blend(t,bs.inputs['Base Color'].links[0].from_socket,tone,.35 if wide else .49,(-476,2632))
    for i,(dest,before,after) in enumerate([('Base Color',base,col),('Roughness',bs.inputs['Roughness'].links[0].from_socket,.122)]):
        mx=newnode(t,'ShaderNodeMixRGB',(-385,3434-i*300))
        t.links.new(w,mx.inputs[0]);t.links.new(before,mx.inputs[1])
        if isinstance(after,float):mx.inputs[2].default_value=(after,after,after,1)
        else:t.links.new(after,mx.inputs[2])
        t.links.new(mx.outputs[0],bs.inputs[dest])
    if not wide:
        b=newnode(t,'ShaderNodeBump',(-631,-493));socket(b,'Strength',.497);socket(b,'Distance',.00377)
        t.links.new(gs,b.inputs['Height']);t.links.new(bs.inputs['Normal'].links[0].from_socket,b.inputs['Normal'])
        t.links.new(b.outputs[0],bs.inputs['Normal'])


def strain(a):
    """Tint the face locally where the lower lids catch the light."""
    m=a.head.rig['o'].data.materials[0];t=m.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    p=newnode(t,'ShaderNodeTexCoord',(-1608,3107)).outputs['Object']
    src=bs.inputs['Base Color'].links[0].from_socket
    tau=newnode(t,'ShaderNodeMixRGB',(-824,2983));tau.blend_type='MULTIPLY'
    tau.inputs[0].default_value=.58;tau.inputs[2].default_value=color('f9d1bd');t.links.new(src,tau.inputs[1])
    src=tau.outputs[0]
    for i,s in enumerate((-1,1)):
        y=2814-i*383
        x=vectorop(t,'SUBTRACT',p,(.031*s,-.072,.036),(-1418,y))
        x=vectorop(t,'MULTIPLY',x,(41,41,77),(-1191,y))
        r=vectorop(t,'LENGTH',x,(0,0,0),(-977,y))
        tint=ramp(t,r,[(0.,'c03c43'),(.467,'ca6061'),(.703,'ba8682'),(1.,'ffffff')],(-711,y),'EASE')
        src=blend(t,src,tint,.716 if Set.shot==32 else .461,(-336,y),'MULTIPLY')
    t.links.new(src,bs.inputs['Base Color'])
