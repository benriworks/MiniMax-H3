"""One continuously skinned palm, thumb and four fingers per hand.
Shared web edges, rounded nails, palmar pads, bony dorsal tendons and flexion
lines. The original controls drive the surface including the phone turnover.
"""
from cvplayer import *
LENGTH=np.array([.075,.083,.078,.063,.078])
BREADTH=np.array([.00987,.00976,.00917,.00832,.01113])
def device_boxes(n):
    parts=[((0,0,0),(36.5,6.52,74.85)),((-17.6,-8.2,61.),(14.5,3.45,7.36))]
    if n==22:parts.extend([((-1.3,-6.76,61.),(2.31,.56,2.31)),
        ((-36.61,0.,21.),(.95,1.95,7.5)),((36.61,0.,27.),(.95,1.95,11.5))])
    elif n==35:parts.append(((0.,-6.82,16.),(8.,.86,13.)))
    return [(np.array(p)*.001,np.array(r)*.001) for p,r in parts]
def offset_surface(v,trans,n,regions,staged=False):
    p=transform(trans,v)
    # The glass is rigid. Skin follows the normal of the nearest edge, with
    # clearance also around the lens island. Never move the phone itself.
    before=p.copy()
    if n==22 and not staged:
        if p[0,0,0]>0.:
            for i,distance in enumerate([-.0014,-.0054,-.00243,-.001,0.]):
                sel=np.flatnonzero(regions==i)
                gradient=cyc(np.linspace(0.,1.,len(sel)),.05,.53)
                part=cyc(trans[:,2,3],.045,.151)[:,None]
                p[:,sel,1]+=distance*(1.-part)*gradient
                p[:,sel,2]+=(.00821*part*(i<4)+.00334*(i==0)*(1.-part))*gradient
    if n==35:
        # Allow the distal pads to pass over the raised bezel of the rear lens.
        dx=np.abs(p[:,:,0]+.0176)-.0145
        dz=np.abs(p[:,:,2]-.061)-.00736
        m=cyc(np.maximum(dx,dz),.0068,.00077)*cyc(p[:,:,1],.0,-.006)
        p[:,:,1]-=m*np.maximum(.01212+p[:,:,1],0.)
    for _ in range(2):
        for center,extent in device_boxes(n):
            z=p-center
            d=np.abs(z)-extent
            inside=d.max(2)<.00079
            ii,jj=np.where(inside)
            if not len(ii):continue
            r=d[ii,jj]
            # Use the true diagonal distance near a rounded corner.
            dx=np.maximum(r,0.)
            k=r.argmax(1)
            m=norm(dx)
            dx=unitv(dx)
            invalid=m<1.e-8
            dx[invalid]=np.eye(3)[k[invalid]]
            gap=np.maximum(.0,.000791-np.where(invalid,r.max(1),m))
            delta=dx*np.sign(z[ii,jj])*gap[:,None]
            p[ii,jj]+=delta
    return transform(np.linalg.inv(trans),p),norm(p-before)
