"""Blocking in metres against three real stair nosings. The planted foot
rolls at the radius measured from the appropriate boot, including the child's.
"""
from evac import *
from footpath import Steps

# x, y, bearing, height of support, lean. Camera at y=0.
PLAN={
 181:[(1,1.29,8.902,83,.083,8),(11,1.357,8.921,86,.114,8),(21,1.536,8.956,91,.239,8),
      (28,1.742,8.94,90,.302,8),(36,1.901,8.931,89,.481,8),(44,2.053,8.959,90,.587,8),
      (52,2.234,8.931,91,.723,6),(64,2.532,8.883,89,.723,4),(82,2.924,8.916,111,.723,4),
      (98,3.164,9.132,152,.723,4),(120,3.213,9.651,180,.723,4)],
 63:[(1,.731,9.162,43,0,4),(12,.803,9.07,50,0,4),(26,.908,8.991,62,0,4),
     (38,1.065,8.956,66,0,4),(49,1.218,8.941,75,0,5),(59,1.319,8.909,81,.006,6),
     (66,1.399,8.842,87,.047,8),(77,1.642,8.905,91,.245,10),(86,1.792,8.914,91,.375,9),
     (94,1.968,8.896,92,.489,8),(102,2.106,8.882,91,.607,7),(110,2.251,8.896,89,.722,4),(120,2.583,8.891,93,.723,4)],
 42:[(1,.27,8.993,28,0,3),(11,.359,8.957,29,0,3),(21,.45,8.803,31,0,4),
     (31,.54,8.761,39,0,4),(43,.656,8.759,43,0,4),(58,.788,8.681,60,0,4),
     (70,.924,8.663,69,0,4),(80,1.095,8.646,78,0,5),(89,1.267,8.647,81,0,6),
     (95,1.364,8.646,89,.061,11),(103,1.516,8.676,89,.227,14),
     (110,1.66,8.699,90,.249,13),(120,1.846,8.712,88,.42,10)]}
# Contact starts, localised toe-off times and landings. Side +1 is the actor's left.
STEPS={
 181:{-1:[(-17,1.178,8.775,75,0),(26,1.886,8.808,87,2,10),(55,2.404,8.814,82,3,40),
      (83,2.981,8.814,108,3,69),(115,3.32,9.54,169,3,97)],
     1:[(-3,1.579,8.991,95,1),(40,2.212,9.033,91,3,26),(69,2.704,8.974,97,3,55),
      (97,3.078,9.177,143,3,83),(129,3.128,9.831,182,3,115)]},
 63:{-1:[(-17,.531,9.063,53,0),(16,.849,8.831,51,0,-2),(60,1.573,8.822,85,1,44),
         (96,2.211,8.817,87,3,79),(124,2.742,8.767,80,3,109)],
     1:[(-4,.776,9.194,51,0),(40,1.236,9.007,76,0,22),(79,1.897,8.989,96,2,60),
        (109,2.453,8.982,92,3,96),(142,3.12,8.999,102,3,124)]},
 42:{-1:[(-6,.23,8.847,31,0),(37,.62,8.684,54,0,20),(74,1.037,8.55,69,0,59),
          (109,1.847,8.605,86,2,94),(142,2.349,8.629,84,3,124)],
     1:[(-21,.106,9.146,26,0),(16,.473,8.908,49,0,0),(57,.836,8.772,63,0,42),
         (94,1.566,8.714,95,1,76),(124,2.167,8.762,95,3,109)]}
}
def angled(yaw,v):return Q((0,0,yaw))@V(v)
def surface(x):return np.clip(np.floor((x-LIP+.00031)/TREAD)+1,0,3)*RISE
def footprint(f,m,s):
    steps=STEPS[m.id][s];k=0
    while k+1<len(steps) and steps[k+1][0]<=f:k+=1
    _,x0,y0,a0,h0,*_=steps[k]
    x=x0;y=y0;angle=a0;pitch=0;z=h0*RISE
    if k+1<len(steps):
        end,x1,y1,a1,h1,start=steps[k+1]
        if f>=start:
            u=(f-start)/(end-start)
            step=h1>h0
            v=ease(u,.221 if step else .079,.988)
            angle=mix(a0,a1,ease(u,.177,.893))
            pitch=path(u,(0,0),(.161,22),(.334,37 if step else 26),(.528,19 if step else 8),(.792,-3.6 if step else -9.2),(1,0))
            lift=path(u,(0,0),(.119,.0034),(.32,.051),(.524,.079),(.788,.031),(1,0))
            dx,dy=angled(angle,(s*.028*sin(u*pi)**2,0,0)).xy
            x=mix(x0,x1,v)+dx;y=mix(y0,y1,v)+dy
            z+=RISE*(h1-h0)*ease(u,.101,.686)+lift
    roll=np.interp(pitch,*m.steps.wheel[s])*m.a.scale
    x+=roll*sin(R(angle));y-=roll*cos(R(angle))
    q=Q((pitch,0,angle))
    v=(m.steps.mesh[s]@np.asarray(q.to_matrix()).T)*m.a.scale
    level=max(z-v[:,2].min(),np.max(surface(x+v[:,0]+.017)-v[:,2]))
    return V((x,y,level+.00084)),q

