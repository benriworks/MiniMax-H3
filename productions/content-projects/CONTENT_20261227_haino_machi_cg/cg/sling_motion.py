"""Choreograph the bag as it moves from the condenser to the wearer's back.
Paths are solved offline. No constraint, tracking or physics plug-in is required
to open or animate the delivered shot.
"""
from sling_pose import *
from scipy.spatial.transform import Slerp
from thread_elbows import through,align

def mix(a,b,u):return a*(1-u)+b*u
def ease(a,x,y):
    t=np.clip((a-x)/(y-x),0,1)
    return t*t*(3-2*t)
def slerp(a,b,u):
    if u<.000001:return a
    if u>.999999:return b
    return Slerp([0,1],Rotation.from_matrix([a,b]))([u]).as_matrix()[0]
def pack_path(b):
    # The case clears the wall, passes outside the right arm, then settles against the back.
    p=curve([(1,.176,-.209,.26093),(8,.176,-.209,.26093),(12,.146,-.291,.305),
       (16,.101,-.421,.371),(20,.013,-.493,.434),(23,-.086,-.484,.526),
       (26,-.231,-.472,.618),(29,-.379,-.393,.728),(32,-.531,-.231,.869),
       (35,-.574,-.048,.873),(37,-.55,.096,.837),(40,-.471,.176,.771),
       (42,-.443,.217,.669),(46,-.41,.228,.563),(50,-.391,.25,.55),(120,-.33,.291,.566)])
    angles=curve([(1,0,0,-92),(8,0,0,-92),(13,-6,2.62,-127),(17,-16,9,-166),
       (23,-22,-13,-195),(28,-17,-24,-216),(33,10,-21,-249),(38,18,-7,-275),
       (42,21,3,-294),(46,19,7,-297),(120,19,7,-298)])
    for j,state in enumerate(b['frames']):
        f=j+1
        q=R(angles[j])
        t=state['roll']
        u=ease(f,37.72,47.8)
        q=slerp(q,t@R([2.-ease(f,57,72)*2.,1.2*sin(f*.16)*(1-ease(f,63,81)),0]),u)
        falloff=(1-ease(f,65,76))
        # Tiny lag at the bottom of the adjustment. The restraint shortens at the click.
        drop=.015*sin(f*.431)*falloff+.022*(1-ease(f,47,62))
        loc=state['hip']+t@np.array([-.006*falloff,.251+.011*falloff,.256-drop])
        v=mix(p[j],loc,u)
        state.update(pack=v,bag=q)
    return b

def target_curves():
    # x and y on a 270px-wide viewing copy. Depth prevents the two wrists
    # from crossing the forehead as a strap changes hands.
    keys=[(1,195,250,-.169,204,237,-.018,132,273,-.226,169,242,.133),
      (8,194,249,-.166,203,235,-.021,132,271,-.222,169,241,.132),
      (11,173,249,-.194,191,229,-.081,113,272,-.284,170,239,.119),
      (15,134,268,-.269,169,218,-.139,77,276,-.276,156,243,.061),
      (18,129,269,-.32,158,221,-.183,62,268,-.23,149,231,.049),
      (21,125,242,-.372,128,197,-.204,55,244,-.221,160,209,.044),
      (24,107,202,-.361,106,151,-.099,37,223,-.15,151,171,.014),
      (27,81,154,-.239,92,121,-.042,36,211,-.119,134,143,.117),
      (30,76,124,-.121,92,103,.003,39,193,-.168,136,133,.24),
      (32,78,113,-.04,99,103,.122,44,180,-.184,138,134,.369),
      (35,86,116,.023,114,110,.226,44,176,-.176,162,138,.433),
      (37,94,123,.026,132,117,.34,49,179,-.164,180,147,.386),
      (40,94,151,-.002,159,157,.314,37,183,-.134,192,175,.311),
      (42,99,185,-.07,171,196,.197,29,212,-.147,189,215,.277),
      (45,102,217,-.123,170,219,.124,28,215,-.148,173,239,.254),
      (48,90,237,-.118,166,226,.126,27,223,-.097,170,257,.243),
      (52,97,248,-.107,168,235,.115,26,231,-.072,167,267,.234),
      (56,91,234,-.132,169,220,.101,24,249,-.084,176,257,.213),
      (60,79,211,-.124,161,205,.096,28,247,-.091,175,242,.218),
      (63,88,218,-.129,157,216,.102,24,252,-.124,172,238,.18),
      (68,101,252,-.146,149,244,.088,26,263,-.137,168,261,.162),
      (73,111,252,-.15,143,244,.059,29,267,-.174,171,268,.114),
      (78,121,245,-.162,137,244,.021,35,275,-.193,173,271,.083),
      (84,124,245,-.166,134,243,.011,42,277,-.209,173,270,.092),
      (91,122,252,-.163,136,252,.012,38,277,-.227,179,267,.084),
      (96,119,260,-.172,139,259,-.034,21,283,-.246,210,273,.07),
      (101,115,264,-.176,139,264,-.045,11,289,-.244,220,278,.059),
      (104,108,283,-.161,167,301,-.014,4,303,-.167,217,278,.118),
      (107,34,327,-.118,128,328,.116,-31,281,-.138,135,252,.26),
      (111,-22,327,-.126,79,338,.176,-49,256,-.106,70,241,.341),
      (116,-41,336,-.097,64,367,.179,-57,254,-.063,58,246,.336),
      (120,-54,346,-.063,41,385,.171,-62,262,-.032,46,251,.367)]
    return curve(keys).reshape(120,2,2,3)

def trace(p,cp):
    # Invert the camera along a chosen depth plane.
    x,y,v=p
    ray=R([-cp[3],0,cp[4]])@[(x-135)/F,1.,(240-y)/F]
    return cp[:3]+ray*((v-cp[1])/ray[1])

