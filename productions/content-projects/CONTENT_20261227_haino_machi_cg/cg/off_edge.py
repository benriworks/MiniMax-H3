"""C11. Bake the leap, including rigid shoe/ledge contacts and camera tilt."""
from flight_path import *

def flyby():
    X=np.load(D/'plane11.npy')
    # For six frames the toes carry the weight, then the arc takes over.
    X[:6]=X[0]
    cams=compose(X)
    acting=np.array(jget(SOURCE/'acting-11.json')['keys'])
    outsole=np.load(SOURCE/'soles.npz')
    frames=[];trace=[]
    for j,(x,c,fact) in enumerate(zip(X,cams,acting)):
        f=j+1
        view=c['lens']
        B,p,n,k,a,w,sh=joints(x)
        Q=view@B
        heading=R(fact[:3]);face=1-ease(f,36,47)
        look=slerp(Rx(x[7]),B.T@heading,face)
        # At first only the toes are over the flashing. Put both floor
        # witnesses inside the cap and release them in the same cut.
        lift=ease(f,6.,12.)
        P=c['pos']+np.array([0,.068,-.0041])*(1.-ease(f,8,29))
        feet=[];test=[f];hands=[]
        for i,s in enumerate((-1,1)):
            # Plantar flexion at takeoff. The ankles relax then roll with the air.
            rock=13+10.3*ease(f,6,17)-12.8*ease(f,23,45)
            rock+=8.667*ease(f,45,67)+3.715*sin((f-16)*.11+s)*ease(f,35,64)
            foot=Rx(x[10+i]+rock)@Ry(s*(3.1+3.13*ease(f,22,43)))@Rz(s*5.22)
            mesh=outsole[str(s)]*.001@(Q@foot).T
            at=P+Q@a[i]
            at[2]-=(at[2]+mesh[:,2].min()-.00048)*(1.-ease(f,6,9))
            witness=at+mesh[mesh[:,2].argmin()]
            test.extend(witness)
            feet.append(dict(ankle=Q.T@(at-P),knee=k[i],foot=foot))
            delta=w[i]-sh-np.array([s*.178,0,0])
            hands.append(dict(root=sh+np.array([s*.178,0,0]),wrist=w[i],fingers=delta+[s*.034,-.086+.058*sin(f*.126+s),-.044]))
        c['camera']+=P-c['pos']
        c['pos']=P
        c.update(root=Q,neck=n,head=look,expression=fact[6:],feet=feet,hands=hands)
        frames.append(c)
        facept=P+Q@(n+look@np.array([0,-.077,.046]))
        test.extend(screen((facept-c['camera'])@view))
        trace.append(test)
    a=np.stack(trace)
    np.savetxt(D/'toe11.csv',a,delimiter=',',fmt='%.6f',header='frame,xR,yR,zR,xL,yL,zL,eyeX,eyeY')
    print(a[[0,5,6,7,8,10,12,18,29,34,38,42]].round(3))
    for part in ('camera','pos','lens','root','head'):
        seq=np.array([g[part] for g in cams])
        if seq.ndim==2:v=norm(np.diff(seq,axis=0),axis=1)
        else:v=(Rotation.from_matrix(seq[:-1]).inv()*Rotation.from_matrix(seq[1:])).magnitude()*180/pi
        print(part,'peak/frame',v.max().round(5),'at',v.argmax()+2)
    dump(dict(frames=frames,angle=50.,street=GROUND),SOURCE/'plunge.json')
if __name__=='__main__':flyby()
