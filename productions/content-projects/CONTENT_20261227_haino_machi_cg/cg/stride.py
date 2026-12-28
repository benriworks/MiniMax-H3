"""C10, one pass in slow motion. Fit ground contacts before solving the hips.
The camera is nearly fixed. Support legs roll along scanned shoe surfaces and do
not take repeated steps when the original action slows.
"""
from ledge_track import *
from sling_pose import hinge,unit,glove_angles,norm
from sling_motion import slerp,ease,mix,dump
from thread_elbows import align
from scipy.integrate import cumulative_trapezoid

def footwork(cp,road,ref,pose):
    lw,lh,rear,xr,xl=road
    samples=np.load(SOURCE/'soles.npz')
    states=[]
    for j,(s,x0) in enumerate(((-1,xr),(1,xl))):
        mesh=samples[str(s)]/1000
        # Solve horizontal arc length from the height of the contact point.
        table=np.arange(-25.,107.01,.25)
        floor=np.array([-np.min(mesh@R([angle,0,90])[2]) for angle in table])
        offset=cumulative_trapezoid(floor,np.radians(table),initial=0)
        offset-=offset[100]
        flight=curve([(1,.038,.014),(11,.012,.026),(14,.0,.071),(43,.0,.076),(53,.0,.053),
                (62,.0,.043),(68,.012,.026),(76,.03,0),(80,.04,.0),(91,.021,.0),
                (109,.036,.0),(120,.024,.0)])
        points=[];flags=[]
        for i,c in enumerate(cp):
            f=i+1;angle=pose[i,j]
            q=R([angle,0,90])
            y=-.107 if s<0 else .097
            # Airborne foot: the observed ankle in the camera plane.
            mark=ref[i,6+2*j]
            p=trace10(mark,y,c)
            rotated=mesh@q.T
            z=-rotated[:,2].min()
            x=x0+np.interp(angle,table,offset)
            if s<0:
                fixed=ease(f,1,14)*(1-ease(f,64,82))
                h=0
                hold=ease(f,1.,14)*(1-ease(f,63.4,75.1))
            else:
                fixed=ease(f,61.,77.);hold=ease(f,70.,76.);h=lh
            p[0]=mix(p[0],x,fixed)
            p[2]=mix(p[2],h+z+.00059,hold)
            if s>0 and 46<f<76:
                # Pick up the heel before swinging the toe past the corner.
                p[2]+=.032*exp(-((f-63)/8.74)**2)
            within=(p[0]+rotated[:,0]>=-.024)&(p[0]+rotated[:,0]<=lw+.015)
            heading=max(0.,lh-float(rotated[within,2].min())-z) if within.any() else 0
            extra=(.058*exp(-((f-61)/8.5)**2)) if s>0 and 43<f<76 else 0
            p[2]=max(z+flight[i,j]+.00059,p[2],z+heading+.00059+extra)
            points.append(p);flags.append([angle,z,heading,fixed,hold])
        a=np.array(points)
        flags=np.array(flags)
        q=gaussian_filter1d(a[:,2],1.83)
        a[:,2]+=np.maximum(0,q-a[:,2])*(1-flags[:,-1])
        print('Foot',s, 'max/frame',np.abs(np.diff(a,axis=0)).max(axis=0))
        states.append(a)
    return np.transpose(np.array(states),(1,0,2))

