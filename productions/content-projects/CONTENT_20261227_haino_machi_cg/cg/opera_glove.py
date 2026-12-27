"""Seamless black rubber glove over the existing finger controls, C28.
Each section is cut perpendicular to the phalanx. Shared webs join four
fingers to the palm. The angle at the wrist is blended into the gauntlet.
The single continuous outer surface is kept in the wrist's local space.
"""
from pumps import *

def surface(a):
    hand=a.hands[-1];qt=hand.root.rotation_quaternion
    inv=qt.inverted()
    elbow=a.elbows[-1]
    span=(hand.current-elbow)
    axis=(inv@span).normalized()
    wrist=V((0,-1,0))
    cuff=wrist.rotation_difference(axis)
    vs=[];fs=[]
    def point(p):
        k=len(vs);vs.append(p);return k
    def link(r,q):
        n=len(r)
        assert n==len(q)
        for i in range(n):
            j=(i+1)%n;fs.append((r[i],r[j],q[j],q[i]))
    def section(space,radius,thick,splay,palm=False):
        # Two edges for each finger side, four across the nail.
        p=[];clamp=[]
        centre=axis*min(0,space)+wrist*max(0,space)
        rot=Quaternion().slerp(cuff,splay)
        for side in (-1,1):
            for i in range(17):
                t=side*(1-i*.125)
                x=t*radius
                z=thick*side*(.392+.608*sqrt(max(0,1-t*t)))
                theta=atan2(z,x)
                if palm:
                    z+=.00241*exp(-((space-.069)/.015)**2)*cos(4*pi*t+pi)*(.58+.42*side)
                    z+=.00109*exp(-((space-.043)/.017)**2)*cos(4*pi*t+pi)
                    if side>0:z+=.0035*exp(-((space-.068)/.024)**2)
                    x+=.00173*side*exp(-((space-.069)/.014)**2)
                    if side<0:z-=.0041*exp(-((x-.021)/.013)**2)*exp(-((space-.035)/.019)**2)
                else:
                    ripple=.00571*sin(88.9*space+1.12*cos(theta*3)-1.1*sin(2*theta))+.0024*cos(52*space+3*theta)
                    ripple*=ease(space,-.019,-.059)
                    x+=ripple*cos(theta);z+=ripple*sin(theta)
                y=(.0067*max(0,-t)**3-.002*max(0,t))*ease(space,.031,.073)
                p.append(point(centre+rot@V((x,y,z))))
            p.append(point(centre+rot@V((-side*radius*1.039,0,.0))))
        return p
    last=None
    for length,rad,thick in [(-.152,.049,.048),(-.147,.051,.05),(-.144,.051,.048),
          (-.141,.048,.046),(-.128,.052,.047),(-.108,.052,.046),(-.096,.046,.043),
          (-.084,.049,.046),(-.073,.046,.041),(-.062,.041,.038),(-.054,.038,.036),
          (-.042,.042,.038),(-.034,.039,.036),(-.026,.035,.032),(-.018,.034,.031),
          (-.007,.036,.029),(.004,.034,.026),(.016,.034,.023),(.031,.036,.021),
          (.046,.04,.019),(.058,.041,.018),(.066,.042,.016),(.069,.041,.014)]:
        r=section(length*.833 if length<0 else length,rad,thick,ease(length,.018,-.033),length>0)
        if last:link(last,r)
        else:fs.append(tuple(reversed(r)))
        last=r
    mid=[last[-1]]+[point(V(((i-2)*.0203,-.072,0.))) for i in range(1,4)]+[last[17]]
    tips=[]
    for j,chain in enumerate(hand.fingers):
        if j>3:continue
        digit=3-j
        # Share the three interior finger webs; no floating phalanx meshes.
        r=last[digit*4:digit*4+5]+[mid[digit+1]]+last[18+j*4:18+j*4+5]+[mid[digit]]
        length=(.075,.083,.078,.063)[j]
        radius=(.0111,.01233,.01172,.01036)[j]
        p=chain[0].location.copy()
        rot=Quaternion()
        scale=length/.075
        for k,bone in enumerate(chain):
            rot1=rot@(bone.rotation_quaternion if bone.rotation_mode=='QUATERNION' else bone.rotation_euler.to_quaternion())
            u=rot@wrist;v=rot1@wrist
            d=(.465,.286,.249)[k]*length
            shape=[(.002,.967,.46),(.007,1.056,.812),(.014,1.009,1),(.022,.952,1)] if k==0 else [
               (-.007,.938,0),(-.004,1.009,.211),(.0,1.048,.504),(.005,.981,.838),(.009,.934,1)]
            if k==2:
                shape+=[(.014,.92,1),(d/scale,.858,1),(d/scale+.0032,.749,1),
                        (d/scale+.00564,.51,1),(d/scale+.00668,.142,1)]
            for pos,m,t in shape:
                centre=p+(u if pos<0 else v)*pos*scale
                q=rot.slerp(rot1,t)
                ring=[]
                for deg in [-153,-122,-90,-58,-27,0,27,58,90,122,153,180]:
                    angle=R(deg)
                    w=radius*m*(1-.027*k)
                    z=sin(angle)*w*(1.236 if k==0 else 1.036)
                    x=cos(angle)*w*(.931 if k==0 else .977)
                    if k==2 and pos>=.013:z-=.00069*(1-abs(cos(angle)))
                    if z>0 and k==0:z+=.00657*ease(pos,.023,.002)
                    if k==0 and j==0:x+=.00164*ease(pos,.026,.001)
                    ring.append(point(centre+q@V((x,0,z))))
                link(r,ring);r=ring
            rot=rot1;p+=v*d
        tips.append(len(vs))
        fs.append(tuple(r))
    return vs,fs,tips

class Rubber:
    def __init__(self,a,cuffs):
        self.a=a
        self.shell=None
        hand=a.hands[-1]
        # Retain the existing transform controls for the other fingers and thumb.
        for item in hand.root.children_recursive:
            if item.type in ('MESH','CURVE'):
                if item.name.startswith('Thenar'):continue
                if item.parent.name.startswith('Thumb'):continue
                item.hide_render=True
                item.hide_set(True)
        cuffs[-1].hide_render=True;cuffs[-1].hide_set(True)
        sleeve=a.rig.objects['arm',-1]
        for p in sleeve.data.polygons:
            if p.center.z<.394:p.material_index=0
        for v in sleeve.data.vertices:
            k=1.-.412*ease(v.co.z,.363,.423)-.276*ease(v.co.z,.473,.529)
            v.co.x*=k;v.co.y*=k
    def bake(self,f):
        vs,fs,tips=surface(self.a)
        if self.shell is None:
            material=bpy.data.materials['Protective latex']
            self.shell=mesh('Gauntlet • continuous',vs,fs,material,self.a.hands[-1].root,smooth=True)
            self.shell['finger_boundary']=tips
            subdiv(self.shell,2)
            self.shell.shape_key_add(name='Rest')
        else:
            # Offline deformation cache. No Python must run when the .blend is opened.
            sh=skey(self.shell,'Grip %03d'%f,vs)
            for j,u in [(f-1,0.),(f,1.),(f+1,0.)]:
                sh.value=u;key(sh,j,'value')
