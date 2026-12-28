"""C18. A focus pull between the runner and the crowd on the empty street."""
from arcade import *

def run_front(a,k):
    d=jget(SOURCE/'race.json')
    assert abs(a.scale-d['scale'])<1e-7
    Set.scene.render.use_motion_blur=True
    Set.scene.render.motion_blur_shutter=.226
    cam0=V(d['camera'])
    cam=camera(cam0,(0,0,cam0.z),degrees(2*atan(360/d['focal'])),fstop=1.57)
    dof=cam.data.dof
    bounce=area('The bright end of the road',(.896,-3.336,2.384),(0,0,1.524),'fbe7ef',88,1.623)
    for f,row in enumerate(d['keys'],1):
        hip=V(row[:3]);r=Q((0,0,row[3]));ph=row[4]
        ch=Q(row[5:8]);hd=Q(row[8:11])
        feet={};arms={}
        for s,j in [(-1,13),(1,19)]:
            feet[s]=(r.inverted()@(V(row[j:j+3])-hip)/a.scale,
                        r.inverted()@Q(row[j+3:j+6]),(s*.077,-1,.002))
            u=cos(pi2*(ph+.096))*s
            shoulder=ch@V((.175*s*a.width,0,.431))
            target=V((s*(.241-.093*u+.026*max(0,-u)+.012*sin(pi2*ph)), -.201-.249*u, .121+.176*u+.065*u*u))
            v=target-shoulder
            if v.length>.531:target=shoulder+.531*v.normalized()
            q=fingers_along((-.412*s,-.736,-.35+.721*u),(s,.05,.146))
            arms[s]=(target,q,[.811,.874,.897,.925,.923],.054,(.437*s,.822,-1.027))
        a.pose(f,hip,r,hip=(0,0,0),feet=feet,torso=ch,head=hd,arms=arms,
               neck=(0,-.044,.626),jaw=min(.74,.107+row[12]*1.73),blink=.073+.714*row[11],look=(-2.4,-3.76),brow=.638,closed=.081)
        d1=12.831-.0276*f
        eye=(a.wp()-cam0).y
        dof.focus_distance=mix(d1,max(1.47,eye),ease(f,8.33,22.72)*ease(f,51,38))
        dof.aperture_fstop=path(f,(1,1.523),(14,1.978),(34,3.893),(48,4.423),(62,2.622),(120,3.18))
        key(dof,f,'focus_distance','aperture_fstop')
        put(bounce,f,(hip.x+.896,hip.y-3.336,2.384))
        put(k,f,(-1.714,hip.y-2.3,3.357))
    mark('Acquire the runner',.726);mark('Pass to camera right',2.179);mark('Return to the crowd',2.348)
    a.report()
    aerial('96a8b4',11.179,36.25,.713)
    Set.scene.view_settings.exposure=-.901