def sculpt(n,side,bones,with_glove):
    fcount=len(bones);glove=with_glove
    positions=[];faces=[];shaders=[];tags=[]
    def pt(v,region):
        q=len(positions)
        positions.append(v);tags.append(region)
        return q
    def face(v,ma):
        faces.append(tuple(v))
        shaders.append(ma)
    def link(a,b,ma=0,except_for=()):
        assert len(a)==len(b)
        for j in range(len(a)):
            if j not in except_for:
                k=(j+1)%len(a)
                face([a[j],a[k],b[k],b[j]],ma if np.isscalar(ma) else ma[j])
    rings=[]
    dims=[(-.028,.027,.023),(-.013,.029,.022),(-.009,.029,.021),(-.002,.029,.020),
       (.006,.03,.0196),(.014,.032,.01891),(.022,.034,.0181),(.031,.0351,.0175),
       (.039,.037,.017),(.047,.038,.0167),(.054,.039,.016),(.06,.0405,.0147),
       (.067,.0407,.0133),(.071,.0402,.01138)]
    tport=5;last_port=9;center=17 if side<0 else 35
    blocked=((center-1)%36,center%36)
    for k,(d,r,b) in enumerate(dims):
        ring=[]
        for hemisphere in [-1,1]:
            for ix in range(17):
                t=hemisphere*(1-ix*.125)
                x=t*r
                z=b*hemisphere*(.389+.611*sqrt(max(0,1-t*t)))
                u=ease(d,.011,.071)
                y=-d+.0051*ease(x*side,.0,.044)*u-.0027*(1-t*t)*u
                if hemisphere>0:
                    # Fan of metacarpals under skin, knuckles crest near the web.
                    for h in range(4):
                        off=x-side*(.0195*h-.029)*(.472+.523*u)
                        z+=.0031*exp(-(off/.00567)**2-((d-.065)/.018)**2)
                        z+=.00193*exp(-(off/.00263)**2-((d-.047)/.027)**2)
                    z+=.00101*exp(-((d-.012)/.01)**2)*cos(t*9.2)
                else:
                    # Thenar and hypothenar eminences, with a concave central palm.
                    z-=.0061*exp(-((x*side+.023)/.015)**2-((d-.031)/.022)**2)
                    z+=.00243*exp(-(x/.014)**2-((d-.047)/.027)**2)
                if glove:
                    x*=1.029;z*=1.059
                    z+=hemisphere*.00106*cos(153.7*d+5.781*t+.73*sin(9.3*t))
                ring.append(pt(np.array([x,y,z]),5))
            ring.append(pt(np.array([-hemisphere*r*(1.067 if glove else 1.047),-d,0.]),5))
        if k==0:face(ring[::-1],1 if glove else 0)
        else:link(rings[-1],ring,1 if glove else 0,blocked if tport<k<=last_port else ())
        rings.append(ring)
    end=rings[-1]
    border=[end[-1]]+[pt(np.array([(k-2)*.0198,-.076+.003*(k-2)**2,.0002]),5) for k in range(1,4)]+[end[17]]
    ca=(center-1)%36;cb=(center+1)%36
    hole=[rings[tport][ca],rings[tport][center]]
    hole+=[r[cb] for r in rings[tport:last_port+1]]
    hole+=[rings[last_port][center]]
    hole+=[r[ca] for r in rings[tport+1:last_port+1][::-1]]
    assert len(hole)==12
    angles0=np.radians([-156.,-124.,-90.,-56.,-24.,0.,24.,56.,90.,124.,156.,180.])
    cos0=np.cos(angles0);sin0=np.sin(angles0)
    for finger in range(5):
        thumb=finger==4
        total=LENGTH[finger]
        radius=BREADTH[finger]
        if n==7:radius*=.932
        if n==22:radius*=.992
        if n==35 and not thumb:radius*=.965
        if not thumb:
            digit=finger if side>0 else 3-finger
            last=end[digit*4:digit*4+5]+[border[digit+1]]+end[18+(3-digit)*4:18+(3-digit)*4+5]+[border[digit]]
        else:last=hole
        M=np.broadcast_to(np.eye(4),(fcount,4,4)).copy()
        phalanx=bones[:,finger]
        for k,rel in enumerate(phalanx.transpose(1,0,2,3)):
            old=M
            M=old@rel
            A=old[:,:3,:3];B=M[:,:3,:3]
            L=total*((.39,.32,.29) if thumb else (.465,.286,.249))[k]
            t0=M[:,:3,3]
            if k==0:
                if thumb:
                    profile=[(.335,1.25,.731),(.443,1.182,.845),(.586,1.086,.931),(.731,1.011,1.)]
                else:
                    profile=[(.011,1.002,.298),(.097,1.011,.456),(.221,1.,.797),(.364,.956,.94),
                            (.517,.923,1.),(.644,.90,1.),(.752,.893,1.)]
            else:
                profile=[(-.31,.92,.0),(-.191,.971,.128),(-.095,1.,.299),(-.035,.963,.418),
                         (.0,.981,.51),(.061,.954,.613),(.118,.986,.742),(.196,.941,.899),(.283,.913,.961)]
                if k==1:profile+=[(.45,.901,1.),(.58,.892,1.)]
                else:profile+=[(.34,.899,1.),(.409,.91,1.),(.533,.907,1.),(.684,.893,1.),(.812,.877,1.),(.94,.844,1.),
                              (1.,.813,1.),(1.089,.725,1.),(1.184,.61,1.),(1.263,.438,1.),(1.331,.193,1.)]
            for number,(u,w,r) in enumerate(profile):
                # Use the bisecting plane at PIP and DIP. No detached capsules.
                D=A*(1.-r)+B*r
                tangent=unitv(-D[:,:,1])
                zaxis=unitv(np.cross(tangent,D[:,:,0]))
                width=unitv(np.cross(zaxis,tangent))
                o=t0+(-A[:,:,1] if u<0 else -B[:,:,1])*(u*L)
                bare=not glove or k>1 or k==1 and u>.119
                if n==7:
                    bare=k>1 or (k==1 and u>(.428 if side>0 else .63))
                if n==35 and not thumb:
                    bare=k>0 or (k==0 and u>(.63 if finger in (0,1) else .711))
                ma=np.zeros(12,dtype=int)
                if not bare:ma+=1
                if glove and k==1 and .061<=u<=.119:ma[:]=2
                if n==35 and thumb and k==1:ma[:]=1 if u<.45 else 2
                if glove and k==0 and .516<=u<=.519:ma[:]=2
                if n==35 and not thumb:
                    if k==1:ma[:]=0
                    if k==0 and .613<=u<=.71 and finger>=2:ma[:]=2
                depth=radius*w*(1-.068*k)
                if not bare:depth*=1.044
                ry=depth*(1.108 if k==0 else 1.018)
                rx=depth*(.914 if k==0 else .969)
                if k!=0:
                    ry*=1.-.052*exp(-((u+.03)/.044)**2)
                    if bare and number in (4,6):ma[6:10]=5
                if n==35 and k==0 and not thumb:
                    ridge=exp(-((u-(.517 if finger in (0,1) else .644))/.048)**2)
                    rx*=1.+.061*ridge;ry*=1.+.049*ridge
                x=cos0*rx
                z=sin0*ry
                if k==0:
                    z+=.00151*np.exp(-((u-.14)/.297)**2)*(sin0+.342)
                    if not thumb:z+=.00211*ease(u,.58,.0)
                if k==2:
                    # Convex short nail with a narrow pale free edge, round pad below.
                    nail=ease(u,.22,.55)*(1.-ease(u,1.002,1.282))
                    z-=.00091*nail*(1.-cos0*cos0)
                    z+=.00064*nail*np.maximum(.0,sin0)
                    z-=.00084*nail*np.maximum(.0,-sin0)
                    if n==35:
                        z+=.000627*nail*np.maximum(.0,sin0)
                        x*=1.-.0267*ease(u,.723,1.39)
                    if .533<=u<=1.089:
                        edge=(u>.997)
                        ma[7:9]=4 if edge else 3
                pts=o[:,None]+x[None,:,None]*width[:,None]+z[None,:,None]*zaxis[:,None]
                if thumb and k==0 and number==0:
                    region=np.stack([positions[idx] for idx in last])
                    test=pts[-1] if n==2 else pts[0]
                    costs=[norm(region[np.roll(np.arange(12),-h)]-test).sum() for h in range(12)]
                    shift=int(np.argmin(costs))
                    last=last[shift:]+last[:shift]
                q=[pt(pts[:,i],finger) for i in range(12)]
                link(last,q,ma)
                last=q
        face(last,0)
    v=np.stack([np.broadcast_to(p,(fcount,3)) for p in positions],1)
    # Relax the thenar web over the saddle joint, while keeping the thumb pad
    # and the fingernails strictly fixed to their distal phalanges.
    tags=np.asarray(tags,dtype=int)
    thumb_idx=np.where(tags==4)[0].reshape(-1,12)
    m=cyc(v[0,:,0]*(-side),.017,.041)*cyc(-v[0,:,1],.003,.022)*cyc(-v[0,:,1],.077,.056)*(tags==5)
    # Move the line of the eminence into the web before relaxing.
    m[thumb_idx[:7].ravel()]=np.repeat([1.,1.,1.,.96,.89,.65,.41],12)
    m[np.array(hole)]=1.
    m[thumb_idx[7:10].ravel()]=np.repeat([.313,.26,.119],12)
    # Project the centre of the proximal thumb around the thenar eminence.
    t=np.array([0.,.83,1.,1.,.87,.66,.455,.26,.1,.03])[:,None]
    v[:,thumb_idx[:10],0]+=(-side)*.00643*t
    v[:,thumb_idx[:10],2]-=(.00506 if n==35 else .0032)*t
    q=np.where(m>.0001)[0]
    neighbors={int(i):set() for i in q}
    for face0 in faces:
        for i,j in zip(face0,face0[1:]+face0[:1]):
            if i in neighbors:neighbors[i].add(j)
    L=max(map(len,neighbors.values()))
    j=np.array([list(sorted(neighbors[k]))+[k]*(L-len(neighbors[k])) for k in q])
    strength=(m[q]*.763)[None,:,None]
    for _ in range(26):
        v[:,q]+=strength*(np.mean(v[:,j],axis=2)-v[:,q])
    # Bias the palmar bend into a curve at narrow joints.
    for i in range(4):
        finger_ix=np.where(tags==i)[0].reshape(-1,12)
        for joint in (11,22):
            sel=finger_ix[joint-5:joint+6]
            if joint==22 and len(sel)<11:continue
            inside=np.maximum(.0,-sin0)**1.24
            s0=(.912*inside)[None,None,:,None]
            for _ in range(8):
                v[:,sel[1:-1]]+=s0*((v[:,sel[2:]]+v[:,sel[:-2]])*.5-v[:,sel[1:-1]])
    if n in (2,3,4) or (n in (31,32,33,8,5) and side<0) or (n==26 and side>0):
        # The fleshy root of the thumb flattens against the closed palm.
        # Keep the nail and the thumb tip fixed and roll the web around it.
        sel=thumb_idx[2:15]
        for _ in range(11):
            v[:,sel[1:-1]]+=.871*((v[:,sel[2:]]+v[:,sel[:-2]])*.5-v[:,sel[1:-1]])
    # Validate all mesh edges including both palm/thenar webs.
    count={}
    for face0 in faces:
        for i,j in zip(face0,face0[1:]+face0[:1]):count[(i,j)]=count.get((i,j),0)+1
    assert all(value==1 and count.get((j,i))==1 for (i,j),value in count.items())
    used=np.unique(np.fromiter((j for face0 in faces for j in face0),np.int32))
    ix=np.zeros(len(tags),np.int32);ix[used]=np.arange(len(used))
    return v[:,used],[tuple(ix[k] for k in face0) for face0 in faces],shaders,np.asarray(tags)[used]


