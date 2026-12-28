"""Original cast surfaces. Metric facial topology fitted to the supplied character sheets."""
from stage import *
D=jget(SOURCE/'faces.json')
if (SOURCE/'extra_faces.json').is_file():D.update(jget(SOURCE/'extra_faces.json'))
if Set.shot==18:D.update(jget(SOURCE/'near_face.json'))
def facefile(src):return (SOURCE if src.get('cache') else MEDIA)/src['file']
OVAL=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
EYES=[([33,246,161,160,159,158,157,173,133],[33,7,163,144,145,153,154,155,133]),
      ([263,466,388,387,386,385,384,398,362],[263,249,390,373,374,380,381,382,362])]
UP=[78,191,80,81,82,13,312,311,310,415,308]
DOWN=[78,95,88,178,87,14,317,402,318,324,308]
def skey(o,name,coords):
    if not o.data.shape_keys:o.shape_key_add(name='Basis')
    k=o.shape_key_add(name=name,from_mix=False)
    k.data.foreach_set('co',np.array(coords,dtype='f').ravel())
    return k
def iris(person,head,side,eye,rad):
    c=empty('Gaze '+side,eye,head)
    if person.startswith('sick'):
        ball('Pale iris '+side,(0,0,0),rad,mat('Glassy eyes','b7c9c4' if Set.shot==18 else 'cce9db',.26,glow=.591 if Set.shot==18 else 2.63),c)
        ball('Pinpoint pupil '+side,(0,-rad,0),.002,'151717',c)
        return c
    pearl=mat('Sclera','968379' if Set.shot==19 else '685652' if Set.shot==18 else '948783' if Set.shot==22 else 'ae9989' if Set.shot in (4,7,8,9,11,13,16) else 'e6e9a5' if Set.shot==29 else '9d8678' if Set.shot in (26,35) else 'ceb5a4',.345,glow=.012 if Set.shot==22 else .186 if Set.shot==29 else .028)
    ball('Sclera '+side,(0,0,0),rad,pearl,c,n=48,k=24)
    lathe('Cornea '+side,[(rad-.00172,.0067),(rad-.0007,.00545),(rad+.00014,.0032),(rad+.00034,.001)],
          mat('Iris | limbus','161115' if Set.shot==29 else '151416' if Set.shot in (4,7,8,9,11,13,16) else '231612',.281 if Set.shot in (4,7,8,9,11,13,16) else .20),c,n=40,rot=(90,0,0))
    eye1=mat('Iris | umber','171316' if Set.shot in (4,7,8,9,11,13,16,26) else '241f1c' if Set.shot==29 else '412319',.29,grain=.68,scale=670)
    lathe('Iris '+side,[(rad-.00073,.00522),(rad+.00004,.00395),(rad+.00032,.002)],
          eye1,c,n=48,rot=(90,0,0))
    ball('Pupil '+side,(0,-rad-.00035,0),(.00446 if Set.shot in (4,7,8,9,11,13,16) else .00386 if Set.shot in (22,29) else .00345,.00059,.00446 if Set.shot in (4,7,8,9,11,13,16) else .00386 if Set.shot in (22,29) else .00345),mat('Pupil | ebony','110e12',.413 if Set.shot in (4,7,8,9,11,13,16) else .23),c)
    ball('Catchlight '+side,(-.0025,-rad-.00055,.0023),(.00082,.00027,.00057),
        mat('Window catch','def5ff',.21,glow=1.75),c,n=14,k=8)
    ball('Second glint '+side,(.0018,-rad-.00077,.0029),(.00029,.00012,.00026),
        mat('Window catch','def5ff',.21,glow=1.75),c,n=10,k=6)
    if Set.shot==18:
        for o in c.children:
            if o.name.startswith(('Cornea','Iris')):
                o.scale.x*=1.203;o.scale.y*=1.161;o.location.y-=.00027
            if 'glint' in o.name or 'Catchlight' in o.name:o.scale*=.592
    if Set.shot==22:
        # The screen is the dominant catchlight. Darken the edge of the limbus.
        for o in c.children:
            if o.name.startswith(('Cornea','Iris')):
                o.scale.x=1.067;o.scale.y=1.082;o.location.y-=.000096
            elif 'glint' in o.name or 'Catchlight' in o.name:
                o.scale*=.6
    if Set.shot==29:
        for o in c.children:
            if 'Catchlight' in o.name:o.scale*=.29
            if 'glint' in o.name:o.scale*=.43
        p=mat('Wet horn','efffcc',.175,.22,glow=4.86)
        for i in range(7):
            box('Fluorescent arc',(-.00221+.000718*i,-rad-.00108,.00229+.000187*cos(.59*i)),(.000495,.000091,.001165),p,c,.000089)
        ball('Window green',(-.00351,-rad-.000576,-.000196),(.000381,.00021,.00119),mat('Tube reflection','a4bb4f',.151,.07,glow=1.57),c,n=16,k=8)
    if Set.shot in (4,7,8,9,11,13,16,31,32,35):
        for o in c.children:
            if o.name.startswith(('Cornea','Iris')):
                o.scale.x*=1.137;o.scale.y*=1.123;o.location.y-=.00009
            if 'glint' in o.name:o.scale*=.78
            if Set.shot in (4,7,9,35) and o.name.startswith(('Cornea','Iris')):
                o.scale.x*=1.043;o.scale.y*=1.041
            if Set.shot in (4,7,9,35) and o.name.startswith('Catchlight'):o.scale*=.735
    return c
def weights(x,center,sigma):return exp(-.5*((x-center)/sigma)**2)
def dust(tex):
    # Object-space ash embedded in the albedo. Glancing angles never lift it off the skin.
    t=tex.node_tree
    p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    original=p.inputs['Base Color'].links[0].from_socket
    xyz=newnode(t,'ShaderNodeTexCoord',(-1540,760)).outputs['Object']
    def mathnode(op,a,b,xy):
        n=newnode(t,'ShaderNodeMath',xy);n.operation=op
        for i,k in enumerate([a,b]):
            if isinstance(k,(float,int)):n.inputs[i].default_value=k
            else:t.links.new(k,n.inputs[i])
        return n.outputs[0]
    def v(op,a,b,xy):
        nn=newnode(t,'ShaderNodeVectorMath',xy);nn.operation=op;t.links.new(a,nn.inputs[0])
        if b is not None:nn.inputs[1].default_value=b
        return nn.outputs['Value' if op=='LENGTH' else 'Vector']
    def mark(origin,scale,y):
        q=v('SUBTRACT',xyz,origin,(-1300,y))
        q=v('MULTIPLY',q,scale,(-1100,y))
        return v('LENGTH',q,None,(-900,y))
    patches=mark((-.044,-.064,.011),(104,32,56),830)
    patches=mathnode('MINIMUM',patches,mark((-.053,-.052,.026),(83,33,102),1110),(-660,1040))
    if Set.shot in (29,35):
        # Ash drawn across the cheek; elongated along the dragged cloth.
        patches=mark((-.047,-.064,.016),(149,46,221),880)
        for k in range(2):
            for i in range(6):
                b=mark((-.055+.0037*i,-.0615-.0025*i,.023-.0017*i-.00267*k),(344,84,777-163*k),1050+i*224+k*1386)
                patches=mathnode('MINIMUM',patches,b,(-695,886+151*i+773*k))
    if Set.shot>=25:
        patches=mathnode('MINIMUM',patches,mark((.061,-.054,.004),(84,37,89),1400),(-480,1200))
    if Set.shot in (31,32,35):
        patches=mathnode('MINIMUM',patches,mark((.048,-.058,.023),(82,26,92),1640),(-562,1356))
        for i in range(8):
            b=mark((.039+.003*i,-.068+.003*i,.013+.0025*i),(168,33,254),1851+i*172)
            patches=mathnode('MINIMUM',patches,b,(-612,1587+i*117))
    n=newnode(t,'ShaderNodeTexNoise',(-1080,540));socket(n,'Scale',340);socket(n,'Detail',5.5);socket(n,'Roughness',.72)
    t.links.new(xyz,n.inputs[0])
    a=mathnode('MULTIPLY',n.outputs[0],6.5,(-820,520))
    a=mathnode('SUBTRACT',a,patches,(-465,710))
    ramp=newnode(t,'ShaderNodeValToRGB',(-290,740));ramp.color_ramp.elements[0].position=.43;ramp.color_ramp.elements[1].position=.73
    a=mathnode('MULTIPLY',a,.224 if Set.shot==35 else .218 if Set.shot in (31,32) else .19,(-490,514));t.links.new(a,ramp.inputs[0])
    mx=newnode(t,'ShaderNodeMixRGB',(5,525));mx.inputs[2].default_value=color('572408' if Set.shot==35 else '391f13')
    t.links.new(ramp.outputs[0],mx.inputs[0]);t.links.new(original,mx.inputs[1])
    for dest in ['Base Color','Emission Color']:t.links.new(mx.outputs[0],p.inputs[dest])
