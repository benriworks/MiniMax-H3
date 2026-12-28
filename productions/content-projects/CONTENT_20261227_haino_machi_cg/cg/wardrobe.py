"""Character wardrobe sewn in local coordinates. 'Lift' precedes 'Fold' in the hood rig."""
from anatomy import *
from portrait import Head,skey
from functools import partial

def camo():
    if bpy.data.materials.get('Field cloth'):return bpy.data.materials['Field cloth']
    m=mat('Field cloth','4a5339',.84,grain=.56,scale=21,bump=.0012,luster=.12)
    n=next(a for a in m.node_tree.nodes if a.type=='VALTORGB')
    r=n.color_ramp;r.interpolation='CONSTANT'
    r.elements[0].position=.07;r.elements[0].color=color('161b17')
    r.elements[1].position=.605;r.elements[1].color=color('6b6650')
    for f,c in [(.36,'333427'),(.445,'454c31'),(.54,'283628'),(.69,'212319')]:r.elements.new(f).color=color(c)
    t=m.node_tree
    ctr=next(a for a in t.nodes if a.type=='TEX_COORD')
    no=next(a for a in t.nodes if a.type=='TEX_NOISE')
    t.links.new(ctr.outputs['Generated'],no.inputs[0]);socket(no,'Scale',7.8)
    if Set.shot in (5,6,8,20,21,26):
        # A second register of broad printed shapes survives foreground defocus.
        while len(r.elements)>2:r.elements.remove(r.elements[-1])
        r.elements[0].position=0;r.elements[1].position=.671
        r.elements[0].color=color('211f1b');r.elements[1].color=color('312c23')
        for f,c in [(.356,'36382f'),(.411,'4c5847'),(.479,'203026'),(.524,'767e60'),(.569,'554732'),(.612,'384934')]:
            r.elements.new(f).color=color(c)
        stretch=newnode(t,'ShaderNodeVectorMath',(-904,602));stretch.operation='MULTIPLY'
        stretch.inputs[1].default_value=(1.,.842,2.776) if Set.shot==26 else (1.0,1.14,3.667)
        t.links.new(ctr.outputs['Generated'],stretch.inputs[0]);t.links.new(stretch.outputs[0],no.inputs[0])
        for keyname,value in [('Scale',2.427 if Set.shot==26 else 2.362),('Detail',2.941),('Roughness',.519),('Distortion',.183)]:socket(no,keyname,value)
        seam=newnode(t,'ShaderNodeBump',(-82,-426))
        rough=newnode(t,'ShaderNodeTexNoise',(-456,-491))
        socket(rough,'Scale',123);socket(rough,'Detail',3)
        t.links.new(ctr.outputs['Generated'],rough.inputs[0])
        t.links.new(rough.outputs[0],seam.inputs['Height'])
        socket(seam,'Strength',.34);socket(seam,'Distance',.00096)
        p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        t.links.new(seam.outputs[0],p.inputs['Normal'])
        cloth=newnode(t,'ShaderNodeMixRGB',(-219,251));cloth.inputs[0].default_value=.446;cloth.blend_type='MULTIPLY'
        t.links.new(n.outputs[0],cloth.inputs[1]);t.links.new(rough.outputs[0],cloth.inputs[2])
        t.links.new(cloth.outputs[0],p.inputs['Base Color'])
    return m

