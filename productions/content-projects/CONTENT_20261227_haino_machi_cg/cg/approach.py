"""C26. Advance on the unconscious guard. Weight transfer first,
left support on the toes, short left crossover, long right step, stop."""
from passage_track import *
from wire_pose import hinge,turn,R,mv,T,smooth_track
from numpy.linalg import norm
from thread_elbows import capsule

def map26(cp,xyz):
    x,y,h,theta,fl,cx=cp.T
    a,b,c=(xyz-cp[:,:3]).T
    co=np.cos(theta);si=np.sin(theta)
    d=b*co-c*si
    return np.c_[202.5+cx+fl*a/d,360+fl*(-c*co-b*si)/d]
def lift26(cp,uv,y):
    x,y0,h,theta,fl,cx=cp.T
    u=(uv[:,0]-202.5-cx)/fl;v=(uv[:,1]-360)/fl
    co=np.cos(theta);si=np.sin(theta)
    d=(y-y0)/(co-v*si)
    return np.c_[x+u*d,y,h-(si+v*co)*d]
def poses():
    a=np.load(OUT/'pose26.npz')['screen'][:,:,:2]
    m=gf(a,1.983,axis=0)
    # Retain the eye line, not the outside edge of the silicone cup.
    eye=(m[:,2]+m[:,5])*.5
    eye+=curve([(1,0,-.7),(26,-.6,-.7),(61,1,-2),(93,1.,-2),(120,-1.8,-2.8)])
    hip=(m[:,23]+m[:,24])*.5
    sh=(m[:,11]+m[:,12])*.5
    return m,eye,hip,sh
def steps():
    soles=np.load(SOURCE/'soles.npz')
    pair={}
    def fixed(side,keys):
        o=curve(keys)
        cloud=soles[str(side)]*.001
        rot=R(o[:,3:])
        co=rot[:,2]@cloud.T
        # Reconstruct the heel height for each orientation. During take-off
        # the ankle rolls around the actual front edge of the raised shoe.
        o[:,2]+=.00063-co.min(axis=1)
        return o
    # Calibrate toe and heel from front and rear constraints, not a moving
    # landmark on the laces. The right shoe remains parked to frame 84.
    pair[-1]=fixed(-1,[(1,-.083,-.052,0,0,0,-1.418),(84,-.083,-.052,0,0,0,-1.418),
        (87,-.084,-.055,.001,6.31,-.8,-1.24),(89,-.092,-.063,.011,13.72,-2,-2.9),
        (91,-.109,-.107,.033,18,-3.1,-3.67),(94,-.139,-.238,.066,11.9,-5,-3.18),
        (97,-.161,-.397,.071,-3.85,-3.6,-1.27),(100,-.167,-.534,.053,-14.87,-2.5,1.312),
        (103,-.156,-.576,.023,-16.3,-.83,2.6),(106,-.15,-.592,0,-6,.01,2.4),
        (109,-.144,-.59,0,0,0,2.2),(120,-.144,-.59,0,0,0,2.2)])
    pair[1]=fixed(1,[(1,.034,.248,.0,23.11,-4.2,34.27),(26,.034,.248,.0,23.11,-4.2,34.27),
        (35,.036,.247,.0,25.15,-4.715,33.87),(38,.039,.246,.001,29.233,-5.12,32.7),
        (41,.042,.232,.005,34.374,-5.24,29.6),(44,.051,.193,.015,37.31,-5.17,21.42),
        (47,.064,.116,.036,32.7,-4.6,17.3),(50,.079,-.004,.052,20.22,-3.1,14.442),
        (53,.092,-.133,.054,4.671,-2,12.4),(56,.106,-.228,.047,-7.86,-.58,9.15),
        (59,.108,-.312,.016,-11.47,-.15,7.9),(62,.101,-.336,0,-3.095,0,9.36),
        (64,.099,-.338,0,0,0,9.5),(120,.099,-.338,0,0,0,9.5)])
    return pair