class BusMover:
    def __init__(self,i,a):
        self.id=i;self.a=a
        self.steps=Steps(a,[row[:3] for row in PLAN[i]],.83,.135)
        self.prev=None
    def sample(self,f):
        i=self.id;a=self.a;scale=a.scale
        x,y,yaw,z,lean=spline(f,PLAN[i])
        yaw=float(yaw)
        phase=(f+{181:3,63:13,42:-4}[i])/({181:29,63:44,42:38}[i])
        m=gait(phase,False,.73,.628,lean)
        pos=V((x,y,z));q=Q((0,0,yaw))
        m['hip'].z=.856+.006*sin(4*pi*phase)
        m['hip'].x*=.613
        maxz=100
        for side in (-1,1):
            p,rot=footprint(f,self,side)
            local=q.inverted()@(p-pos)/scale
            u,v=local[:2]
            maxz=min(maxz,local.z+sqrt(max(.005,.807**2-(u-m['hip'].x-.079*side)**2-(v-m['hip'].y)**2)))
            m['feet'][side]=(local,q.inverted()@rot,(.111*side,-1,.027))
        down=min(0,maxz-m['hip'].z)
        pos.z+=down*scale
        for side in (-1,1):m['feet'][side][0].z-=down
        # Close the yaw as the girl steps up and the woman turns back to her.
        turn=0.
        if i==42:
            target=path(f,(1,44),(13,39),(26,-6),(38,-25),(51,-22),(62,15),(72,52),(85,73),(104,87),(120,86))
            turn=np.clip(target-yaw,-63,48)
        elif i==63:turn=path(f,(1,13),(26,17),(42,12),(67,7),(77,-12),(96,-15),(120,-3))
        else:turn=-6+4*sin(2.31*phase)
        m['head']=(-lean+3.48+4.6*cos(f*.074)-9.72*(i==42)*(1-ease(f,39,66)),-1.5+2.67*sin(phase*5.7),turn)
        m['pos']=pos;m['rot']=q
        # Give the outside elbow room at the jamb and soften the swing on the stairs.
        for side in (-1,1):
            arm=m['arms'][side]
            m['arms'][side]=blend_limb(arm,loose(side,.231,.791),ease(x,1.12,1.61)*.886)
        self.m=m
        return self
    def point(self,p):return self.m['pos']+self.m['rot']@(V(p)*self.a.scale)
    def actor(self,p):return self.m['rot'].inverted()@(V(p)-self.m['pos'])/self.a.scale
    def shoulder(self,s):return self.point(self.m['hip']+self.m['torso']@V((s*.175*self.a.width,0,.431)))
    def reach(self,s,p,k,curl=.51,back=None):
        a=self.a
        origin=self.actor(self.shoulder(s))
        u=self.actor(p)-origin;d=u.normalized()
        wrist=origin+d*min(.537,max(.184,u.length-.071))
        if back is None:back=(s,.033,.063)
        q=fingers_along(d,back)
        limb=(wrist,q,curl,.076,(s*.548,.641,-.84))
        self.m['arms'][s]=blend_limb(self.m['arms'][s],limb,k)
    def hold(self,s,p,rotation,k,bend):
        wrist=self.actor(p)
        limb=(wrist,self.m['rot'].inverted()@rotation,bend,.095,(s*.394,.747,-.826))
        self.m['arms'][s]=blend_limb(self.m['arms'][s],limb,k)
    def perform(self,f):
        self.a.pose(f,**self.m)

