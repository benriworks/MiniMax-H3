"""Anatomical response around brow, eye socket and deep lid closure during grief."""
from cvplayer import *

def fit_lids(a,v):
    a.shut=[]
    if a.n==29:
        from amber import aperture
        aperture(a,v)
    for eye,(up,down) in enumerate(EYES):
        u=np.array(up[1:-1])
        d=np.array(down[1:-1])
        # Matched aperture from the lens, including occlusion by the nasal bridge.
        uv=a.project(v)
        height=norm(uv[:,up[4]]-uv[:,down[4]])
        width=norm(uv[:,up[0]]-uv[:,up[-1]])
        ratio=height/np.maximum(1.,width)
        shutter=cyc(ratio,.149,.057)
        if a.n==22:shutter=np.maximum(shutter,cyc(a.age,100,108))
        if a.n in (28,34,33):shutter*=.771
        if a.n==4:shutter=np.maximum(shutter,cyc(a.age,89.4,81.4))
        if a.n in (9,11):shutter*=.389
        if a.n==29:shutter*=0
        if a.n==9:
            # In profile the detector follows the shadow in the socket.
            # Two observed downcasts: shouldering the load, then finding
            # the split buckle by touch. Reopen sharply on the second turn.
            t=a.age
            blink=cyc(t,9.,12.)*(1.-cyc(t,40.,47.))
            tuck=cyc(t,51.,57.)*(1.-cyc(t,93.,96.))
            shut=cyc(t,62.,70.)*(1.-cyc(t,92.,95.))
            shutter=np.maximum(shutter,.891*blink+.693*tuck+.247*shut)
        amount=shutter*.923
        if a.n in (7,35,22,26,32):
            # The landmark runs inside the dark root of the lashes. Narrow by
            # the measured thickness of that line at the projected scale.
            extra=({7:.081,22:.033,35:.069,26:.104,32:.09})[a.n]
            if a.n==7 and eye==1:extra=.144
            amount+=extra*(1.-shutter)
        if a.n==4:
            amount+=.084*(1.-shutter)
        if a.n==9:
            amount+=.106*(1.-shutter)
        offset=(v[:,d]-v[:,u])*amount[:,None,None]
        v[:,u]+=.711*offset
        v[:,d]-=.289*offset
        a.shut.append(shutter)
def batch(a,tag,path,direction,width,colors,rng):
    length=path.shape[2]
    angle=width[None,:,None,None]*direction
    fall=np.linspace(0.,1.,length)[None,None,:,None]
    angle=angle*(1.-fall**1.47)*(.769+.291*cyc(fall,.0,.186))
    v=np.stack([path-angle,path+angle],3)
    ids=np.arange(path.shape[1]*length*2).reshape(path.shape[1],length,2)
    fs=np.stack([ids[:,:-1,0],ids[:,:-1,1],ids[:,1:,1],ids[:,1:,0]],2).reshape(-1,4)
    region=np.repeat(rng.choice(len(colors),len(ids),p=[.53,.367,.103]),length-1)
    g=surface(tag,v,fs,colors,a.skull,mid=region,step=2)
    g.visible_shadow=False
    return g
