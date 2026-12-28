"""Character close-up materials and hand controls. All masks are evaluated on the rig."""
from detail import *
from atmos import *
from anatomy import texcloth,Q,clasp_state

def grime(a,amount=1):
    m=a.head.rig['o'].data.materials[0]
    t=m.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    old=bs.inputs['Base Color'].links[0].from_socket
    xyz=newnode(t,'ShaderNodeTexCoord',(-2692,1553)).outputs['Object']
    def radius(center,scale,y):
        p=vectorop(t,'SUBTRACT',xyz,center,(-2438,y))
        v=vectorop(t,'MULTIPLY',p,scale,(-2212,y))
        n=newnode(t,'ShaderNodeVectorMath',(-2011,y));n.operation='LENGTH';t.links.new(v,n.inputs[0])
        return n.outputs['Value']
    # The broad patches and granular edges move with the head. The lips and nose stay clear.
    left=radius((-.051,-.061,.012),(66,24,117),2088)
    right=radius((.056,-.049,.009),(71,27,61),1806)
    forehead=radius((-.031,-.072,.074),(182,29,42),1498)
    broad=mathop(t,'MINIMUM',left,right,(-1756,2042))
    broad=mathop(t,'MINIMUM',broad,forehead,(-1546,1844))
    n1=variation(t,xyz,85,4.6,.647,(-2171,1148),.58)
    n2=variation(t,xyz,268,5,.79,(-2171,796),.26)
    dust=mathop(t,'MULTIPLY',n1,3.3,(-1828,1193))
    dust=mathop(t,'ADD',dust,mathop(t,'MULTIPLY',n2,2.8,(-1805,935)),(-1562,1188))
    v=mathop(t,'SUBTRACT',dust,broad,(-1331,1479))
    v=mathop(t,'MULTIPLY',v,.284,(-1123,1484))
    ash=ramp(t,v,[(.363,(0,)*3),(.533,(.096,)*3),(.708,(.439,)*3),(.789,(.56,)*3),(.953,(.93,)*3)],(-925,1507),'EASE')
    ratio=mathop(t,'MULTIPLY',ash,amount,(-665,1505))
    sand=ramp(t,n1,[(.223,'201815'),(.53,'392124'),(.652,'623523'),(.8,'623021')],(-879,1195))
    marked=blend(t,old,sand,ratio,(-368,1487))
    # Cool shadows under the eyes. A hint of pink at the edge of each eyelid.
    left=radius((-.033,-.061,.041),(41,16,69),2499)
    right=radius((.033,-.061,.041),(41,16,69),2831)
    radius_eye=mathop(t,'MINIMUM',left,right,(-1503,2499))
    moist=ramp(t,radius_eye,[(0,(.34,)*3),(.4,(.217,)*3),(1,(0,)*3)],(-1224,2326),'EASE')
    cheeks=blend(t,marked,'8e4c4d',moist,(-78,1555),'MULTIPLY')
    mottled=ramp(t,n2,[(.134,(.418,)*3),(.477,(.836,)*3),(.864,(1.249,)*3)],(-505,1961))
    rough=blend(t,cheeks,mottled,.27,(144,1509),'MULTIPLY')
    grade=newnode(t,'ShaderNodeGamma',(376,1559));grade.inputs[1].default_value=1.136
    t.links.new(rough,grade.inputs[0]);t.links.new(grade.outputs[0],bs.inputs['Base Color'])
    t.links.new(grade.outputs[0],bs.inputs['Emission Color'])
    socket(bs,'Coat Weight',.103);socket(bs,'Coat Roughness',.244)
    socket(bs,'Specular IOR Level',.284)
    texture=next((m for m in bpy.data.materials if m.name=='Skin • knuckles'),None)
    if texture and not texture.get('ash'):
        texture['ash']=1
        t=texture.node_tree;p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        co=next(n for n in t.nodes if n.type=='TEX_COORD').outputs['Object']
        x=variation(t,co,151.1,4.2,.72,(-860,-467),.387)
        dark=ramp(t,x,[(.086,'321d18'),(.349,'593f34'),(.397,'c1a59c'),(.519,'f0e1d6'),(.79,'fef7f1')],(-573,-443),'EASE')
        hue=blend(t,p.inputs['Base Color'].links[0].from_socket,dark,.326,(-108,497),'MULTIPLY')
        t.links.new(hue,p.inputs['Base Color'])