def fabric(tag):
    jacket=texcloth('Heather • graphite','50505a' if Set.shot in (2,3) else '595961' if Set.shot==1 else '494b4b' if Set.shot==24 else '464846' if Set.shot==23 else '585958' if Set.shot==22 else '494b57' if Set.shot==11 else '31404c' if Set.shot in (9,10,12) else '505154' if Set.shot in (13,16) else '535356' if Set.shot in (4,5,7,8) else '505255' if Set.shot==35 else '454747' if Set.shot in (31,32) else '505254' if Set.shot==26 else '3c4446' if Set.shot==25 else '373b46',.6,65)
    if not jacket.get('folds'):
        jacket['folds']=True
        t=jacket.node_tree
        ctr=next(a for a in t.nodes if a.type=='TEX_COORD')
        p=next(a for a in t.nodes if a.type=='BSDF_PRINCIPLED')
        xyz=newnode(t,'ShaderNodeVectorMath',(-950,-480));xyz.operation='MULTIPLY'
        xyz.inputs[1].default_value=(1.4,1.4,4.9)
        t.links.new(ctr.outputs['Generated'],xyz.inputs[0])
        fold=newnode(t,'ShaderNodeTexNoise',(-690,-460))
        for a,b in [('Scale',3.2),('Detail',1.8),('Roughness',.36),('Distortion',.14)]:socket(fold,a,b)
        t.links.new(xyz.outputs[0],fold.inputs[0])
        no=newnode(t,'ShaderNodeBump',(-199,-490))
        socket(no,'Strength',.62);socket(no,'Distance',.0102 if Set.shot in (9,10,11,12) else .0131 if Set.shot in (4,8) else .0281 if Set.shot in (5,7,8,9,10,11,22,23,26,31,32,35) else .00584 if Set.shot==24 else .0153 if Set.shot in (22,25) else .014)
        t.links.new(fold.outputs[0],no.inputs['Height'])
        t.links.new(p.inputs['Normal'].links[0].from_socket,no.inputs['Normal'])
        t.links.new(no.outputs[0],p.inputs['Normal'])
        xm=newnode(t,'ShaderNodeMixRGB',(-165,465));xm.blend_type='MULTIPLY';xm.inputs[0].default_value=.39
        t.links.new(p.inputs['Base Color'].links[0].from_socket,xm.inputs[1])
        t.links.new(fold.outputs[0],xm.inputs[2]);t.links.new(xm.outputs[0],p.inputs['Base Color'])
        if Set.shot in (2,3,4,5,7,8,9,10,11,13,16,22,23,26,31,32,35):
            socket(p,'Sheen Weight',.0334)
            wear=newnode(t,'ShaderNodeTexNoise',(-615,832))
            t.links.new(ctr.outputs['Generated'],wear.inputs[0])
            for k,v in [('Scale',61.111),('Detail',5.612),('Roughness',.602)]:socket(wear,k,v)
            stains=newnode(t,'ShaderNodeValToRGB',(-371,823))
            rr=stains.color_ramp
            rr.elements[0].position=.323;rr.elements[0].color=color('1c2021')
            rr.elements[1].position=.685;rr.elements[1].color=color('ada995')
            rr.elements.new(.524).color=color('363737')
            blend=newnode(t,'ShaderNodeMixRGB',(-126,768))
            blend.inputs[0].default_value=.093
            t.links.new(xm.outputs[0],blend.inputs[1])
            t.links.new(stains.outputs[0],blend.inputs[2]);t.links.new(wear.outputs[0],stains.inputs[0])
            t.links.new(blend.outputs[0],p.inputs['Base Color'])
    lining=texcloth('Hood shade','1e2029',.61,88)
    jeans=texcloth('Black cotton','14141b',.53,89)
    if tag=='soldier':jacket=jeans=camo()
    if tag in ('runner','sick','sick2'):
        c={'runner':'1b2028','sick':'353e42','sick2':'262627'}[tag]
        jacket=texcloth('Overcoat '+tag,c,.73,52)
        jeans=texcloth('Pants '+tag,'191e24',.5,67)
    if tag=='doctor':
        jacket=mat('Stained lab coat','b3b09b',.77,grain=.7,scale=11,bump=.00082,luster=.15)
        ra=next(n for n in jacket.node_tree.nodes if n.type=='VALTORGB').color_ramp
        if not jacket.get('coat tint'):
            jacket['coat tint']=1
            for f,c in [(.235,'4b2211'),(.29,'8a6038'),(.38,'afa588'),(.58,'c2c5b3')]:ra.elements.new(f).color=color(c)
            if Set.shot>=27:
                t=jacket.node_tree
                p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
                xyz=next(n for n in t.nodes if n.type=='TEX_COORD')
                scale=newnode(t,'ShaderNodeVectorMath',(-841,767));scale.operation='MULTIPLY'
                scale.inputs[1].default_value=(1.6,1.1,.691)
                t.links.new(xyz.outputs['Object'],scale.inputs[0])
                texture=newnode(t,'ShaderNodeTexNoise',(-655,688))
                for name,value in [('Scale',12.6),('Detail',7.6),('Roughness',.662),('Distortion',.864)]:socket(texture,name,value)
                t.links.new(scale.outputs[0],texture.inputs[0])
                stains=newnode(t,'ShaderNodeValToRGB',(-365,711));r=stains.color_ramp
                for j,(f,c) in enumerate([(.286,'21120c'),(.357,'5e2815'),(.423,'c29964'),(.478,'ede4bc'),(.62,'ffffff')]):
                    step=r.elements[j] if j<2 else r.elements.new(f);step.position=f;step.color=color(c)
                if Set.shot==28:
                    r.elements[1].position=.337;r.elements[2].position=.388
                    r.elements[1].color=color('481d0e');r.elements[2].color=color('ab7252')
                if Set.shot in (30,33,34):
                    r.elements[1].position=.371 if Set.shot==30 else .351;r.elements[2].position=.44 if Set.shot==30 else .416
                    r.elements[1].color=color('421f17');r.elements[2].color=color('996857' if Set.shot in (33,34) else 'ac8363')
                t.links.new(texture.outputs[0],stains.inputs[0])
                mx=newnode(t,'ShaderNodeMixRGB',(-152,652));mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.85 if Set.shot==27 else .844 if Set.shot==28 else .876 if Set.shot==30 else .867 if Set.shot in (33,34) else .623
                t.links.new(p.inputs['Base Color'].links[0].from_socket,mx.inputs[1])
                t.links.new(stains.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],p.inputs['Base Color'])
                dent=newnode(t,'ShaderNodeBump',(-184,-402));socket(dent,'Strength',.483);socket(dent,'Distance',.0163)
                t.links.new(texture.outputs[0],dent.inputs['Height']);t.links.new(p.inputs['Normal'].links[0].from_socket,dent.inputs['Normal'])
                t.links.new(dent.outputs['Normal'],p.inputs['Normal'])
        jeans=mat('Slacks • silt','323635',.836,grain=.887,scale=29,bump=.00311) if Set.shot in (30,33,34) else texcloth('Slacks','494247')
    if tag=='anchor':jacket=texcloth('Studio • linen','273756')
    return jacket,lining,jeans

