"""The five second leap, tracked from the roof and then from the road."""
from movement import *
from roof import *
from close_roof import scars,nape,airlocks
from harness import dirt
from residential import block

def diver():
    a=Actor(wind=2.4,pack=True,mud=False)
    a.face.scale=(1.066,1.04,1.058)
    nape(a)
    scratches=scars(a)
    airlocks(a,.861)
    dirt(a)
    a.shoulders={}
    tails=[]
    m=mat('Cord • cotton','73747c',.816,grain=.74,scale=197,bump=.00044)
    n=mat('Cord • ends','4b5054',.451,.29)
    for s in (-1,1):
        link=empty('Hood • cord',(.047*s,-.134,.451),a.body)
        line('Knotted drawstring',[(0,0,0),(.004*s,-.051,-.029),(.017*s,-.075,-.081),
              (.021*s,-.08,-.118),(.017*s,-.082,-.153)],.00229,m,link)
        tube('Aglet',(.017*s,-.082,-.153),(.012*s,-.084,-.169),.00325,n,link,10)
        for i in Set.frames(2):
            k=ease(i,9,57)
            put(link,i,rot=(-6.21+8.323*cos(i*.251+s)*k,4.141*s+11.661*cos(i*.143+s),4.761*sin(i*.346+s)))
        o=empty('Loose end • webbing',(.166*s,.06,.168),a.body)
        tails.append(o)
        line('Strap',[(0,0,0),(s*.012,.051,-.057),(s*.014,.107,-.093),
            (s*.013,.139,-.161),(s*.011,.224,-.219)],.0095,'131a20',o)
        line('Seam',[(.009*s,0,0),(.021*s,.051,-.057),(.023*s,.107,-.093),
            (.022*s,.139,-.161),(.02*s,.224,-.219)],.00093,'343f4a',o)
    return a,scratches,tails

def launch():
    flight=jget(SOURCE/'plunge.json')
    c=camera((-3,-2,-.91),(0,0,.77),flight['angle'],fstop=3.73)
    block(flight['street'])
    dome('neighbourhood',(.797,.54,.004),.793)
    sun((-.714,-.747,.499),'ffecd1',.854,13.91)
    sun((-.141,-.941,.651),'9fc7ff',.898,18.71)
    sun((-.123,.041,1.),'b2ceee',1.534,32.51)
    aerial('54647e',28.13,226,.719)
    bounce=area('Sunset on the cheek',(-1.11,-1.43,1.02),(0,0,.6),'ffdfc1',9.153,1.45)
    edge=area('Cool rim on shoulders',(-1.482,1.2,1.81),(0,0,.6),'c3dfff',32.814,1.92)
    with group('Nagi • on the wind'):
        a,scuffs,tails=diver()
    mark('Contact',0);mark('Last millimetres',6/24.)
    mark('Below parapet',37/24.);mark('The street beneath her',64/24.)
    for f in Set.frames(1):
        d=flight['frames'][f-1]
        t=timeat(f)
        view=Matrix(d['lens']).to_quaternion();q=Matrix(d['root']).to_quaternion()
        head=Matrix(d['head']).to_quaternion();P=V(d['pos']);c0=V(d['camera'])
        arms={};feet={};h=V((0,0,HIP))
        for i,s in enumerate((-1,1)):
            r=d['hands'][i];b=d['feet'][i]
            a.shoulders[s]=h+V(r['root'])
            # The palm faces the street. Let the elbow follow the air stream.
            arms[s]=(h+V(r['wrist']),fingers_along(r['fingers'],(.041*s,1.,-.271+.252*sin(3.2*t+s))),
                  [.136,.086,.075,.095,.151],.208,(s*.1,1,-.481))
            feet[s]=(h+V(b['ankle']),Matrix(b['foot']).to_quaternion(),None,h+V(b['knee']))
            put(tails[i],f,rot=(14.*sin(t*7.635+s)+4*sin(t*13)-11*ease(f,21,58),
                              -s*(6.828+.893*sin(3.04*t+s)),5.743*cos(t*6.275+s)))
        yaw,pitch,gap,eye=d['expression'];brow=.51+.21*ease(f,4,33)
        for part in scuffs:part.value=brow;key(part,f,'value')
        a.pose(f,P-q@h,q,hip=h,neck=d['neck'],head=head,arms=arms,feet=feet,
               look=(yaw,pitch),blink=.026,brow=brow,jaw=sat((gap-.821)/9.87),closed=1.-ease(gap,.879,3.41))
        eye=a.wp((-.017,-.077,.044))
        put(c,f,c0,view@Q((90,0,0)))
        aimpos=eye.lerp(P+q@V((0,.166,.361)),ease(f,41,58))
        c.data.dof.focus_distance=(aimpos-c0).dot(view@V((0,1,0)))
        c.data.dof.aperture_fstop=path(f,(1,6.21),(18,4.32),(38,2.81),(64,2.44),(75,2.68),(90,5.24),(117,10.52))
        key(c.data.dof,f,'focus_distance','aperture_fstop')
        for lamp,p0,target in [(bounce,eye+V((.187,-1.108,.314)),eye),(edge,P+V((.603,.697,1.218)),P)]:
            put(lamp,f,p0);aim(lamp,target);key(lamp,f,'rotation_quaternion')
    a.report()
