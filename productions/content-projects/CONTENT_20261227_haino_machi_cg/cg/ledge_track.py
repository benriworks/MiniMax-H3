"""C10. Optical track of the curb and read-back of the two brief bursts.
Markers are digitised on a 340 x 256 working crop (40..240, 160..310).
"""
from sling_camera import *
# frame, eye, pelvis, elbow & fist near, fist far, near knee ankle, far knee ankle,
# pitch near far, torso pitch and counter-rotation relative to a side view.
KEYS=[
(1,141,60,96,145,83,101,69,129,156,108,127,180,136,226,85,188,44,215,-14,81,29,14),
(12,150,60,106,145,91,99,80,134,161,113,141,180,141,227,96,188,53,211,-7,85,29,14),
(20,160,58,115,145,103,104,102,145,170,129,146,182,144,233,115,194,72,199,3,97,28,12),
(29,171,56,126,146,122,106,158,146,158,148,154,192,143,232,148,193,103,192,1,94,28,7),
(36,181,55,134,146,142,119,178,129,132,152,161,192,141,232,171,188,124,191,2,82,28,-1),
(43,189,55,144,145,166,130,195,112,121,147,159,192,137,232,191,175,151,193,4,62,27,-11),
(50,196,52,150,143,179,115,213,95,121,132,151,191,134,230,202,166,169,196,9,33,26,-14),
(57,206,48,157,139,193,106,224,80,126,128,159,190,132,230,211,150,193,197,19,10,25,-15),
(64,216,45,167,135,205,95,231,66,134,123,159,186,133,224,221,143,220,195,36,-10,25,-16),
(71,225,42,177,132,217,85,241,57,157,117,163,178,138,219,230,141,241,195,58,-19,25,-15),
(77,232,40,184,130,229,83,252,57,175,117,172,172,141,211,238,141,251,195,73,-17,24,-14),
(85,242,40,194,128,236,77,261,66,203,110,190,175,143,201,245,146,253,196,83,0,23,-12),
(96,249,40,200,128,238,80,264,81,248,110,210,181,159,189,248,147,247,196,88,0,23,-10),
(106,260,44,206,129,235,85,283,92,276,92,228,181,182,179,246,148,242,196,79,0,23,-8),
(116,267,47,209,133,256,86,300,80,266,103,241,163,201,178,244,153,238,196,56,0,27,-7),
(120,271,48,211,134,265,82,310,65,272,92,244,160,214,180,245,157,236,196,39,0,30,-7)]
def targets():
    q=curve(KEYS)
    ref=q[:,:18].reshape(-1,9,2)*np.array([200/340,150/256])+[40,160]
    return ref,q[:,18:]
def video():
    file=D/'run10.csv'
    if file.is_file():return np.loadtxt(file,delimiter=',')
    cap=cv.VideoCapture(str(MASTER));cap.set(cv.CAP_PROP_POS_FRAMES,limits(10)[0])
    # The brightest warm cluster is below the shoulder of the smoke cloud.
    corners=np.float32([[201.52,263],[218.21,263],[206,351],[180.01,412],
           [160,217],[218,405],[68,262],[149,261],[136,230],[191,418]])*4
    data=[]
    for f in range(1,121):
        ok,im=cap.read();assert ok
        g=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
        if f>1:
            corners,st,err=cv.calcOpticalFlowPyrLK(prev,g,corners,None,winSize=(31,31),maxLevel=3,
                      criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,32,.005))
        prev=g
        row=[f,*corners.ravel()/4]
        for x in [0,50]:
            a=im[4*268:4*313,x*4:(x+50)*4]
            sel=(a[:,:,2]>182)&(a[:,:,1]>124)
            y,v=np.nonzero(sel)
            row.extend([len(y),np.mean(v)*.25+x if len(y) else -1,np.mean(y)*.25+268 if len(y) else -1])
        edge=g[4*np.array([325,365,406,455]),590:985].astype(float)
        for p in edge:
            start=np.where(p>71)[0]
            row.extend([(start[0]+590)/4 if start.size else -1,(start[-1]+590)/4 if start.size else -1])
        data.append(row)
    cap.release()
    a=np.array(data)
    np.savetxt(file,a,fmt='%.4f',delimiter=',')
    return a
if __name__=='__main__':
    a=video()
    print('edges on 325,365,406,455')
    print(a[::20,[0,1,2,3,-8,-7,-6,-5,-4,-3,-2,-1]].round(2))
    for j in [21,24]:
        sel=a[:,j].argsort()[-8:]
        print(a[sel][:,[0,j,j+1,j+2]].round(2))
    print('light',a[::3,[21,24]].astype(int).T)


from math import *
F=506.
def project10(p,c):
    x,y,z,t,az=c
    q=(np.asarray(p)-np.array([x,y,z]))@R([-t,0,az])
    return q[...,[0,2]]*[F,-F]/q[...,1:2]+[135,240]
def trace10(uv,depth,cam):
    k=R([-cam[3],0,cam[4]])@[(uv[0]-135)/F,1.,(240-uv[1])/F]
    return cam[:3]+k*(depth-cam[1])/k[1]
def solve_view():
    paths=video()
    drift=gaussian_filter1d((paths[:,3]-218.21)*.408+(paths[:,7]-180.01)*.592,1.834)
    for j in range(91,120):drift[j]=paths[j,7]-180.01
    drift=gaussian_filter1d(drift,1.681)
    ref,pose=targets()
    def camera(cp):return np.array([*cp[:4],cp[4]+degrees(atan(drift[0]/F))])
    def pan(cp,i):return np.array([*cp[:4],cp[4]+degrees(atan(drift[i]/F))])
    def res(p):
        c=camera(p);lw,lh,rear,xr,xl=p[5:]
        def rim(x,v):
            n=project10([[x,-5.01,lh],[x,rear,lh]],c)
            return n[1,0]+(v-n[1,1])*(n[0,0]-n[1,0])/(n[0,1]-n[1,1])
        def sole(i,x,y,z,k):return project10([x,y,z],pan(p,i-1))-ref[i-1,k]
        items=[]
        for f in [13,20,29,36,44]:items.extend(sole(f,xr,-.107,.08,6)*[.74,.41])
        for f in [85,97,103,120]:items.extend(sole(f,xl,.097,lh+.08,8)*[.71,.75])
        return np.r_[np.array([rim(0.,265.)-202.3,rim(0.,415)-194.5,rim(lw,265.)-221.8,rim(lw,367)-256.9])*.83,
                     (project10([.026,rear,lh],c)-[203.3,262.7])*[.68,.73],
                     (project10([-.55,.101,0],c)[1]-302.)*.95,
                     (c[1]+6.819)*3.76,(c[2]-1.183)*12,(lw-.352)*19,(lh-.298)*22,(rear-2.48)*1.63,
                     (xl-.113)*19,(c[3]-2.7)*2.,items]
    sol=least_squares(res,[.049,-6.79,1.174,2.714,7.88,.37,.31,2.55,-.88,.127])
    p=sol.x
    print('View',p.round(4),'residual',sol.fun.round(1))
    cp=np.array([pan(p,i) for i in range(120)])
    return cp,p[5:]