def hood_point(a,b,status):
    # u around the face, v from the hem to the point at the back of the cap.
    c=cos(a);g=sin(a)
    ridge=sin(a*7+b*16)*.002+cos(4*a-b*8)*.003
    w=(.109+.012*(1-c)*.5+ridge-.021*c**8+.006*sin(3*a))
    if status==0:
        x=w*g*(1+.085*sin(b*pi))*cos(.5*pi*b)**.59
        z=.033+(.169+.012*c**10+ridge)*c*cos(.5*pi*b)**.427+.018*b
        y=-.095-.026*c+b*.282+.006*sin(pi*b)+ridge*1.3
        z-=.011*b
        if Set.shot in (1,4):
            z+=.026*exp(-((b-.429)/.227)**2)*max(0,c)-.042*max(0,c)**4*(1.-ease(b,0,.359))
            y+=.031*max(0,c)**3*(1.-ease(b,0,.243))
            x*=1+.069*sin(b*pi)
            z+=.0053*cos(5*a+11.56*b)*sin(pi*b)
            y+=.0058*cos(8*a-9.88*b)*sin(pi*b)
    elif status==1:
        x=(w+.01)*g*(1+.06*sin(b*pi))*cos(.5*pi*b)**.62
        z=.041+(.155+.014*c**6)*c*cos(.5*pi*b)**.68-.054*b+.052*(1-b)*smooth(.5*c+.5)
        y=.012+.015*c+.177*b+ridge*1.6-.073*(1-smooth(.5*c+.5))
    else:
        # rim lies around base of the neck while fabric pools between the shoulder blades
        x=(.14+.016*cos(4*a+8*b))*g*cos(.5*pi*b)**.66
        y=(.028+c*.136+ridge*1.5)*(1-b)+b*.165+sin(b*pi)*.046
        z=-.101+.011*sin(5*a+18*b)+.009*g+.015*c-.157*b-.026*b*c+.013*sin(b*3.6+a)
    if Set.shot in (13,16):
        z-=.016*sin(a*4+b*7)*sin(b*pi)+.029*(.5-.5*c)
        x+=.012*sin(a*4+17*b)*sin(pi*b)
        y+=.009*cos(a*7-b*15)*sin(pi*b)+.005*max(0,c)
    if Set.shot==16 and status==0:
        # Pull back the front lip and give the crown a soft rounded silhouette.
        z-=.073*max(0,c)**6*exp(-(b/.255)**2)
        z+=.009*max(0,c)*exp(-((b-.48)/.217)**2)
        y+=.044*max(0,c)**3*exp(-(b/.168)**2)
        x*=1.+.049*sin(5*a+.81)*sin(pi*b)
    if Set.shot==24:
        # Weight of the folded hood rests against the upper back.
        z+=.00474*sin(3*a+b*11.37)*sin(pi*b)+.0036*sin(a*6-8*b)
        y+=.0114*cos(14.31*b+.92*sin(2*a))*sin(pi*b)+.00594*cos(3*a+b*11.4)*sin(b*pi)
    if Set.shot in (5,7,8,9,10,11,31,32,35):
        z+=.011*sin(4*a+11*b)*sin(pi*b)+.018*cos(a)*cos(.6*pi*b)-.027*max(0,c)-.0088*exp(-((b-.37)/.228)**2)
        x+=.008*cos(6*a+14*b)*sin(pi*b)
        y+=.012*cos(7*a-11*b)*sin(pi*b)-.013*max(0,c)+.0093*cos(21*b+sin(4*a))*sin(pi*b)
    if Set.shot==23:
        z+=.006*sin(4*a+12*b)*sin(pi*b)
        x+=.006*cos(6*a+b*13)*sin(pi*b)
        y+=.006*cos(7*a-b*15)*sin(pi*b)
    return V((x,y,z))
class Hood:
    def __init__(self,parent,material,lining,animate=False):
        self.root=o=empty('Cowl',(0,-.018,.608),parent)
        self.shapes=[]
        n=72
        rings=[0,.012,.025,.056,.106,.18,.24,.31,.39,.5,.6,.69,.76,.82,.87,.91,.95,.98,.998]
        for hem in [False,True]:
            def calc(status):
                if not hem:return [hood_point(a,b,status) for b in rings for a in angles(n)]
                pts=[]
                for a in angles(n):
                    g=hood_point(a,0,status)
                    u=unit(hood_point(a,.014,status)-g)
                    v=unit(u.cross(hood_point(a+.012,0,status)-g))
                    pts.extend([g+.0052*(u*cos(h)+v*sin(h)) for h in angles(8)])
                return pts
            faces=grid(len(angles(8)),n+1,True) if hem else grid(n,len(rings),True)
            if hem:faces=[tuple(k%(n*8) for k in face) for face in faces]
            else:faces.append(tuple(range(n*(len(rings)-1),n*len(rings))))
            init=calc(0 if animate else 2)
            m=mesh('Rolled hood seam' if hem else 'Hood • pull back',init,faces,
                    texcloth('Hood seam','2d3136' if Set.shot==26 else '464751',.5,178) if hem else material,o,smooth=True)
            if animate:
                self.shapes.append((skey(m,'Lift',calc(1)),skey(m,'Fold',calc(2))))
            subdiv(m,1)
            if not hem:
                m.data.materials.append(lining)
                thick(m,.005)
                m.modifiers[-1].material_offset=1
        if Set.shot in (5,7,8,9,10,11,31,32,35):
            for h in range(3):
                line('Cowl • gathered fold',[(.121*sin(a),.092+.046*cos(a)+.0071*sin(4*a+h),-.133-.011*h+.018*sin(a+1.16*h)) for a in np.linspace(-1.77,1.77,36)],.015 if h<2 else .0094,material,o)
        # A ribbed, gathered collar connects the two poses across the back.
        def wr(i,a,p):
            p.z+=.008*sin(3*a+i*.51)+.005*sin(7*a+i*.64)-.037*(.56-.44*sin(a))
            return p
        lathe('Gathered collar',[(-.18,.112,.083),(-.138,.138,.086),(-.108,.131,.087),(-.091,.108,.088),(-.081,.093,.081),(-.074,.067,.072),(-.13,.060,.059)],
            material,o,n=48,soft=2,fn=wr)
    def state(self,f,value):
        v=sat(value)
        for l,r in self.shapes:
            r.value=max(0,v*2-1);l.value=1-r.value-max(0,1-v*2)
            key(l,f,'value');key(r,f,'value')
    def grip(self,value,side=-1):
        t=sat(value)*2;k=min(1,int(t))
        return V(mix(hood_point(side*.535,0,k),hood_point(side*.535,0,k+1),t-k))+self.root.location

