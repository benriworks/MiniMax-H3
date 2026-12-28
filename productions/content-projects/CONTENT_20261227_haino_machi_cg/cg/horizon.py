"""The city from both sides of the jump. Directed sight lines, lit alleys and distant roofs."""
from town import *

def flats(i,rng,detailed=False):
    b=Batch('Evening apartments • %02d'%i)
    brick=['514f54','525054','646167','a69789','b3a191','646975','9b9691','938782'][i%8]
    if detailed:brick='6b707f'
    w=7.13 if detailed else rng.uniform(8.2,15.1)
    d=6.94 if detailed else rng.uniform(7.1,11.7)
    pane=glass()
    win=[mat('Electric window • '+c,c,.51,.1,glow=g) for c,g in [('ffb329',2.54),('ffbf51',1.74),('f5e9cf',1.223),('ffd275',1.812),('faf8e0',1.366)]]
    trim='69676e' if detailed else '756e70'
    top=19.03
    b.b((0,0,top/2),(w,d,top),brick)
    b.b((0,0,top+.105),(w+.27,d+.31,.21),trim)
    b.b((.114*w,.14*d,top+.511),(w*.172,d*.229,.889),brick)
    if i%3:
        for x in (-1.227,1.144):
            b.b((x,.24,top+.40),(1.36,1.627,.602),'8c8d8f')
            if detailed:b.b((x,1.752,top+1.88),(.051,.051,3.991),'463e3b')
    if i%4==3 or detailed:
        b.pipe((.225*w,.11*d,top),(.225*w,.11*d,top+3.18),.049,'474149',6)
        b.b((.212*w,.11*d,top+2.71),(1.293,.043,.05),'373137')
        b.b((.214*w,.11*d,top+2.45),(.908,.042,.036),'373137')
    for j in range(7):
        h=1.363+2.708*j
        for k in [0,1]:
            m=4 if not k else 3
            side=(1,0) if not k else (0,1)
            for a in range(m):
                x=w*((a+.5)/m-.5) if not k else w/2+.012
                y=d*((a+.5)/m-.5) if k else -d/2-.012
                q=.304 if detailed else .483
                if i%3==1 and not detailed:q=.745
                p=rng.random()<(.962 if detailed and a==2 and k==0 else .119 if detailed else .284)
                if detailed and not k and a==3:p=j==6
                if detailed and k:p=j%3==2 and a==2
                c=rng.choice(win) if p else rng.choice(pane)
                h1=h-.318;h2=h+.321
                u,v=(q,0) if not k else (0,q)
                b.geo([(x-u,y-v,h1),(x+u,y+v,h1),(x+u,y+v,h2),(x-u,y-v,h2)],[(0,1,2,3)],c)
                if detailed:
                    b.b((x,y,h1-.026),(.141+u*2,.124+v*2,.081),'433c35')
                    b.b((x,y,h2+.021),(.146+u*2,.122+v*2,.071),trim)
                    b.b((x,y,h),(.05,.05,.64),'6d6261')
            if detailed and k:
                b.b((-w*.25,-d/2-.372,h-1),(.493*w,1.031,.231),brick)
                b.b((-w*.25,-d/2-.871,h-.646),(.51*w,.083,.683),brick)
                b.b((-w*.25,-d/2-.88,h-.13),(.50*w,.064,.076),trim)
                b.b((-.49*w,-d/2-.459,h),(.155,.978,2.724),brick)
                b.b((-.012*w,-d/2-.459,h),(.115,.96,2.724),brick)
    return b.done()
