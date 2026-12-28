"""The bank behind the seated doctor. No simulations or external textures."""
from cvplayer import *
import math

def console(a):
    # Millivolt meters, drilled steel, rocker guards and enamel dishes.
    s=a.s
    old=s.objects['Breakers, ammeters and levers']
    cabinet=old.parent
    face,gridmet,steel,bakelite,nickel,fibre,red,lamp=list(old.data.materials)[:8]
    hide(old)
    patina=mat('Oxidation • spot','443427',.571,.286,grain=.66,scale=46,bump=.0007)
    chrome=mat('Contact • worn rim','a1a39d',.254,.813,grain=.37,scale=103,bump=.00021)
    copper=mat('Contact • thumb','743833',.251,.439,grain=.41,scale=134,bump=.000174)
    resin=mat('Switch • faded celluloid','9c9c8b',.428,.219,grain=.527,scale=162,bump=.00048)
    shade=mat('Printed graduations','22282d',.391,.63)
    b=Batch('Counter • vertical',cabinet)
    desk=Batch('Counter • sloped panels',cabinet)
    salt=Batch('Counter • pitting',cabinet)
    rng=np.random.default_rng(14330)
    def knob(x,z,state,j):
        for y0,y1,r,m,n in ((-.215,-.227,.028,patina,13),(-.225,-.231,.024,nickel,20),
                (-.228,-.237,.0184,chrome,6),(-.236,-.244,.013,bakelite,26)):
            b.pipe((x,y0,z),(x,y1,z),r,m,n)
        y=-.244
        p=V((x,y,z))
        q=V((x+.0012,y-.0307,z+.027*state))
        b.pipe(p,q,.00543,chrome,14)
        b.pipe(q,q+.33*(q-p),.00925,copper if j and state>0 else bakelite,14)
        for k in (-1,1):
            b.b((x+.044*k,-.219,z),(.0081,.0024,.0037),shade)
    for col in range(4):
        x=(col-1.5)*.522
        b.b((x,0,1.071),(.517,.366,2.063),face)
        b.b((x,.012,.071),(.503,.383,.128),gridmet)
        b.b((x,-.188,1.489),(.495,.027,1.163),steel)
        b.b((x,-.208,1.493),(.473,.017,1.139),face)
        for sign in (-1,1):
            x1=x+sign*.117
            z=1.779
            b.b((x1,-.226,z),(.157,.055,.125),bakelite)
            b.b((x1,-.256,z),(.138,.011,.107),chrome)
            b.b((x1,-.261,z),(.124,.01,.094),resin)
            for k in range(23):
                u=(k-11)*.06131
                scale=.076 if k%4 else .081
                b.pipe((x1+.0694*sin(u),-.267,z-.04+.0694*cos(u)),(x1+scale*sin(u),-.267,z-.04+scale*cos(u)),.001,nickel if k==21 else shade,5)
            theta=rng.uniform(-.59,.56)
            b.pipe((x1,-.268,z-.036),(x1+.068*sin(theta),-.268,z-.036+.068*cos(theta)),.00142,red,6)
            b.b((x1,-.268,z-.036),(.029,.0029,.017),shade)
            b.b((x1,-.218,1.934),(.121,.005,.028),gridmet)
            for k in range(7):
                b.b((x1-.042+.014*k,-.221,1.934),(.007,.0016,.01),resin)
            for z in (1.141,1.603,2.01):
                b.pipe((x+sign*.216,-.216,z),(x+sign*.216,-.224,z),.0079,chrome,6)
            for z in (1.261,1.533):
                b.b((x+sign*.226,-.224,z),(.034,.016,.111),steel)
                b.pipe((x+sign*.226,-.238,z-.048),(x+sign*.226,-.238,z+.048),.012,nickel,18)
        for j in range(3):
            x1=x+(j-1)*.129
            for k in range(3):
                z=1.606-.177*k
                knob(x1,z,int(rng.choice([-1,1,1])),k%2)
                b.b((x1,-.22,z-.063),(.056,.007,.017),chrome if j==1 else steel)
                b.b((x1,-.224,z-.063),(.034,.003,.005),shade)
        for sign in (-1,1):
            b.b((x+sign*.23,-.018,.469),(.053,.469,.821),steel)
        b.b((x,-.215,.487),(.481,.02,.781),face)
        for k in range(5):b.b((x,-.226,.251+.036*k),(.258,.012,.0071),gridmet)
        desk.b((x,-.368,.989),(.519,.554,.231),face,(17,0,0))
        angle=math.radians(17)
        dy=V((0,cos(angle),sin(angle)))
        up=V((0,-sin(angle),cos(angle)))
        ex=V((1,0,0))
        def at(u,v,z):return V((x,-.368,.989))+dy*v+ex*u+up*(z+.1155)
        desk.b(at(0,0,.0011),(.487,.531,.00341),steel,(17,0,0))
        desk.b(at(0,0,.00291),(.478,.52,.00372),face,(17,0,0))
        desk.b(at(0,-.273,-.0092),(.518,.0083,.0191),steel,(17,0,0))
        for u in (-.211,.211):
            for v in (-.232,.221):
                desk.pipe(at(u,v,.0043),at(u,v,.01121),.0071,nickel,6)
        for j in range(3):
            for k in range(2):
                u,v=(j-1)*.136,-.144+.176*k
                desk.b(at(u,v,.006),(.086,.079,.006),nickel,(17,0,0))
                desk.b(at(u,v,.0101),(.067,.06,.009),bakelite,(17,0,0))
                desk.b(at(u,v-.001,.0167),(.053,.043,.013),resin if (k+j+col)%4 else copper,(8 if (col+j+k)%3 else 26,0,0))
                desk.b(at(u,v+.053,.006),(.061,.023,.0025),chrome,(17,0,0))
                for m in (-1,0,1):desk.b(at(u+m*.014,v+.053,.008),(.009,.0037,.0009),shade,(17,0,0))
        for j in range(105):
            xx=rng.uniform(-.249,.249)
            z=.985 if j<36 else 1.113+rng.uniform(.028,.832)
            dx=rng.uniform(.0008,.0064);dz=rng.uniform(.001,.012)
            if j<36:
                salt.b(at(xx,-.2793,rng.uniform(-.193,-.021)),(dx,.00087,dz),patina,(17,0,0))
            else:salt.b((x+xx,-.217,z),(dx,.00131,dz),patina if j%6 else steel)
    b.done(.00124);desk.done(.000861);salt.done()