def bodymesh(parent,who,m,lining,jeans):
    strong=who in ('doctor','soldier','runner','sick','sick2')
    width=1.10 if strong else 1
    rings=[(-.035,.158,.147),(-.025,.182,.149),(.010,.188,.149),(.022,.185,.138),
        (.037,.169,.121),(.049,.180,.131),(.072,.176,.127),(.092,.167,.12),(.109,.171,.118),(.128,.162,.114),
        (.177,.151,.108),(.193,.156,.108),(.207,.155,.106),(.222,.151,.11),(.267,.155,.116,-.007),
        (.301,.163,.12,-.010),(.336,.174,.13,-.012),(.379,.176,.132,-.011),(.405,.179,.127,-.008),
        (.431,.187,.118,-.003),(.453,.193,.108),(.466,.188,.101),(.483,.179,.092),
        (.502,.141,.084),(.511,.117,.077),(.517,.094,.069),(.527,.070,.065),(.538,.048,.051)]
    def wr(i,a,p):
        w=.65+.5*sin(a+i*.21)**2
        fold=(.0039*sin(9*a+6*p.z)+.003*sin(5*a+p.z*31)+.0022*cos(a*12-p.z*12))*w
        if i>4 and i<23:
            fold+=.005*sin(5*a+p.z*58)*(.6+.4*sin(a*2))+.004*cos(8*a-p.z*42)
        if who=='doctor' and Set.shot in (33,34):
            fold+=.0086*sin(47*p.z+4*a)+.0068*sin(6*a+121*p.z)
        if who=='nagi' and Set.shot in (5,7,8,9,10,11,31,32,35):
            if Set.shot in (9,10,11):
                p.z-=.052*ease(p.z,.399,.53)*exp(-(p.x/.087)**2)*(.42+.58*max(0,-sin(a)))
                p.x*=1.+.051*ease(p.z,.1,.489)
                if Set.shot==11:p.y-=.037*exp(-(p.x/.109)**2-((p.z-.387)/.075)**2)*max(0,-sin(a))
            fold+=.0084*cos(86*p.z+6*a)*sin(pi*sat(p.z/.501))+.0075*sin(107*p.z-3*a)*sin(pi*sat(p.z/.468))
            fold+=.0069*sin(9*a+82*p.z)+.0097*cos(6*a-132*p.z)*exp(-((p.z-.115)/.105)**2)
        if who=='nagi' and Set.shot in (13,16):
            fold+=.0087*sin(a*5+53*p.z)*sin(pi*sat((p.z+.039)/.541))+.0094*sin(a*6-87*p.z)*exp(-((p.z-.087)/.11)**2)
            p.x*=1.+.064*ease(.488-p.z,0,.291)
            p.y-=.012*max(0,-sin(a))**2*exp(-((p.z-.05)/.17)**2)
            k=ease(.178-p.z,0,.187)
            p.y*=1.+.211*k
            p.x*=1.+.031*k
            p.z-=.061*ease(.339-p.z,0,.37)+.041*ease(p.z,.32,.516)*max(0,-sin(a))**6
        if who=='nagi' and Set.shot in (23,24,25,26):
            fold+=(.328 if Set.shot==24 else .43 if Set.shot==25 else .822 if Set.shot==26 else 1)*sin(a)*(.011*sin(p.z*86-4*a)+.0093*cos(p.z*114+3*a))*sin(pi*sat(p.z/.43))
        if who=='nagi' and Set.shot==24:
            p.y*=1+.107*ease(.395-p.z,.0,.361)
            p.x*=1+.052*ease(.409-p.z,.0,.473)
            p.y+=.0061*max(sin(a),0)*sin(11*a+4*p.z)+.0026*sin(13*a+12.*p.z)
            p.z-=.014*ease(.421-p.z,.08,.405)
            p.y*=1-.041*ease(.053-p.z,0,.072)
            p.x*=1-.009*ease(.056-p.z,0,.074)
            fold+=.0059*cos(7*a+3.2*p.z)*sin(a)+.0049*sin(15*a+6*p.z)*sin(a)
            p.y+=.0058*sin(8*a+14*p.z)*max(0,sin(a))*ease(p.z,.011,.062)
            if i<=6:fold*=.181
        if who=='nagi' and Set.shot in (22,35) and i>=18:
            front=exp(-(p.x/.096)**2)*max(0,-sin(a))
            p.z-=.062*front*ease(p.z,.391,.513)
            p.y+=.016*front*ease(p.z,.364,.478)
        if who=='nagi' and Set.shot==26:
            p.z+=.0091*ease(p.z,.4,.49)-.019*max(0,-sin(a))*ease(p.z,.398,.516)
            p.x*=1-.048*ease(p.z,.409,.492)
            p.y+=.017*max(0,-sin(a))*ease(p.z,.35,.491)
            fold+=.00532*cos(6.1*a+p.z*113)*sin(pi*sat(p.z/.48))
        if who=='nagi' and Set.shot==4:
            if p.z>.4 and sin(a)<0:
                p.y+=.031*ease(-sin(a),.31,.88)*ease(p.z,.4,.477)
                p.z-=.057*ease(-sin(a),.31,.81)*ease(p.z,.43,.523)
            fold+=.0068*sin(6*a+73*p.z)+.0028*sin(4*a-p.z*168)
            p.x*=1.-.086*ease(p.z,.293,.485)
            p.z+=.023*ease(p.z,.293,.469)
            p.y-=.011*ease(p.z,.32,.521)
        p.x=(p.x+cos(a)*fold)*width
        p.y+=sin(a)*fold
        p.z+=(.013*sin(a*3+p.z*14)+.009*sin(6*a-p.z*20))*min(1,.2+i*.16)*(.4+.6*sin(i*.135)**2)
        return p
    if who=='nagi' and Set.shot==24:
        # Knit the hem into the body. No doubled top edge at the waistband.
        rings[:5]=[(-.042,.163,.134),(-.041,.185,.156),(-.035,.194,.165),
            (-.007,.19,.157),(.005,.19,.152),(.008,.188,.148),(.011,.186,.142),
            (.015,.188,.148),(.022,.191,.149),(.041,.179,.137)]
    body=lathe('Tunic' if strong else 'Sweatshirt',rings,m,parent,n=48,soft=2,fn=wr)
    body.data.materials.append(lining if who=='nagi' else m)
    for p in body.data.polygons:
        if p.index<48*3 and Set.shot!=4:p.material_index=1
    lathe('Hip',[(-.083,.014,.035),(-.064,.063,.075),(-.021,.149,.110),(.051,.131,.093),(.123,.129,.086)],jeans,parent,n=36,soft=1)
    if who=='nagi' and Set.shot==24:
        h=texcloth('Graphite waist rib','444747',.71,172)
        body.data.materials.append(h)
        for poly in body.data.polygons:
            if poly.index<48*6:poly.material_index=2
    if who=='nagi' and Set.shot in (13,16):
        def wrapped(i,az,p):
            p.x+=.0048*cos(5*az+i*.126)
            p.z+=.0084*cos(3*az+.631)+.0043*sin(7.*az+i*.116)
            p.y+=.007*cos(6*az+i*.37)
            return p
        lathe('Bottom band',[(-.107,.186,.161),(-.102,.206,.172),(-.077,.206,.173),(-.056,.21,.179),
            (-.053,.213,.18),(-.042,.216,.182),(-.021,.21,.175),(-.011,.198,.171),(.036,.189,.169),
            (.063,.171,.147)],m,parent,n=64,soft=2,fn=wrapped)
    if who=='nagi' and Set.shot not in (4,5,7,8,9,10,11,31,32,35):
        if Set.shot!=26:line('Collar seam',[(-.101,-.078,.501),(-.072,-.102,.477),(0,-.123,.445),(.082,-.102,.479),(.109,-.077,.505)],.0066,m,parent)
        for s in [-1,1]:
            line('Trouser cord',[(s*.015,-.122,-.007),(s*.022,-.133,-.050),(s*.025,-.135,-.089+s*.005)],.0028,'101217',parent)
        pocket=[]
        for height,w,bow in [(.059,.129,.138),(.085,.132,.133),(.121,.13,.129),(.166,.095,.121),(.19,.082,.119),(.205,.074,.117)]:
            for a in np.linspace(-1,1,21):
                pocket.append((w*a,-bow*sqrt(1-(w*a/.168)**2)-.003,height+.003*cos(7*a)))
        if Set.shot in (13,16):
            pocket=[]
            for h in np.linspace(0,1,19):
                height=.021+.146*h
                w=.13-.048*ease(h,.164,.884)
                for r in np.linspace(-1,1,21):
                    pocket.append((r*w,-(.182-.046*h)*sqrt(1.-(r*w/.197)**2)-.0049-.0043*cos(31.*r*w+4*h)-.0018*sin(7*r-h*9),height+.0039*cos(7*r+3*h)))
            line('Left piping',pocket[18*21:],.0027,m,parent,bz=False)
        if Set.shot==25:
            pocket=[(x,y-.009-.002*cos(29*x-z*23),z+.004*sin(21*x+z*38)) for x,y,z in pocket]
        pm=texcloth('Knit • pocket','424347',.51,67) if Set.shot in (13,16) else texcloth('Pocket • graphite','303a40',.496,94) if Set.shot==25 else m if Set.shot==26 else texcloth('Kangaroo pocket • knit','343741',.64,58)
        o=mesh('Kangaroo pocket',pocket,grid(21,19 if Set.shot in (13,16) else 6),pm,parent,smooth=True);thick(o,.002);subdiv(o,1)
        for x in (0,20):
            line('Pocket hem',pocket[x::21],.0032,m,parent)
        for row in ((0,18) if Set.shot in (13,16) else (0,5)):
            line('Piping',pocket[row*21:row*21+21],.0017,m,parent,bz=False)
        for s in (-1,1):
            if Set.shot!=26:line('Shoulder stitch',[(s*.068,-.027,.519),(s*.125,-.03,.499),(s*.167,-.018,.473),(s*.184,-.011,.452)],.0015,m,parent)
        box('Woven tag',(.098,-.112,.079),(.023,.004,.011),lining,parent,.001,(0,0,23))
    return body

