"""Estimate shallow crease relief in a neutral coordinate system. Shots 33 / 34.

The caustic on the glasses, eyelid gap, iris, mouth cavity and hair are excluded.
An oblique shadow alone cannot give metric depth. Use the evidence as a guide to
the placement of folds. Height and width are art-directed in millimetres.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from config import *
import numpy as np
D=CACHE/'cast'
SWATCH=STORE/'Source'/VERSION/'Performance'
size=1152

def ease(x,a,b):
    j=np.clip((x-a)/(b-a),0.,1.)
    return j*j*(3.-2.*j)

def neutral():
    a,b=[np.load(D/f'wrap_{n}_r70c.npz')['base'] for n in (33,34)]
    assert np.allclose(a,b)
    x,y,z=a[:468].astype(float).T*1000.
    x=x*(1.+.385*ease(-y,72.,13.))
    return np.stack([x/224.+.5,(z-10.)/224.+.5],axis=-1)

def gather():
    import cv2 as cv
    cv.setNumThreads(3)
    tri=np.array(jget(SOURCE/'faces.json')['faces'],int)
    source=np.load(D/'wrap_34_r70c.npz')
    sub=jget(SWATCH/'pigment/34/selected.json')
    dst=neutral()*size-.5
    src=np.stack([source['uv'][s['frame']-1,:468].astype(float)-[s['x'],s['y']] for s in sub])
    weight=np.zeros((size,size),np.float32)
    coords=np.full((len(src),size,size,2),-1.,np.float32)
    for i,j,k in tri:
        a,b,c=dst[[i,j,k]]
        t=np.stack((b-a,c-a),axis=1)
        if abs(np.linalg.det(t))<.001:continue
        x1,y1=np.maximum(0,np.floor(np.minimum.reduce([a,b,c])).astype(int))
        x2,y2=np.minimum(size-1,np.ceil(np.maximum.reduce([a,b,c])).astype(int))
        u,v=np.meshgrid(np.arange(x1,x2+1),np.arange(y1,y2+1))
        flat=np.stack([u.ravel(),v.ravel()],axis=1)
        p=(flat-a)@np.linalg.inv(t).T
        inside=(p.min(1)>=-1e-6)&(p.sum(1)<=1.000001)
        if not inside.any():continue
        p=p[inside]
        px,py=flat[inside].T
        value=src[:,i:i+1]+(p[None]@(src[:,[j,k]]-src[:,i:i+1]))
        coords[:,py,px]=value
        weight[py,px]=1.
    def soft(z,sd):
        return cv.GaussianBlur(z,(0,0),sd,borderType=cv.BORDER_REFLECT)
    take=[]
    for a,s in zip(coords,sub):
        p=SWATCH/s['path']
        assert sha(p)==s['sha256']
        v=cv.imread(str(p),cv.IMREAD_COLOR)
        b,g,r=cv.split(v.astype(np.float32))
        intensity=np.log(17.+.258*r+.501*g+.241*b)
        # Remove broad colour and directional lighting before taking a
        # median across the three different orientations of the head.
        local=intensity-soft(intensity,7.0)
        single=cv.remap(local,a,None,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
        take.append(single)
    stack=np.stack(take)
    compact=np.median(stack,axis=0)
    support=ease(cv.distanceTransform(weight.astype('uint8'),cv.DIST_L2,5),8.,28.)
    w=soft(weight,15.)
    centered=soft(compact,3.8)-soft(compact,15.)*weight/np.maximum(.1,w)
    fine=soft(compact,2.)-soft(compact,6.7)
    x=(np.arange(size,dtype='f')+.5)*224./size-112.
    z=x[:,None]+10.
    y=x[None]
    y=np.abs(y+.019*z-.438)
    # Lower lid and crow's feet, smile lines below cheekbones, chin,
    # upper forehead and the pair of vertical lines over the nose.
    lower=ease(y,9.,19.)*ease(y,86.,68.)*ease(z,40.,33.)*ease(z,4.,17.)
    crease=ease(y,48.,57.)*ease(y,91.,71.)*ease(z,22.,30.)*ease(z,58.,46.)
    trough=ease(y,16.,22.)*ease(y,73.,51.)*ease(z,20.,3.)*ease(z,-66.,-39.)
    lip=ease(y,25.,44.)*ease(z,-5.,-18.)*ease(z,-58.,-37.)
    chin=ease(z,-43.,-54.)*ease(z,-78.,-63.)*ease(y,45.,18.)
    brow=ease(z,60.,69.)*ease(z,96.,85.)*ease(y,75.,36.)
    glabella=ease(y,19.,11.)*ease(z,42.,56.)*ease(z,84.,72.)
    mask=np.maximum.reduce([lower,crease,trough*(.25+.75*np.maximum(lip,ease(z,-20.,-4.))),chin*.51,brow,glabella*.748])
    deviations=np.std(stack,axis=0)
    score=support*mask*(.276+.724*ease(deviations,.237,.071))
    field=np.tanh(4.12*centered+1.138*fine)
    relief=soft(score*field,1.985)
    # Fill shallow gaps left between the three forehead samples. A folded
    # strip has a shaded furrow and a softer, broader lip above it.
    for k,(height,depth) in enumerate(((68.,.328),(73.63,.482),(81.48,.466),(88.8,.282))):
        arch=height-4.63*(x/52.)**2+.98*np.sin(.197*x+.663*k)+.73*np.sin(.387*x-1.743*k)
        v=z-arch
        mask=ease(abs(x),57.-k,31.-k)*ease(abs(x-4.),1.,6.+k)
        wave=.623+.344*np.cos(.116*x-1.87*k)+.107*np.cos(.441*x+.551*k)
        ridge=.723*np.exp(-((v-1.64)/1.651)**2)-np.exp(-((v+.28)/1.176)**2)
        relief+=mask*wave*depth*ridge*support
    for sign in (-1.,1.):
        x0=sign*(5.18+.228*(z-61.))+.861*np.cos(z*.464)+.561
        d=x[None]-x0
        relief+=(-.42*np.exp(-(d/1.264)**2)+.197*np.exp(-((d-2.31*sign)/1.376)**2))*ease(z,53.,62.)*ease(z,78.,67.)*support
    return np.clip(relief,-1.,1.),cv.__version__,sub

def bake(label):
    import cv2 as cv
    u,version,src=gather()
    p=SWATCH/'sculpt'/label
    p.mkdir(parents=True,exist_ok=False)
    target=p/'relief.png'
    assert np.isfinite(u).all()
    ok=cv.imwrite(str(target),np.uint16(np.round(32767.5*(1.+u[::-1]))),[cv.IMWRITE_PNG_COMPRESSION,5])
    assert ok and cv.imread(str(target),cv.IMREAD_UNCHANGED).dtype==np.uint16
    data=dict(source=[(s['frame'],s['sha256']) for s in src],texture=sha(target),
        kind='signed anatomical relief, midpoint 0.5',version=version,
        zones=np.percentile(u,[0,.1,1,5,50,95,99,99.9,100]).round(6).tolist())
    jput(p/'relief.json',data)
    print(data,flush=True)

def bind(s,label,amplitude,detail):
    import bpy
    p=SWATCH/'sculpt'/label
    target=p/'relief.png'
    assert sha(target)==jget(p/'relief.json')['texture']
    m=s.objects['Performance • skin']
    base=neutral()
    co=np.zeros((len(m.data.vertices),2),np.float32)
    co[:468]=base
    ix=0
    # Triangles were split at all three midpoints in dermal.facial_shell.
    for a,b,c in jget(SOURCE/'faces.json')['faces']:
        poly=m.data.polygons[4*ix+3]
        for midpoint,i,j in zip(poly.vertices,(a,b,c),(b,c,a)):
            co[midpoint]=(base[i]+base[j])*.5
        ix+=1
    idx=int(m['reconstructed_vertices'])
    assert (co[:idx]>0.).all() and (co[:idx]<1.).all()
    sub=m.modifiers['Silhouette']
    sub.levels=sub.render_levels=detail
    # Reserve an outer zero strip for the back, oral and eye inserts.
    for poly in m.data.polygons[3408:]:
        q=poly.vertices
        for i in q:
            if i>=idx and co[i,0]==0.:
                origins=[j for j in q if co[j,0]>0.]
                if origins:co[i]=co[origins].mean(0)
    layer=m.data.uv_layers.new(name='Relief • neutral')
    src=np.empty(len(m.data.loops),np.int32)
    m.data.loops.foreach_get('vertex_index',src)
    layer.data.foreach_set('uv',np.float32(co[src].ravel()))
    image=bpy.data.images.load(str(target),check_existing=True)
    image.colorspace_settings.name='Non-Color'
    image.pack()
    tex=bpy.data.textures.new('Crease relief',type='IMAGE')
    tex.image=image;tex.extension='EXTEND'
    group=m.vertex_groups.new(name='Expression lines')
    group.add(list(range(idx)),1.,'REPLACE')
    relief=m.modifiers.new('Compression around the eyes','DISPLACE')
    relief.texture=tex
    relief.texture_coords='UV'
    relief.uv_layer=layer.name
    relief.mid_level=.5
    relief.strength=.002*amplitude
    relief.vertex_group=group.name
    m['relief_bound_mm']=amplitude
    # Retain pores while reducing double shading across the broad creases.
    for node in m.data.materials[0].node_tree.nodes:
        if node.type=='BUMP' and node.inputs['Distance'].default_value>.002:
            node.inputs['Strength'].default_value*=.83
    # Shade the recessed wrinkles without imprinting a second freestanding
    # shadow on them. The albedo follows the very same UVs as the relief.
    tree=m.data.materials[0].node_tree
    bs=next(x for x in tree.nodes if x.type=='BSDF_PRINCIPLED')
    from cvplayer import newnode
    uv=newnode(tree,'ShaderNodeUVMap',(-1752,-1748))
    uv.uv_map=layer.name
    plate=newnode(tree,'ShaderNodeTexImage',(-1521,-1748))
    plate.image=image
    tree.links.new(uv.outputs[0],plate.inputs[0])
    hue=newnode(tree,'ShaderNodeValToRGB',(-1207,-1748))
    rr=hue.color_ramp
    for i,(h,r,g,b) in enumerate([(.19,.28,.239,.173),(.416,.93,.749,.632),(.493,1.029,.909,.893),(.753,1.261,1.112,.981)]):
        q=rr.elements[i] if i<2 else rr.elements.new(h)
        q.position=h
        q.color=(r,g,b,1.)
    tree.links.new(plate.outputs[0],hue.inputs[0])
    for socket,y in [('Base Color',-1406),('Emission Color',-1689)]:
        inlet=bs.inputs[socket]
        if not inlet.links:continue
        q=newnode(tree,'ShaderNodeMixRGB',(-655,y))
        q.blend_type='MULTIPLY'
        q.inputs[0].default_value=.652
        tree.links.new(inlet.links[0].from_socket,q.inputs[1])
        tree.links.new(hue.outputs[0],q.inputs[2])
        tree.links.new(q.outputs[0],inlet)
    return m

def optical(s,n):
    from cvplayer import Set,area,group,color,socket
    import bpy
    from mathutils import Vector
    from neckline import readco,writeco
    skull=s.objects['Reconstructed skull • OpenCV']
    shield=s.objects['Goggles']
    shield.delta_location.y-=.00216
    shield.delta_location.z+=.00474
    # Part the hair just above the lenses. The top rim compresses the
    # roots behind the strap as the long ends spring away at the temple.
    for o in skull.children_recursive:
        if o.type=='MESH' and o.parent.name.startswith('Salt & silver'):
            M=np.asarray(skull.matrix_world.inverted()@o.matrix_world)
            T=np.linalg.inv(M)
            for block in [o.data.vertices]+([q.data for q in o.data.shape_keys.key_blocks] if o.data.shape_keys else []):
                v=readco(block)
                p=v@M[:3,:3].T+M[:3,3]
                x,y,z=p.T
                fore=ease(-y,.017,.066)*ease(z,.031,.093)
                hold=ease(z,.171,.131)
                a=fore*hold
                shift=np.clip((.133-z),0.,.043)*a*ease(abs(x),.088,.037)
                z+=.398*shift
                y+=a*(.0094+.0101*ease(-y,.044,.101))
                cap=ease(z,.118,.177)
                x-=.0288*cap*ease(-y,-.061,.063)
                z-=.00164*cap
                x*=1.-.067*ease(abs(x),.026,.102)
                writeco(block,p@T[:3,:3].T+T[:3,3])
            o.data.update()
        if o.name.startswith(('Shield rim','Rear seal')):
            o.data.bevel_depth*=.528 if o.name.startswith('Rear') else .539
        if o.name.startswith('Shield rim'):
            bs=next(x for x in o.active_material.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
            socket(bs,'Base Color',color('a6adad'))
            socket(bs,'Roughness',.151)
            socket(bs,'Metallic',.192)
        if o.name.startswith('Wraparound lens'):
            bs=next(x for x in o.active_material.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
            socket(bs,'Base Color',color('829497'))
            socket(bs,'Alpha',.197)
            socket(bs,'Roughness',.216)
    from lens_return import reflect
    Set.group=s.collection;Set.scene=s;Set.shot=n;Set.N=s.frame_end
    with group('Goggles • acetate'):
        reflect(s,shield)
    for mat in s.objects['Enamel • arc'].data.materials:
        bs=next(x for x in mat.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
        mult=bs.inputs['Base Color'].links[0].from_node
        rgba=mult.inputs[2].default_value
        for i,c in enumerate([2.02,1.99,1.942]):rgba[i]*=c
    # Bounce from the stained smock back onto the underside of the jaw.
    t=s.objects['Neck • sternomastoid']
    mat=t.active_material
    bs=next(x for x in mat.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    bs.inputs['Emission Strength'].default_value*=1.684
    Set.group=s.collection;Set.scene=s;Set.shot=n;Set.N=s.frame_end
    linked=bpy.data.collections.new('Book light • lower face')
    for o in [t,s.objects['Performance • skin'],s.objects['Pinna • modelled R'],s.objects['Pinna • modelled L']]:
        linked.objects.link(o)
    with group('Floor return • jaw'):
        light=area('Book bounce',(-.312,-.241,-.158),(.0,.0,-.02),'edcda1',.911,.287,parent=skull)
        light.light_linking.receiver_collection=linked

def sculpt(shot,src,revision,label,amplitude,detail):
    import bpy
    from renderlib import save,configure
    n=int(shot)
    assert n in (33,34)
    path=BUILD/src/f'{n}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    s.frame_set(1)
    o=bind(s,label,float(amplitude),int(detail))
    optical(s,n)
    if n==34:
        from whiskers import add
        add(s,o)
    s['age_base']=src
    s['age_sha']=sha(path)
    s['version']=revision
    configure(s,1080,54,'cpu')
    save(s,BUILD/revision/f'{n}.blend')

if __name__=='__main__':
    if '--' in sys.argv:
        for item in sys.argv[sys.argv.index('--')+1:]:sculpt(*item.split(':'))
    else:bake(sys.argv[1])
