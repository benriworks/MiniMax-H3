"""C27. Tilt the plastic drum about its long axis and time the reaching motion
to the measured hand positions. The two wrists are solved in drum space.
"""
from gallery_track import *
from pail import SCALE,MOUTH
from wire_pose import Rotation,R,turn,unit,mv,T,norm,hinge,smooth_track
ROOTS=np.array([[-.961,-.579],[-.899,-.123]])
ANK_Z=.0800*SCALE+.000688
# Coordinates in a 326 pixel inspection crop of the local film, from top left.
# Closed end, neck centre, top glove, temple and right elbow. The last two endpoints
# are partially occluded at the end so they are only soft constraints.
def mark():
    a=curve([(1,153,288,230,267,165,251,113,182,91,266),
        (13,153,275,231,258,169,233,114,169,91,250),
        (21,154,261,232,252,172,220,116,155,92,234),
        (32,154,248,233,239,174,205,116,141,91,215),
        (43,154,231,235,221,176,190,116,128,92,199),
        (60,153,209,240,207,178,163,116,106,92,171),
        (75,151,191,241,193,178,141,115,89,90,152),
        (90,150,169,242,177,178,120,112,66,87,136),
        (102,149,150,243,158,180,107,111,47,84,118),
        (112,148,137,245,150,180,88,108,29,82,106),
        (120,146,126,246,139,181,77,106,16,80,97)])
    return a.reshape(-1,5,2)*(.625*384/326)+[209.375,376.25]
def pour_data():
    c=np.array(jget(SOURCE/'gantry.json')['camera'])
    direction=np.array([basis(x) for x in c])
    def screen(q):
        a=mv(direction,q-c[:,:3])
        return [337.5,600]+a[:,:2]*c[:,6,None]/a[:,2,None]
    return screen
def jar(q):
    # The local cylinder is built from z=0 to z=.524. Its neck is eccentric.
    base=q[:,:3]
    A=R(np.c_[np.zeros(len(F)),90-q[:,3],q[:,4]])
    return base,A@turn(7.613+2.46*ease(F,11,109))
def pose(q,clasp):
    base,drum=jar(q)
    hip=q[:,5:8]
    torso=R(q[:,8:11])
    neck=hip+torso@[0,-.019*SCALE,.621*SCALE]
    face=R(q[:,11:14]);temple=neck+face@[-.073,-.023,.057]
    out={}
    for s in [-1,1]:
        shoulder=hip+torso@[s*.1696*SCALE,0,.431*SCALE]
        wrist=base+drum@np.array(clasp[str(s)]['wrist'])
        out[s]=(shoulder,wrist)
    return base,drum,hip,torso,neck,face,temple,out
def feet():
    return {s:np.c_[np.broadcast_to(ROOTS[int(s>0)],(120,2)),np.full(120,ANK_Z)] for s in [-1,1]}
def pole_vector(s):
    return np.array([-.462,-.912,.248]) if s<0 else np.array([.683,.881,-.654])
