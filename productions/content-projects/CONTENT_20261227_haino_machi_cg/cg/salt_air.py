"""C24. Matte indigo, wind under the hood and the hanging wrist."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from coast_knit import *
from atmos import blend

def dye(s):
    source=OUT/'knit.npz'
    vals=np.load(source)
    assert vals['original']==SOURCE_SHA and vals['scene']==sha(BUILD/'mist04'/'24.blend')
    ref,old=[vals[k] for k in ('ref','before')]
    ratio=np.median((ref+2.)/(old+2.),0)
    aim=np.median(ratio[2:6],axis=0)
    ink=np.clip(np.mean(aim)**1.56,.278,.528)
    print('Shirt reference',np.round(aim,3),'gain',round(ink,3),flush=True)
    o=s.objects['Raglan • fleece']
    # At the shoulder, skylight leaves a softer highlight than on the arm.
    attr=o.data.attributes.new(name='Overcast • upper arm',type='FLOAT',domain='POINT')
    pt=read(o.data.vertices)
    k=np.arange(146*48*2).reshape(2,146,48)
    m=np.full(len(pt),.114,'f')
    m[k]=cyc(pt[k,2],.361,.501)*.917
    m[k[:,117:]]+=.089
    attr.data.foreach_set('value',m)
    o.data.update()
    for name,power in [('Wool • shoulder seam',1.),('Pullover • diagonal knit',1.65),
                       ('Rib • double layer',1.014),('Raised seam • hem',1.077)]:
        mat0=bpy.data.materials[name]
        t=mat0.node_tree
        bs=principal(mat0)
        socket(bs,'Sheen Weight',.0131*power)
        socket(bs,'Specular IOR Level',.091*power)
        socket(bs,'Emission Strength',.0781*power)
        d=tuple(ink*power*np.array([.913,1.017,1.109]))
        if name.startswith('Wool'):
            high=newnode(t,'ShaderNodeAttribute',(-1458,-1890))
            high.attribute_name=attr.name
            d=blend(t,d,tuple(np.array(d)*1.64),high.outputs['Fac'],(-942,-1916))
        base=bs.inputs['Base Color']
        t.links.new(blend(t,base.links[0].from_socket,d,1.,(-328,-1842),'MULTIPLY'),base)
        for n in t.nodes:
            if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY' and n.inputs[0].is_linked and not n.inputs[2].is_linked:
                n.inputs[2].default_value=(.634,.652,.665,1.)
            if n.type=='BUMP' and n.inputs['Distance'].default_value>.0024:
                socket(n,'Distance',.00068)
    s['24 • dye reference']=sha(source)

def returning(s):
    for o in s.objects:
        if not o.hide_render and o.name.startswith(('Hood • slack and returned','Turned hood • hem','Overlocked seam','Cowl •')):
            def hood(p):
                x,y,z=p.T.copy()
                mid=cyc(y,.006,.154)
                low=cyc(z,.479,.298)
                top=cyc(z,.397,.522)
                # Lift the free flap with the wind. Allow a soft vertical fold
                # around the hood's centre seam and the high roll at the nape.
                p[:,2]+=mid*low*(.059+.011*np.sin(24.*x+.33)+.004*np.cos(52.*x))
                p[:,1]-=mid*low*.011
                p[:,2]+=top*(.014+.015*cyc(x,-.062,.117))
                p[:,1]+=mid*(.0063*np.cos(43.*x+29.*z)-.017*cyc(z,.388,.503))
                p[:,0]*=1.-.12*low*mid
                fall=cyc(z,.541,.375)*cyc(z,.294,.396)
                p[:,2]+=mid*fall*(.039*cyc(x,-.014,.093)-.021*cyc(x,.012,-.13))
                p[:,1]+=mid*fall*.0132*np.sin(37.*x+37.*z)
            shape(o,hood)

def tail(s):
    def hem(p):
        x,y,z=p.T.copy()
        w=cyc(z,.101,.016)
        p[:,0]*=1.-.043*w
        p[:,1]*=1.-.063*w*cyc(y,.022,.086)
        p[:,2]+=(.0012+.005*cyc(y,.033,.129))*w*(.579+.421*np.sin(.886+41.*x))
    for o in s.objects:
        if not o.hide_render and o.name.startswith(('Hem • folded over','Pocket hem','Kangaroo pocket')):
            shape(o,hem)
    return hem

def knuckles(s):
    from dexterity import sculpt
    state=np.load(DATA/'cloth_24_r65h.npz')
    fingers=state['bones'][:,1].copy()
    f=np.arange(1,121)
    r=np.load(OUT/'hand_area.npz')
    assert r['digit']==sha(OUT/'hold.npz') and r['source']==SOURCE_SHA
    area=r['ref'][:,4]
    visible=np.isfinite(area)
    assert visible.sum()>=100
    open_area=np.median(area[:8])
    area=np.interp(f,f[visible],area[visible])
    unroll=np.convolve(np.pad(area,(7,7),mode='edge'),np.hanning(15)/7.,'valid')
    grip=cyc(unroll/open_area,.987,.411)
    gain=cyc(f,1.,29.)*(.84+.16*cyc(f,98.,71.))
    for digit,values in enumerate([[-28,-39,-23],[-26,-36,-23],[-24,-35,-20],[-28,-41,-23],[-14,-4,-10]]):
        for part,value in enumerate(values):
            extra=[11.,21.,10.] if digit!=4 else [4.1,3.9,6.9]
            bend=[9.,13.,8.] if digit!=4 else [-3.7,-2.4,3.]
            angles=np.radians(value+extra[part]*gain+bend[part]*grip)
            m=np.stack([np.array(Matrix.Rotation(angle,3,'X')) for angle in angles])
            B=fingers[:,digit,part,:3,:3]
            B[:]=B@m
    v,fs,mid,tags=sculpt(24,1,fingers,False)
    # Redistribute compressed skin on the palm side of each bent joint.
    # The nail, dorsal ridge and fingertip retain their original silhouette.
    for index in range(4):
        rows=np.flatnonzero(tags==index).reshape(-1,12)
        for joint in (11,22):
            local=rows[joint-5:joint+6]
            active=local[1:-1]
            for _ in range(5):
                p=v[:,active]
                q=(v[:,local[:-2]]+v[:,local[2:]])*.5
                v[:,active]=p+(.76*grip[:,None,None,None])*(q-p)
    hand=s.objects['Glove and fingertip • L']
    assert len(hand.data.polygons)==len(fs) and len(v)==120
    assert np.max(abs(v[0]-read(hand.data.vertices)))<1.e-5
    for block,values in zip(hand.data.shape_keys.key_blocks,v,strict=True):
        put_shape(block.data,values)
    hand.data.update()
    for o in s.objects:
        if o.hide_render or not o.name.startswith('Long cuff') or not o.parent.name.startswith('L'):continue
        def drape(p):
            x,y,z=p.T.copy()
            u=cyc(.64*x+.79*z,-.006,.031)*cyc(-y,.001,.038)
            p[:,1]-=.0241*u
            p[:,0]*=1.+.039*u
            p[:,0]+=.0051*cyc(x,.025,.04)*cyc(-y,.006,.035)
            p[:,2]*=1.+.061*u
        shape(o,drape)
    s['24 • cuff']=sha(OUT/'hand_area.npz')

def elbow(s):
    # The wrist rotates as the fist closes. The inner cuff remains attached
    # to the wrist. Hold the upper arm fixed, including the measured sleeve.
    o=s.objects['Raglan • fleece']
    w=s.objects['L • wrist']
    mats=[];frames=[];rel=[]
    for f in range(1,121):
        s.frame_set(f)
        A=o.parent.matrix_world.inverted()@w.matrix_world
        frames.append(np.array(A))
        rel.append(np.asarray(w.parent.matrix_world.inverted()@o.parent.matrix_world))
    j=np.arange(1,121)
    add=cyc(j,1,26)*cyc(j,110,82)
    pos=np.stack([.0064+.0021*add,.0039+.0071*add,.0038+.0079*add],-1)
    m=np.stack([np.array(Matrix.Rotation(t,4,'Y')) for t in .013-.083*add])
    after=np.stack(frames)@m
    after[:,:3,3]+=pos
    keypose(w,np.stack(rel)@after)
    s.frame_set(1)
    rings=np.arange(146*48,292*48).reshape(146,48)
    k=np.arange(146)[:,None]
    alter=tail(s)
    for f,block in enumerate(o.data.shape_keys.key_blocks):
        p=read(block.data)
        v=p[rings]
        tip=v-v.mean(1,keepdims=True)
        phi=np.arctan2(tip[...,1],tip[...,0])
        # Fine folds hold to the lower sleeve and drift around the wrist.
        ripple=(.00284*np.sin(.428*k+1.23*np.sin(2*phi+.06*k))+.00303*np.cos(.29*k+2.1*phi))
        ripple*=cyc(k,91,113)*cyc(k,145,126)
        v+=unitv(tip)*ripple[:,:,None]
        v+=pos[f]*cyc(k,86.,137.)[...,None]
        p[rings]=v
        alter(p[292*48:])
        if f==0:put_shape(o.data.vertices,p)
        put_shape(block.data,p)
    o.data.update()

def build(tag):
    src=BUILD/'mist04'/'24.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    assert s['version']=='mist04'
    Set.N=120;Set.shot=24;Set.group=s.collection
    s.frame_set(1)
    dye(s)
    returning(s)
    knuckles(s)
    elbow(s)
    s.frame_set(1)
    s['version']=tag;s['previous']=sha(src)
    configure(s,1080,48,'cpu')
    save(s,BUILD/tag/'24.blend')
if __name__=='__main__':
    tag=sys.argv[-1]
    assert tag.isalnum()
    build(tag)
