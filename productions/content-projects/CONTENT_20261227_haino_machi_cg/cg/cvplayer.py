"""Rebuild the filmed performance as deformed facial geometry in the 3-D rig.

Run with --factory-startup and --disable-autoexec. Inputs are local author-owned
shots and data computed off-line. No callbacks or plug-ins are needed for playback.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from stage import *
from renderlib import configure,save
from read_performance import person

DATA=CACHE/'cast'
ACTOR=STORE/'Source'/VERSION/'Performance'
EYES=[([33,246,161,160,159,158,157,173,133],[33,7,163,144,145,153,154,155,133]),
      ([263,466,388,387,386,385,384,398,362],[263,249,390,373,374,380,381,382,362])]
TOP=[78,191,80,81,82,13,312,311,310,415,308]
BOTTOM=[78,95,88,178,87,14,317,402,318,324,308]
EDGE=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
MASKED=(25,26,29,31,32,35)
def cyc(t,a,b):
    h=np.clip((t-a)/(b-a),0,1)
    return h*h*(3-2*h)
def norm(p):return np.linalg.norm(p,axis=-1)
def unitv(p):return p/np.maximum(norm(p)[...,None],1e-8)
def transform(T,p):
    return np.einsum('fij,fkj->fki',T[:,:3,:3],p)+T[:,None,:3,3]
def curve(p,num):
    r=len(p[0]);t=np.linspace(0,r-1,num);j=np.clip(t.astype(int),0,r-2)
    a,b,c,d=p[:,np.maximum(0,j-1)],p[:,j],p[:,j+1],p[:,np.minimum(r-1,j+2)]
    h=(t-j)[None,:,None]
    return b+.5*h*((c-a)+h*((2*a-5*b+4*c-d)+h*(3*b-3*c+d-a)))
def keypose(o,matrix):
    o.rotation_mode='QUATERNION'
    last=None
    for f,m in enumerate(matrix,1):
        p,q,sc=Matrix(m).decompose()
        if last is not None:q.make_compatible(last)
        put(o,f,p,q,sc)
        last=q.copy()
def morph(o,co,step=1):
    assert np.isfinite(co).all() and co.shape[1]==len(o.data.vertices),(o.name,co.shape)
    o.shape_key_add(name='Neutral • f001')
    keys=[]
    times=sorted(set([*range(1,len(co)+1,step),len(co)]))
    for j,f in enumerate(times[1:],1):
        k=o.shape_key_add(name=f'Acting · {f:03}',from_mix=False)
        k.data.foreach_set('co',np.asarray(co[f-1],dtype='f').ravel())
        for t in times[j-1:j+2]:
            k.value=float(t==f)
            key(k,t,'value')
        keys.append(k)
    return o

def surface(name,co,fs,m,r,uv=None,mid=None,level=0,step=1):
    co=co.reshape(len(co),-1,3)
    o=mesh(name,co[0],fs,m,r,uv=uv,smooth=True,mid=mid)
    if level:subdiv(o,level)
    return morph(o,co,step)
def trace(name,path,radius,mat0,root,level=0,k=6):
    # Continuous swept tube with a roll-stable local frame.
    axis=unitv(np.gradient(path,axis=1))
    a=unitv(np.cross(axis,[0,1,0]))
    b=np.cross(axis,a)
    angles=np.arange(k)*2*pi/k
    r=radius if np.isscalar(radius) else np.broadcast_to(radius,path.shape[:-1])[:,:,None,None]
    points=path[:,:,None,:]+r*(a[:,:,None,:]*np.cos(angles)[:,None]+b[:,:,None,:]*np.sin(angles)[:,None])
    d=surface(name,points,grid(k,path.shape[1],True),mat0,root,level=level)
    return d
def on(p,k):return p[:,k:k+1]
def hide(o):
    o.hide_render=True
    o.hide_set(True)
    for b in o.children_recursive:b.hide_render=True;b.hide_set(True)
class Character:
    def __init__(self,shot,tag=None,source=None):
        self.n=shot
        self.person=person(shot)
        if source is None and shot==9:source=DATA/'wrap_09_refit.npz'
        if source is None and shot==24:source=DATA/'wrap_24_back.npz'
        if source is None and shot==28:source=DATA/'wrap_28_r69i.npz'
        if source is None and shot in (33,34):source=DATA/f'wrap_{shot:02d}_r70c.npz'
        if source is None and shot in (31,32):source=DATA/f'wrap_{shot:02d}_focus3.npz'
        if source is None and shot in (16,11,18):source=DATA/f'wrap_{shot:02d}_safe.npz'
        self.actor=source if source else DATA/f'wrap_{shot:02d}.npz'
        with np.load(self.actor,allow_pickle=False) as z:self.data={k:z[k] for k in z.files}
        d=self.data
        tag=tag or str(d['tag'])
        scene=BUILD/tag/f'{shot:02d}.blend'
        assert sha(scene)==str(d['sha']),('Different take',scene)
        bpy.ops.wm.open_mainfile(filepath=str(scene),load_ui=False,use_scripts=False)
        s=Set.scene=self.s=bpy.context.scene
        Set.N=self.N=s.frame_end
        Set.group=s.collection;Set.shot=shot
        s.frame_set(1)
        self.old=s.objects['Expression | '+self.person]
        self.head=self.old.parent
        self.xyz=d['xyz'].copy()
        self.base=d['base']
        self.proj=d['view']
        # The PnP solve is ill-conditioned in depth for long lenses. Intersect
        # the optical axis with the neck plane rather than translating the head
        # along it. The compensating *uniform* metric correction is projection-invariant.
        t0=d['film']
        v=self.proj[:,:3,3]
        mag=(t0[:,:3,3]*v).sum(1)/(v*v).sum(1)
        self.proj[:,:3]*=mag[:,None,None]
        d['trans']=np.linalg.inv(t0)@self.proj
        self.undone=np.linalg.inv(self.proj)
        self.lens=d['lens'];self.c=d['center']
        self.uv=d['uv'];self.iris=d['iris']
        self.rng=random.Random(2753)
        self.input=tag
        self.origin=scene
        self.age=np.arange(1,self.N+1)
        self.gain=2.**(-float(s.view_settings.exposure))
        self.expos=float(s.view_settings.exposure)
        self.masked=shot in MASKED
        self.doctor=self.person=='doctor'
        if self.doctor:
            readings=DATA/f'chemist_{shot:02d}.npz'
            with np.load(readings) as f:self.silver={k:f[k] for k in f.files}
        assert self.N==len(self.xyz)
    def camera(self,p):
        return transform(self.proj,p)
    def project(self,p):
        v=self.camera(p)
        return self.c[:,None,:]+v[:,:,:2]*self.lens[:,None,None]/v[:,:,2:]
    def unproject(self,xy,z):
        view=np.concatenate([(xy-self.c[:,None,:])*z[:,:,None]/self.lens[:,None,None],z[:,:,None]],axis=2)
        return transform(self.undone,view)
    def rebind(self):
        if self.data.get('fit_camera',False):
            lens=self.s.camera.data
            assert lens.sensor_fit=='VERTICAL'
            for f,((cx,cy),fl) in enumerate(zip(self.c,self.lens),1):
                lens.shift_x=(540.-float(cx))/1920.
                lens.shift_y=(float(cy)-960.)/1920.
                lens.lens=float(fl)*lens.sensor_height/1920.
                key(lens,f,'lens','shift_x','shift_y')
            self.s.frame_set(1)
        # The old performance is kept on a hidden mesh for editing/reference.
        # Hair anchors, ears and worn apparatus inherit the refined skull motion.
        frame=self.head;items=list(frame.children)
        skull=self.skull=empty('Reconstructed skull • OpenCV',parent=frame)
        keypose(skull,self.data['trans'])
        for o in items:
            if self.n==7 and o.name.startswith('Lock crossing'):
                hide(o)
            elif o.name.startswith(('Bite','Gaze ','Lash','Expression |','Lacrimal','Worry','Tear','Glabella','Bridge crease',
                    'Pin light','Lift of the inner','Waterline','Wet ','Lowered gaze','Old crease','Old scar','Tension crease',
                    'Individual eyebrow','Forehead wrinkle','Moist edge','Damped path','Light through','Moving light',
                    'Thin glistening','Liquid rim','Falling tear')):
                hide(o)
            else:o.parent=skull
        skull['measurement']='OpenCV '+str(self.data['opencvd'])
        skull['source_shot']=self.n
        skull['template_frame_count']=self.N
    def build(self):
        with group('Character • performance capture'):
            self.rebind()
            from dermal import facial_shell
            from ocular import eyes
            from phoneme import mouth
            facial_shell(self)
            eyes(self)
            from expression import brow_action
            brow_action(self)
            if self.masked:
                from respirator_fit import fit
                fit(self)
            if self.n in (24,25):
                from silhouette import pixie
                pixie(self)
            elif self.person=='nagi':
                from groom_close import flight
                flight(self)
            if not self.masked:mouth(self)
            from anatomical import pinna,neck
            from tear_shape import droplets
            pinna(self)
            neck(self)
            droplets(self)
            if self.doctor:
                from chemist import outfit
                outfit(self)
                if self.n==28:
                    from doctorhands import glove
                    glove(self)
                elif self.n in (30,33,34):
                    from gloved_performance import make
                    make(self)
            if self.n in (31,32):
                from kneecap import damp
                damp(self)
            if self.n in (24,25,26):
                from windcoat import jacket
                jacket(self)
            if self.n==18:
                from sprint import race
                race(self)
            if self.n==19:
                from broadcast import dress
                dress(self)
            if self.n==4:
                from pullback import remove_hood
                remove_hood(self)
            if self.n in (8,9,11,13):
                from road import dress
                dress(self)
            if self.n in (16,):
                from escape_coat import folds
                folds(self)
            if self.n in (7,22,35):
                from bespoke import fit_costume
                fit_costume(self)
            self.s.frame_set(1)
    def write(self,tag,spp):
        s=self.s
        s['underlying_scene']=self.input
        s['version']=tag
        s['actor_fit']=sha(self.actor)
        s['actor_type']='3D camera solve and local deformation • OpenCV'
        configure(s,1080,spp,'cpu')
        save(s,BUILD/tag/f'{self.n:02d}.blend')
def rebuild(args):
    for spec in args:
        n,tag,spp=spec.split(':')
        print('REBUILD',n,tag,flush=True)
        start=time.perf_counter()
        a=Character(int(n))
        a.edition=tag
        a.build()
        a.write(tag,int(spp))
        print('NEW CAST',n,tag,'sec',round(time.perf_counter()-start,3),flush=True)
if __name__=='__main__':rebuild(sys.argv[sys.argv.index('--')+1:])
