"""C12. Release on F45 and transfer from the ripcord to the steering lines."""
from descent import *
WALL=[-1.114,.129,5.392,-1.155]
# Local wrist and elbow-pole positions on the side with the red loop.
RIP=[
(1,-.211,-.233,.337,-.472,.491,-1),
(9,-.208,-.224,.344,-.492,.427,-1),
(15,-.192,-.221,.388,-.575,.314,-1),
(24,-.151,-.222,.438,-.82,.161,-1),
(33,-.131,-.212,.447,-.968,.13,-.87),
(41,-.127,-.233,.428,-1.1,.108,-.76),
(46,-.163,-.286,.411,-1,.116,-.84),
(50,-.193,-.294,.401,-.798,.131,-.856),
(54,-.263,-.309,.345,-.747,.179,-.73),
(58,-.373,-.337,.273,-.735,.24,-.679),
(64,-.487,-.302,.228,-.57,.391,-.711),
(71,-.622,-.193,.326,-.442,.453,-.719),
(82,-.514,-.211,.572,-.644,.544,-.71),
(96,-.329,-.256,.627,-.721,.547,-.94),
(120,-.299,-.237,.664,-.824,.337,-.91)]
GLIDE=[(1,3.5),(25,3.95),(35,4.31),(50,5.727),(61,6.927),(68,7.943),(75,8.859),
       (80,9.357),(84,9.658),(92,9.882),(102,10.117),(120,10.513)]
# Projected center seam, camber, width and depth of the individual cells.
SAIL=[
 (1,162,210,.00012,.00012,.00012,0.,0.,0.),
 (44,162,210,.00012,.00012,.00012,0.,0.,0.),
 (45,163,207,.027,.082,.158,-19.,12.,7.),
 (46,169,196,.052,.151,.414,-24.,16.,9.),
 (47,173,181,.081,.18,.601,-23.,15.,11.),
 (48,177,164,.094,.209,.747,-21.,15.,12.),
 (50,182,135,.133,.283,.862,-19.,14.,14.),
 (53,185,93,.197,.331,1.181,-18.,13.,17.),
 (56,188,63,.284,.417,1.262,-17.,11.,17.),
 (60,191,35,.361,.649,1.327,-11.,12.,16.),
 (65,195,26,.524,.78,1.211,-7.,11.,11.),
 (69,192,27,.654,.827,1.026,-4.7,11.,8.),
 (74,180,32,.818,.864,.874,-2.1,12.,6.),
 (80,163,52,.947,.884,.781,-3.,12.,4.),
 (89,151,79,1.016,.902,.774,-7.,13.,2.),
 (97,148,91,1.008,.897,.838,-11.,14.,2.),
 (104,148,93,1.,.886,.862,-11.,15.,1.),
 (120,148,93,1.,.899,.858,-11.5,15.,1.3)]
def tension(f):return ease(f,43,51)
def wing_at(f,x,P,q,sw):
    h=P+q@[0,.273,.337]
    # Camber line drifts as the slider runs down. Depth is different from
    # the hips' depth because the canopy is several metres higher.
    wind=sw[f-1]
    px,py=wind[:2]
    px+=22.*ease(f,57,68)-12.*ease(f,73,86)+11.4*ease(f,88,100)
    py+=15.*ease(f,47,53)-13.*ease(f,55,62)+3.1*ease(f,66,87)
    w=wind[2:5].copy()
    w[0]*=1.+.173*ease(f,49,61)-.106*ease(f,69,83)
    w[2]*=1.-.417*ease(f,44,52)+.291*ease(f,56,70)+.16*ease(f,74,93)
    Q=R(wind[5:])@Rx(43.*(1-ease(f,53,80))+9.*ease(f,72,84)-5.8*ease(f,85,105))
    w[0]*=1.-.034*ease(f,90,113)
    w[1]*=1.-.164*ease(f,68,86)
    w[2]*=1.-.109*ease(f,69,92)
    px-=3.7*ease(f,88,106)
    py+=4.9*ease(f,72,111)
    t=ease(f,44,48)
    d=x[2]-.179*ease(f,44,47)+.372*ease(f,47,51)-1.493*ease(f,48,62)+.25*ease(f,61,97)
    pt=mix(h,beam([px,py])*d,t)
    if f<45:pt=h
    tilt=R([-.45*sin(.251*f),.51*sin(.147*f),.91*sin(.211*f)])
    return pt,Q@tilt,w
def reaches(p,q,ref,r,far=True):
    d=beam(ref)
    u=unit(d)
    l=p@u
    v=norm(p-u*l)
    s=sqrt(max(0.,r*r-v*v))
    w=u*(l+(s if far else -s))-p
    return q.T@unit(w)*r