def creases(a,held):
    rig=a.head.rig
    neutral=face_surface(a)
    rig['brow'].value=.886
    sad=face_surface(a,held,1)
    rig['brow'].value=0;held.value=0
    keys=[]
    for s in (-1,1):
        for index in range(3):
            x0=.011+index*.0026
            alpha=.14 if index==2 else .194
            v=[];w=[];faces=[]
            for j in range(16):
                t=j/15
                x=(x0+.0036*sin(pi*t)-.0033*t)*s
                z=.052+.017*t+.001*index
                dx=.00071*(sin(pi*t)**.85+.033)
                for d in [-1,1]:
                    v.append(neutral(x,z,.00001))
                    w.append(sad(x+dx*d,z,.000167))
                if j:k=j*2;faces.append((k-2,k-1,k+1,k))
            col='392833' if index!=1 else 'bb9077'
            o=mesh('Bridge crease',v,faces,mat('Fold '+str(index),col,.81,alpha=alpha),a.face,smooth=True)
            o.visible_shadow=False
            keys.append(skey(o,'Contract',w))
    return keys

def sleeve_detail(a):
    jacket=a.torso.data.materials[0]
    lining=texcloth('Heather rib','292c33',.46,119)
    a.torso.scale=(1.019,1.013,1)
    # Gathered material drops into a V below the collarbone.
    for child in a.hood.root.children:child.hide_render=True
    cells=92
    pts=[]
    for d in np.linspace(0,1,22):
        for angle in angles(cells):
            front=cos(angle)
            side=sin(angle)
            x=side*(.099+.067*d-.019*d*d)
            wrap=(.141+.029*d)*front
            y=-wrap+.02*d+.026*(1-front*front)
            ridge=.015*cos(5.11*pi*d-.353*front+side)
            z=.546-.151*max(0,front)**2-.068*d-.024*front*d+.035*sin(d*pi)*(.7+.3*side)
            x+=side*ridge*.594
            z+=.011*sin(angle*4.573+6.14*d+.65)+.0031*cos(angle*7)+.008*(1-front)
            y-=front*ridge*.518
            pts.append((x,y,z))
    o=mesh('Cowl • gathered cloth',pts,grid(cells,22,True),jacket,a.body,smooth=True)
    thick(o,.007);subdiv(o,1)
    line('Collar • edge',pts[0:cells],.0041,lining,a.body,loop=True,bz=False)
    def inner(u,k):
        v=u*u
        return V((u*(.056+.043*k),-.126-.038*k+.074*v+.005*cos(4*u+11*k),
                 .469-.09*k+.025*v+.004*sin(6*u+.33)))
    yoke=mesh('Interior of collar',[inner(u,k)
                 for k in np.linspace(0,1,11) for u in np.linspace(-1,1,33)],grid(33,11),lining,a.body,smooth=True)
    thick(yoke,.004);subdiv(yoke,1)
    line('Inner hem',[inner(u,0) for u in np.linspace(-1,1,25)],.0044,lining,a.body,bz=False)
    for s in [-1,1]:
        line('Sleeve • stitch',[(s*.064,-.044,.497),(s*.138,-.057,.49),(s*.177,-.036,.466),
             (s*.197,-.034,.411)],.00214,'303238',a.body)
        line('Hood • welt',[(s*.0007,-.161,.393),(s*.025,-.154,.408),(s*.074,-.136,.448),(s*.133,-.065,.505),
              (s*.149,-.011,.529),(s*.126,.057,.544)],.0051,lining,a.body,radii=[.32,.95,1.123,1.059,.94,.91])
        ball('Eyelet',(s*.04,-.168,.438),(.009,.006,.009),mat('Crimp','414449',.271,.662),a.body)
        line('Cotton cord',[(s*.04,-.172,.445),(s*.034,-.178,.416),(s*.049,-.168,.308),
              (s*.063,-.158,.207)],.00332,lining,a.body)
        trouser=a.rig.objects['leg',s].data.materials[0]
        # Ribbed hems sit above the laces and overlap the lower leg through the entire pose.
        lathe('Trouser hem',[(.081,.043,.047),(.088,.048,.052),(.092,.048,.052),(.096,.049,.053),
              (.116,.049,.054),(.122,.052,.055),(.128,.051,.057),(.135,.047,.051),(.152,.044,.047)],
              trouser,a.shoes[s].root,rot=(-7,0,0),n=44,soft=2)
def grip(s,f):
    # Solved in phone space. Sign consistency matters for interpolated rotation.
    row=clasp_state(s,f)
    rot=Quaternion(row[3:7]).normalized()
    if rot.w<0:rot.negate()
    xyz=row[:3];curl=row[7:11]+[.47];spread=row[11]
    return V(xyz),Q(rot),curl,spread