def brow_action(a):
    if a.n not in (4,7,9,22,28,29,30,31,32,34,35,26,13):return
    rng=np.random.default_rng(42704)
    high=([70,63,105,66,107],[300,293,334,296,336])
    low=([46,53,52,65,55],[276,283,282,295,285])
    pigment=['151418','211815','3d3029'] if not a.doctor else ['49392a','625045','9e8667']
    colors=[mat('Brow • '+c,c,.615,.022) for c in pigment]
    dark=[mat('Lash • '+c,c,.515,.018) for c in ('130d0f','1e1511','432724')]
    for j,sg in enumerate((-1,1)):
        name='RL'[j]
        cnt=329 if a.n in (7,35,29) else 199
        outer=curve(a.live[:,high[j]],181)
        lower=curve(a.live[:,low[j]],181)
        # Sparse tapered ends; upright hairs inside the brow and horizontal
        # fibres at its arch. The scar interrupts the left-side arch.
        u=rng.random(cnt)**.894
        v=np.clip(rng.normal(.386,.267,cnt),-.057,.915)
        rise=.21+.548*cyc(u,.186,1.05)
        if a.n==29:rise*=.631
        v2=np.clip(v+rise+rng.normal(.0,.113,cnt),.122,1.144)
        span=rng.uniform(.049,.176,cnt)*(1.-cyc(u,.741,1.023)*.819)
        if a.n==29:span*=1.236
        idx=np.clip(np.int32(u*180),0,180)
        tip=np.clip(np.int32((u-span)*180),0,180)
        begin=lower[:,idx]+(outer[:,idx]-lower[:,idx])*v[None,:,None]
        end=lower[:,tip]+(outer[:,tip]-lower[:,tip])*v2[None,:,None]
        t=np.linspace(0.,1.,6)[None,None,:,None]
        lift=(.739+rng.random(cnt)*.533)[None,:,None,None]
        vec=np.array([sg*.24,-1.,.082])
        hair=begin[:,:,None,:]+(end-begin)[:,:,None,:]*t
        hair+=vec*(.000961+(.00023+.000436*np.sin(t*pi))*lift)
        hair[:,:,:,2]+=.00084*np.sin(t[:,:,:,0]*pi)
        radius=rng.uniform(.000046,.000129,cnt)*(.39+.67*cyc(u,0.,.26))
        if a.n in (7,35,22,29) and j==0:
            radius*=.098+.902*cyc(abs(u-.364),.033,.087)
        if a.n==22:radius*=.872
        if a.n==35:radius*=.767
        if a.n==9:radius*=.711
        if a.n==29:radius*=.359
        direct=unitv(np.cross((end-begin),np.asarray([sg*.34,-1.,.33])))[:,:,None,:]
        batch(a,'Supercilium • '+name,hair,direct,radius,colors,rng)
        # A real lash begins within the tarsal rim and curls away from the eye.
        lashes=curve(a.eyes[j][0],173)
        count=113 if a.n in (7,22,35,29) else 73
        position=rng.uniform(.011,.913,count)
        path=lashes[:,np.int32(position*172)]
        radius=rng.uniform(.000032,.000102,count)
        length=rng.uniform(.00209,.00561,count)*(.317+.695*np.sin(pi*position**.71))
        grow=(.163+.497*(1.-position))+rng.normal(0,.128,count)
        depth=(.571+.331*np.sin(pi*position))*.957
        stroke=t[0,:,:,0]*length[:,None]
        ramp=cyc(t[0,:,:,0],0.,1.)
        brush=path[:,:,None,:]+np.stack([sg*grow[:,None]*stroke,-depth[:,None]*stroke,
            stroke*((.767*ramp-.212)+rng.normal(0,.047,count)[:,None])],2)
        brush[:,:,:,2]-=a.shut[j][:,None,None]*.816*stroke
        direction=unitv(np.cross(np.gradient(brush,axis=2),np.array([sg*.177,-.81,.514])))
        if a.n==29:
            # The upper lashes cast an uneven fine shadow over the surface
            # and partly occlude the strong white of the lower hemisphere.
            sweep=cyc(a.age,48,82)[:,None,None]
            bunch=.31+.69*np.maximum(0.,np.cos(position*49.+.731*j))[:,None]
            reach=.41+.42*bunch+.251*np.sin(position*173.11)[:,None]
            brush[:,:,:,2]-=stroke*(.699+.776*sweep*reach)
            brush[:,:,:,1]-=stroke*(.367+.176*sweep)
            brush[:,:,:,0]-=sg*stroke*(.157+.239*sweep)*np.sin(position*19)[:,None]
            radius*=.729+.728*bunch[:,0]
            direction=unitv(np.cross(np.gradient(brush,axis=2),np.array([sg*.177,-.81,.514])))
            lower=curve(a.eyes[j][1],173)[:,np.int32(position*172)]
            small=lower[:,:,None,:]+np.stack([sg*grow[:,None]*stroke*.671,-depth[:,None]*stroke*.631,
                  -stroke*(.587-.151*ramp)],2)
            small[:,:,:,2]-=.00059
            tangent=unitv(np.cross(np.gradient(small,axis=2),np.array([sg*.32,-.75,.232])))
            batch(a,'Tear rim lashes • '+name,small,tangent,radius*.437,dark,rng)
        batch(a,'Eyelashes • '+name,brush,direction,radius,dark,rng)