def bake12():
    X=np.load(D/'plane12.npy')
    targets=curve(POINTS).reshape(-1,9,2)
    rip=curve(RIP);canopy=curve(SAIL);depth=curve(GLIDE)[:,0]
    X[:,2]=mix(X[:,2],depth,ease(np.arange(1,121),39,65))
    frames=[];rows=[];joints=[]
    soles=np.load(SOURCE/'soles.npz')
    for j,(x,m) in enumerate(zip(X,targets)):
        f=j+1
        J,P,q,head,k,a,shin=evaluate(x)
        head=head@R([-5.*ease(f,28,49)+4.*ease(f,64,90),1.41*sin(f*.143),-5.+6.088*sin(f*.057)])
        pup,Pq,span=wing_at(f,x,P,q,canopy)
        hands=[];feet=[];checks=[];arms=[]
        for i,s in enumerate([1,-1]):
            # Adjust shoe pitch independently of the knee. After the canopy
            # fills, switch from a flexed instep to a long relaxed ankle.
            kick=22.12+8.69*ease(f,23,48)-13.93*ease(f,52,81)+11.778*ease(f,84,101)
            ball=shin[i]@Rx(kick+2.1*s)@Rz(s*6.17)
            A=P+q@a[i];vs=soles[str(s)]*.001@(q@ball).T+A
            gap=np.max(np.array([vs[:,0]-WALL[1]*vs[:,1]-WALL[0],vs[:,1]-WALL[2]]),axis=0)
            checks.extend([gap.min(),*project(A)])
            feet.append(dict(knee=k[i],ankle=a[i],shoe=ball))
            shoulder=np.array([s*.178,-.017,.431])
            target=m[6+i]
            right=s<0
            # Outside arm slowly rises to catch the control line.
            if not right:
                r=.523-.009*ease(f,38,62)-.16*ease(f,64,89)
                w=shoulder+reaches(P+q@shoulder,q,target,r)
                pole=np.array([.232+.699*ease(f,65,81),.774,-.52-.337*ease(f,59,85)])
            else:
                w=rip[j,:3];pole=rip[j,3:]
            # Steer with raised wrists and elbows flared as she settles.
            flight=ease(f,64,85) if not right else ease(f,57,81)
            surf=P+q@shoulder
            z=surf@M[:,1]+.188
            hand=shoulder+q.T@(beam(target)*z-surf)
            v=hand-shoulder
            hand=shoulder+unit(v)*min(.528,norm(v))
            w=mix(w,hand,flight)
            pole=mix(pole,np.array([s*.944,.372,-.947]),flight)
            arm=unit(w-shoulder)
            w=shoulder+arm*np.clip(norm(w-shoulder),.130,.537)
            hands.append(dict(root=shoulder,wrist=w,pole=pole))
            arms.extend(w)
        frames.append(dict(pos=P,q=q,head=head,hands=hands,feet=feet,wing=pup,wingRotation=Pq,span=span))
        joints.append(arms)
        rows.append([f,x[2],*checks,*P,*pup,*span])
    # Elbow continuity is imposed after camera fit. The fingertips follow a
    # point on the control line; the toggles are attached to the palms.
    smooth=gaussian_filter1d(np.array(joints),1.837,axis=0)
    for i,s in enumerate([1,-1]):
        last=None
        for j,(st,row) in enumerate(zip(frames,rows)):
            f=j+1;P=st['pos'];q=st['q'];d=st['hands'][i]
            start=d['root'];w=smooth[j,i*3:i*3+3];pole=d['pole']
            el=hinge(start,w,pole)
            pull=1-ease(f,45,56) if s<0 else 0.
            brake=ease(f,67,83)
            aim=unit(w-el)
            reach=unit(mix(aim,np.array([.206,-.181,.948]),pull*.489))
            if s>0:
                fwd=q.T@unit(M@np.array([-1.,.179,-.204]))
                reach=unit(mix(reach,fwd,.751*(1-ease(f,51,70))))
            reach=unit(mix(reach,q.T@unit(np.array([-.14*s,.06,.971])),brake*.526))
            outward=unit(mix(np.array([.151*s,.997,.112]),np.array([s*1.,.27,.0]),max(pull,brake)))
            v=unit(outward-reach*(reach@outward))
            if last is not None:
                old=unit(last-reach*(reach@last))
                a=degrees(atan2(reach@np.cross(old,v),old@v))
                v=Rotation.from_rotvec(reach*radians(np.clip(a,-13,13))).apply(old)
            last=v
            d.update(wrist=w,elbow=el,hand=glove_angles(reach,v))
            row.extend([norm(w-start),*project(P+q@w),*project(P+q@el)])
    A=np.array(rows)
    np.savetxt(D/'deploy.csv',A,fmt='%.6f',delimiter=',',
      header='f,d,clearL,ul,vl,clearR,ur,vr,x,y,z,sx,sy,sz,wx,wy,wz,lenL,lwx,lwy,lex,ley,lenR,rwx,rwy,rex,rey')
    print('shoe clearance left/right (mm)',A[:,[2,5]].min(0)*1000.,'reach',A[:,[17,22]].max(0))
    for f in [1,15,27,36,46,51,56,60,67,73,81,92,120]:
        print(f,'wrist/elb',A[f-1,[18,19,20,21,23,24,25,26]].round().astype(int),'harness',A[f-1,8:11].round(2),'wing',A[f-1,11:14].round(2))
    for i in range(2):
        for name in ('wrist','elbow'):
            v=norm(np.diff([st['hands'][i][name] for st in frames],axis=0),axis=1)
            print(i,name,v.max(),v.argmax()+2)
    dump(dict(frames=frames,wall=WALL,camera=M,angle=degrees(2*atan(240/F12))),SOURCE/'descent.json')
if __name__=='__main__':bake12()