def backpack(parent):
    if Set.shot in (10,11,12):
        from harness import chase_load
        return chase_load(parent)
    o=empty('Parachute • pack',(0,0,0),parent)
    case=texcloth('Ripstop','171f28',.46,177)
    edge=texcloth('Pipe binding','242930')
    web=texcloth('Load straps','10161c')
    latch=mat('Buckles','899696',.29,.72)
    box('Main canopy bag',(0,.178,.281),(.325,.159,.475),case,o,.064)
    box('Flap',(0,.245,.302),(.274,.063,.311),edge,o,.033,(9,0,0))
    box('Reserve',(0,.241,.125),(.27,.060,.124),case,o,.031)
    box('Pull tab',(-.127,.249,.156),(.046,.037,.018),'c54926',o,.004)
    for s in [-1,1]:
        line('Back seam',[(s*.133,.222,.058),(s*.153,.227,.154),(s*.153,.231,.421),(s*.126,.216,.506)],.0048,edge,o)
        line('Webbing',[(s*.091,.197,.455),(s*.127,.08,.51),(s*.123,-.012,.527),(s*.114,-.1,.458),
            (s*.11,-.114,.348),(s*.14,-.081,.248),(s*.174,-.05,.15),(s*.17,.119,.118)],.021,web,o)
        line('Topstitch',[(s*.11,.12,.48),(s*.123,0,.547),(s*.109,-.109,.465),(s*.104,-.134,.348),(s*.132,-.1,.24)],.0025,edge,o)
        for z,y in [(.436,-.125),(.166,-.07)]:
            x=s*(.113 if z>.36 else .176)
            line('D-ring',[(x-.026,y,z),(x,y-.005,z+.042),(x+.026,y,z)],.003,latch,o,bz=False,loop=True)
        box('Tensioner',(s*.113,-.127,.382),(.038,.021,.045),edge,o,.005)
        line('Compression strap',[(s*.143,.193,.179),(s*.112,.277,.232),(s*.038,.285,.364)],.011,web,o)
    box('Sternum strap',(0,-.145,.323),(.215,.020,.033),web,o,.006)
    for s in (-1,1):box('Sternum link',(s*.102,-.129,.323),(.052,.052,.033),web,o,.006,(0,0,s*27))
    box('Harness buckle',(0,-.166,.323),(.065,.023,.046),edge,o,.004)
    box('Buckle bar',(.019,-.180,.323),(.006,.004,.024),latch,o,.001)
    return o