def buckle(s,f):
    u=ease(f,67.,81.4)
    tighten=ease(f,78.,83.7)
    return np.array([s*(.0177+.107*(1-u)),-.201+.035*tighten-.006*exp(-((f-95)/5.)**2),
                         .401-.016*(1-u)-.009*sin(f*1.015)*u*(1-tighten)])

def wrap(b):
    guide=target_curves()
    arc=curve([(1,.0,.0,.0),(36,-.103,.011,.244),(39,-.11,-.063,.162),
              (41,-.056,-.121,.086),(43,.024,-.153,-.006),(45,.077,-.162,-.103),(49,.065,-.187,-.18),(120,.065,-.187,-.18)])
    end=curve([(1,.058,-.206,.398,.262,-.036,.183),(98,.058,-.206,.401,.283,-.05,.225),
            (102,.061,-.21,.398,.284,-.023,.221),(105,.137,-.191,.296,.317,.091,.238),
            (109,.216,-.038,.147,.351,.174,.266),(113,.259,.154,.069,.375,.214,.287),
            (120,.249,.278,.001,.358,.247,.302)])
    for side,s in enumerate((-1,1)):
        controls=[]
        for j,st in enumerate(b['frames']):
            f=j+1;cp=b['cp'][j]
            p=st['hip'];t=st['roll'];n=st['neck']
            def local(v):return p+t@v
            hand=trace(guide[j,0,side],cp)
            elbow=trace(guide[j,1,side],cp)
            # At the chest the hands, latch and straps share a local reference.
            down=.416-.009*sin(f*.574)+.067*exp(-((f-59)/3.868)**2)
            slide=local([s*.151,-.184,down])
            clip=local(buckle(s,f)+[s*.031,-.036,.016-.021*ease(f,92,105)])
            y=mix(slide,clip,ease(f,63.,76.38))
            hand=mix(hand,y,ease(f,42.38,49.51))
            if s<0:
                S=local([s*.173,-.015,.43])
                hand=mix(hand,S+arc[j],ease(f,36.,40.)*(1-ease(f,45.,50.)))
            else:
                hand+=np.array([.071,.026,.041])*exp(-((f-31.5)/4.71)**4)
                elbow+=np.array([.091,.012,.059])*exp(-((f-33.)/5.11)**4)
            hand[0]=min(.267,hand[0])
            start=ease(f,99.,103.)
            hand=mix(hand,local(end[j,:3]*[s,1.,1.]),start)
            elbow=mix(elbow,local(end[j,3:]*[s,1.,1.]),ease(f,74.,100.))
            elbow[0]=min(.234,elbow[0])
            # From the first adjustment until the snap a forearm lies along the webbing.
            S=local([s*.173,-.015,.43])
            rise=exp(-((f-32.)/8.14)**4)
            S+=np.array([.043 if s>0 else -.009,.016,.066])*rise
            controls.append((S,elbow,hand))
        controls=gaussian_filter1d(np.array(controls),1.109,axis=0)
        A,E,C=through(b,s,controls)
        controls=np.stack([A,E,C],axis=1)
        V=[];prev=None
        for j,(a,e,h) in enumerate(controls):
            f=j+1;t=b['frames'][j]['roll']
            # A cue by the elbow resolves the otherwise ambiguous roll of the IK chain.
            d=h-a
            direction=unit(d)
            elbow=e
            w=unit(h-elbow)
            # Right hand and left hand pass on opposite sides of the crown.
            out=t@np.array([s,.03,.071])
            camera=unit(np.array([.671*s,-.693,.14]))
            back=mix(camera,out,ease(f,25.,53.)*.688)
            back=mix(back,t@[s*.267,-1.,.158],ease(f,60.,76.)*(1-ease(f,99.9,111.)))
            mixed=back-w*(back@w)
            if prev is not None:
                previous=unit(prev-w*(prev@w))
                k=unit(mixed)
                ang=degrees(atan2(w@np.cross(previous,k),previous@k))
                mixed=Rotation.from_rotvec(w*radians(18.*tanh(ang/24.))).apply(previous)
            prev=unit(mixed)
            V.append([w,prev])
        V=np.array(V)
        V[:,1]=gaussian_filter1d(V[:,1],.918,axis=0)
        poses=[]
        for j,((a,e,h),(u,v)) in enumerate(zip(controls,V)):
            f=j+1;t=b['frames'][j]['roll']
            q=glove_angles(u,v)@align(s)
            wrist=h-q@np.array([.002*s,-.059,-.028])
            assert abs(norm(wrist-e)-.255)<1.e-5
            poses.append(np.r_[a,wrist,h,e,q.ravel(),norm(wrist-a)])
        poses=np.array(poses)
        for j,d in enumerate(poses):
            st=b['frames'][j]
            st.setdefault('arms',[]).append(dict(origin=d[:3],wrist=d[3:6],hold=d[6:9],elbow=d[9:12],hand=d[12:21].reshape(3,3)))
        for a,label in [(poses[:,3:6],'wrist'),(poses[:,9:12],'elbow')]:
            vel=norm(np.diff(a,axis=0),axis=1)
            print(s,label,'max/frame',round(vel.max(),3),'at',vel.argmax()+2)
        print('reach',round(poses[:,-1].max(),3),poses[:,-1].argmax()+1)
    return b

def dump(b,output=SOURCE/'sling.json'):
    def encode(v):
        if isinstance(v,(np.ndarray,np.generic)):return v.round(7).tolist()
        if isinstance(v,dict):return {k:encode(g) for k,g in v.items()}
        if isinstance(v,list):return [encode(i) for i in v]
        return v
    jput(output,encode(b))
if __name__=='__main__':dump(wrap(pack_path(plan())))
