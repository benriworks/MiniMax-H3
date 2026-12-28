"""Stationary diagram reflected in the operator's real curved visor.
Blender traces the reflection vector to the luminous wall opposite the actor.
The procedural map is authored once in metres. It contains no moving image.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
import numpy as np
from math import pi,sin,cos
BANK=STORE/'Source'/VERSION/'Performance'/'visor'
# World origin of the lower-left corner, panel size.
plane=(-2.661,-5.459,-.258)
length=2.538

def draw(version):
    import cv2 as cv
    cv.setNumThreads(3)
    count=3000
    root=BANK/version
    root.mkdir(parents=True,exist_ok=False)
    target=root/'plant.png'
    rng=np.random.default_rng(76239)
    canvas=np.zeros((count,count,3),np.uint8)
    def points(p):
        q=(np.array(p)+[1.291,1.802])*(count/length)
        return np.int32(np.round(q*[1,-1]+[0,count-1]))
    def trace(p,c,w=2):
        cv.polylines(canvas,[points(p)],False,c,w,cv.LINE_AA)
    def area(p,c):
        cv.fillPoly(canvas,[points(p)],c,cv.LINE_AA)
    def back(x,z,w,h,c):
        area([(x,z),(x+w,z),(x+w,z+h),(x,z+h)],c)
    def tint(k):return (int(52*k),int(191*k),int(96*k))
    def location(turn,r):
        return (-.053+r*np.cos(turn)*1.39+.053*r*np.sin(turn),-.014+r*np.sin(turn)*.877+.049*r*np.cos(turn))
    # Routes reflected from the same service chart as the one on the wall.
    back(-.592,-.308,1.122,.617,(1,6,3))
    trace([(-.471,-.277),(.431,-.277),(.431,.225),(-.471,.225),(-.471,-.277)],tint(.263),2)
    for i in range(193):
        angle=rng.uniform(.0,2*pi)
        r=rng.uniform(.058,.431)
        j=np.stack([np.linspace(r,r+rng.uniform(.026,.102),7),np.full(7,angle)],1)
        j[:3,1]+=np.linspace(.0,-.063,3)
        j[3:,1]-=.063
        trace([location(t,u) for u,t in j],tint(rng.uniform(.419,.94)),int(rng.integers(1,4)))
    for j,r in enumerate((.067,.128,.184,.269,.337)):
        ts=np.linspace(.0,pi*2,216)
        t=r*(1.+.032*np.cos(5.*ts+.673*j)+.025*np.sin(7.*ts))
        p=np.column_stack(location(ts,t))
        trace(p,tint(1.231-.093*j),5 if j in (1,3) else 3)
    for i in range(12):
        angle=i*pi/6.+rng.uniform(-.123,.083)
        k=np.linspace(.011,rng.uniform(.244,.428),19)
        turn=angle+.079*np.sin(k*16.+i*.692)+k*.092
        trace(np.column_stack(location(turn,k)),tint(rng.uniform(.923,1.26)),int(rng.integers(4,8)))
    for k in range(314):
        x,z=rng.uniform([-.491,-.272],[.418,.223])
        dx=.014*rng.uniform(.6,2.9)
        dz=.009*rng.uniform(.8,2.4)
        trace([(x,z),(x+dx,z+.001),(x+dx,z+dz),(x+dx*1.411,z+dz)],tint(rng.uniform(.24,.714)),2+k%2)
    # A pair of irregular reservoirs and a trunk canal.
    p=np.array([[.032,.022],[.109,.011],[.181,-.069],[.22,-.041],[.266,-.086],[.31,-.049],[.416,-.033]])
    trace(p,(41,159,137),19)
    for k,(x,z) in enumerate(((.243,-.149),(.374,.027),(-.283,.101))):
        t=np.linspace(0,pi*2,42)
        q=.052+.0133*np.sin(t*5+k*1.31)+.0137*np.cos(t*3.)
        area(np.column_stack([x+1.19*q*np.sin(t),z+q*.613*np.cos(t)]),(16,141,116))
    # The lamp is below a curved bezel beneath the map. A second
    # reflector bends around the unlit switches at the front edge.
    shelf=np.linspace(-.671,.683,80)
    ztop=-.272+.029*np.cos(7.*shelf)-.049*shelf*shelf
    zlow=-.838+.027*shelf+.021*np.sin(shelf*4.31)*np.cos(11.*shelf)
    def shape(x,a,b,c):
        v=np.stack([x,a],axis=1)
        w=np.stack([x,b],axis=1)
        area(np.vstack([v,w[::-1]]),c)
    shape(shelf,ztop-.013,zlow-.052,(82,94,34))
    shape(shelf,ztop-.026,zlow,(145,168,43))
    shape(shelf,ztop-.052,zlow+.053,(158,180,41))
    shape(shelf,ztop-.058,zlow+.141,(163,183,47))
    trace(np.column_stack([shelf,zlow+.041]),(188,211,79),14)
    for dx in [-.653,.46,.567]:
        trace([(dx,-.249),(dx+.057,-.847)],(124,147,58),5)
    trace([(.376,-.412),(.406,-.407),(.459,-.723)],(229,223,169),4)
    for x in (-1.047,.903):
        back(x,-.117,.073,.636,(35,54,49))
        back(x,-.876,.062,.508,(15,31,38))
        trace([(x-.063,0.),(x-.062,.46)],(44,70,81),7)
    # Mild spread on the plexiglass, without baking in the camera angle.
    col=canvas.astype('f')
    out=.552*cv.GaussianBlur(col,(0,0),1.13)+.316*cv.GaussianBlur(col,(0,0),6.013)
    small=cv.resize(col,(600,600),interpolation=cv.INTER_AREA)
    out+=.29*cv.resize(cv.GaussianBlur(small,(0,0),6.73),(count,count))
    assert cv.imwrite(str(target),np.uint8(np.clip(out+.5,0.,255.))[:,:,::-1],[cv.IMWRITE_PNG_COMPRESSION,6])
    jput(root/'plant.json',dict(image=sha(target),origin=plane,size_m=length,version=cv.__version__))
    print('Chart',sha(target),flush=True)

def attach(s,version):
    from cvplayer import hide,newnode,subdiv,socket,color
    import bpy
    root=BANK/version
    image=root/'plant.png'
    record=jget(root/'plant.json')
    assert sha(image)==record['image'] and list(plane)==record['origin'] and length==record['size_m']
    for o in s.objects:
        if o.name.startswith(('Supply map • glint','Reflected control panel','Acrylic • reflected edge')):hide(o)
    eye=s.objects['Wraparound lens']
    if not len(eye.modifiers):subdiv(eye,2)
    glass=eye.active_material
    tree=glass.node_tree
    bs=next(q for q in tree.nodes if q.type=='BSDF_PRINCIPLED')
    alpha=bs.inputs['Alpha']
    img=bpy.data.images.load(str(image),check_existing=True)
    img.colorspace_settings.name='Non-Color';img.pack()
    def con(q,p):
        if hasattr(q,'is_output'):tree.links.new(q,p)
        else:p.default_value=q
    def vec(kind,a,b,x,y):
        node=newnode(tree,'ShaderNodeVectorMath',(x,y))
        node.operation=kind
        con(a,node.inputs[0]);con(b,node.inputs[1])
        return node.outputs['Value' if kind in ('DOT_PRODUCT','DISTANCE') else 'Vector']
    def math(kind,a,b,x,y):
        node=newnode(tree,'ShaderNodeMath',(x,y))
        node.operation=kind
        con(a,node.inputs[0]);con(b,node.inputs[1])
        return node.outputs[0]
    # Intersection of P+tR with the wall plane in world space.
    surf=newnode(tree,'ShaderNodeNewGeometry',(-3029,-741))
    incoming=vec('MULTIPLY',surf.outputs['Incoming'],(-1.,-1.,-1.),-2775,-904)
    ray=vec('REFLECT',incoming,surf.outputs['Normal'],-2502,-791)
    p=vec('SUBTRACT',surf.outputs['Position'],plane,-2672,-506)
    t=vec('DOT_PRODUCT',p,(0.,1.,0.),-2337,-441)
    vy=vec('DOT_PRODUCT',ray,(0.,-1.,0.),-2318,-904)
    vy=math('MAXIMUM',vy,.001,-2101,-886)
    depth=math('DIVIDE',t,vy,-1879,-879)
    d=vec('MULTIPLY',ray,depth,-1697,-807)
    q=vec('ADD',p,d,-1481,-657)
    matrix=newnode(tree,'ShaderNodeSeparateXYZ',(-1213,-617))
    tree.links.new(q,matrix.inputs[0])
    uv=newnode(tree,'ShaderNodeCombineXYZ',(-1031,-696))
    tree.links.new(matrix.outputs['X'],uv.inputs['X'])
    tree.links.new(matrix.outputs['Z'],uv.inputs['Y'])
    pos=vec('MULTIPLY',uv.outputs[0],(1./length,1./length,0.),-835,-681)
    tex=newnode(tree,'ShaderNodeTexImage',(-606,-932))
    tex.image=img
    tex.extension='CLIP'
    tree.links.new(pos,tex.inputs[0])
    # Occlusion by the raised black glove. Three tapered lobes share one
    # articulated control. Its timing follows the knuckles at the front panel.
    hand=newnode(tree,'ShaderNodeVectorMath',(-345,-1555))
    hand.operation='SUBTRACT'
    tree.links.new(uv.outputs[0],hand.inputs[0])
    position=hand.inputs[1]
    for frame,x,z in ((1,-1.66,-1.07),(54,-1.63,-.987),(61,-1.094,-.916),
            (69,-.641,-.837),(79,-.302,-.702),(88,-.258,-.628),
            (97,-.238,-.616),(103,-.236,-.613),(110,-.303,-.602),
            (116,-.458,-.535),(120,-.521,-.583)):
        position.default_value=(x+1.291,z+1.802,0.)
        position.keyframe_insert(data_path='default_value',frame=frame)
    mask=None
    def capsule(x0,z0,x1,z1,r,i):
        x=x1-x0;z=z1-z0
        row=-1793-314*i
        p=vec('SUBTRACT',hand.outputs[0],(x0,z0,0.),-94,row)
        u=vec('DOT_PRODUCT',p,(x/(x*x+z*z),z/(x*x+z*z),0.),135,row)
        a=math('MULTIPLY',u,1.,338,row)
        a.node.use_clamp=True
        v=vec('MULTIPLY',(x,z,0.),a,552,row)
        dist=vec('DISTANCE',p,v,773,row)
        rate=math('SUBTRACT',dist,r,998,row)
        m=math('MULTIPLY',rate,25.741,1212,row)
        m.node.use_clamp=True
        return m
    for i,bone in enumerate([(-.631,-.119,-.172,-.018,.159),(-.244,-.07,.114,.093,.0492),
                              (-.184,.007,.047,.124,.043),(-.123,-.093,.103,.006,.0441)]):
        weight=capsule(*bone,i)
        mask=weight if mask is None else math('MINIMUM',weight,mask,1432,-1809-323*i)
    amount=math('ADD',.046,math('MULTIPLY',mask,.954,1662,-1900),1866,-2041)
    rgb=vec('MULTIPLY',tex.outputs[0],amount,2092,-1966)
    value=vec('DOT_PRODUCT',rgb,(.194,.637,.169),-296,-931)
    opacity=math('MULTIPLY',value,.413,-107,-864)
    con(math('ADD',opacity,.092,74,-941),alpha)
    con(rgb,bs.inputs['Emission Color'])
    socket(bs,'Emission Strength',3.314*2.**(-s.view_settings.exposure))
    socket(bs,'Specular IOR Level',.352)
    socket(bs,'Roughness',.142)
    socket(bs,'Base Color',color('a2a8ab'))
    socket(bs,'Metallic',.086)
    eye['reflection']='Service wall, plane intersection in world coordinates'

if __name__=='__main__':draw(sys.argv[1])