def formal(parent,doctor=False,anchor=False,infected=False):
    lining=texcloth('Gray undershirt' if infected or doctor or anchor else 'White broadcloth','45494a' if doctor else '172342' if anchor else '555d5a' if infected else 'dddcd6')
    outside=fabric('doctor')[0] if doctor else texcloth('Blazer','263453' if anchor else '191d25')
    if doctor:
        lathe('Tail of coat',[(-.343 if Set.shot==27 else -.274,.206,.14),(-.32 if Set.shot==27 else -.255,.205,.147),(-.146,.19,.135),(.018,.184,.134),(.14,.16,.11)],outside,parent,n=36,soft=1)
    a=.059 if anchor else .081 if doctor or infected else .099
    path0=[(-.184,.14,.13),(-.069,.126,.132),(.0,.097,.144),(.1,.089,.145),(.20,.076,.134),(.315,a,.155),(.412,a,.15),(.488,a,.103),(.52,.068,.079)]
    if not doctor:path0=path0[2:]
    if anchor:path0=[(.002,.016,.15),(.156,.029,.128),(.314,.044,.151),(.368,.056,.153),(.426,.067,.139),(.469,.08,.107),(.50,.075,.086),(.53,.059,.072)]
    pts=[]
    for z,w,y in path0:
        for j in range(7):
            g=(j-3)/3
            wrinkle=.0092*sin(58*z+g*(4+3*sin(24*z)))*sin(pi*z/.501) if Set.shot==18 else 0
            pts.append((g*w,-y-.013+.014*g*g+wrinkle,z))
    if anchor:path0shirt,pts=path0[:6],pts[:42]
    else:path0shirt=path0
    o=mesh('Shirtfront',pts,grid(7,len(path0shirt)),lining,parent,smooth=True);thick(o,.003);subdiv(o,1)
    for s in (-1,1):
        pts=[]
        for z,w,y in path0:
            if z>.28:w+=.022*ease(z,.29,.43)-.018*ease(z,.43,.521)
            ww=.067 if z>=.25 else .025
            pts.extend([(s*(w-.025),-y-.016,z),(s*(w+ww*.51),-y-.011,z),(s*(w+ww),-y+.044,z)])
        o=mesh('Lapel',pts,grid(3,len(path0)),outside,parent,smooth=True);thick(o,.005);subdiv(o,1)
        line('Fold',pts[:-3:3] if anchor else pts[::3],.0026,outside,parent)
        if doctor:
            for h in (.05,.157,.25,.37):cyl('Button',(s*.081,-.159,h),.008,.006,'bbb9a4',parent,14,(90,0,0))
    if not (anchor or doctor or infected):
        for s in (-1,1):
            p=[(.032*s,-.115,.513),(.073*s,-.107,.486),(.064*s,-.152,.417),(.014*s,-.135,.474)]
            v=mesh('Shirt collar',p,[(0,1,2,3)],lining,parent)
            thick(v,.006);bevel(v,.003)
    if doctor:
        box('Lab coat pocket',(.134,-.12,.296),(.079,.014,.095),outside,parent,.005,(0,0,30))
        for j in range(2):
            x=.117+.017*j
            tube('Pens',(x,-.131,.303),(x,-.12,.382),.004,'433426' if not j else '40322a',parent)
        ball('Dust mask',(0,-.154,.383),(.066,.04,.057),'364240',parent)
        for s in [-1,1]:
            cyl('Filter',(s*.055,-.179,.387),.032,.025,'555f60',parent,24,(85,0,s*25),.004)
            for j in range(3):hoop('Filter • edge',(s*.055,-.194,.387),.011+j*.007,.0014,'253234',parent,(90,0,0))
            line('Ties',[(s*.049,-.164,.419),(s*.076,-.112,.486),(s*.059,-.026,.546),(0,.044,.521)],.004,'242c2c',parent)

def patrol_helmet(parent):
    # The close shot shows an exposed face with closed lids and the mask down.
    g=Head('runner',parent,mask=False,wind=0,mud=False)
    g.expression(1,blink=1,jaw=.048,closed=.718,look=(0,-3))
    from tunnel import grime
    grime(g,True)
    g.root.scale=(1.074,1.088,1.031)
    root=g.root
    m=mat('Army enamel','4f6250',.397,.273,grain=.398,scale=83,bump=.00053)
    trim=mat('Worn rim','283833',.312,.363)
    strap=texcloth('Chinstrap','1a211b',.64,83)
    buckle=mat('Buckle','696f63',.399,.472)
    lathe('Combat helmet',[(.069,.108,.133,.004),(.073,.111,.135,.003),(.082,.106,.129,.004),
          (.103,.101,.124,.001),(.139,.089,.111),(.167,.066,.083),(.182,.041,.056),
          (.191,.021,.027),(.193,.003,.003)],m,root,n=64,soft=2)
    line('Rubber rim',[(.109*cos(a),.134*sin(a)+.004,.071+.0036*cos(a*2)) for a in angles(64)],.004,trim,root,bz=False,loop=True)
    for s in (-1,1):
        line('Strap',[(s*.094,-.051,.067),(s*.076,-.046,.004),(s*.061,-.04,-.046),(0,-.058,-.071)],.0076,strap,root)
        line('Webbing',[(s*.087,.064,.071),(s*.073,.022,-.017),(s*.064,-.036,-.038)],.0054,strap,root)
        box('Clip',(s*.067,-.039,-.031),(.014,.027,.02),buckle,root,.003,(0,-19*s,0))
        for y in [-.064,.039]:
            ball('Helmet stud',(s*(.103-.011*(y<0)),y,.092),.0051,buckle,root)
    return root