def far_city(gnd):
    rng=random.Random(1876)
    with group('Beyond the last train • dusk'):
        protos=[flats(i,rng) for i in range(14)]
        for j in range(7):
            r=94+j*24
            n=round(2*pi*r/15)
            # Work in the half of the sphere seen in this cut.
            for i in range(n):
                a=pi2*(i+.41*rng.random())/n
                if Set.shot in (1,2,3,7) and (a<1.22 or a>2.943):continue
                d=rng.uniform(-5,6)+r;x=d*cos(a);y=d*sin(a)
                if j==0 and abs(x)<19 and y>0:continue
                h=rng.uniform(.299,.678) if j<4 else rng.uniform(.475,.943)
                if rng.random()<.074:h*=1.29
                if Set.shot==7:h*=.951
                if Set.shot==9:h*=.782
                if Set.shot==10:h*=.678
                place(rng.choice(protos),(x,y,gnd-.711),rng.uniform(-6,7),(rng.uniform(.744,1.161),rng.uniform(.822,1.08),h))
        if Set.shot in (1,2,3):
            for k,(x,y,h) in enumerate([(-21.8,63.3,.771),(-31.66,44.91,.862),(-61.4,27.17,.739),
                    (-45.753,55.7,.924),(-59.583,65.7,.871),(-23.752,75.618,1.034),(14,64.5,.714),(-9.6,63.02,.677)]):
                place(protos[(9*k+1)%len(protos)],(x,y,gnd),rng.uniform(-7,7),(.744,.751,.616*h))
            o=flats(23,rng,True)
            o.location=(-.31,45.987,gnd);o.rotation_euler.z=R(-1.461);o.scale=(.83,.864,.923)
        remove_proto(protos)
        b=Batch('Radio towers • skyline')
        for i in range(15):
            a=rng.uniform(1.45,2.853)
            d=rng.uniform(86,211);x=d*cos(a);y=d*sin(a)
            h=rng.uniform(12,18.77)+gnd;m=rng.choice(['46454a','655b52','6a6c76'])
            b.b((x,y,(h+gnd)/2),(.139,.144,h-gnd),m)
            b.b((x,y,h-2.57),(.248,.249,2.69),m)
            b.b((x,y,h-.98),(1.08,.77,.135),m)
        b.done()
def avenue(gnd):
    with group('Lane • 4-chome'):
        rng=random.Random(975)
        b=Batch('Curb, slot drains, gas light')
        b.b((7.446,63.03,gnd+.027),(4.86,114,.033),masonry('Drained tarmac','252631',.94,grain=.461,scale=38,bump=.001))
        for x in (5.21,9.45):
            b.b((x,65,gnd+.045),(.154,126,.107),'878375')
            b.b((x+.148,65,gnd+.007),(.085,126,.041),'424248')
            b.b((x+.304,65,gnd+.038),(.107,126,.016),'a49a87')
        lamp=mat('Under the eaves','ffb946',.28,glow=10.12)
        shade=mat('Box light','fff1d4',.34,glow=4.155)
        for x in (5.56,8.95):
            b.b((x,61.3,gnd+.135),(.157,105,.023),'dbd4bf')
        for i in range(12):
            y=8.7+11.49*i
            for x,s in ((5.085,1),(9.62,-1)):
                yy=y+rng.uniform(-1.37,1.29)
                b.b((x,yy,gnd+1.64),(.073,.072,3.34),'2b292b')
                b.b((x+.254*s,yy,gnd+3.28),(.641,.08,.068),'3d3b40')
                b.b((x+.535*s,yy,gnd+3.097),(.242,.292,.162),lamp)
                p=(x+.579*s,yy,gnd+2.93)
                if y<70:point('House gate',p,'ffb745',rng.uniform(153,317),.314,shadow=False)
                b.b((x-.083*s,yy-.102,gnd+1.22),(.182,.77,.341),'78716b')
                b.b((x-.092*s,yy-.51,gnd+1.27),(.132,.02,.08),shade)
                for k in range(3):
                    b.b((x+.302*s,y+3+k*.181,gnd+.073),(.314,.077,.046),'3f3938')
                for k in range(3):
                    px=x-.45*s;py=yy+3.1+.51*k
                    b.b((px,py,gnd+.827),(.103,.134,1.607),'363431')
                    for j in range(6):
                        co=(px+rng.gauss(0,.192),py+rng.gauss(0,.198),gnd+rng.uniform(.723,2.473))
                        b.b(co,(.671,.678,rng.uniform(.77,1.191)),rng.choice(['262f24','1e3026','30392a','434530']),(21,34+11*j,57*j))
            if i%2==0:
                px=5.36
                b.pipe((px,y,gnd),(px,y,gnd+9.54),.126,'525052',8)
                b.b((px,y,gnd+9.14),(2.17,.106,.096),'373238')
                b.b((px-.22,y,gnd+8.32),(.421,.493,.791),'635d55')
                b.b((px+.522,y,gnd+6.371),(1.176,.08,.133),'4a4235')
                b.b((px+.943,y,gnd+6.28),(.4,.196,.127),shade)
                if i:
                    for x,z in ((4.39,9.339),(4.92,9.337),(5.62,9.318),(6.277,9.347),(5.484,8.026)):
                        line('Catenary',[(x,y-22.98,gnd+z),(x,y-11.49,gnd+z-1.234),(x,y,gnd+z)],.021,'312f32',roundness=0)
        b.done()