def surface(person,head,skinm,mud=True):
    src=D[person]
    doctor=person=='doctor'
    pts=np.array(src['pts'],float)
    e=pts[468:474:5].mean(axis=0)
    scale=(.066 if doctor else .063)/np.linalg.norm(pts[473]-pts[468])
    v=(pts-e)*scale
    # Neutralise the small pitch of the portraits in camera space.
    tilt=.15 if person=='nagi' else .015
    v=np.stack([v[:,0],v[:,2]*.96-tilt*v[:,1]-.074,-v[:,1]-tilt*v[:,2]+.045],axis=-1)
    if person=='nagi' and Set.shot in (4,7,8,9,11,13,16,24):
        # Release the smile on the reference portrait. A fuller lower lip retains its own curve.
        mid=(v[13,2]+v[14,2])*.5
        for i,(x,y,z) in enumerate(v[:468].copy()):
            if y>-.059:continue
            l=weights(x,.0,.025)*weights(z,mid,.012)
            u=weights(abs(x),.0218,.0091)*weights(z,mid,.0119)
            v[i,2]-=.003427*u
            v[i,1]+=.00032*u-.00294*l
            v[i,0]-=.042*x*u
            if i not in (UP+DOWN):
                v[i,2]+=.00137*weights(z,mid+.007,.0044)*weights(x,0,.014)-.00136*weights(z,mid-.009,.0051)*weights(x,0,.019)
            # A small, curved nose bridge, whilst preserving the projected eye spacing.
            v[i,1]+=.00211*weights(z,.012,.014)*weights(x,.001,.012)
            v[i,0]-=.093*x*weights(z,.011,.0111)*weights(abs(x),.012,.0091)
            if Set.shot==24:v[i,1]+=.0026*weights(z,.012,.0096)*weights(x,0,.010)
    if person in ('sick','sick2'):
        angle=atan2(v[473,2]-v[468,2],v[473,0]-v[468,0]);x=v[:,0].copy();z=v[:,2]-.045
        v[:,0]=cos(angle)*x+sin(angle)*z;v[:,2]=-sin(angle)*x+cos(angle)*z+.045
    v[:,2]+=v[:,0]*(-.024 if doctor else -.008)
    v[:468,0]*=1.015
    f=[tuple(x) for x in D['faces']]
    if np.mean([np.cross(v[b]-v[a],v[c]-v[a])[1] for a,b,c in f])>0:f=[x[::-1] for x in f]
    if person=='anchor':
        # Ease the turned-up corners in the source sheet for an emergency bulletin.
        for j,(x,y,z) in enumerate(v[:468]):
            v[j,2]-=.0034*weights(abs(x),.024,.011)*weights(z,v[13,2],.016)
    eyes=[]
    for z,(up,dn) in enumerate(EYES):
        ix=up+dn
        x=(v[up[0],0]+v[up[-1],0])*.5
        if Set.shot==29:
            for j in ix:v[j,0]=x+(v[j,0]-x)*1.086
        top=v[up[4],2];bottom=v[dn[4],2];h=(top+bottom)/2
        rad=max(.0168,abs(v[up[0],0]-x)*1.22)
        y=min(v[ix,1])+.0018+rad
        eye=V((x,y,h))
        if Set.shot==29:
            for j in ix:
                v[j,2]=h+(v[j,2]-h)*1.073
                v[j,2]+=.00141*weights(abs(v[j,0]-x),.014,.0046)*(-1 if j in up and j not in dn else 1 if j in dn and j not in up else -.037)
                if j in [up[-2],dn[-2]]:v[j,2]+=.000418
        if Set.shot in (4,7,8,9,11,13,16,22):
            # Lower the high arch of the lid and relax the canthi.
            for j in set(ix):
                u=abs(v[j,0]-x)/rad
                v[j,2]+=(-.00166 if j in up and j not in dn else -.00088 if j in dn and j not in up else .00072)*(1.-u**3)
                v[j,2]+=.0016*exp(-((abs(v[j,0])-.021)/.008)**2)
        if Set.shot==18 and person.startswith('sick'):
            for j in set(ix):
                e=weights(v[j,0],x,.0115)
                v[j,2]+=e*(.00242 if j in up and j not in dn else -.00216 if j in dn and j not in up else 0)
        for j in ix:
            xx,yy,zz=v[j]
            d2=(xx-x)**2+(zz-h)**2
            v[j,1]=y-sqrt(max(1e-8,rad**2-d2))-.00065
        for j,(xx,yy,zz) in enumerate(v[:468]):
            if j in ix or yy>-.054:continue
            d2=(xx-x)**2+(zz-h)**2
            if d2<rad**2:
                v[j,1]=min(v[j,1],y-sqrt(rad**2-d2)-.00062)
        eyes.append((iris(person,head,'RL'[z],eye,rad),eye,rad))
    # The temples and jaw continue into the skull, behind the ears. A separate material
    # carries skin around the back rather than stretching the projective UV.
    base=v[:468].tolist()
    uv=(pts[:468,:2]/[src['width'],src['height']])
    uv[:,1]=1-uv[:,1]
    uv=uv.tolist()
    m=[0]*len(f)
    prev=OVAL
    for k in range(1,7):
        t=k/7;cur=[]
        for j in OVAL:
            x,y,z=v[j]
            cur.append(len(base))
            q=(cos(t*pi/2)**.72)
            base.append((x*q, y*(1-t)**2+.101*sin(t*pi/2),.033+(z-.033)*q))
            uv.append(uv[j])
        for j in range(len(OVAL)):
            n=(j+1)%len(OVAL)
            f.append((prev[j],prev[n],cur[n],cur[j]));m.append(1)
        prev=cur
    f.append(tuple(reversed(prev)));m.append(1)
    sk=skinm
    if doctor and Set.shot>=27:
        lathe('Temples • under hair',[(.045,.069,.064,.01),(.072,.075,.073,.002),(.085,.076,.080,.002),
              (.094,.073,.081,0),(.117,.062,.073,.003),(.15,.021,.03,.01),(.155,.001,.001)],sk,head,n=64,soft=2)
    tex=image_shader(person+' | portrait albedo',facefile(src),'e4ac8b' if not doctor else 'bc896c',.88,.61,.025)
    p=next(n for n in tex.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    socket(p,'Specular IOR Level',.32)
    tex.use_backface_culling=False
    if person=='nagi' and mud:dust(tex)
    if person=='anchor' and Set.shot==19:
        t=tex.node_tree
        b=p.inputs['Base Color']
        g=newnode(t,'ShaderNodeMixRGB',(-27,467))
        g.blend_type='MULTIPLY'
        g.inputs[0].default_value=.641
        g.inputs[2].default_value=color('f4e1dc')
        t.links.new(b.links[0].from_socket,g.inputs[1]);t.links.new(g.outputs[0],b)
        t.links.new(g.outputs[0],p.inputs['Emission Color'])
        socket(p,'Emission Strength',.257)
        socket(p,'Specular IOR Level',.21)
        # Round out the brow behind the mesh, between the hairline and the temples.
        lathe('Hairline',[(.059,.056,.066,.003),(.076,.062,.078,.005),(.089,.062,.084,.003),
          (.097,.061,.084,.006),(.107,.057,.079,.008),(.12,.052,.069,.008),(.136,.039,.054,.002),
          (.147,.006,.012,.003)],mat('Hairline • anchor','c39880',.633),head,n=56,soft=1)
    if person in ('runner','sick','sick2'):
        mac=tex.node_tree
        rgb=p.inputs['Base Color'].links[0].from_socket
        gm=newnode(mac,'ShaderNodeGamma',(-148,391))
        gm.inputs[1].default_value=(.696 if Set.shot==18 else .684) if person=='runner' else (.929 if Set.shot==18 else .666)
        mac.links.new(rgb,gm.inputs[0])
        if person=='runner' and Set.shot==18:
            mixskin=newnode(mac,'ShaderNodeMixRGB',(23,466))
            mixskin.inputs[0].default_value=(.923 if Set.shot==18 else .747);mixskin.inputs[1].default_value=color('a77761')
            mac.links.new(gm.outputs[0],mixskin.inputs[2]);mac.links.new(mixskin.outputs[0],p.inputs['Base Color'])
        else:mac.links.new(gm.outputs[0],p.inputs['Base Color'])
    # Build the palate from the actual lip edge. Recessed walls keep it inside the cheeks.
    rim=UP+DOWN[-2:0:-1]
    prev=rim
    for k in [1,2]:
        cur=[]
        for j in rim:
            x,y,z=v[j]
            cur.append(len(base))
            base.append((x*(.988 if k==1 else .85),y+(.0013 if k==1 else .014),z if k==1 else -.030))
            uv.append(uv[j])
        for i,j in enumerate(prev):
            l=(i+1)%len(prev)
            f.append((j,prev[l],cur[l],cur[i]));m.append(2)
        prev=cur
    f.append(tuple(reversed(prev)));m.append(2)
    a=np.array(base)
    o=mesh('Expression | '+person,a,f,[tex,sk,asmat('30131d')],head,smooth=True,uv=uv,mid=m)
    # Feather the projected skin into the uncovered jaw on profile views.
    attr=o.data.attributes.new(name='Portrait falloff',type='FLOAT',domain='POINT')
    vals=[.93 if i<468 else 0 for i in range(len(a))]
    for i in OVAL:vals[i]=.021 if Set.shot in (4,7,8,9,11,13,16,35) else .22 if a[i][2]<.08 else .54
    attr.data.foreach_set('value',np.array(vals,dtype='f'))
    t=tex.node_tree;fader=newnode(t,'ShaderNodeAttribute',(-720,-190))
    fader.attribute_name='Portrait falloff'
    mnode=next(n for n in t.nodes if n.type=='MIX_RGB' and n.location.x<0)
    mnode.inputs[1].default_value=color('73645f' if person=='runner' and Set.shot==18 else '394749' if person.startswith('sick') and Set.shot==18 else '687378' if person.startswith('sick') else 'c89b82' if doctor else '976854' if Set.shot==35 else '97624f' if Set.shot in (4,7,8,9,11,13,16) else 'd3a887')
    t.links.new(fader.outputs['Fac'],mnode.inputs[0])
    if person=='nagi' and Set.shot in (4,7,8,9,11,13,16):
        from atmos import blend
        attr=o.data.attributes.new(name='Lip line',type='FLOAT',domain='POINT')
        m0=(a[13,2]+a[14,2])*.5
        vals=[]
        for i,(x,y,z) in enumerate(a):
            vals.append(.734*weights(x,0,.023)*weights(z,m0-.002,.009) if y<-.073 and i<468 else 0.)
        attr.data.foreach_set('value',np.array(vals,dtype='f'))
        u=newnode(t,'ShaderNodeAttribute',(-791,-1444));u.attribute_name=attr.name
        b=p.inputs['Base Color']
        t.links.new(blend(t,b.links[0].from_socket,'9a423f',u.outputs['Fac'],(-315,-1415)),b)
    if person in ('runner','sick','sick2') and Set.shot==18:
        from atmos import blend
        runner=person=='runner'
        dark=o.data.attributes.new(name='Orbits',type='FLOAT',domain='POINT')
        beard=o.data.attributes.new(name='Cheek hollows',type='FLOAT',domain='POINT')
        deep=[];lower=[]
        lipz=.5*(v[13,2]+v[14,2])
        for i,(x,y,z) in enumerate(a):
            g=weights(abs(x),.031,.022)*weights(z,.045,.017)
            k=weights(abs(x),.043,.023)*weights(z,.013,.027)
            m=.706*weights(x,0,.035)*weights(z,lipz+.007,.006)+weights(x,0,.059)*ease(z,lipz+.011,lipz-.026)
            deep.append(min(1,g*(.633 if runner else 1.212)) if i<468 and y<-.036 else 0.)
            lower.append(min(.83,m*.738+k*.3 if runner else k*.71+m*.78) if i<468 and y<-.025 else 0.)
        for j,attribute,vals,hue in [(0,dark,deep,'2a2023' if runner else '0f1419'),(1,beard,lower,'40312d' if runner else '1e2123')]:
            attribute.data.foreach_set('value',np.asarray(vals,dtype='f'))
            node=newnode(t,'ShaderNodeAttribute',(-202,-1300-297*j));node.attribute_name=attribute.name
            base=p.inputs['Base Color']
            t.links.new(blend(t,base.links[0].from_socket,hue,node.outputs['Fac'],(27,-1300-281*j)),base)
        socket(p,'Specular IOR Level',.172 if runner else .122)
    blink=a.copy()
    for k,(up,dn) in enumerate(EYES):
        _,eye,rad=eyes[k]
        for ui,li in zip(up[1:-1],dn[1:-1]):
            p,q=a[ui],a[li]
            x,y,z=q*.78+p*.22
            zz=z-.0004
            yy=eye.y-sqrt(max(1e-7,rad**2-(x-eye.x)**2-(zz-eye.z)**2))-.002
            blink[ui]=(x,yy,zz-.0006);blink[li]=(x,yy,zz+.00055)
    lid=skey(o,'Blink',blink)
    lashes=[]
    for k,(up,dn) in enumerate(EYES):
        pts=[];shut=[]
        for u,i in enumerate(up):
            w=sin(pi*u/9)**.55+.04
            for delta in [(0,-.00083,.00027*w),(0,-.00084,-.00074*w),(0,-.0038*w,.0005*w)]:
                pts.append(a[i]+delta)
                shut.append(blink[i]+delta)
        e=mesh('Lashes '+'RL'[k],pts,grid(3,len(up),True),'211819',head,smooth=True)
        lashes.append(skey(e,'Upper lashes',shut));subdiv(e,2)
    tension=a.copy()
    for i,(x,y,z) in enumerate(a[:468]):
        if i in D['eyes']: continue
        strength=weights(z,.061,.008)*weights(abs(x),.017,.012)
        tension[i,2]-=(.0064 if Set.shot==29 else .005)*strength
        tension[i,1]-=(.0041 if Set.shot==29 else .001)*strength
        if Set.shot==29:
            tension[i,1]+=(.0035*weights(abs(x),.007,.0039)-.0043*weights(abs(x),.013,.0039))*weights(z,.064,.0083)
    brow=skey(o,'Resolve',tension)
    op=a.copy()
    crease=(v[13,2]+v[14,2])/2
    for j,(x,y,z) in enumerate(a[:468]):
        xx=abs(x-v[13,0])
        if xx>.065 or z>crease+.02:continue
        w=weights(xx,0,.030)
        if j in DOWN[1:-1] or z<crease-.002 and j not in UP and j not in (61,291):
            gain=smooth((.025+doctor*.009-xx)/.015) if abs(z-crease)<.008 else .91
            op[j,2]-=(.022 if person.startswith('sick') and Set.shot==18 else .01 if doctor else .008)*w*gain
            op[j,1]+=.002*w*gain
        if j in UP[1:-1]:op[j,2]+=.0022*w
    if Set.shot==22:
        for i,(x,y,z) in enumerate(a[:468]):
            if y>-.054:continue
            pull=weights(abs(x),.021,.0095)*weights(z,crease,.013)
            op[i,2]-=.00482*pull
            op[i,0]+=.135*x*pull
            op[i,1]+=.00176*pull
            if i in DOWN[1:-1] and abs(x)>.011:
                op[i,2]-=.0023*weights(abs(x),.015,.005)
    for i,j in enumerate(rim):op[-2*len(rim)+i]+=op[j]-a[j]
    jaw=skey(o,'Speech',op)
    close=a.copy()
    for ui,li in zip(UP[1:-1],DOWN[1:-1]):
        mid=(a[ui]+a[li])*.5
        close[li]=mid+(0,0,.0001);close[ui]=mid-(0,0,.0001)
    for i in range(468):
        x,y,z=a[i]
        if person=='nagi' and Set.shot==22:
            pull=weights(abs(x),.023,.009)*weights(z,crease,.012)
            close[i,2]+=.000293*pull-.00101*weights(x,0,.0067)*weights(z,crease,.012)
            close[i,1]+=.00487*pull
            close[i,0]*=1+.069*pull
            if i not in rim:
                close[i,2]-=.00478*weights(x,0,.023)*weights(z,crease+.006,.004)
                close[i,2]+=.00391*weights(x,0,.021)*weights(z,crease-.008,.005)
                close[i,1]-=.00281*weights(x,0,.023)*weights(z,crease-.013,.006)
        if doctor and i not in rim:
            close[i,2]-=.0047*weights(x,0,.02)*weights(z,crease+.007,.004)
            close[i,2]+=.0041*weights(x,0,.02)*weights(z,crease-.008,.005)
    for i,j in enumerate(rim):close[-2*len(rim)+i]+=close[j]-a[j]
    closed=skey(o,'Lips together',close)
    subdiv(o,2)
    # A shallow curved oral cavity stays behind the animated lip line.
    mc=v[13];width=abs(v[61,0]-v[291,0])*.49
    teeth=empty('Bite',(0,0,0),head)
    for i in range(-4,5):
        x=i*width/4.65
        if doctor and Set.shot>=27:
            box('Teeth',(mc[0]+x,mc[1]+.00331+.0167*(i/4.5)**2,mc[2]-.0032+.00284*(i/4.3)**2),
                (width/(5.176 if Set.shot in (33,34) else 4.784),.0041,.0086-.00053*abs(i)),'b9a48c' if Set.shot in (33,34) else 'd9c8ab',teeth,.00136,(0,0,i*8.31))
        elif Set.shot==19:
            box('Teeth',(mc[0]+x,mc[1]+.0035+.013*(i/4.5)**2,mc[2]-.00108-.00019*abs(i)),
                 (width/4.77,.0029,.0065-.00041*abs(i)),'c4b4a2',teeth,.00121,(0,0,i*6.76))
        elif Set.shot==18:
            box('Teeth',(mc[0]+x,mc[1]+.004+.009*(i/4.5)**2,mc[2]-.002+.00162*(i/4)**2),
                (width/4.86,.00341,.00571-.00021*abs(i)),mat('Dull enamel','8a7d6b',.546,glow=.047),teeth,.00102,(0,0,i*5.92))
        elif Set.shot in (4,7,8,9,11,13,16,22):
            box('Teeth',(mc[0]+x,mc[1]+(.00479 if Set.shot==22 else .005937)+.0122*(i/4.5)**2,mc[2]-(.00137 if Set.shot==22 else -.000471)-.00112*(abs(i)/4)**2),
                 (width/4.872,.0033,.0077-.00045*abs(i)),mat('Enamel','948982' if Set.shot==22 else '796c5a',.553,glow=.045 if Set.shot==22 else .027),teeth,.00103,(0,0,i*6.57))
        else:
            box('Teeth',(mc[0]+x,mc[1]+.0047+(.015 if doctor else .012)*(i/4.5)**2,mc[2]+(.0015 if not doctor else .0001)),
                 (width/4.66,.0029,.006),'d6c8ab',teeth,.001,(0,0,6*i))
    for s in (-1,1):
        x=.072*s
        ball('Pinna',(x,.002,.026),(.013,.016,.026),sk,head,rot=(-11,5*s,0))
        ball('Concha',(x+s*.009,-.004,.027),(.0043,.009,.014),mat('Ear warm','a06954',.7),head)
        if Set.shot in (4,7,8,9,11,13,16,22,31,32,35) and person=='nagi':
            rim=mat('Auricular rim','ac8368',.592,grain=.431,scale=347,bump=.00027)
            line('Helix',[(x+s*dx,y,z) for dx,y,z in [(.008,.003,.009),(.011,.012,.029),(.01,.012,.041),
                (.007,.009,.049),(.006,.001,.051),(.007,-.007,.046),(.009,-.011,.04),(.009,-.009,.034),(.008,-.004,.032)]],
                .00252,sk,head,roundness=3,radii=[.04,.86,1,1,1.21,1.091,.91,.76,.04])
            line('Auricle',[(x+.007*s,-.007,.011),(x+.012*s,.003,.019),(x+.013*s,.006,.035),
                 (x+.01*s,.003,.043),(x+.008*s,-.008,.035)],.00213,rim,head,roundness=3,radii=[.01,.91,.96,.82,.01])
            line('Antihelix',[(x+.011*s,-.006,.026),(x+.013*s,.004,.033),(x+.011*s,.004,.039)],.0021,sk,head,roundness=2,radii=[.021,1,.012])
            ball('Ear ridge',(x+.009*s,-.008,.022),(.0038,.0036,.0054),rim,head,(11,12*s,0))
        else:
            line('Helix',[(x+.010*s,.004,.009),(x+.011*s,.012,.034),(x+.009*s,.001,.050),(x+.008*s,-.013,.034)],.0024,sk,head)
    return dict(o=o,lid=lid,eyes=eyes,brow=brow,jaw=jaw,closed=closed,v=v,lashes=lashes,teeth=teeth)
def hair(head,person,wind=0):
    """Layered tapered locks on a sculpted cap, with separate fine flyaways."""
    if person=='doctor' and Set.shot in (27,28,30,33,34):
        from silver import brushed
        return brushed(head,wind)
    if person=='anchor' and Set.shot==19:
        from news_hair import tucked
        return tucked(head)
    rng=random.Random(32)
    doctor=person=='doctor'; anchor=person=='anchor'
    male=person in ('runner','sick','sick2')
    colors=(['706e63','949489','a7a79d','bab8b2','dbd8c7'] if doctor else
            ['22191a','31221d','3f2e25','503931','624d3c'] if anchor else
            ['0c1018','10141b','111a23','17222a','202832'])
    if doctor and Set.shot>=27:colors=['5d6467','868f95','acb9be','b7c3cd','e0ebed']
    mats=[mat('Groom '+c,c,.281 if Set.shot==26 else .334 if Set.shot in (4,5,7,8,9,10,11,12,13,16,31,32,35) else .5,metal=.087 if Set.shot in (4,5,7,8,9,10,11,12,13,16,31,32,35) else .065,luster=.011 if Set.shot in (4,5,7,8,9,10,11,12,13,16,26,31,32,35) else .055) for c in colors]
    roots=empty('Short cut • underlayer',(0,0,0),head)
    gust=empty('Breeze',(0,0,.110),head)
    if Set.shot in (4,5,7,8,9,10,11,12,13,16,29,31,32,35):
        from resolve import fringe
        fringe(head)
    def coord(a,t,dr=0,disp=0):
        # top down from crown to bangs, sideburns and nape
        f=cos(a);side=sin(a)
        cut=smooth((f-.48)/.34)
        end=-.022+.073*cut+.029*f-.014*abs(side)
        if male:end=.013+.055*cut+.011*f+.008*sin(a*7)+.005*cos(13*a)
        if Set.shot in (22,24,25,26):
            end+=.016*(1-cut)+.0033*sin(a*7)
        if person=='nagi' and Set.shot in (4,5,7,8,9,10,11,12,13,16,31,32,35):
            end+=.0361*(1-cut)+.0065*cut+.0073*sin(a*7)-.018*max(0,-f)+.0241*exp(-((f-.456)/.296)**2)+.039*exp(-((f-.131)/.31)**2)
        if person=='nagi' and Set.shot in (4,5,7,8,9,10,11,12,13,16):
            end+=.0054*cut+.011*exp(-((f-.568)/.241)**2)-.0231*exp(-((f-.726)/.172)**2)
            end-=.041*(1-cut)+.009*max(0,-f)+.019*exp(-((f-.187)/.28)**2)
        if person=='nagi' and Set.shot in (13,16):
            end+=.011*cut-.017*exp(-((f-.367)/.196)**2)
            end+=.0072*cos(a*24.+.61)+.0039*sin(a*45.77)
        if person=='nagi' and Set.shot==35:
            end+=.0084*cut+.0126*exp(-((f-.54)/.27)**2)-.0341*exp(-((f-.789)/.115)**2)
        if person=='nagi' and Set.shot in (24,25):
            # Ear tucked behind the nearer temple, leaving a clean view of the cheek and eye.
            end+=.039*exp(-((f-.60)/.231)**2)+.008*max(0,f)
        if Set.shot==36:end+=.043*(1-cut)+.0064*sin(a*17)-.023*max(0,-f)
        if person=='nagi' and Set.shot==22:end+=.026*(1-cut)+.00571*cos(8*a)+.0013*cut+.0223*exp(-((f-.316)/.198)**2)
        if person=='runner' and Set.shot in (15,18):end+=.017*cut+.015*max(0,f)
        if Set.shot==26 and person=='nagi':end+=.003*cut+.001*max(0,f)+.009*sin(11*a)+.006*cos(19*a)-.021*exp(-((f-.346)/.156)**2)
        if Set.shot in (22,29) and person=='nagi':end+=.0064*cut+.00241*max(0,f)
        if doctor:end=.022+.048*cut+.009*f-.006*abs(side)+.007*sin(a*7)+(.0195*cut+.0106*abs(side) if Set.shot>=28 else 0)
        if anchor:end=.004+.064*cut+.017*f-.017*sin(a*2)*cut+.009*cos(a*3)*cut
        p_end=acos(max(-.94,min(.99,(end-.039)/.114)))
        ang=t*p_end
        spread=1+.021*sin(2*a+ang)
        a=a+((.31 if not doctor else -.13) if not anchor else 1.33)*(1-t)**2+.11*t*sin(3*a)+disp
        r=(.084 if not doctor else .09)*spread+dr
        x=r*sin(ang)*sin(a)-.009*(1-t)**2
        y=.007-(.106+dr)*sin(ang)*cos(a)+.019*(1-t)**2
        z=.039+(.114+dr)*cos(ang)
        if person=='nagi' and Set.shot==22:
            y+=.0272*t*t*exp(-((f-.442)/.393)**2)
            z+=.0142*(1.-t*t)
            x+=.00617*sin(ang)*sin(a)
        if person=='nagi' and Set.shot in (4,5,7,8,9,10,11,12,13,16,31,32,35):
            y+=.034*t*t*exp(-((f-.501)/.325)**2)
        if person=='nagi' and Set.shot in (24,25,26):
            y+=.023*t*t*exp(-((f-.527)/.304)**2)
        if person=='nagi' and Set.shot in (4,5,7,8,9,10,11,12,13,16):
            y+=.005*t*t*exp(-((f-.412)/.31)**2)+.021*t*t*max(0,-f)
            x+=.00485*sin(ang)*sin(a)
            z+=.0157*(1.-t*t)
        if male:y+=.01;z+=.006+.0035*sin(7*a)*t+.0043*cos(11*a)*t
        if doctor:y+=.007;z+=.0002
        if doctor and Set.shot>=27:y+=.004*max(f,0)*t+.009*t*t;z+=.002*t*t
        if anchor:
            x+=.016*(1-t)**2
            x+=.0067*side*sin(pi*t)+.0068*max(0,f)*t**2
            z+=.009*(1-t)+.0111*sin(a*2+.23)*t*(1-t)*3
        return V((x,y,z))
    vs=[];n=96
    for t in np.linspace(.798 if Set.shot==29 else .795 if Set.shot in (4,5,7,8,9,10,11,12,13,16,22,26,31,32,35,36) else .926,.002,24):
        for a in angles(n):vs.append(coord(a,t,.0005))
    cap=mesh('Groom foundation',vs,walls(24,n,False),mats[0],roots,smooth=True)
    thick(cap,.004)
    for fine,count in (((False,413),(True,1150)) if male else ((False,1169 if Set.shot in (4,5,7,8,9,10,11,12,13,16,26,29,31,32,35) else 640),(True,11992 if Set.shot==29 else 6926 if Set.shot in (4,5,7,8,9,10,11,12,13,16,26,31,32,35) else 3600 if not doctor else 4200))):
        Vt=[];Ft=[];mi=[]
        for i in range(count):
            c=rng.choices(range(5),weights=(2,4,3,1.6,.7))[0]
            a=i*pi2/count+rng.uniform(-.025,.025)
            phase=rng.uniform(0,pi2)
            t1=rng.uniform(.89,1.12 if not doctor else 1.18)
            if Set.shot in (4,5,7,8,9,10,11,12,13,16,31,32,35):
                t1=min(1.089,t1)-.086*max(0,cos(18*a+1.687))-.032*cos(34*a+1)
            if person=='nagi' and Set.shot==26:
                t1=min(1.107,t1)-.121*max(0,cos(17*a+1.487))-.038*cos(34*a+1.24)
            if Set.shot==29 and cos(a)>.5:
                t1=min(1.051,t1)-.067*max(0,cos(28*a+.88))-.006*cos(58*a)
            if Set.shot in (22,29) and cos(a)>.51:t1=min(1.083,t1)
            if Set.shot==22 and cos(a)>.53:t1-=.056*max(0,sin(33*a))-.021*cos(57*a)
            offset=rng.uniform(.001,.007)+(0 if not fine else .0042)
            width=rng.uniform(.00076,.0029) if not fine else rng.uniform(.000075,.000225)
            delta=rng.uniform(-.105,.095)
            if Set.shot in (4,5,7,8,9,10,11,12,13,16,26,29,31,32,35):
                width*=.477 if not fine else .851
                delta*=.693
            fly=rng.random()<(.057 if Set.shot==29 else .094 if not doctor else .18)
            if fine and fly:t1+=rng.uniform(.01,.082 if Set.shot==29 else .22)
            start=len(Vt)
            off=rng.uniform(-.012,.012) if not fly else rng.uniform(-.034,.034)
            for j in range(14):
                t=j/13
                zz=offset*sin(t*2.3)+(.009 if doctor else .002)*sin(t*3)
                if fine and fly:zz+=.017*t*t
                if doctor:zz+=.005*sin(12*t+4*a+phase)+.006*abs(sin(10*a))+.007*sin(t*pi)
                t0=t*t1
                q=coord(a,t0,zz,delta*t*t)
                side=V((cos(a),sin(a),.02))
                q+=off*t**3*side
                if doctor:
                    vol=1 if fine else .68
                    q.x+=vol*.011*sin(8*t+phase)*t+.009*(1-t)**2+.014*sin(2*a)*t*t
                    q.y+=vol*.008*cos(11*t+phase)*t+.03*t*t*max(0,cos(a))
                    q.z+=.013*sin(9*t+phase)*t+.011*sin(pi*t)+.008*t*t
                    if fine and fly:q.z+=.021*sin(pi*t);q.x+=.013*t*sin(phase)
                if male:
                    q.z+=.008*sin(9*t+phase)*t+.013*sin(t*pi)+.005*t*t
                    q.x+=.008*sin(7*t+phase)*t
                    q.y+=.004*t*t*max(0,cos(a))-.012*t
                    q.z+=.007*sin(3*pi*t+5*a)+.009*cos(a*8+phase*.25)*sin(pi*t)
                    q.x+=.014*t**2*sin(a*4+phase*.43)
                    if fly:q.y+=.032*sin(pi*t);q.z+=.019*sin(pi*t)
                if person=='runner' and Set.shot in (15,18):
                    q.x*=1+.146*sin(2.64*t)
                    q.z+=.008*sin(10*t+phase)*sin(pi*t)+.004*cos(13*a)*sin(pi*t)-.012*(1-t)
                    if fly:q.x+=.022*sin(phase)*t;q.z+=.009*sin(pi*t)
                    if Set.shot==18:
                        q.z-=.018*ease(q.z,.111,.198)
                        q.y+=.046*ease(q.z,.115,.168)
                        q.x-=.013*ease(q.z,.118,.165)
                if person=='nagi' and Set.shot in (4,5,7,8,9,10,11,12,13,16,31,32,35):
                    q+=side*(.0039*sin(3.6*t+19*a+phase)*t**2)
                    q.y+=.0053*sin(9.31*t+13*a+phase)*sin(pi*t)
                    q.z+=.0057*sin(6.12*t+14*a+phase)*t+.00694*cos(13*a)*t*t
                    if fly:q+=side*.015*cos(4*t+phase)*t
                    q.y-=.0056*t*t*max(0,cos(a))**2
                    q.z-=.0042*max(0,cos(24*a+1.41))*t*t*max(0,cos(a))
                    if fine and fly:
                        q.z+=.009*sin(t*6+phase)*sin(pi*t)
                if person=='nagi' and Set.shot in (13,16):
                    q.z+=.0042*cos(27*a+1.428)*t**3
                    q.x*=1.012+.068*t**3*(1.-max(cos(a),0))
                    q.y+=.014*t**3*max(0,-cos(a))
                    if fly:q.x+=.015*cos(a*19.+phase)*t**2
                if person=='nagi' and Set.shot==29:
                    q+=side*(.00223*sin(13*t+phase+15*a)*t**2)
                    q.z+=.0024*sin(7.353*t+11*a+phase)*t+.00181*cos(19*a+phase*.32)*t*t+.0029*t*t
                    q.y+=.00172*cos(13*a+t*4.752)*sin(t*pi)
                if person=='nagi' and Set.shot==26:
                    q.y+=.0041*sin(13*a+2*t)*sin(pi*t)
                    q+=side*.0083*sin(14*a+phase+8*t)*t*t
                    q.y-=.0054*t*t*max(cos(a),0)**3
                    if fly:q+=side*.0188*cos(3.5*t+phase)*t*t
                    q.z+=.0037*cos(9*t+26*a)*t*t
                    q.x+=.0047*sin(12*a+6*t)*sin(pi*t)+.007*sin(6*a)*t*t
                    q.z+=.0065*sin(5.2*t+10*a)*sin(pi*t)+.003*cos(10*t+phase)*t
                if person=='nagi' and Set.shot in (4,5,7,8,9,10,11,12,13,16,22,24,25,26,31,32,35):
                    q+=side*(.0023*sin(6.4*t+3*a+phase)*sin(pi*t))
                    q.z+=.0026*sin(5.3*t+13*a)*sin(pi*t)+.00092*cos(14*t+phase)
                    if fly and fine:
                        q+=side*.0046*cos(17*t+2*phase)*t*t
                        q.z+=.0071*sin(pi*t)
                if Set.shot in (22,24,25,26):
                    q.x+=.0038*sin(t*3.1+phase*.21+13*a)*sin(t*pi)
                    q.z+=.00476*sin(8*t+phase*.26+10*a)*sin(pi*t)
                    if fine:q.z+=.0023*sin(6*t+phase)*sin(pi*t)
                if anchor:
                    q.x+=.024*t*(1-t)*cos(a)*3+.0036*sin(7*t+phase*.2+4*a)*t
                    q.z+=.0037*sin(6.8*t+phase*.138+7*a)*sin(pi*t)
                    if fine:q.x+=.0038*side.x*sin(13*t+phase*.26)*t
                    q.z+=.006*(sin(t*pi)+.38)*max(0,cos(a))
                amt=width*(.03+.91*sin(pi*t)**.58)
                if fine:q.z-=.110
                Vt.extend([q-amt*side,q+amt*side])
                if j:
                    k=start+2*j;Ft.append((k-2,k,k+1,k-1));mi.append(c)
        hairmesh=mesh('Wind strands' if fine else 'Layered taper',Vt,Ft,mats,gust if fine else roots,smooth=True,mid=mi)
        if fine:hairmesh.visible_shadow=False
    if person=='nagi' and Set.shot in (4,5,7,8,9,10,11,12,13,16,22,24,25,26,29,31,32,35):
        # Separate groups of fine crown hairs catch the wind, especially on the open roof.
        wt=1.295 if Set.shot==24 else (.72 if Set.shot==25 else .869 if Set.shot in (4,5,7,8,9,10,11,12,13,16,31,32,35) else .45)
        for clump in range(23):
            b=empty('Crown lock %02d'%clump,((clump/22-.5)*.114,rng.uniform(-.039,.04),.144),head)
            x,y,z=b.location
            b.location.z-=.033*((x/.08)**2+(y/.096)**2)
            h=rng.uniform(.009,.028)*wt
            drift=rng.uniform(.011,.055)*wt*(-1 if Set.shot==24 and clump<12 else 1)
            v=[];fs=[];mi=[]
            for i in range(23 if Set.shot==24 else 41):
                c=rng.choice([0,1,1,2,3,3,4])
                base=V((rng.gauss(0,.0058),rng.gauss(0,.0065),rng.gauss(0,.0025)))
                r=rng.uniform(.57,1.092) if Set.shot==24 else rng.uniform(.48,1.24)
                side=(V((.3,1,-.94)) if i%2 else V((.24,.2,1)))*rng.uniform(.00013,.00049)
                dy=rng.uniform(-.014,.028) if Set.shot==24 else rng.uniform(-.028,.034);a=rng.uniform(.59,.77) if Set.shot==24 else rng.uniform(.65,1.15)
                for j in range(12):
                    t=j/11
                    q=base+V((drift*t*r,dy*t*t,h*r*(1.16*sin(2.17*t)+.67*t-.94*a*t*t)+(.0024 if Set.shot==24 else .005)*sin(6*t+i*.171)*t))
                    side_t=side*(1-t*t*.973)
                    v.extend([q-side_t,q+side_t])
                    if j:
                        k=len(v)-2;fs.append((k-2,k,k+1,k-1));mi.append(c)
            mesh('Wind tips',v,fs,mats,b,smooth=True,mid=mi)
            for f in Set.frames(3):
                t=timeat(f)
                u=ease(t,3.921,4.651) if Set.shot==24 else .693
                put(b,f,rot=(12*sin(7*t+clump),26-28*u+8*cos(9*t+clump)+4*sin(14*t),9*sin(t*5+clump)),sc=(1,1,.57+.56*u))
    if person=='nagi' and Set.shot in (4,5,7,8,9,10,11,12,13,16,24,25,26,31,32,35):
        # Wind arrives after the turn. The roots stay at the scalp as loose ends fan out.
        v=[];wind_v=[];fs=[];mi=[]
        for k in range(127):
            a=pi2*(k+.311*rng.random())/127
            h=rng.uniform(.146,.662)
            ph=rng.random()*pi2
            ca=cos(a)
            u=.083+(.582-h)*.109 if h<.60 else .056
            h2=min(1.022,h+rng.uniform(.247,.586))
            length=rng.uniform(.016,.048)*(.63 if ca>.38 else 1)
            lean=rng.uniform(.13,.53)
            for i in range(14):
                theta=a+rng.uniform(-.049,.051)
                wi=rng.uniform(.000084,.00036)
                if i==3:wi=.00104 if Set.shot==24 else .00081
                m=rng.choice((0,1,1,2,2,3,4));amp=rng.uniform(.586,1.232)
                bend=rng.uniform(-.012,.012)
                shift=rng.uniform(-.06,.06)
                for j in range(13):
                    t=j/12
                    p=coord(theta,h+(h2+shift-h)*t,.008+.005*amp*sin(t*pi)+.006*t,.136*t*sin(.66*t+ph))
                    y=V((cos(theta),sin(theta),.41*sin(theta)))
                    p+=y*(bend*t+.0039*sin(7*t+ph)*t)
                    p.z+=.0036*amp*sin(9*t+ph)*sin(t*pi)
                    d=V((-.013+sin(theta)*length*.792,-cos(theta)*.012+.013*sin(ph),length*(.792+.621*sin(ph+3*t))))
                    if Set.shot==24:d*=1.442
                    free=p+d*amp*t**1.621+y*(.012*lean*sin(7*t+ph)*t*t)
                    for s in (-1,1):
                        delta=y*(s*wi*(1-.955*t*t))
                        v.append(p+delta);wind_v.append(free+delta)
                    if j:
                        u1=len(v)-2;fs.append((u1-2,u1,u1+1,u1-1));mi.append(m)
        o=mesh('Hair • lifted by the wind',v,fs,mats,head,smooth=True,mid=mi)
        k=skey(o,'Rising gust',wind_v)
        for f in Set.frames(2):
            u=timeat(f)
            k.value=ease(u,3.783,4.542)*(.919+.088*sin(9*u)+.081*cos(14*u)) if Set.shot==24 else (.346 if Set.shot==32 else .621 if Set.shot in (4,5,7,8,9,10,11,12,13,16) else .217)+.121*sin(8.9*u)+.074*cos(7*u)
            key(k,f,'value')
    if doctor:
        # Uncombed wisps, lifted from the hairline in small alternating tufts.
        v=[];fs=[];mi=[]
        for i in range(1700):
            a=rng.uniform(-1.48,1.48);d=1 if a>.06 else -1
            base=coord(a,.86+rng.random()*.09,.0)
            u=V((.038*d,.011,.040));phase=rng.random()*pi2
            w=rng.uniform(.00013,.00036)
            side=V((.8,.54,0))*w
            for j in range(12):
                t=j/11
                q=base+u*t+V((.022*d*t*t,.073*t*t,.017*sin(t*4)))
                q+=V((.009*sin(9*t+phase),.012*cos(7*t+phase),.013*sin(8*t+phase)))*t
                k=len(v)
                v.extend([q-(1-t)*side,q+(1-t)*side])
                if j:fs.append((k-2,k,k+1,k-1));mi.append(i%5)
        mesh('Lifted fringe',v,fs,mats,roots,smooth=True,mid=mi)
        if Set.shot>=28:
            # Individual curls across a receding hairline, with irregular ends breaking the silhouette.
            v=[];fs=[];mi=[]
            for i in range(1840):
                a=rng.uniform(-1.834,1.886)
                phase=rng.uniform(0,pi*2)
                length=rng.uniform(.024,.076)
                d=1 if a>.0 else -1
                b0=coord(a,rng.uniform(.831,.989),rng.uniform(.005,.014))
                if abs(a)<.967:
                    b0.z=.092+.008*abs(cos(a*4.31))+.006*sin(15*a+phase*.167)+rng.uniform(-.0125,.009)
                    b0.y=-.088+.029*abs(a)**1.44
                    b0.x=.069*a+.003*cos(phase)
                w=rng.uniform(.000072,.000347)
                sign=sin(4*a+.139)
                c=rng.randrange(1,5)
                side=V((.671+.38*cos(phase),.3,.417*cos(phase)))*w
                for j in range(16):
                    t=j/15
                    p=b0+V((d*(.011+.037*t)*t+.022*sign*t,.077*t*t-.025*t,.042*sin(pi*t)+.018*t))*length/.061
                    p+=V((sin(7*t+phase),cos(9*t+phase),sin(13*t+phase)))*(.0028+.0118*t)
                    p.x+=.0114*sin(5*t+3*a)*t
                    p.z+=.0073*cos(13*t+phase)*(.43+sin(pi*t))+.01*abs(sin(5*a+phase*.304))*sin(pi*t)
                    p.x+=.0071*sin(13*t+phase)+.0042*cos(14*a)+.022*sin(5.64*a+1.23)*sin(pi*t)
                    k=len(v);v.extend([p-side*(1-.98*t),p+side*(1-.98*t)])
                    if j:fs.append((k-2,k,k+1,k-1));mi.append(c)
            mesh('Unkempt • curls',v,fs,mats,roots,smooth=True,mid=mi)
            v=[];fs=[];mi=[]
            for i in range(683):
                a=rng.uniform(-1.7,1.671)
                q0=V((.083*sin(a),-.084*cos(a),.102+.015*cos(2.19*a)))
                ph=rng.uniform(0,pi*2)
                size=rng.uniform(.26,.92)
                d=(.943 if a>0 else -.921)
                w=rng.uniform(.000064,.000242)
                side=V((1,.71,sin(ph)))*w
                for j in range(15):
                    u=j/14
                    q=q0+V((d*(.043*u+.0147*sin(u*9+ph)),.055*u*u-.018*sin(4*u),.049*sin(u*pi)+.0135*sin(ph+u*10)))*size
                    q.z+=.0098*sin(ph*2+u*5)*u
                    k=len(v);v.extend([q-side*(1-.93*u),q+side*(1-.93*u)])
                    if j:fs.append((k-2,k,k+1,k-1));mi.append((i%3)+2)
            mesh('Loose white wisps',v,fs,mats,roots,smooth=True,mid=mi)
    # Free ends frame the cheek.
    if not doctor and not male:
        for s in [-1,1]:
            for i in range(14):
                k=i/14
                line('Temple locks',[(s*.037,-.043,.128),(s*(.067+k*.006),-.048,.078),(s*(.066+k*.007),-.034,.031),
                    (s*(.065+k*.009),-.023+k*.009,.017-.022*k)],.00075,mats[i%4],head,1,True,False,[1,1.7,1.05,.024])
    if person=='nagi' and wind>1.5:
        # Free air: additional tapered layers lift off the scalp and trail back.
        verts=[];faces=[];ids=[]
        lift=empty('Slipstream',(0,.012,.101),head)
        for i in range(637):
            a=rng.uniform(-pi,pi)
            p=coord(a,rng.uniform(.39,.73),.0036)
            ph=rng.random()*pi2
            w=rng.uniform(.00024,.00181) if i%9 else rng.uniform(.0018,.00339)
            d=V((.034*sin(a)+.015*cos(ph),rng.uniform(.053,.149),rng.uniform(.022,.075)))
            side=V((.4+.6*abs(cos(a)),0,-.841*sin(a)))*w
            for j in range(11):
                v=j/10;u=v**1.6
                q=p+d*v+V((.019*sin(v*5+ph),.013*sin(6*v+a),.0097*cos(9*v+ph)))*u
                q.z+=.011*sin(v*pi)
                q-=lift.location
                k=len(verts);sz=(1-v)**.65
                verts.extend((q+side*sz,q-side*sz))
                if j:faces.append((k-2,k,k+1,k-1));ids.append(i%4)
        mesh('Swept hair',verts,faces,mats,lift,smooth=True,mid=ids)
        for f in Set.frames(3):
            t=timeat(f);k=1-ease(t,2.21,3.38) if Set.shot==12 else (.141+.793*ease(f,8.,39.)-.56*ease(f,50.,82.)) if Set.shot==11 else 1
            put(lift,f,rot=(2*wind*sin(9*t)*k,3.34*sin(8*t)*k,3.9*cos(t*8.7)*k),sc=1-.63*(1-k))
    if person=='nagi' and wind>.49:
        # Fine windswept hairs on the camera-facing side and flyaways over the crown.
        for i in range(61):
            a=rng.uniform(.3,1.84)*rng.choice([-1,1]);s=copysign(1,a)
            r=rng.uniform(.000061,.000175)
            p=coord(a,.3,.0026)
            u=coord(a,.52,.011)
            k=coord(a,.71,.008)
            end=coord(a,.941,.009)
            offset=V((rng.uniform(-.017,.001),rng.uniform(-.008,.003),rng.uniform(.0,.026)))
            o=line('Stray hair',[p,u+offset*.71,k+offset,end+offset*1.43],r,mats[i%5],gust,1,True,False,[.74,1,.74,.059])
            o.location.z=-.11;o.visible_shadow=False
    for f in Set.frames(4):
        t=timeat(f)
        put(gust,f,rot=(wind*sin(4*t)*2.8,wind*(2*sin(4.1*t)+1),wind*(3*sin(t*5.1)-2)))
    return roots
def halfmask(head):
    rubber=mat('Rubber','546879' if Set.shot in (31,32) else '515c60' if Set.shot==35 else '526b7a' if Set.shot==29 else '86969a' if Set.shot==26 else '263b48',.51,grain=.24,scale=150,bump=.0004)
    metal=mat('Vent rim','546978',.43,.44)
    black=mat('Strap','131820',.76)
    m=empty('Respirator',(0,-.076,-.011),head)
    if Set.shot==26:
        from tunnel import valve_mask
        valve_mask(m)
        return m
    if Set.shot in (25,31,32,33,35):
        from skirmish import facepiece
        facepiece(m,rubber,metal,black)
        return m
    if Set.shot==29:
        from resolve import respirator
        respirator(m,rubber,metal,black)
        return m
    lathe('Respirator shell',[(-.054,.022,.021,.004),(-.048,.043,.039,.002),(-.031,.052,.056,.002),(-.005,.058,.057,.004),(.014,.051,.046,.001),(.022,.037,.036,.001),(.032,.024,.028,-.009),(.046,.011,.016,-.012),(.048,.008,.014,-.012)],rubber,m,n=36,soft=2)
    for s in (-1,1):
        a=empty('Filter assembly',(s*(.034 if Set.shot==29 else .042),-.037 if Set.shot==29 else -.030,-.016 if Set.shot==29 else -.019),m,(15,0,s*33))
        for r,y,h,ma in [(.024,0,.026,rubber),(.022,-.013,.006,metal),(.019,-.017,.005,black)]:
            cyl('Filter',(0,y,0),r,h,ma,a,40,(90,0,0),.001)
        for i in range(-4,5):
            l=.0175*sqrt(1-(i/5)**2)
            tube('Grille',(-l,-.020,.0034*i),(l,-.020,.0034*i),.00078,metal,a,8)
        for i in [-1,1]:
            tube('Grille brace',(.006*i,-.0205,-.016),(.006*i,-.0205,.016),.00072,metal,a,8)
        for high in [True,False]:
            pts=[(s*.047,-.079,.001),(s*.064,-.060,.007 if high else -.015),(s*.074,-.018,.030 if high else -.031),(s*.074,.038,.079 if high else -.02),(s*.054,.079,.082 if high else .016)]
            line('Mask webbing',pts,.0046,black,head)
        box('Clip',(s*.057,-.064,.002),(.011,.013,.011),metal,head,.0015,(0,0,s*27))
    return m
def goggles(head,lift=False):
    root=empty('Goggles',(0,-.081,.044),head)
    if Set.shot>=27:
        headband=mat('Goggle elastic','212327',.67,grain=.37,scale=97)
        lens=mat('Goggle shield','accbca',.116,.058,alpha=.212)
        edge=mat('Moulded plastic','7a8d8e',.213,.297)
        shell=mat('Moulded corners','708389',.267,.127)
        outline=[(-.071,.012),(-.061,.025),(-.019,.028),(0,.027),(.019,.028),(.061,.025),(.071,.012),(.068,-.009),
            (.057,-.023),(.027,-.025),(.014,-.021),(.004,-.011),(0,-.008),(-.004,-.011),(-.014,-.021),(-.027,-.025),
            (-.057,-.023),(-.068,-.009)]
        def front(x,z):return (x,-.021+.014*(x/.071)**2+.002*(z/.026)**2,z)
        points=[front(x,z) for x,z in outline]
        line('Shield rim',points,.00374,edge,root,roundness=2,loop=True)
        line('Rear seal',[(x,y+.006,z) for x,y,z in points],.00398,shell,root,loop=True)
        vs=[];fs=[]
        for x in np.linspace(-.067,.067,31):
            bz=-.024+.014*exp(-((x/.012)**2))+.008*(x/.067)**8
            for z in np.linspace(bz,.026-.006*(x/.067)**6,7):
                vs.append(front(x,z))
        shield=mesh('Wraparound lens',vs,grid(7,31),lens,root,smooth=True)
        for s in [-1,1]:
            box('Plastic clip',(s*.056,-.007,.024),(.021,.018,.007),edge,root,.003,rot=(0,0,s*11))
            line('Temple loop',[(s*.067,-.006,.008),(s*.077,.031,.012),(s*.081,.086,.016),(s*.057,.148,.017)],.007,headband,root)
            line('Lens glint',[front(s*x,.023) for x in [.012,.026,.042,.052]],.000813,'d8f4e8',root)
        if lift:root.location=(0,-.067,.101);root.rotation_euler.x=-.534
        return root
    rim=mat('Goggle rim','a7c0c5',.27,.36)
    for s in (-1,1):
        ball('Goggles | lens',(s*.033,-.012,0),(.032,.009,.022),mat('Lens glass','98d5cf',.17,.14,alpha=.13),root,n=40)
        line('Oval frame',[(s*.033+.032*cos(a),-.013+cos(a)*s*.008,.024*sin(a)) for a in angles(36)],.0027,rim,root,bz=False,loop=True)
        line('Goggle temple',[(s*.067,-.005,.005),(s*.079,.035,.009),(s*.082,.093,.011),(s*.055,.158,.016)],.007,'483936',root)
        line('Glass glint',[(s*.032-.020,-.021,.013),(s*.032,-.024,.019),(s*.032+.019,-.022,.013)],.0009,'ebf4e4',root)
    box('Bridge',(0,-.012,.011),(.017,.009,.007),rim,root,.002)
    if lift:root.location=(0,-.076,.094);root.rotation_euler.x=-.28
    return root
class Head:
    def __init__(self,who='nagi',parent=None,mask=False,wind=.35,close=True,mud=True):
        self.who=who
        self.root=h=empty('Face • '+who,(0,0,0),parent)
        cm='4c5858' if who.startswith('sick') else 'a87a62' if who=='runner' else 'bd8a68' if who=='doctor' else '976854' if Set.shot==35 else '97624f' if Set.shot in (4,7,8,9,11,13,16) else 'd2a280'
        self.sk=mat('Skin '+who,cm,.65)
        self.rig=surface(who,h,self.sk,mud)
        self.hair=hair(h,who,wind)
        if mask:self.mask=halfmask(h)
        if who=='doctor':self.specs=goggles(h,Set.shot!=28)
    def expression(self,f,blink=0,jaw=0,look=(0,0),brow=0,closed=0):
        for v,expr in [(blink,'lid'),(jaw,'jaw'),(brow,'brow'),(closed,'closed')]:
            sh=self.rig[expr];sh.value=sat(v);key(sh,f,'value')
        put(self.rig['teeth'],f,loc=(0,.012*sat(closed),.002*sat(closed)))
        for l in self.rig['lashes']:l.value=sat(blink);key(l,f,'value')
        for c,eye,r in self.rig['eyes']:
            put(c,f,rot=(-look[1],0,look[0]-(1 if eye.x>0 else -1)*(2.465 if Set.shot==22 else 1.8)))