def helmet(parent):
    if Set.shot in (5,6,8):
        from equipment import helmet_plate
        return helmet_plate(parent)
    if Set.shot==26:return patrol_helmet(parent)
    root=empty('Helmet and mask',parent=parent)
    m=mat('Ballistic green','384736',.61,.24,grain=.65,scale=125,bump=.00095)
    trim=asmat('141e1a')
    rubber=mat('Face seal','232a26',.47,grain=.34,scale=100,bump=.00043)
    lens=mat('Mask lenses','172934',.14,.53)
    ball('Balaclava',(0,.003,.039),(.089,.099,.127),texcloth('Balaclava','1b211e'),root)
    lathe('Helmet shell',[(.047,.102,.121),(.05,.109,.127),(.061,.111,.128),(.08,.106,.125),(.122,.091,.109),(.16,.062,.075),(.174,.035,.044),(.18,.008,.013)],m,root,n=48,soft=1)
    line('Kevlar hem',[(.106*cos(a),.125*sin(a),.054) for a in angles(48)],.0055,trim,root,bz=False,loop=True)
    box('Front mount',(0,-.120,.095),(.056,.017,.044),trim,root,.005,(-12,0,0))
    box('Clip',(0,-.128,.095),(.04,.006,.023),m,root,.003,(-12,0,0))
    ball('Mask rubber',(0,-.065,.003),(.083,.068,.088),rubber,root)
    ball('Snout',(0,-.112,-.019),(.042,.061,.053),trim,root)
    for s in [-1,1]:
        p=empty('Gasmask eyepiece',(s*.038,-.116,.030),root,(0,0,s*26))
        cyl('Lens shade',(0,0,0),.035,.025,trim,p,40,(90,0,0),.003)
        ball('Safety glass',(0,-.014,0),(.0295,.008,.0295),lens,p)
        hoop('Rim',(0,-.014,0),.030,.0025,'4b4940',p,(90,0,0))
        line('Helmet strap',[(s*.097,0,.066),(s*.092,-.012,.012),(s*.066,-.031,-.051),(0,-.082,-.074)],.012,trim,root)
        box('Radio',(s*.095,.001,.012),(.025,.056,.088),m,root,.011)
        p=empty('Cartridge',(s*.059,-.105,-.041),root,(21,0,s*51))
        cyl('Filter drum',(0,-.02,0),.043,.053,m,p,24,(90,0,0),.004)
        for j in range(5):
            hoop('Filter mesh',(0,-.047,0),.0077*(j+1),.0021,trim,p,(90,0,0))
    cyl('Valve',(0,-.172,-.022),.027,.019,rubber,root,24,(90,0,0),.002)
    hoop('Valve rim',(0,-.182,-.022),.024,.0026,'505954',root,(90,0,0))
    return root

def vest(parent):
    if Set.shot==26:
        from in_stillness import carrier
        return carrier(parent)
    if Set.shot in (5,6,8):
        from equipment import webbing
        return webbing(parent)
    m=texcloth('Carrier','343b2c',.74,100)
    edge=texcloth('Straps • green','242a20')
    box('Front plate',(0,-.104,.284),(.35,.128,.378),m,parent,.051)
    box('Rear plate',(0,.113,.285),(.347,.13,.368),m,parent,.051)
    for s in (-1,1):
        line('Shoulder webbing',[(s*.127,-.14,.293),(s*.124,-.092,.456),(s*.119,.0,.507),(s*.116,.128,.425),(s*.128,.146,.285)],.032,edge,parent)
        box('Side pouch',(s*.181,.029,.114),(.085,.148,.139),m,parent,.023)
        for i in range(4):
            y=(i-1.5)*.03
            box('Back strap',(0,.171,.34+y*1.6),(.305,.020,.028),edge,parent,.004)
        for j in range(2):
            x=s*(.045+.082*j)
            box('Pouch',(x,-.194,.215),(.08,.082,.167),m,parent,.013)
            box('Pocket cover',(x,-.213,.257),(.083,.056,.075),edge,parent,.009)
            cyl('Snap',(x,-.243,.242),.008,.005,'464637',parent,12,(90,0,0),.001)
    box('Unit badge',(.036,-.173,.409),(.093,.01,.040),edge,parent,.002)
    line('Radio wire',[(-.152,-.14,.333),(-.176,-.09,.495),(-.131,.081,.525),(-.109,.202,.347)],.004,'181c1a',parent)
    if Set.shot in (5,6,8):return
    tube('Aerial',(-.132,.146,.345),(-.159,.127,.724),.005,'181c1a',parent)