def join_hands(parent,kid,f):
    # One moving contact for both performers. Mark the back of the hand in world space.
    w=1-ease(f,78,86)
    if not w:return
    p=parent.shoulder(-1);k=kid.shoulder(1)
    h=p.lerp(k,.47)
    h.z=.761+.013*sin(f*.218)+.315*ease(f,62,88)
    h.x+=.027*cos(f*.126)-.017*(1-ease(f,26,39));h.y-=.038
    for it in range(6):
        for o,d in ((p,.606*parent.a.scale),(k,.586*kid.a.scale)):
            if (h-o).length>d:h=o+(h-o).normalized()*d
    v=unit(h-p+V((-.019,.029,.006)));v1=unit(h-k+V((.04,.019,.035)))
    u=V((.014,-.011,.005))
    palm=h+u
    # Preserve contact around the thumb without straightening the wrist on the step.
    parent.hold(-1,palm-v*(.072*parent.a.scale),fingers_along(v,(.29,-.927,.013)),w,[.791,.83,.836,.871,.767])
    palm=h-u*.72
    kid.hold(1,palm-v1*(.079*kid.a.scale),fingers_along(v1,(-.303,.885,.184)),w,[.793,.751,.764,.684,.561])
    arm=parent.m['arms'][-1]
    parent.m['arms'][-1]=(*arm[:4],mix(arm[4],(-.73,-.178,-.57),w))
    arm=kid.m['arms'][1]
    kid.m['arms'][1]=(*arm[:4],mix(arm[4],(.43,.513,-.92),w))

def rail(m,f,start,end,z1,z2):
    k=ease(f,start-11,start)*(1-ease(f,end+3,end+16))
    if k<.001:return
    # Thumb upwards, straight horizontal palm, fingers cupped around the vertical tube.
    z=mix(z1,z2,ease(f,start+3,end-3))
    a=V((1.683,DOOR+.525,z))
    rot=fingers_along((0,1,0),(-1,0,0))
    opening=ease(f,end,end+2)
    approach=(1-ease(f,start-1,start)) if f<=start else ease(f,end+1,end+4)
    center=a+rot@V((0,.08,.033))*m.a.scale+V((-.095*approach,-.029*approach-.111*ease(f,end+3,end+7),0))
    m.hold(1,center,rot,k,[.4-.259*opening]*4+[.903])
    u=ease(f,end+3,end+7)*(1-ease(f,end+9,end+15))
    if u:
        w=m.m['arms'][1]
        m.m['arms'][1]=(*w[:4],mix(w[4],(-.137,.956,-.727),u))

def boarding(lead,parent,child):
    lead=BusMover(181,lead);parent=BusMover(63,parent);child=BusMover(42,child)
    for f in Set.frames(1):
        lead.sample(f);parent.sample(f);child.sample(f)
        join_hands(parent,child,f)
        rail(lead,f,1,20,1.426,1.64)
        rail(parent,f,54,76,1.333,1.591)
        child.reach(1,(1.71,DOOR+.061,1.06+.26*ease(f,92,114)),ease(f,87,96)*(1-ease(f,102,115)))
        for who in (lead,parent,child):who.perform(f)
    for mover in (lead,parent,child):
        print('BOARDED',mover.id,mover.a.maxext,len(mover.a.warnings),flush=True)
