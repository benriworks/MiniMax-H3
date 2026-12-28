"""C26. Stage the inert sentry on his side on the concrete in front of Nagi."""
from pumps import *

def ground_guard():
    with group('The fallen guard'):
        g=Actor('soldier',fine=True)
        q=Q((-4,-90,5))@Q((0,0,-44))
        up=V((0,0,HIP))
        centre=V((.873,-1.191,.229))
        v=centre-q@up*g.scale
        def local(p):return q.inverted()@(V(p)-v)/g.scale
        def ori(q1):return q.inverted()@Q(q1)
        g.shoulders={-1:local((.407,-.929,.098)),1:local((.371,-1.373,.315))}
        elbow=[(.163,-.819,.086),(.223,-1.604,.0695)]
        hand=[(-.074,-1.121,.043),(-.046,-1.498,.124)]
        arms={
            -1:(local(hand[0]),ori((11.93,-1.841,-63.67)),[.086,.085,.08,.066,.075],.208,(0,1,0),local(elbow[0])),
            1:(local(hand[1]),ori((18.796,-3.84,-74.827)),[.156,.145,.104,.092,.121],.109,(0,-1,0),local(elbow[1]))}
        # Knees folded at the far wall, out of shot.
        feet={-1:(local((1.132,-.602,.0958)),ori((3,1,-7)),(0,-1,.1),local((1.178,-1.035,.117))),
              1:(local((1.202,-.778,.182)),ori((0,-38,-9)),(0,-1,.1),local((1.196,-1.195,.234)))}
        head=V((.225,-1.117,.153))
        top=unit((-.532,.615,.578))
        front=unit((-.713,-.672,-.212))
        lateral=unit(top.cross(front))
        headrot=Matrix((lateral,top.cross(lateral),top)).transposed().to_quaternion()
        neck=local(head)-up
        g.pose(1,v,q,arms=arms,neck=neck,head=ori(headrot),feet=feet)
        g.face.scale=(1.056,1.111,1.046)
        prop=rifle()
        put(prop,1,(-.038,-1.558,.0353),(0,90,-140.4),(1.,.828,.856))
        retract(g,neck,ori(headrot))
        # Fit hands to the concrete and the rail using the evaluated glove mesh.
        heights=settle(g,prop)
        for j,side in enumerate([-1,1]):
            w=V(hand[j]);w.z+=heights[j]
            arms[side]=(local(w),*arms[side][1:])
        g.pose(1,v,q,arms=arms,neck=neck,head=ori(headrot),feet=feet)
        mask_on_floor(g)
        area('Helmet bounce',(-.33,-1.817,.544),(.206,-1.064,.127),'fff3e1',3.164,.214)
        area('Across the uniform',(.601,-1.792,.774),(.356,-1.246,.174),'d7eee4',5.681,.266)
        area('Cold path lights',(-.743,-.8,1.547),(.131,-1.16,.091),'a6cfe4',17.184,.312)
        area('Skin under the visor',(-.03,-1.335,.211),(.211,-1.061,.162),'fd9075',.262,.103)
        g.report()


def carrier(parent):
    panel=texcloth('Compact vest','424b38',.63,87)
    belt=texcloth('Retaining band','29372b',.522,136)
    tab=texcloth('Lower panel','384433',.674,209)
    clip=mat('ABS clasp','132020',.365,.217)
    plate=mat('Scratched enamel','5c6356',.63,.147,grain=.637,scale=147,bump=.00049)
    box('Back plate',(0,.097,.285),(.341,.119,.349),panel,parent,.044)
    box('Soft front',(0,-.102,.288),(.294,.087,.311),belt,parent,.044)
    for s in (-1,1):
        line('Buckle tape',[(s*.117,-.094,.324),(s*.12,-.102,.428),(s*.135,-.053,.481),
             (s*.121,.07,.503),(s*.122,.127,.448),(s*.117,.139,.324)],.0214,panel,parent)
        if s<0:continue
        box('Radio clip',(s*.151,.012,.275),(.062,.193,.213),tab,parent,.024)
        for j in range(5):
            zz=.202+j*.052
            line('Modular tape',[(.078,-.141,zz),(.168,-.093,zz),(.191,-.022,zz),
                 (.184,.071,zz),(.128,.148,zz),(.09,.153,zz)],.014,belt,parent)
            for sign in [-1,1]:
                box('Loop',(.189,sign*.046,zz),(.018,.021,.036),panel,parent,.003)
        box('Clasp',(.198,.009,.353),(.019,.054,.041),clip,parent,.007)
        box('Tongue',(.204,.019,.355),(.014,.021,.038),plate,parent,.003)
        for i in [-1,1]:
            cyl('Eyelet',(.212,.009+.013*i,.355),.004,.003,clip,parent,12,rot=(0,90,0))