def rifle(parent=None,strap=False):
    """Prop coordinates: origin at trigger, local -Y along the barrel."""
    o=empty('Prop • rifle',(0,0,0),parent)
    stock=mat('Composite','171d20',.47,.16,grain=.34,scale=119,bump=.00042)
    metal=mat('Blued steel','262e33',.38,.68,grain=.38,scale=86,bump=.00026)
    rim=mat('Worn edges','414b50',.41,.75)
    box('Receiver',(0,-.034,.047),(.064,.234,.082),metal,o,.008)
    box('Rail',(0,-.047,.092),(.041,.253,.014),stock,o,.003)
    box('Buttstock',(0,.196,.042),(.054,.251,.064),stock,o,.011)
    box('End plate',(0,.313,.02),(.061,.043,.128),stock,o,.011,(4,0,0))
    box('Grip',(0,.015,-.045),(.041,.055,.105),stock,o,.007,(18,0,0))
    box('Magazine',(0,-.108,-.07),(.046,.087,.170),stock,o,.008,(-11,0,0))
    box('Magazine floor',(0,-.126,-.154),(.049,.091,.022),metal,o,.004,(-11,0,0))
    box('Handguard',(0,-.266,.049),(.060,.248,.069),stock,o,.011)
    for k in range(14):
        y=-.161-k*.0164
        box('Rib',(0,y,.05),(.065,.006,.072),metal,o,.002)
    for k in range(13):
        box('Sight rail',(0,-.149+.017*k,.102),(.048,.010,.006),metal,o,.001)
    if Set.shot in (5,6,8,26,31,32,33):
        # Preserve the low silhouette of the hero's prop against the eyes in the close shot.
        grip=[(0,.092,.095),(0,.056,.127),(0,.039,.128),(0,-.065,.128),(0,-.119,.094)]
        for a,b in zip(grip,grip[1:]):tube('Handle',a,b,.0097,metal,o,10)
        box('Top plane',(0,-.016,.128),(.042,.134,.015),metal,o,.003)
        box('Rear notch',(0,.045,.134),(.04,.024,.021),metal,o,.002)
        for s in [-1,1]:
            box('Post guard',(s*.009,-.417,.127),(.004,.014,.021),rim,o,.00052,(0,s*12,0))
        tube('Barrel band',(0,-.629,.053),(0,-.651,.053),.0202,rim,o,24)
        cyl('Opening',(0,-.652,.053),.012,.004,'010308',o,28,(90,0,0))
    else:
        cyl('Scope',(0,-.011,.135),.032,.136,metal,o,24,(90,0,0),.003)
        cyl('Optics',(0,-.080,.135),.024,.006,'10161b',o,24,(90,0,0))
        box('Optics foot',(0,.004,.105),(.036,.084,.028),stock,o,.002)
    for y,l,r in [(-.497,.273,.012),(-.421,.038,.019),(-.622,.051,.019)]:
        cyl('Barrel',(0,y,.053),r,l,metal,o,16,(90,0,0),.002)
    cyl('Bore',(0,-.649,.053),.010,.003,'04060b',o,16,(90,0,0))
    if Set.shot==8:
        # The camera sees the triangular guard in silhouette over the white roof.
        for x in (-.011,.011):
            tube('Sight • web',(x,-.394,.052),(x,-.429,.137),.0062,metal,o,10)
            tube('Sight • web',(x,-.465,.052),(x,-.429,.137),.0062,metal,o,10)
    else:box('Front post',(0,-.417,.097),(.014,.018,.075),metal,o,.002)
    for s in [-1,1]:
        for i in range(3):
            cyl('Pin',(s*.033,-.110+.067*i,.042),.004,.003,rim,o,12,(0,90,0))
        for i in range(3):
            box('Magazine pressing',(s*.022,-.084-.023*i,-.072),(.005,.009,.127),metal,o,.001,(-11,0,0))
    line('Guard',[(0,.016,.006),(0,.004,-.033),(0,-.053,-.028),(0,-.058,.003)],.004,metal,o)
    if strap:line('Sling',[(.024,.24,.026),(.043,.081,-.228),(.039,-.21,-.201),(.033,-.34,.02)],.01,stock,o)
    return o


def lab_detail(parent,jacket):
    collar=texcloth('Ribbed sweater','373934',.74,218)
    lathe('Turtleneck',[(.419,.089,.143,-.018),(.456,.102,.134,-.017),(.485,.101,.114,-.015),(.51,.084,.088,-.012),
            (.533,.074,.077,-.013),(.545,.071,.074,-.011),(.549,.069,.074,-.011)],collar,parent,n=48,soft=1)
    b=Batch('Ribbing',parent)
    for t in np.linspace(-1.241,1.241,42):
        b.pipe((.082*sin(t),-.021-.091*cos(t),.506),(.071*sin(t),-.012-.075*cos(t),.548),.0014,collar,6)
    b.done()
    rib=mat('Sweater edging','494d42',.82,grain=.517,scale=243,bump=.00032)
    for i in range(-19,20):
        x=i*.00289
        line('Knit wale',[(x,-.168+.0141*(x/.081)**2,.099),
              (x,-.172+.014*(x/.081)**2,.214),(x,-.173+.0129*(x/.081)**2,.31),
              (x,-.165+.0241*(x/.059)**2,.414),(x,-.152+.026*(x/.079)**2,.476)],.000816,rib,parent,0)
    cotton=texcloth('Lapel thread','c6b99d',.513,179)
    for s in [-1,1]:
        points=[(s*.039,-.131,.472),(s*.081,-.054,.534),(s*.152,-.101,.447),(s*.119,-.132,.443),
                (s*.144,-.138,.415),(s*.08,-.183,.29),(s*.07,-.146,.453)]
        p=mesh('Notched collar',points,[(0,1,2,3,6),(6,3,4,5)],jacket,parent)
        thick(p,.0061);bevel(p,.005)
        line('Notch',[V(v)+V((0,-.0022,.0)) for v in points[1:-1]],.00146,cotton,parent,bz=False)
        m=mat('Respirator vents','597378',.28,.37)
        cyl('Filter grille',(s*.057,-.193,.384),.029,.017,m,parent,36,(85,0,s*23),.003)
        for i in range(-4,5):
            x=s*.057+.00475*i
            y=-.201+(x-s*.057)*s*.371
            z=.384
            tube('Filter slots',(x,y,z-.018*sqrt(1-(i/5)**2)),(x,y,z+.018*sqrt(1-(i/5)**2)),.00109,'19272a',parent,7)
    cyl('Breather',(0,-.166,.342),.032,.025,'536365',parent,26,rot=(12,0,0),bev=.003)