def atmosphere(a):
    s=a.s
    s.camera.data.dof.aperture_fstop=3.14 if a.n==34 else 1.523
    console(a)
    s.objects['Map fill'].data.energy*=.866
    s.objects['Meter work light'].data.energy*=.871
    s.objects['Narrow glints'].data.energy*=1.407
    # Light from the fluorescent tube behind and above the bank.
    area('Bounce off the instruments',(-1.462,.703,1.302),(-2.14,.531,.771),'a6deff',4.159,.347)
    if a.n==33:
        area('A pool behind him',(-.902,1.364,1.028),(-1.578,-.6,0),'b7e3f8',21.826,.411)
        area('From the port',(-1.361,2.296,1.43),(-.718,2.719,1.23),'68b6ae',24.16,.691)
        m=bpy.data.materials['Galvanised tank']
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        socket(bs,'Coat Weight',.436);socket(bs,'Coat Roughness',.284)
        lid=s.objects.get('Hatch liner')
        if lid:
            m=mat('Scuffed lid • inside','2b3734',.371,.683,grain=.693,scale=8.73,bump=.0059)
            lid.data.materials[0]=m
            parent=lid.parent
            hoop('Embedded seal',(.422,.045,0),.309,.017,mat('Seal • nitrile','0d1918',.486),parent,(90,0,0),64)
            ball('Pressed dish',(.422,.038,0),(.296,.047,.296),m,parent,n=68,k=22)