def retract(g,neck,turn):
    # The nape angles out of the standard upright collar. Re-form the end of the
    # neckline from the sternum into the real base of the head.
    ob=next(x for x in g.body.children if x.name=='Neck')
    end=neck+turn@V((0,.027,-.047))
    for v in ob.data.vertices:
        u=sat((v.co.z-.448)/.213)
        v.co=V((v.co.x*(1-.28*u),v.co.y*(1-.19*u),0))+V((0,0,.448)).lerp(end,u)
    ob.data.materials[0]=texcloth('Raised collar','293530',.614,136)
    for x in g.face.children_recursive:
        if x.name.startswith(('Groom foundation','Layered taper','Wind strands')):
            x.scale=(.912,.909,.723)
            x.location.z=.006
        if x.name.startswith(('Pinna','Concha')):
            x.location.x*=1.112
            x.location.z+=.003
            x.location.y-=.0026
            x.scale*=1.031
        if x.name.startswith('Helix'):
            x.scale=(1.103,1.1,1.019)
            x.location.z+=.0017
            x.location.y-=.003
        if x.name.startswith('Combat helmet'):
            x.scale=(.934,.958,.908)
            x.location.z+=.0076
        if x.name.startswith('Rubber rim'):
            x.scale=(.934,.958,.908)
            x.location.z+=.0076

def settle(g,prop):
    from switch_probe import samples
    from mathutils.bvhtree import BVHTree
    s=Set.scene;s.frame_set(1)
    dg=bpy.context.evaluated_depsgraph_get()
    def soup(ob):
        v=[];faces=[];n=0
        for a in ob.children_recursive:
            if a.type!='MESH' or a.hide_render:continue
            co=samples(a,dg,Matrix.Identity(4))*.001
            v.extend(co)
            faces.extend([tuple(n+i for i in p.vertices) for p in a.evaluated_get(dg).data.polygons])
            n+=len(co)
        return np.asarray(v),faces
    gun=BVHTree.FromPolygons(*soup(prop))
    shifts=[]
    for side in [-1,1]:
        hand,poly=soup(g.hands[side].root)
        low=-hand[:,2].min()+.00034
        if side>0:
            h=.176
            # Descend from above the rail to find the first intersection,
            # then approach the upper edge with a bisection in height.
            def touching(z):
                return gun.overlap(BVHTree.FromPolygons(hand+[0.,0.,z],poly))
            while h>low and not touching(h):h-=.004
            if h>low:
                high=h+.004
                for _ in range(9):
                    mid=(h+high)*.5
                    if touching(mid):h=mid
                    else:high=mid
                low=high+.00025
        shifts.append(low)
    print('Hand contact',shifts,flush=True)
    return shifts


def mask_on_floor(g):
    # The seal has slipped off the face. One eyepiece rests against the floor.
    o=empty('Dislodged respirator')
    rubber=mat('Sentry • rubber','1e302e',.411,grain=.45,scale=461,bump=.00038)
    strap=texcloth('Dusty elastic','151c19',.569,240)
    brass=mat('Sentry • filter','425541',.533,.195,grain=.361,scale=253,bump=.00032)
    steel=mat('Eyepiece rim','9aadb1',.34,.628,glow=.173,grain=.355,scale=261,bump=.00011)
    trim=mat('Blacked edge','0a1918',.322,.114)
    pane=mat('Dark visor','101a22',.166,.427)
    beam=mat('Tube under the lamp','afd7da',.294,.171,glow=.877)
    ball('Sentry • seal',(.128,-1.216,.072),(.093,.068,.056),rubber,o,(-16,-28,2),36,19)
    ball('Sentry • skirt',(.124,-1.21,.0375),(.088,.06,.037),trim,o,(0,0,11))
    eye=empty('Lower lens',(.064,-1.292,.084),o,(-19,26,-29))
    outline=[(-.047,-.031),(-.042,-.037),(-.018,-.041),(.014,-.038),(.034,-.024),
             (.036,.014),(.031,.034),(.023,.041),(-.007,.044),(-.041,.034),(-.049,.019),(-.05,-.007)]
    for label,y,rad,m in [('Seal inner',.013,.012,rubber),('Gasket',0,.009,trim),('Seal trim',-.006,.004,steel)]:
        line(label,[(x,y,z) for x,z in outline],rad,m,eye,loop=True)
    sv=[(0,-.011,0)]+[(x,-.003,z) for x,z in outline]
    mesh('Safety glass',sv,[(0,i+1,(i+1)%len(outline)+1) for i in range(len(outline))],pane,eye,smooth=True)
    line('Lens glint',[(.018,-.009,-.019),(.003,-.013,.008),(-.022,-.008,.034)],.00231,beam,eye)
    line('Rim glint',[(-.044,-.012,.023),(-.028,-.012,.037),(-.007,-.012,.044),(.023,-.012,.039)],.00173,beam,eye)
    canister=empty('Filter assembly • sentry',(.18,-1.235,.115),o,(11.636,3.077,21.471))
    for y,r,h,m in [(0,.056,.071,brass),(.03,.052,.013,trim),(-.035,.056,.005,rubber),
                     (-.041,.053,.009,brass),(-.047,.027,.006,trim),(-.049,.023,.011,brass)]:
        cyl('Filter pad',(0,y,0),r,h,m,canister,40,(90,0,0),.0018)
    for r in [.021,.032,.046,.049]:
        hoop('Cap rim',(0,-.046,0),r,.00193,brass,canister,(90,0,0),40)
    for v in angles(24):
        tube('Filter notch',(.051*cos(v),-.028,.051*sin(v)),(.051*cos(v),.017,.051*sin(v)),.002,trim,canister,7)
    line('Loose strap',[(.191,-1.231,.121),(.218,-1.23,.156),(.285,-1.201,.166),(.302,-1.147,.179),
         (.294,-1.084,.209)],.0083,strap,o)
    # Retain editability at the guard's head, using absolute surveyed placement.
    bpy.context.view_layer.update()
    o.parent=g.face
    o.matrix_parent_inverse=g.face.matrix_world.inverted()