def materials(a):
    n=a.n
    dermis=mat('Temperature • fingertips','ce998b' if n in (2,3) else 'c2968d' if n==7 else 'c4a495' if n==22 else 'c79985' if n==19 else '776865' if n==18 else 'bd938b' if n==35 else 'a78e7b',.529,.012,
            (.068 if n in (22,35) else .034)*a.gain,grain=.197,scale=521,bump=.000191)
    t=dermis.node_tree;bs=next(p for p in t.nodes if p.type=='BSDF_PRINCIPLED')
    socket(bs,'Specular IOR Level',.278 if n==22 else .249)
    co=newnode(t,'ShaderNodeTexCoord',(-1436,-614))
    marble=newnode(t,'ShaderNodeTexNoise',(-1164,-597));socket(marble,'Scale',72.1);socket(marble,'Detail',3.716)
    t.links.new(co.outputs['Object'],marble.inputs[0])
    var=newnode(t,'ShaderNodeValToRGB',(-876,-544))
    r=var.color_ramp
    for k,(x,c) in enumerate([(.182,'674541'),(.277,'b18d7e'),(.484,'edd8d1'),(.714,'f6f2eb')]):
        h=r.elements[k] if k<2 else r.elements.new(x)
        h.position=x;h.color=color(c)
    t.links.new(marble.outputs[0],var.inputs[0])
    mask=newnode(t,'ShaderNodeMixRGB',(-215,583));mask.blend_type='MULTIPLY'
    mask.inputs[0].default_value=.347 if n==22 else .297
    base=bs.inputs['Base Color'].links[0].from_socket
    t.links.new(base,mask.inputs[1]);t.links.new(var.outputs[0],mask.inputs[2])
    t.links.new(mask.outputs[0],bs.inputs['Base Color'])
    t.links.new(mask.outputs[0],bs.inputs['Emission Color'])
    # Dirt collects on the outside knuckles, in the creases and on the
    # lower fingertips. Coordinates stay fixed to the deformed mesh.
    dry=newnode(t,'ShaderNodeAttribute',(-519,931));dry.attribute_name='Road dust'
    dark=newnode(t,'ShaderNodeMixRGB',(70,768));dark.blend_type='MULTIPLY'
    dark.inputs[2].default_value=color('422e24')
    t.links.new(mask.outputs[0],dark.inputs[1]);t.links.new(dry.outputs['Fac'],dark.inputs[0])
    oa=newnode(t,'ShaderNodeAmbientOcclusion',(-141,1379))
    oa.samples=3
    socket(oa,'Distance',.0238)
    shade=newnode(t,'ShaderNodeMixRGB',(274,847));shade.blend_type='MULTIPLY'
    shade.inputs[0].default_value=.77
    t.links.new(dark.outputs[0],shade.inputs[1]);t.links.new(oa.outputs['AO'],shade.inputs[2])
    t.links.new(shade.outputs[0],bs.inputs['Base Color']);t.links.new(shade.outputs[0],bs.inputs['Emission Color'])
    cloth=mat('Palm • cotton twill','0d1015',.687,.039,.022,grain=.877,scale=1007,bump=.00068,luster=.025)
    seam=mat('Edge • jersey','182025',.761,.032,grain=.671,scale=983,bump=.000409,luster=.029)
    nails=mat('Nail • pearl','dbaca2' if n in (2,3) else 'cca898' if n==22 else 'cb8e89' if n==35 else 'ac9386',.367,.039,glow=.065*a.gain,grain=.134,scale=611,bump=.000046)
    edge=mat('Edge of the nail','c7b4a9',.373,grain=.218,scale=333,bump=.000136)
    mark=mat('Joint creases','ae9387' if n==22 else '8a7465',.739,grain=.277,scale=461,bump=.000141)
    if n in (2,3):
        for fabric in (cloth,seam):
            nt=fabric.node_tree
            coat=next(node for node in nt.nodes if node.type=='BSDF_PRINCIPLED')
            socket(coat,'Specular IOR Level',.157)
            socket(coat,'Roughness',.873)
            socket(coat,'Sheen Weight',.0183)
    if n in (9,35):
        for fabric in (cloth,seam):
            coat=next(p for p in fabric.node_tree.nodes if p.type=='BSDF_PRINCIPLED')
            socket(coat,'Specular IOR Level',.227)
            socket(coat,'Roughness',.586)
            socket(coat,'Sheen Weight',.013)
            # Knitted sections run across the back and along the wrists.
            # At the finger openings the cotton turns into a double welt.
            nt=fabric.node_tree
            uv=newnode(nt,'ShaderNodeTexCoord',(-1587,874))
            stitch=newnode(nt,'ShaderNodeTexWave',(-1323,969))
            stitch.wave_type='BANDS';stitch.bands_direction='DIAGONAL'
            socket(stitch,'Scale',129.7);socket(stitch,'Distortion',1.13)
            socket(stitch,'Detail',2.237);socket(stitch,'Detail Scale',34.43)
            nt.links.new(uv.outputs['Object'],stitch.inputs[0])
            w=newnode(nt,'ShaderNodeMixRGB',(-547,769));w.blend_type='MULTIPLY'
            w.inputs[0].default_value=.391
            nt.links.new(coat.inputs['Base Color'].links[0].from_socket,w.inputs[1])
            nt.links.new(stitch.outputs['Color'],w.inputs[2])
            nt.links.new(w.outputs[0],coat.inputs['Base Color'])
    if n in (22,35):
        # Keep very fine creases from reading as rings of a uniform colour.
        socket(bs,'Subsurface Weight',.154)
        socket(bs,'Subsurface Scale',.00224)
        socket(bs,'Subsurface Radius',(1.,.512,.291))
        mark=dermis.copy();mark.name='Hand • fold in the skin'
        node=next(p for p in mark.node_tree.nodes if p.type=='BSDF_PRINCIPLED')
        shade=node.inputs['Base Color'].links[0].from_socket
        deep=newnode(mark.node_tree,'ShaderNodeMixRGB',(471,731));deep.blend_type='MULTIPLY'
        deep.inputs[0].default_value=.226
        deep.inputs[2].default_value=color('7b4530')
        mark.node_tree.links.new(shade,deep.inputs[1])
        mark.node_tree.links.new(deep.outputs[0],node.inputs['Base Color'])
    return [dermis,cloth,seam,nails,edge,mark]

