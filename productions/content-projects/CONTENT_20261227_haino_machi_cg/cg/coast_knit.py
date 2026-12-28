"""C24. Let the sleeve turn as the fist closes, then stretch the wool in the wind.

Displace the photographed side of the three-dimensional arm in the chest
frame. No camera-space surface or painted sleeves. Keep the two panels
stitched and the inner gusset clear. Use the same wrist and finger controls.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from look_back import *
from read_drape24 import project,OUT

def closure(pts):
    x,y,z=pts.T.copy()
    rib=cyc(z,.109,.023)
    gather=.143*rib*cyc(y,-.157,-.044)
    pts[:,1]*=1.-gather
    pts[:,0]*=1.-(.077+.027*cyc(x,-.154,.102))*rib
    loose=cyc(y,.021,.156)*cyc(z,.116,.018)
    pts[:,2]+=loose*(.0043*np.cos(31.*x+1.5)+.0021*np.sin(62*x))-.005*cyc(z,.093,.007)
    lift=.0117*np.sin(52.*x+z*15+1.47*np.cos(12.6*z))
    pts[:,1]+=cyc(y,.071,.14)*cyc(z,.376,.238)*cyc(z,.019,.132)*lift

def tighten(s):
    from dexterity import sculpt
    guide=DATA/'cloth_24_r65h.npz'
    state=np.load(guide)
    source=BUILD/'r65h'/'24.blend'
    assert sha(source)==state['sha']
    fingers=state['bones'][:,1].copy()
    f=np.arange(1,121)
    flex=cyc(f,5.,34.)*(.82+.18*cyc(f,99.,71.))
    for digit,values in enumerate([[-28,-39,-23],[-26,-36,-23],[-24,-35,-20],[-28,-41,-23],[-14,-4,-10]]):
        for part,value in enumerate(values):
            extra=[11.6,20.,10.] if digit!=4 else [4.1,3.9,6.9]
            angles=np.radians(value+extra[part]*flex)
            m=np.stack([np.array(Matrix.Rotation(angle,3,'X')) for angle in angles])
            B=fingers[:,digit,part,:3,:3]
            B[:]=B@m
    v,fs,mid,tags=sculpt(24,1,fingers,False)
    hand=s.objects['Glove and fingertip • L']
    assert len(hand.data.polygons)==len(fs) and len(v)==120
    assert np.max(abs(v[0]-read(hand.data.vertices)))<1e-5
    for block,values in zip(hand.data.shape_keys.key_blocks,v,strict=True):
        put_shape(block.data,values)
    hand.data.update()
    s['24 • finger joints']=sha(guide)
    for o in s.objects:
        if o.hide_render:continue
        if o.name.startswith(('Hem • folded over','Pocket hem','Kangaroo pocket')):
            shape(o,closure)
def motion(s):
    u=np.load(OUT/'motion.npz')
    assert u['scene']==sha(BUILD/'gale07'/'24.blend') and u['input']==sha(OUT/'gale07.npz')
    assert u['measure']==sha(DATA/'look_back02'/'profile.npz')
    field=u['table'];camera=u['camera']
    assert field.shape==(120,1900) and len(camera)==120
    w=s.objects['L • wrist']
    o=s.objects['Raglan • fleece']
    assert o.parent.name=='Chest • pitch, roll, twist'
    original=np.load(DATA/'look_back02'/'clearance.npz')['wrist'][:,1]
    tr=[]
    for f in range(1,121):
        s.frame_set(f)
        R=np.array(w.parent.matrix_world.inverted()@o.parent.matrix_world)
        assert np.max(abs(R@original[f-1]-np.array(w.matrix_local)))<1.e-4
        tr.append(R)
    s.frame_set(1)
    # The hand hangs open at first, then turns in towards the thigh. Use the
    # recording's turn and settle to place the small lift of the knuckles.
    j=np.arange(1,121)
    bend=cyc(j,4,33)*cyc(j,90,53)
    wave=cyc(j,39,69)*cyc(j,102,76)
    lift=cyc(j,9,35)*cyc(j,91,48)
    shift=cyc(j,67.,42.)
    delta=np.stack([.0041+.0011*lift+.0051*cyc(j,19.,2.),.0116-.0131*wave+.021*shift,.003+.0089*lift+.0047*wave],axis=-1)
    turn=-.264-.297*bend-.091*cyc(j,72,81)
    m=np.stack([np.array(Matrix.Rotation(a,4,'Y')) for a in turn])
    after=original@m
    after[:,:3,3]+=delta
    keypose(w,np.stack(tr)@after)
    s.frame_set(1)
    # The arm patch has 146 rings, starting at the neck. No changes to the
    # bottom of the shoulder and no movement across the wrist binding.
    rings=np.arange(146*48,292*48).reshape(146,48)
    k=np.arange(146)[:,None]
    assert len(o.data.shape_keys.key_blocks)==120
    def fit(p,f):
        P=camera[f]
        v=p[rings].copy()
        c=v.mean(axis=1,keepdims=True)
        r=v-c
        uv=project(P,v)
        # Horizontal camera differential normalized at each point. Keep the
        # correction in the plane normal to the upright body axis.
        screen=uv[...,0:1]/540.-1.
        grad=-(P[0,:2]-screen*P[3,:2])*540./(v@P[3,:3]+P[3,3])[...,None]
        d=grad/np.maximum(norm(grad)[...,None],1.)
        outer=np.sum(d*r[...,:2],axis=-1)
        side=cyc(outer,-.029,.041)
        ease=cyc(k,0.,9.)*cyc(k,127.,86.)
        hit=np.interp(uv[...,1],np.arange(1900),field[f])
        correction=np.clip(hit/norm(grad),-.016,.037)
        gain=(.96*side+.26*(1.-side)*cyc(k,9.,23.))
        loosen=.0022*cyc(k,9.,21.)*cyc(k,46.,23.)
        v[...,:2]+=d*(ease*(correction*gain+loosen*side))[...,None]
        # The gathers radiate from the armpit. Hold the folds with the arm
        # as the camera moves rather than generating a fresh pose each frame.
        angle=np.arctan2(r[:,:,1],r[:,:,0])
        dr=unitv(r)
        a=k+3.7*np.sin(angle+.27)+.93*np.sin(k*.29-2*angle)
        b=(.0022*np.sin(5*angle-.132*k)+.0019*np.cos(3*angle+.171*k))
        b*=cyc(k,9.,20.)*cyc(k,93.,51.)
        b+=.00167*np.sin(3.3*angle+76.2*v[:,:,1]+.612*k+.653*np.sin(.19*k+angle))*cyc(k,23.,47.)*cyc(k,89.,61.)
        b+=.0037*np.sin(.372*a+.006*k+1.21*np.sin(angle*2.3+.067*k))*cyc(k,56.,99.)*cyc(k,136.,111.)
        b+=.0037*np.cos(.467*a+.07*f/24.)*cyc(k,109.,121.)*cyc(k,139.,127.)
        b+=.0045*cyc(k,103.,119.)*cyc(k,141.,125.)
        v+=dr*(b*cyc(outer,-.032,.012))[...,None]
        v+=delta[f]*cyc(k,62.,110.)[...,None]
        for cut in range(3):
            a=np.pad(v,((4,4),(0,0),(0,0)),mode='edge')
            smooth=sum(a[i:i+146] for i in range(9))/9
            v+=.72*cyc(k,91,107)[...,None]*cyc(k,135,115)[...,None]*(smooth-v)
        p[rings]=v
        # The elastic turns in at the hip. Fold material over the waistband and
        # preserve a tighter lower edge. Do not deform the opposite sleeve.
        torso=p[292*48:]
        x,y,z=torso.T.copy()
        band=cyc(y,.021,.119)*cyc(z,.162,.078)*cyc(abs(x),.181,.081)
        drape=.0069*np.exp(-((z-.083-.006*np.cos(x*49.))/.0126)**2)
        roll=.00289*np.cos(121*z+3.7*np.sin(16.*x))
        torso[:,1]+=band*(drape+roll-.009*cyc(z,.079,.037))
        closure(torso)
        # Fold the inner flap up inside the elastic. The waist starts after
        # the two 13 by 59 knitted chest panels. Keep the turn a few mm deep.
        inside=torso[2*13*59:2*13*59+11*144].reshape(11,144,3)
        inside[:10,:,:2]+=(inside[10:11,:,:2]-inside[:10,:,:2])*.791
        inside[:10,:,2]+=.0048*cyc(np.arange(10)[:,None],9.,0.)
        return p
    for f,block in enumerate(o.data.shape_keys.key_blocks):
        a=fit(read(block.data),f)
        if f==0:put_shape(o.data.vertices,a)
        put_shape(block.data,a)
    o.data.update()
    s['24 • projected sleeve guide']=sha(OUT/'motion.npz')

def lighter(s):
    for key in ('Pullover • diagonal knit','Rib • double layer','Raised seam • hem'):
        m=bpy.data.materials[key]
        for nd in m.node_tree.nodes:
            if nd.type=='BUMP':
                nd.inputs['Strength'].default_value*=.284
            if nd.type=='VECTOR_MATH' and nd.operation=='SCALE':
                nd.inputs['Scale'].default_value*=.861
            if nd.type=='VALTORGB':
                ramp=nd.color_ramp.elements
                middle=(np.array(ramp[0].color)+np.array(ramp[-1].color))*.5
                for k in ramp:
                    k.color=tuple(middle+.537*(np.array(k.color)-middle))
        socket(principal(m),'Sheen Weight',.041)
        socket(principal(m),'Specular IOR Level',.189)
    # Let the neck show above the folded binding. The sewn edges and their
    # piping follow a single, smooth bend toward the back.
    for o in s.objects:
        if o.hide_render:continue
        if o.name.startswith(('Hood • slack and returned','Turned hood • hem','Overlocked seam','Cowl •')):
            def fold(p):
                x,y,z=p.T.copy()
                g=cyc(z,.401,.548)
                p[:,2]-=g*(.0142+.0132*cyc(y,-.018,.11)+.00387*np.sin(x*22.1))
                p[:,1]+=g*(.017*cyc(y,.009,.131)+.0032*np.cos(x*26.))
                p[:,0]*=1.-.0621*g
                p[:,2]+=.0192*cyc(z,.451,.292)*cyc(y,.081,.172)
            shape(o,fold)

def silhouette(s):
    for o in s.objects:
        if o.hide_render or not o.name.startswith(('Swirl • ','Parting • return')):continue
        blocks=o.data.shape_keys.key_blocks
        base=read(blocks[0].data)
        for block in list(blocks)[1:]:
            p=read(block.data)
            if o.name.startswith('Swirl'):
                j=int(o.name.split(' • ')[-1])
                q=(j+.43)/19.
                h=np.array([-.768,.64,0])
                sign=int(o.name.split(' • ')[1])
                t=np.linspace(0.,1.,25)[None,:,None,None]
                v=p.reshape(-1,25,2,3)
                # Coherent, irregular locks instead of a uniform comb.
                amt=.0047+.0155*np.sin(3.87*j+sign)+.006*np.cos(1.641*j)+.0083*q
                w=v.mean((0,2),keepdims=True)
                v+=.382*cyc(t,.32,.914)*(w-v)
                v+=h*amt*sign*cyc(t,.028,.881)
                v[:,:,:,2]+=(.0091*np.sin(4.81*j+.63*sign)+.0068)*cyc(t,.111,.933)[...,0]
            else:
                v=p.reshape(-1,31,2,3)
                v[:,:,:,2]+=.0043*cyc(np.linspace(0.,1.,31)[None,:,None],.0,.86)
                v[:,:,:,0]+=np.linspace(-.013,.012,len(v))[:,None,None]*np.linspace(0.,1.,31)[None,:,None]**2
            # Widen the ribbon at the root and taper it to the tip.
            a=p.reshape(-1,2,3)
            a+=.478*(a-a.mean(1,keepdims=True))
            put_shape(block.data,p)
        o.data.update()

def build(tag):
    src=BUILD/'gale07'/'24.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    assert s['version']=='gale07'
    Set.N=120;Set.shot=24;Set.group=s.collection
    motion(s);lighter(s);silhouette(s);tighten(s)
    s['version']=tag;s['previous']=sha(src)
    configure(s,1080,48,'cpu')
    save(s,BUILD/tag/'24.blend')
if __name__=='__main__':
    tag=sys.argv[-1]
    assert tag.isalnum()
    build(tag)