def solve():
    clasp=jget(SOURCE/'grip27.json')
    screen=pour_data()
    marks=mark()
    t=(F-1)/119
    # Calibrate reach, leaning less as he raises the base of the drum.
    start=curve([(1,-.554,-.205,1.241,12.52,23.67,-.946,-.342,1.043,13.5,-1.67,85.01,21.3,-2.13,106.33),
        (24,-.556,-.182,1.322,6.321,21.06,-.947,-.34,1.051,11.26,-2,83.7,20.8,-2,106.56),
        (51,-.557,-.175,1.403,-.7,19.72,-.966,-.341,1.064,9.61,-3.8,82.6,19.2,-1.83,105.9),
        (82,-.564,-.176,1.478,-7.44,18.42,-.979,-.343,1.065,8.37,-4.61,81.6,17.4,-1.3,106.78),
        (120,-.57,-.194,1.563,-13.18,17.53,-.982,-.351,1.065,7.12,-4.92,80.11,16.441,-1.44,105.76)])
    start[:,10]-=6.13
    start[:,11]=11.9-4.78*t+1.83*np.sin(t*3.91)
    start[:,13]=64.78+6.79*t-3.21*np.sin(5.119*t)
    spread=np.array([.046,.092,.083,2.67,6.22,.045,.059,.062,3.31,3.35,5.3,2.23,1.78,2.31])
    feet_p=feet()
    def score(q):
        b,a,h,o,n,r,p,hands=pose(q,clasp)
        end=b+a@[0.,0.,.506];mouth=b+a@MOUTH
        # The top glove grips the moulded handle. Other fingers wrap around the bottom.
        glove=b+a@np.array(clasp['-1']['knuckles'])
        br=b+a@[0,0,.018]
        high=b+a@[-.205,0,.294]
        ar=[(q-start)/spread,(screen(br)-marks[:,0])/[3.27,3.83],(screen(end)-marks[:,1])/[4.3,5.14],
            (screen(glove)-marks[:,2])/[6.33,6.97],(screen(p)-marks[:,3])/[3.61,3.92],
            (mouth-[-.103,-.014,1.346])/[.042,.061,.057],
            np.minimum(0,mouth[:,2]-1.257)/.002,
            np.minimum(0,b[:,2]-.201-1.012)/.017,
            np.minimum(0,norm(n-high,axis=1)-.274)/.011,
            np.minimum(0.,norm(hands[1][1]-h,axis=1)-.302)/.0036,
            np.minimum(0.,norm((b-h)[:,:2],axis=1)-.402)/.0066]
        # Near the mouth, keep the shoulder of the jug above the outer edge
        # of the funnel, even when the neck is pointed up at the start.
        for z in (.262,.312,.359,.416,.46,.487):
            p=b+a@[0.,0.,z]
            ar.append(np.minimum(0,p[:,2]-1.396+np.maximum(0,norm(p[:,:2],axis=1)-.326)*.49)/.00118)
        # Keep the forearm out of the chest volume. Shoulder to elbow and
        # elbow to wrist are constrained to the rig's segment lengths.
        sh,wr=hands[1]
        elbow=hinge(sh,wr,pole_vector(1),.285*SCALE,.255*SCALE)
        for x,dist in [(elbow,.266),(elbow*.583+wr*.417,.246),(wr,.224)]:
            local=mv(T(o),x-h)/SCALE
            rad=norm(local[:,:2]*[.819,1.],axis=1)
            ar.append(np.minimum(0.,rad-dist)/.00261)
        # Euclidean clearance around the bottom corner of the drum for
        # the rubber cuff and the added fullness of the rolled sleeve.
        for u,clearance in [(.213,.068),(.336,.074),(.424,.077),(.525,.084),(.631,.089),(.764,.1),(.91,.116)]:
            v=mv(T(a),wr*(1.-u)+elbow*u-b)
            radius=np.hypot(np.minimum(0,v[:,2]),np.maximum(0.,norm(v[:,:2],axis=1)-.194))
            ar.append(np.minimum(0.,radius-clearance)/.00196)
        ar.extend([np.minimum(0.,b[:,0]-h[:,0]-.439)/.0035,
                   np.maximum(0.,q[:,8]-12.261)/.56])
        for s in [-1,1]:
            shoulder,wrist=hands[s]
            gap=norm(shoulder-wrist,axis=1)
            hip=h+[s*.019,.094*s,0]
            leg=norm(hip-feet_p[s],axis=1)
            ar.extend([np.maximum(0,gap-.535*SCALE)/.00168,np.maximum(0,leg-.805*SCALE)/.00131,
              np.minimum(0,leg-.784*SCALE)/.0118])
        return np.column_stack(ar)
    q=smooth_track(start,score,[.00001]*3+[.001]*2+[.00001]*3+[.001]*6,
                       [.00051]*3+[.061,.045]+[.00042]*3+[.051,.066,.071,.062,.065,.074],83)
    b,a,h,o,n,r,p,hands=pose(q,clasp)
    pos=b+a@MOUTH
    elbow={}
    for s in [-1,1]:
        sh,wr=hands[s]
        axis=unit(wr-sh)
        pole=pole_vector(s)
        e=hinge(sh,wr,pole,.285*SCALE,.255*SCALE)
        elbow[s]=e
        print('arm',s,'extension',np.max(norm(wr-sh,axis=1))/(.54*SCALE),'elbow',screen(e)[[0,59,119]].round(1).ravel())
    x=np.column_stack((screen(b+a@[0,0,.018])-marks[:,0],screen(b+a@[0,0,.506])-marks[:,1],
                    screen(b+a@np.array(clasp['-1']['knuckles']))-marks[:,2],screen(p)-marks[:,3]))
    print('base neck glove temple screen residuals',np.percentile(abs(x),[50,100],axis=0).round(2))
    print('start mid end',q[[0,59,119]].round(3))
    print('mouth',pos.min(0).round(4),pos.max(0).round(4))
    jput(SOURCE/'pour.json',dict(positions=q.round(8).tolist(),scale=SCALE,drum=a.round(9).tolist(),clasp=clasp,marks=marks.round(3).tolist(),
            elbows={s:u.round(7).tolist() for s,u in elbow.items()},
            feet={s:u[0].tolist() for s,u in feet_p.items()}))
if __name__=='__main__':solve()