def tailor(a,d):
    root=a.head.parent.parent
    mats=materials(a)
    assert d['bones'].shape==(a.N,2,5,3,4,4)
    for j,s in enumerate((-1,1)):
        side='RL'[j]
        wrist=next(q for q in root.children if q.name.startswith(side+' • wrist'))
        for obj in wrist.children_recursive:
            if obj.type not in ('MESH','CURVE'):continue
            if obj.name.startswith(('Wrist closure','Velcro strip','Stud','Glove • elastic','Glove • hem')):continue
            hide(obj)
        fingers=d['bones'][:,j]
        if a.n==24:
            from mathutils import Euler
            fingers=fingers.copy()
            for digit,values in enumerate([[-28,-39,-23],[-26,-36,-23],[-24,-35,-20],[-28,-41,-23],[-14,-4,-10]]):
                for part,value in enumerate(values):
                    rot=Euler((np.radians(value),.0,.0)).to_matrix()
                    B=fingers[:,digit,part,:3,:3]
                    B[:]=B@np.asarray(rot)
        if a.n==18:
            from mathutils import Euler
            fingers=fingers.copy()
            for digit,values in enumerate([[-12,-9,-8],[-13,-13,-8],[-16,-15,-8],[-19,-22,-12],[-12,-9,-12]]):
                for part,value in enumerate(values):
                    rot=Euler((np.radians(value),.0,.0)).to_matrix()
                    B=fingers[:,digit,part,:3,:3]
                    B[:]=B@np.asarray(rot)
        v,fs,mid,tags=sculpt(a.n,s,fingers,a.n not in (13,16,18,19,22,23,24))
        if a.n in (2,3):
            assert np.array_equal(tags,d['label'+side])
            v=d['v'+side]
        if a.n==25:
            # Push the compliant finger pads just clear of the cylindrical
            # steel bar. Then deproject the correction into the wrist space.
            hand_matrix=d['hands'][:,j]
            p=transform(hand_matrix,v)
            length=norm(p[:,:,:2])
            r=np.maximum(.0,.02087-length)*cyc(np.arange(len(p))[:,None],45.,51.)
            p[:,:,:2]+=unitv(p[:,:,:2])*r[:,:,None]
            v=transform(np.linalg.inv(hand_matrix),p)
        if a.n==19:
            from broadcast import fold
            v=fold(a,d,j,v)
        if a.n==16:
            from escape_coat import breath
            v=breath(a,d,j,v,tags)
        if a.n in (31,32,33):
            from kneecap import finger_contact
            v=finger_contact(a,d,j,v,tags)
        if 'device' in d:
            space=np.linalg.inv(d['device'])@d['now'][:,j]
            if a.n==22:
                ctl=np.load(DATA/'controls_22_vfx14.npz')
                assert str(ctl['source'])==d['origin_controls']
                assert np.array_equal(tags,ctl[side+'tags'])
                v=d['sculpted'][side].copy()
            if a.n==35 and j==0:
                # The thumb rolls around the far edge of the phone.
                p=transform(space,v)
                keep=1.-cyc(a.age,43.,54.)
                sel=np.where(tags==4)[0].reshape(-1,12)
                t=cyc(np.linspace(0.,1.,len(sel)),.122,.918)[None,:,None]
                p[:,sel,0]+=.00514*t*keep[:,None,None]
                p[:,sel,1]+=.00018*t*keep[:,None,None]
                p[:,sel,2]+=.00192*t*keep[:,None,None]
                v=transform(np.linalg.inv(space),p)
            if a.n==35 and j==1:
                p=transform(space,v)
                sel=np.where(tags==4)[0].reshape(-1,12)
                t=cyc(np.linspace(0.,1.,len(sel)),.24,.869)[None,:,None]
                lift=np.exp(-((a.age-77.)/1.65)**2)[:,None,None]*t
                p[:,sel,1]+=.00164*lift
                v=transform(np.linalg.inv(space),p)
            v,dev=offset_surface(v,space,a.n,tags,staged=a.n==22)
            print('Hand correction',side,np.round(np.percentile(dev*1000,[99,99.9,100]),4),flush=True)
        hand=surface('Glove and fingertip • '+side if a.n!=22 else 'Hand • '+side,
                     v,fs,mats,wrist,mid=mid,level=2,step=1)
        hand['continuity']='one closed triangle-free hand including thumb'
        hand['legacy digit controls']=True
        mark=hand.data.attributes.new(name='Anatomical region',type='FLOAT',domain='POINT')
        mark.data.foreach_set('value',np.float32(tags))
        attr=hand.data.attributes.new(name='Road dust',type='FLOAT',domain='POINT')
        x,y,z=(v[0]*1000.).T
        dorsal=cyc(z,0.,14.)
        # Dirt at the metacarpals and several separate grains above the wrist.
        sooty=.24*np.exp(-((y+65.)/11.9)**2)*dorsal
        sooty+=.14*np.exp(-((y+48.)/24.)**2)*(.5+.5*np.cos(x*.318+.023*y))*dorsal
        if a.n==22:
            sooty+=.52*np.exp(-((x+14.)/5.)**2-((y+24.)/4.)**2)*dorsal*(s<0)
            sooty+=.32*np.exp(-((x+9.)/6.)**2-((y+50.)/6.)**2)*dorsal*(s>0)
            sooty+=.107*cyc(-y,72.,81.)
            sooty+=.143*np.exp(-((y+76.)/8.)**2)*dorsal
            sooty*=.883
            sooty+=.517*np.exp(-((x-12.)/4.)**2-((y+31.)/3.1)**2)*dorsal*(s<0)
            sooty+=.411*np.exp(-((x-7.)/3.7)**2-((y+62.)/2.9)**2)*dorsal*(s>0)
        sooty+=.056*(1.+np.cos((x+y)*.783)*np.cos(.521*z))
        if a.n==19:sooty*=.007
        if a.n in (2,3):sooty*=.294
        attr.data.foreach_set('value',np.float32(np.clip(sooty,0.,.79)))
        if a.n==9 or (a.n==35 and j==0):
            from glove_seams import welt
            welt(a,hand,wrist,side)
        if a.n==7:
            for h in (-1.,1.):
                k=h*.0184
                pts=[(k*.89,.006,.023),(k,-.004,.022),(k*1.28,-.028,.018),(k*1.478,-.048,.017),(k*1.413,-.066,.0143)]
                line('Glove side seam',pts,.000717,mats[2],wrist,roundness=2)
        print('Hand',side,'closed',len(tags),'points',len(fs),'polygons',flush=True)
