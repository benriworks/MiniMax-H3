"""World-space stance and heel-to-toe rotation along a marked path.
Every contact uses the evaluated shoe geometry for that particular boot.
"""
from movement import *
from launch import spline

class Steps:
    def __init__(self,a,marks,stride,offset,correction=None):
        self.a=a
        self.stride=stride
        self.offset=offset
        self.xys=np.array([spline(f,marks)+(0 if correction is None else correction(f)) for f in Set.frames(1)])
        dist=np.linalg.norm(np.diff(self.xys,axis=0),axis=1)
        self.length=np.r_[0.,np.cumsum(dist)]
        self.period=stride*a.scale
        self.i=0
        self.mesh={};self.wheel={}
        dg=bpy.context.evaluated_depsgraph_get();dg.update()
        for s in (-1,1):
            sole=a.shoes[s].root
            inv=sole.matrix_world.inverted()
            v=[]
            for ob in sole.children_recursive:
                if ob.type!='MESH':continue
                obj=ob.evaluated_get(dg)
                pose=inv@obj.matrix_world
                u=np.empty(3*len(obj.data.vertices),dtype=np.float32)
                obj.data.vertices.foreach_get('co',u)
                t=np.asarray(pose)
                v.append(u.reshape(-1,3)@t[:3,:3].T+t[:3,3])
            self.mesh[s]=np.concatenate(v)
            az=np.arange(-16.,42.,.5)
            h=np.array([-min(self.mesh[s]@np.asarray(Q((ang,0,0)).to_matrix())[2]) for ang in az])
            d=np.r_[0,np.cumsum(.5*(h[:-1]+h[1:])*np.diff(np.radians(az)))]
            self.wheel[s]=(az,d-d[32])
    def travel(self,d):
        # Linear continuation beyond each endpoint avoids shortening the last step.
        t=self.length;v=self.xys
        index=min(len(t)-2,max(0,int(np.searchsorted(t,d,side='right'))-1))
        dx=max(t[index+1]-t[index],1e-10)
        return v[index]+(v[index+1]-v[index])*((d-t[index])/dx)
    def sample(self,f):
        d=self.length[f-1]
        self.i=d/self.period+self.offset
        return self.xys[f-1],self.i
    def plant(self,xy,az,feet):
        a=self.a
        for side in (-1,1):
            phase=(self.i+(0 if side==1 else .5))%1
            p0,q0,pole=feet[side]
            contact=.595
            stance=self.length[round(np.argmin(np.linalg.norm(self.xys-xy,axis=1)))]+(.24-phase)*self.period
            def mark(d):
                p=self.travel(d)
                direction=self.travel(d+.219)-self.travel(d-.183)
                ang=degrees(atan2(direction[0],-direction[1]))
                w=Q((0,0,ang))@V((.098*side*a.scale,0,0))
                return (*tuple(p+w.xy),ang)
            if phase<=contact:
                x0,y0,angle=mark(stance)
                angle+=side*5.3
                h=0.
                pitch=path(phase,(0,-11.2),(.063,0),(.391,0),(.467,5.13),(.54,21.1),(contact,31.6))
            else:
                w=(phase-contact)/(1-contact)
                x1,y1,z1=mark(stance)
                x2,y2,z2=mark(stance+self.period)
                progress=ease(w,.016,.978)
                n=sin(w*pi)
                ds=.0342*side*n*n
                x0=x1+(x2-x1)*progress+ds*cos(R(az))
                y0=y1+(y2-y1)*progress+ds*sin(R(az))
                angle=z1+((z2-z1+180)%360-180)*progress+side*(5.3+6.5*n*n)
                h=path(w,(0,0),(.17,.038),(.361,.075),(.61,.064),(.894,.023),(1,0))
                pitch=path(w,(0,31.6),(.16,37),(.313,24),(.568,-.24),(.836,-13.1),(1,-11.2))
            # Fixed radius for toe roll and heel strike is insufficient for the curved sole.
            distance=np.interp(pitch,*self.wheel[side])*a.scale
            x=x0+distance*sin(R(angle));y=y0-distance*cos(R(angle))
            q=Q((pitch,0,angle-az))
            rel=Q((0,0,-az))@V((x-xy[0],y-xy[1],0))/a.scale
            cloud=self.mesh[side]
            heights=cloud@np.asarray(q.to_matrix())[2]
            low=-min(heights)+.00052
            if Set.shot==5 and abs(x-10.36)<.38:
                wx=cloud@np.asarray(Q((pitch,0,angle)).to_matrix())[0]*a.scale+x
                step=ease(abs(wx-10.363).min(),.113,.094)
                low+=.0178*step/a.scale
            rel.z=low+h
            feet[side]=(rel,q,pole)
