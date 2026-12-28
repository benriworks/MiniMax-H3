"""One-piece raglan on the roof after the rain. Keep the hand and waist fastenings."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from look_back import *

def rib(p):
    x,y,z=p.T.copy()
    # The folded edge rests a little above the top of the trousers.
    p[:,2]+=.0491*cyc(z,.224,-.03)
    edge=cyc(z,.054,-.022)
    extra=.033*cyc(-x,.039,.141)*cyc(-z,.036,.074)
    p[:,:2]*=(1.+edge*(.021-.016*cyc(y,-.023,.106)+extra))[:,None]
    p[:,0]-=.0121*cyc(x,.115,.169)*cyc(z,.112,.024)

def wrist_fit(v,wrist,j):
    # Smoothly turn the last rows towards the palm. Hold the edge of
    # the ribbing deep inside the outer sleeve. Preserve circumference
    # on the wrist side, where the author's tube had closed its end.
    u=np.linalg.inv(wrist[:,j])
    region=v[:,-31:].copy()
    p=np.einsum('fij,fabj->fabi',u[:,:3,:3],region)+u[:,None,None,:3,3]
    k=np.arange(31)[None,:,None]
    t=cyc(k,.0,28.)
    base=p[:,:24].copy()
    # The last, interior rows of the old shape close into the palm.
    # End the pattern earlier, centered around the cuff instead.
    select=np.interp(np.arange(31),[0,9,18,30],[0.,9.,16.,22.8])
    lo=select.astype(int)
    q=base[:,lo]+(base[:,lo+1]-base[:,lo])*(select-lo)[None,:,None,None]
    c=q.mean(2,keepdims=True)
    d=q-c
    angle=np.arctan2(d[:,:,:,2],d[:,:,:,0])
    blend=cyc(k,2.,26.)
    rad=.0468-.0023*t+.00157*np.sin(6.23*angle+.216*k)+.0012*np.sin(k*.68+2.*angle)
    q[:,:,:,0]+=blend*(rad*np.cos(angle)-q[:,:,:,0])
    q[:,:,:,2]+=blend*(rad*np.sin(angle)-q[:,:,:,2])
    q[:,:,:,1]+=blend*(.0121+.068*(1.-k/30.)-q[:,:,:,1]+.0021*np.cos(3.*angle))
    v[:,-31:]=np.einsum('fij,fabj->fabi',wrist[:,j,:3,:3],q)+wrist[:,j,None,None,:3,3]

def tailor(pos,darts,stem,loads):
    X,Y,Z=pos.transpose(2,0,1)
    m=np.load(DATA/'look_back02'/'clearance.npz')
    assert m['src']==sha(BUILD/'gale01'/'24.blend')
    wrist=m['wrist']
    # Smoothly return the upper side seam to the
    # underside of each shoulder. The material gathers around the ribbing.
    field=np.ones((1,pos.shape[1]),np.float32)
    for tube in darts:
        field[:,tube]=cyc(np.arange(len(tube)),32,0)[:,None]
    center=cyc(Y,.001,.078)*cyc(Z,.039,.114)*cyc(Z,.459,.356)*field
    drape=np.cos(63.*X+6.371*Z+1.4*np.sin(11.3*Z-14.*X))
    yoke=np.sin(17.4*X+48.26*Z+1.62*np.sin(27.*X+.64))
    Y+=center*(.00387*drape+.00381*yoke+.0071)
    # Shape the shoulder cap with the torso. Direct the seam under the
    # hood and along the front of the arm, away from the camera.
    edge=cyc(np.abs(X),.102,.202)*cyc(Z,.269,.463)
    Z-=.0167*edge
    X-=np.sign(X)*.0151*edge
    basis=pos[:,stem].copy()
    rib(basis.reshape(-1,3))
    pos[:,stem]=basis
    for j,tube in enumerate(darts):
        v=pos[:,tube]
        width=len(tube)
        c=v.mean(axis=2)
        k=np.arange(width)[None,:,None]
        gain=cyc(k,21.,0.)*.38+cyc(k,6.,14.)*cyc(k,39.,22.)*.62
        axis=np.pad(v,((0,0),(3,3),(0,0),(0,0)),mode='edge')
        soft=sum(axis[:,d:d+width] for d in range(7))/7.
        v+=.561*gain[...,None]*(soft-v)
        r=unitv(v-c[:,:,None,:])
        fold=.0041*np.sin(5.*np.arctan2(r[:,:,:,1],r[:,:,:,0])+k*.27)
        v+=r*(fold*cyc(k,3.,20.)*cyc(k,74.,21.))[...,None]
        if j:
            # Retain an oval cross-section against the side of the jumper.
            d=cyc(k,53.,105.)*cyc(k,139.,102.)
            v[:,:,:,0]+=.0091*d
            v[:,:,:,1]-=.0069*d
        wrist_fit(v,wrist,j)
        if j:
            x,y,z=v.transpose(3,0,1,2)
            height=cyc(z,.171,.06)*cyc(z,-.063,-.019)
            radial=np.sqrt(x*x+(1.176*y)**2)
            gap=.2055-radial
            x+=height*.523*(gap+np.hypot(.0071,gap))
            # Reduce the abrupt dip where the sleeve is inside the cuff.
            for _ in range(4):
                pad=np.pad(v,((0,0),(6,6),(0,0),(0,0)),mode='edge')
                relaxed=sum(pad[:,i:i+len(tube)] for i in range(13))/13.
                mask=cyc(k,72.,121.)*cyc(k,145.,122.)
                v+=.78*mask[:,:,:,None]*(relaxed-v)
        pos[:,tube]=v

def chest(s):
    from raglan import layout
    path=DATA/'cloth_take24_gale01.npz'
    with np.load(path) as u:
        assert u['sha']==sha(BUILD/'gale01'/'24.blend')
        p,fs,ids,panels,_=layout(u,lookout=True)
    torso=s.objects['Pullover • shaped back']
    parent=torso.parent
    layers=[s.objects['Fleece • folds '+str(i)] for i in (-1,1)]
    fabrics=list(layers[0].data.materials)
    for o in [torso,*layers]:hide(o)
    for o in list(parent.children):
        if o.name.startswith('Pullover • side seam'):hide(o)
        if o.name.startswith(('Hem • folded over','Kangaroo pocket','Pocket hem','Piping')) and not o.hide_render:shape(o,rib)
    fabrics.append(bpy.data.materials['Rib • double layer'])
    ids=np.where((np.asarray(ids)==1)&(np.asarray(panels)==0),len(fabrics)-1,np.asarray(ids))
    garment=surface('Raglan • fleece',p,fs.tolist(),fabrics,parent,mid=ids,level=1)
    attr=garment.data.attributes.new(name='Panel id',type='INT',domain='FACE')
    attr.data.foreach_set('value',np.int32(panels))
    garment.data.update()
    print('JUMPER',p.shape,fs.shape,flush=True)
    s['Jumper guide']=sha(path)
    s['Wrist guide']=sha(DATA/'look_back02'/'clearance.npz')

def cuffs(s):
    for o in s.objects:
        if o.hide_render:continue
        if o.name.startswith(('Cargo trousers •','Stitch • leg')):
            def roll(p):
                # Ease the trousers inside the waistband without enlarging
                # the visible hem. Carry both rows of stitching with it.
                gain=cyc(p[:,2],.213,.042)
                p[:,0]*=1.-.223*gain
                p[:,1]*=1.-.173*gain
            shape(o,roll)
        if not o.name.startswith('Long cuff'):continue
        def stretch(p):
            x,y,z=p.T.copy()
            tip=cyc(-y,-.02,.032)
            p[:,0]+=.143*x*tip
            p[:,1]+=(.0131 if o.parent.name.startswith('R') else .0073)*tip
            if o.parent.name.startswith('R'):
                p[:,1]+=.012*cyc(-x,.013,.038)*tip
            p[:,2]+=.211*z*tip
        shape(o,stretch)

def sweep(s):
    folder=DATA/'look_back02'
    v=np.load(folder/'gust.npz')
    assert v['source']==sha(folder/'profile.npz')
    u=np.load(folder/'profile.npz')
    ref=u['master'];prior=u['prior']
    # Each side lifts at a slightly different moment. Follow the extension
    # beyond the first silhouette at the temple, plus one curl on top.
    frames=np.arange(1,121)
    side=[prior[:,2]-ref[:,2],ref[:,3]-prior[:,3]]
    rise=np.clip((ref[:,1]-ref[:,0]-8.)/43.,0.,1.)
    base=s.objects['Pixie • crown to ear']
    mats=list(s.objects['Pixie • 1'].data.materials)
    for o in list(base.children):
        if o.name.startswith(('Lift • lock ','Gust • flyaways')):hide(o)
    rng=np.random.default_rng(77514)
    # A narrow arc at the parting, several locks at the ear and temple.
    # Twist the tufts in depth as they lift from the scalp.
    h=np.array([-.768,.640,.0])
    d=np.array([.640,.768,.0])
    count=0
    for g,sign in enumerate((-1,1)):
        gust=np.clip((side[g]-3.)/(24. if g==0 else 27.),0.,1.19)
        power=(.73*gust+.27*v['strength'])*cyc(frames,98,106)
        power=np.convolve(np.pad(power,(1,1),mode='edge'),[.169,.662,.169],mode='valid')
        for j in range(19):
            n=59+(j%4)*7
            count+=n
            q=(j+.34+.137*np.sin(j*6.731))/19.
            t=np.linspace(0.,1.,25)[None,:]
            rnd=lambda u:rng.normal(0.,u,(n,1))
            offset=.025*np.sin(j*3.721+sign*.91)+rnd(.0067)
            start=.044+q*.967
            angle=start+t*(.67-.197*q)+rnd(.046)
            L=np.sin(angle)*(.098+.0071*np.sin(t*np.pi)+rnd(.00243))
            lift=.118*np.cos(angle)+.0051*np.sin(np.pi*t)+rnd(.00273)
            drift=offset+.0062*np.cos(7.3*t+j*1.374)+.007*t
            P=(L*sign)[:,:,None]*h+drift[:,:,None]*d+[.0,.011,.039]
            P[:,:,2]+=lift
            tone=rng.choice(7,n,p=[.221,.192,.203,.156,.114,.076,.038])
            rad=rng.uniform(.000131,.000471,(n,1))*(.91-.621*t)*(1.-t**5.41)
            obj=fibre_field('Swirl • '+str(sign)+' • '+str(j),base,P,rad,mats,tone,shadow=False)
            obj.shape_key_add(name='Sheathed')
            # Embed roots just below the layer of finer hairs.
            keyblock=obj.shape_key_add(name='Raised')
            keyblock.slider_max=1.19
            vtx=read(obj.data.vertices).reshape(n,len(t[0]),2,3)
            phase=j*2.61+sign*1.77
            u0=(.071+.051*np.sin(2.09*q)+.0133*np.sin(phase)+rnd(.00611))
            dz=.108-.089*q**1.5+.0087*np.sin(phase+1.004)+rnd(.00618)
            r0=np.sin(start)*.097
            diff=(u0-r0)*t**1.047+r0-L
            delta=h*sign*diff[:,:,None]
            delta+=d*(.0121*np.sin(phase+t*3.21)*t+rnd(.0031)*t)[:,:,None]
            crest=.0157-.0077*q+.0023*np.cos(phase)
            slope=(np.cos(start)*.118*(1.-t)+dz*t+crest*np.sin(t*np.pi)
                   +(.00377+rnd(.00167))*np.sin(6.37*t+phase)*t)
            delta[:,:,2]+=slope-lift
            vtx+=delta[:,:,None,:]*cyc(t,.0,.334)[:,:,None,None]
            put_shape(keyblock.data,vtx)
            for f,amp in enumerate(power,1):
                target=.711*amp+.294*cyc(f,102.,109.)+.038
                target*=.947+.129*np.sin(phase+f*.606)+.082*np.cos(f*.887+3.*q)
                keyblock.value=min(1.176,target)
                key(keyblock,f,'value')
    # A curved forelock springs up, then folds to the left.
    n=113
    t=np.linspace(0.,1.,31)[None,:]
    phase=rng.normal(0.,.351,(n,1))
    along=t*(-.058+rnd(.0039))+.004+phase*.011
    deep=.0023*np.sin(6.*t+phase)+rnd(.00412)
    z=.144+.0194*np.sin(t*3.21)-.0063*t+rnd(.0016)
    p=along[:,:,None]*h+deep[:,:,None]*d+[.0,.012,.0]
    p[:,:,2]+=z
    rad=rng.uniform(.000089,.000313,(n,1))*(1.-t**1.618)
    o=fibre_field('Parting • return',base,p,rad,mats,rng.integers(0,5,n),shadow=False)
    o.shape_key_add(name='Rest')
    k0=o.shape_key_add(name='Arch')
    k1=o.shape_key_add(name='Tip left')
    raw=read(o.data.vertices).reshape(n,-1,2,3)
    for keyblock,dx,dz in [(k0,.017*(1.-np.cos(t*np.pi))+.011*np.sin(t*5.3),
                           .051*t+.0181*np.sin(np.pi*t)),
                          (k1,-.038*t+.007*np.sin(np.pi*t),.059*t+.0073*np.sin(4.77*t))]:
        vtx=raw.copy()
        delta=h*(dx+.003*np.sin(6.8*t+phase)*t-along)[:,:,None]
        delta[:,:,2]+=.146+dz-z+.0037*phase*t
        vtx+=delta[:,:,None,:]*cyc(t,.0,.35)[:,:,None,None]
        put_shape(keyblock.data,vtx)
    for f,a in enumerate(rise,1):
        flow=cyc(f,114,119)
        for k,rate in [(k0,1.-flow),(k1,flow)]:
            k.value=rate*(.11+.89*a)*cyc(f,98,111)
            key(k,f,'value')
    print('GUST',count+n,flush=True)

def breeze(s):
    for o in s.objects:
        if o.hide_render:continue
        if o.name.startswith('Cowl • folded throat'):
            o.data.bevel_depth*=.301
    # Turn the binding under the outer lip and let one side hang lower.
    for o in list(s.objects):
        if o.hide_render:continue
        if o.name.startswith('Turned hood • hem'):
            if o.name.endswith(('.002','.003','.004')):hide(o);continue
            o.data.bevel_depth*=.73
        if o.name.startswith(('Hood • slack and returned','Turned hood • hem','Overlocked seam')):
            def turn(p):
                x,y,z=p.T.copy()
                crest=cyc(z,.441,.516)*cyc(y,.035,.158)
                p[:,2]-=.0197*crest*cyc(x,-.12,.092)+.0031*np.sin(x*41.+2.)*crest
                p[:,2]-=.028*cyc(z,.407,.307)*cyc(y,.066,.164)
                p[:,1]+=.0047*np.sin(27.*x+32.*z)*cyc(y,.074,.151)
            shape(o,turn)
    sweep(s)
    s.camera.data.dof.aperture_fstop=5.37

def build(tag):
    src=BUILD/'gale01'/'24.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    assert s['version']=='gale01'
    Set.N=120;Set.shot=24;Set.group=s.collection
    s.frame_set(1)
    chest(s);cuffs(s);breeze(s)
    s['version']=tag;s['previous']=sha(src)
    configure(s,1080,44,'cpu')
    save(s,BUILD/tag/'24.blend')
if __name__=='__main__':
    tag=sys.argv[-1]
    assert tag.isalnum()
    build(tag)