def stack(cp,targets,pose,feet):
    guesses=[]
    for i,c in enumerate(cp):
        head,hip=targets[i,:2]
        v=trace10(hip,0,c)
        lean,twist=pose[i,2:]
        guesses.append(np.r_[v,90+twist*.416,lean,90.-twist,1.])
    poses=[]
    for j,(c,g,ref) in enumerate(zip(cp,guesses,targets)):
        steps=feet[j];f=j+1
        # Anchor the leading shoulder just as the second burst blooms.
        gaze=R([11.52+3.65*sin(f*.11),0,76.8+4.77*sin(f*.054)])
        def calc(x):
            p=x[:3];yaw,tilt,turn,scale=x[3:]
            q=R([tilt,1.76*sin(j*.054),turn])
            neck=p+q@[0,-.027,.626*scale]
            eyes=neck+gaze@[0,-.076,.046]
            joints=np.array([p+R([0,0,yaw])@[s*.079,0,0] for s in (-1,1)])
            return q,neck,eyes,joints
        def loss(x):
            p=x[:3];yaw,tilt,turn,scale=x[3:]
            q,n,e,joints=calc(x)
            length=norm(joints-steps,axis=1)
            return np.r_[(project10(e,c)-ref[0])*2.61,(project10(p,c)-ref[1])*.723,
                        p[1]*54.,(yaw-g[3])*.351,(tilt-g[4])*.533,
                        (turn-g[5])*.311,(scale-1.008)*316,
                        np.maximum(0,length-.795)*488.,np.maximum(0,length-.807)*1700.,
                        np.maximum(0,.484-length)*53.]
        sol=least_squares(loss,g,max_nfev=58)
        poses.append(sol.x)
    smooth=gaussian_filter1d(poses,1.087,axis=0)
    data=[];stats=[]
    for j,(c,v,ref) in enumerate(zip(cp,smooth,targets)):
        p=v[:3];yaw,tilt,turn,scale=v[3:]
        q=R([tilt,1.76*sin(j*.054),turn])
        f=j+1
        gaze=R([11.52+3.65*sin(f*.11),0,76.8+4.77*sin(f*.054)])
        # Under hard extension, bring the pelvis back towards the planted ankle.
        for _ in range(4):
            for i,s in enumerate((-1,1)):
                a=p+R([0,0,yaw])@[s*.079,0,0]
                d=a-feet[j,i]
                p-=max(0,norm(d)-.8069)*unit(d)
        neck=p+q@[0,-.027,.626*scale]
        eyes=neck+gaze@[0,-.076,.046]
        stats.append([*(project10(eyes,c)-ref[0]),*(project10(p,c)-ref[1])])
        knees=[]
        for i,s in enumerate((-1,1)):
            a=p+R([0,0,yaw])@[s*.079,0,0]
            b=feet[j,i]
            pole=unit(np.cross([0,1,0],b-a))*-1
            k=hinge(a,b,pole+[0,.058*s,0],.402,.405)
            knees.append(k)
        data.append(dict(hip=p,pelvis=yaw,head=gaze,roll=q,neck=neck,feet=feet[j],tilt=pose[j,:2],knees=knees))
    print('Projection MAE',np.abs(stats).mean(0).round(3),'peak',np.max(np.abs(stats),0).round(3))
    print('Lean, twist, neck min/max',smooth[:,4:].min(axis=0),smooth[:,4:].max(axis=0))
    return data


def swing(cp,states,ref):
    # When her right arm is forward, the distant fist is temporarily occluded by the hip.
    far=curve([(1,.32,.052,-.176),(14,.26,.089,-.18),(23,.198,.095,-.196),
          (39,-.145,.071,-.244),(51,-.248,.043,-.27),(67,-.226,.034,-.273),
          (76,-.165,.067,-.25),(84,.01,.091,-.194),(95,.189,.117,-.162),(120,.313,.127,-.119)])
    near_z=curve([(1,-.225),(21,-.26),(36,-.29),(46,-.24),(66,-.231),(92,-.261),
            (110,-.324),(120,-.362)])[:,0]
    for i,s in enumerate((-1,1)):
        cloud=[]
        for j,(c,st,p) in enumerate(zip(cp,states,ref)):
            f=j+1;q=st['roll'];hip=st['hip']
            o=hip+q@[.174*s,-.021,.432]
            if s>0:
                h=trace10(p[4],.231,c)
                h=mix(h,hip+[far[j,0],.26+far[j,1]*.3,.319+far[j,2]],ease(f,17,32)*(1-ease(f,79.,95.)))
                el=o+np.array([-.222,.152,-.204])*(1.-ease(f,84.,107.))+np.array([.137,.142,-.191])*ease(f,83.,106.)
            else:
                h=trace10(p[3],near_z[j],c)
                el=trace10(p[2],min(-.267,near_z[j]-.042),c)
            aim=unit(h-o)
            shrink=max(0.,norm(h-o)-.589)
            o+=aim*min(.024,shrink*.4)
            h-=aim*max(0.,norm(h-o)-.591)
            h+=aim*max(0.,.272-norm(h-o))
            cloud.append([o,el,h])
        g=gaussian_filter1d(np.array(cloud),1.711,axis=0)
        elbows=[]
        b=norm([.002,.314,.028])
        for o,e,h in g:
            elbows.append(hinge(o,h,e-o,.285,b))
        for _ in range(2):
            pred=gaussian_filter1d(elbows,2.581,axis=0)
            elbows=[hinge(o,h,p-o,.285,b) for p,(o,e,h) in zip(pred,g)]
        wrists=[]
        for j,((o,e,h),a) in enumerate(zip(g,elbows)):
            t=glove_angles(h-a,[.13,s,.16])@align(s)
            w=h-t@[.002*s,-.059,-.028]
            assert abs(norm(w-a)-.255)<.00001
            states[j].setdefault('arms',[]).append(dict(origin=o,elbow=a,wrist=w,hand=t))
            wrists.append(w)
        for label,pts in [('elbow',elbows),('wrist',wrists)]:
            v=norm(np.diff(pts,axis=0),axis=1)
            print(s,label,'peak',v.max().round(4),'at',v.argmax()+2)
    return states

def fit():
    c,rd=solve_view()
    ref,angles=targets()
    feet=footwork(c,rd,ref,angles)
    frames=swing(c,stack(c,ref,angles,feet),ref)
    return dict(cp=c,road=rd,frames=frames,reference=ref,view=degrees(2*atan(240./F)))
if __name__=='__main__':dump(fit(),SOURCE/'stride.json')