def solve(cp,ft,k):
    marks,eye,hip,sh=k
    start=curve([
        (1,-.039,.192,.55,-13,49.6,10,7.4,8.4,-1.31,1.73,.118,.05),
        (24,-.062,.167,.584,-11,46.1,9,7.7,8.6,-1.8,1.566,.138,.05),
        (42,-.087,.061,.628,-6.9,43.1,10,7.3,8.344,.7,1.5,.11,.033),
        (54,-.083,-.077,.659,-2.1,42,8.4,6,9.31,.5,1.6,.039,.04),
        (65,-.031,-.175,.694,3.76,39.4,6.14,4.26,10.3,1.1,.211,-.047,.05),
        (78,.046,-.236,.719,9.195,37.61,5.14,4,10.5,.76,-1.2,-.08,.034),
        (91,.085,-.299,.744,9.84,36.8,6.1,4.51,11.9,-1.1,-.7,-.161,.02),
        (105,.05,-.402,.752,3.74,35.677,7,4.37,10.1,-1.5,-.3,-.135,.12),
        (120,-.012,-.474,.772,-3.1,34.63,8.296,4.9,9.8,-1.84,.6,-.042,.093)])
    lens=np.array([.064,.048,.042,6.6,5.,4.78,6.43,4.46,3.2,4.143,.108,.118])
    eye0=np.array([.0003,-.0813,.049])
    def points(q):
        pos=q[:,:3];a=turn(q[:,3]);b=R(q[:,4:7]);c=R(q[:,7:10])
        neck=pos+b@[0.,-.019,.621];mid=neck+c@eye0
        shoulder=pos+b@[0,0,.431]
        return pos,a,b,c,neck,mid,shoulder
    def legs(q,s):
        a=turn(q[:,3])
        v=q[:,:3]+a@[s*.079,0,0]
        u=ft[s][:,:3]
        pole=np.c_[q[:,10+(s>0)],-np.ones(120),np.repeat(.027,120)]
        if s>0:pole[:,2]-=.938*(1-ease(F,22,57))
        knee=hinge(v,u,pole)
        return v,knee,u
    def cost(q):
        pos,a,b,c,neck,mid,shoulder=points(q)
        r=[(q-start)/lens,(map26(cp,mid)-eye)/2.028,(map26(cp,pos)-hip-[0,.5])/7.86,
               (map26(cp,shoulder)-sh-[0,1.3])/10.84]
        for s in [-1,1]:
            v,knee,foot=legs(q,s)
            target=marks[:,25+(s<0)]
            r.extend([(map26(cp,knee)-target)/[6.673,7.13],
                 np.maximum(0.,norm(v-foot,axis=1)-.802)/.00091,
                 np.minimum(0.,knee[:,2]-.126)/.0041])
        _,left,lf=legs(q,1);_,right,rf=legs(q,-1)
        r.extend([np.minimum(0,norm(left-right,axis=1)-.188)/.0061,
                 np.minimum(0,left[:,0]-right[:,0]-.178)/.027])
        return np.column_stack(r)
    q=smooth_track(start,cost,[.00001]*3+[.001]*9,
                   [.0023,.00283,.00161,.42,.28,.297,.451,.393,.341,.363,.0132,.0156],57)
    pos,a,b,c,neck,mid,shoulder=points(q)
    print('head/hip/shoulder projection',np.percentile(abs(np.c_[map26(cp,mid)-eye,map26(cp,pos)-hip,map26(cp,shoulder)-sh]),[50,95,100],axis=0).round(2))
    print(q[[0,40,53,61,85,96,105,119]].round(3))
    return q, {s:legs(q,s) for s in [-1,1]}


def gap(p,a,b):
    line=b-a
    t=np.clip(np.sum((p-a)*line,axis=1)/np.sum(line*line,axis=1),0,1)
    return norm(p-(a+line*t[:,None]),axis=1)

def arms(cp,ft,k,q,leg,s):
    marks=k[0];hip=q[:,:3];b=R(q[:,4:7])
    sh=hip+b@[s*.175,0,.431]
    target=marks[:,15+(s<0)]+[-.71*s,-1.61]
    elbow=marks[:,13+(s<0)]+[1.22*s,.29]
    t=F/24
    behind=.086+.019*s*np.sin(t*2.4)
    wy=sh[:,1]-.175+.064*s*np.sin(t*1.91)
    arm=lift26(cp,elbow,sh[:,1]+behind)
    wrist=lift26(cp,target,wy)
    prior=np.c_[arm,wrist]
    def res(v):
        a=v[:,:3];w=v[:,3:6]
        aa=norm(a-sh,axis=1);bb=norm(a-w,axis=1)
        rr=[(v-prior)/[.046,.076,.055,.024,.112,.035],(aa-.285)/.0033,(bb-.255)/.0033,
            (map26(cp,w)-target)/3.146,(map26(cp,a)-elbow)/6.817,
            np.minimum(0,(w[:,0]-hip[:,0])*s-.136)/.019]
        for k in [hip,leg[1]]:
            rr.append(np.minimum(0,gap(k,a,w)-(.214 if k is hip else .162))/.012)
        for u in [w,a,a*.4+w*.6]:
            rr.append(np.minimum(0,gap(u,leg[0],leg[1])-.155)/.006)
        tip=w+[.006*s,-.039,-.118]
        rr.append(np.minimum(0,gap(tip,leg[0],leg[1])-.159)/.0038)
        for u in (w,a,a*.5+w*.5):
            rr.append(np.minimum(0,gap(u,hip,hip+b@[0,0,.401])-.201)/.0069)
        return np.column_stack(rr)
    aw=smooth_track(prior,res,[1.e-5]*6,[.0024,.00313,.00169,.0024,.00269,.00193],105)
    print('arm',s,'length',np.percentile(np.abs(norm(aw[:,:3]-sh,axis=1)-.285),[50,100]),np.percentile(np.abs(norm(aw[:,3:6]-aw[:,:3],axis=1)-.255),[50,100]))
    print('wrist error (px)',np.percentile(norm(map26(cp,aw[:,3:6])-target,axis=1),[50,100]).round(2))
    return np.c_[sh,aw]
def work():
    cp,st,fix=tracks()
    k=poses();ft=steps()
    q,legs=solve(cp,ft,k)
    out=dict(pose=q,cam=cp,eye=k[1],points=st,ids=fix,targets=track()[:,fix])
    for s in [-1,1]:
        pair=arms(cp,ft,k,q,legs[s],s)
        out['glove'+str(s)]=pair
        out['legs'+str(s)]=np.c_[ft[s],legs[s][1]]
    jput(SOURCE/'approach.json',{k:np.round(v,7).tolist() for k,v in out.items()})
if __name__=='__main__':work()
