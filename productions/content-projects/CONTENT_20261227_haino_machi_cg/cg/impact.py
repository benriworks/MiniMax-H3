"""Contact pass for C02-03. Use the surface of the individual articulated fingers."""
from anatomy import *

def vertices(items,dg,root):
    result=[]
    for u in items:
        if u.type!='MESH':continue
        obj0=u.evaluated_get(dg)
        p=np.empty(3*len(obj0.data.vertices),dtype=np.float32)
        obj0.data.vertices.foreach_get('co',p)
        M=np.array(root.matrix_world.inverted()@obj0.matrix_world)
        result.append(p.reshape(-1,3)@M[:3,:3].T+M[:3,3])
    return np.concatenate(result)
class Support:
    def __init__(self,hand,shoe,dg):
        self.sh=hand
        self.s=hand.s
        self.heel=vertices(hand.root.children,dg,hand.root)
        self.sole=vertices(shoe.root.children,dg,shoe.root)
        self.digits=[[vertices(o.children,dg,o) for o in chain] for chain in hand.fingers]
    def foot_elevation(self,q):
        return -np.min(self.sole@np.array(Q(q).to_matrix())[2])
    def fingers(self,f,wrist,weight,curl):
        w=np.asarray(wrist.to_matrix())[2]
        actual=-np.min(self.heel@w)
        lift=actual+.000291
        bottom=0
        for i,chain in enumerate(self.sh.fingers):
            p1,p2,p3=chain
            src=np.array([list(degrees(a) for a in obj0.rotation_euler) for obj0 in chain])
            digits=self.digits[i]
            def shape(rots):
                cloud=digits[2]
                for j in (2,1):
                    cloud=cloud@np.asarray(Q(rots[j]).to_matrix()).T+np.asarray(chain[j].location)
                    cloud=np.concatenate([cloud,digits[j-1]])
                return cloud
            if weight>0:
                # Spread, brace, flex the distal joints, release. The base joint is free
                # to rotate until the lowest part of the pad touches the roof.
                dst=src.copy()
                if i==4:
                    dst=np.array([[2.4,8.*self.s,-31.*self.s],[4.5,4.*self.s,6.*self.s],[9.6,0.,5.2*self.s]])
                    dst[1,0]+=curl*10.7;dst[2,0]+=curl*17
                else:
                    dst[0,2]=self.s*[-7.16,-.78,6.61,14.02][i]*(1.-.49*curl)
                    dst[1,0]=3.2+curl*48.6
                    dst[2,0]=1.2+curl*31.8
                cloud=shape(dst)
                axis_z=np.asarray(p1.location)@w
                lo,hi=-60.,33.
                for j in range(15):
                    h=(lo+hi)*.5
                    dst[0,0]=h
                    floor=np.min(cloud@(w@np.asarray(Q(dst[0]).to_matrix())))+axis_z
                    if floor+lift<.000243:hi=h
                    else:lo=h
                dst[0,0]=lo
                src+=weight*(dst-src)
                for o,rot in zip(chain,src):put(o,f,rot=rot)
            floor=np.min(shape(src)@(w@np.asarray(Q(src[0]).to_matrix())))+np.asarray(p1.location)@w
            bottom=max(bottom,-float(floor))
        return max(bottom+.000091,lift)
