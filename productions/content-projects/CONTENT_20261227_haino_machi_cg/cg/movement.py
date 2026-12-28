"""Foot plants in ground space, retargeted shoulder rhythms from the local motion library."""
from actor import *
@lru_cache(None)
def takes():return jget(SOURCE/'motion.json')
def sample(clip,key,t):
    z=takes()[clip][key];data=z['data'];times=z['t']
    tt=times[-1]*(t%1)
    i=max(0,min(len(times)-2,int(np.searchsorted(times,tt))-1))
    k=sat((tt-times[i])/max(.0001,times[i+1]-times[i]))
    if key.endswith('translation'):
        x,y,z=mix(data[i],data[i+1],k)
        return V((x,-z,y))
    def quat(row):
        x,y,z,w=row
        return Quaternion((w,x,-z,y)).normalized()
    return quat(data[i]).slerp(quat(data[i+1]),k)
def gait(phase,run=False,stride=None,energy=1,lean=None,wide=1):
    # A full two-step cycle. The stance interval is linear in ground distance.
    name='12_GaitRun' if run else '11_GaitWalk'
    stride=stride or (2.49 if run else 1.14)
    hips=sample(name,'hips.translation',phase)
    hips.x*=energy; hips.z=HIP+(.844 if run else .927)*(hips.z-(.88 if run else .9))*energy
    hips.z-=.028 if run else .012
    q=sample(name,'hips.rotation',phase)
    twist=q@sample(name,'spine.rotation',phase)@sample(name,'chest.rotation',phase)
    torso=Q(((15 if run else 3) if lean is None else lean,0,0))@Quaternion().slerp(twist,.81*energy)
    feet={};arms={}
    for s in (-1,1):
        t=(phase+(0 if s==1 else .5))%1
        if run:
            y0=-.137*stride;end=.282
            if t<=end:
                y=y0+stride*t;ang=path(t,(0,-7),(.074,0),(.182,1),(end,36))
                h=shoe_raised(ang)
            else:
                y,h,ang=path(t,(end,(y0+stride*end,shoe_raised(36),36)),(.412,(.545,.278,74)),
                     (.533,(.349,.432,69)),(.662,(-.01,.372,48)),(.787,(-.411,.285,14)),(.919,(y0-.081,.093,-10)),(1,(y0,shoe_raised(-7),-7)))
        else:
            y0=-.259*stride;end=.592
            if t<=end:
                y=y0+stride*t;ang=path(t,(0,-13),(.076,0),(.37,0),(.478,9),(end,34))
                h=shoe_raised(ang)
            else:
                y,h,ang=path(t,(end,(y0+stride*end,shoe_raised(34),34)),(.643,(stride*.312,.147,46)),
                    (.736,(stride*.102,.126,33)),(.827,(-stride*.106,.079,8)),(.938,(y0-.023,.041,-10)),(1,(y0,shoe_raised(-13),-13)))
        x=s*wide*((.072 if run else .089)+.012*max(0,-cos(t*pi2)))
        feet[s]=((x,y,ANK+h),(ang,1.4*s*sin(t*pi2),s*(3 if run else 6)),(s*.097,-1,0))
        # Use the recorded swing, including the original arm asymmetry. Finish the wrist in IK.
        side='left' if s==1 else 'right'
        qa=torso@sample(name,side+'Shoulder.rotation',phase)@sample(name,side+'UpperArm.rotation',phase)
        qb=qa@sample(name,side+'LowerArm.rotation',phase)
        elbow=qa@V((s*.285,0,0));fore=qb@V((s*.255,0,0))
        swing=elbow+fore
        target=hips+torso@V((s*.175,0,.431))
        if run:
            prog=cos(pi2*(t+.107))
            hand=V((s*(.246+.032*prog),-.135+.385*prog,1.132-.252*prog))
            hand=V(mix(hand,target+swing,.235))
            wrist=fingers_along((-.18*s,-.825+.43*prog,-.156-.72*prog),(s,0,.04))
            pole=(s*.352,.75,-1.)
        else:
            hand=target+V(mix(V((s*.053,-.091,-.501)),swing,energy))
            hand.x=s*max(.214,s*hand.x)
            wrist=Q((78+20*cos(pi2*t),-3*s,84*s))
            pole=(s*.56,1,-.27)
        arms[s]=(hand,wrist,.69 if run else .22,.095,pole)
    return dict(hip=hips,torso=torso,arms=arms,feet=feet)
def blend_limb(a,b,t):
    if t<=0:return a
    if t>=1:return b
    seq=[V(mix(a[0],b[0],t)),interp(a[1],b[1],t)]
    for j in range(2,min(len(a),len(b))):
        x,y=a[j],b[j]
        if isinstance(x,(tuple,list)) and isinstance(y,(int,float)):y=[y]*len(x)
        if isinstance(y,(tuple,list)) and isinstance(x,(int,float)):x=[x]*len(y)
        seq.append(mix(x,y,t))
    return tuple(seq)
def blend_gait(a,b,t):
    return dict(hip=V(mix(a['hip'],b['hip'],t)),torso=interp(a['torso'],b['torso'],t),
                arms={s:blend_limb(a['arms'][s],b['arms'][s],t) for s in (-1,1)},
                feet={s:blend_limb(a['feet'][s],b['feet'][s],t) for s in (-1,1)})
def loose(s,x=None,h=.797):
    return ((s*(x or .238),-.094,h),relaxed(s),.198,.195,(.4*s,1,-.54))
def stance(w=.12):
    return {s:((s*w,.0,ANK),(0,0,6*s),(s*.11,-1,0)) for s in [-1,1]}
def neutral(w=.12):
    return dict(hip=(0,0,HIP),torso=(0,0,0),feet=stance(w),arms={s:loose(s) for s in (-1,1)})
def mark(text,t):
    Set.scene.timeline_markers.new(text,frame=round(t*24)+1)
def sway(t,k=1.0):
    return V((.005*sin(2.3*t)+.0008*cos(11*t),.006*sin(2.6*t+2),.0038*cos(1.6*t)+.0009*sin(9*t)))*k
