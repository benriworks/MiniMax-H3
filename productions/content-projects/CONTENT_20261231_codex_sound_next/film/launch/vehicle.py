"""Parametric tessellation of the swept mid-wing courier and its three thrust bells."""
import math
import numpy as np

def build():
    mesh=[]
    def quad(a,b,c,d,material):
        n=np.cross(np.subtract(b,a),np.subtract(d,a))
        n=n/max(1e-7,np.linalg.norm(n))
        for pt in [a,b,d,d,b,c]:
            mesh.append([*pt,*n,material])
    def hull(x,y,slices,material,N=32):
        prev=None
        for row in slices:
            z,w,h,oy=row[:4]
            pts=[]
            for j in range(N):
                u=(j+.5)*math.tau/N
                pts.append((x+w*math.sin(u),y+oy+h*math.cos(u),z))
            if prev is not None:
                for j in range(N):
                    quad(prev[j-1],prev[j],pts[j],pts[j-1],row[4] if len(row)>4 else material)
            prev=pts
    def ring(x,y,sections,m,n=48):
        hull(x,y,[(z,r,r,0) for z,r in sections],m,n)
    def box(x,y,z,l,h,w,m):
        points=[(x+u*l*.5,y+v*h*.5,z+k*w*.5) for u in (-1,1) for v in (-1,1) for k in (-1,1)]
        for a,b,c,d in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)):
            quad(points[a],points[b],points[c],points[d],m)
    def foil(s,spec):
        prev=None
        for x,y,lo,hi,h,m in spec:
            pts=[(s*x,y+off*h,lo+(hi-lo)*f) for f,off in [(0,.18),(.055,.78),(.31,1),(.86,.8),(1,0),(.9,-.64),(.16,-.9),(0,-.18)]]
            if prev is not None:
                for j in range(len(pts)):
                    quad(prev[j-1],prev[j],pts[j],pts[j-1],m)
            prev=pts
    # ceramic shells, graphite belly and glazed canopy
    hull(0,0,[(-3.46,1.18,.67,0),(-2.55,1.34,.81,.03),(-1.18,1.19,.9,.045),(.28,1.08,.86,.04),
              (1.38,.95,.71,.06),(3.2,.69,.49,0),(4.72,.36,.32,-.08),(6.33,.075,.09,-.21),
              (6.65,.001,.001,-.22,2)],0,16)
    hull(0,0,[(-1.65,.03,.03,.92),(-.65,.68,.43,.82),(-.22,.70,.50,.82),(.05,.68,.5,.82,2),
              (1.23,.54,.55,.73,3),(2.4,.4,.30,.62,3),(3.53,.1,.07,.41,3)],0,16)
    for s in (-1,1):
        # two discontinuities in the swept leading edge
        foil(s,[(.60,0,-2.48,4.26,.38,0),(1.10,0,-2.33,3.54,.4,0),(1.44,-.08,-2.22,2.95,.38,1),
                (1.63,-.1,-2.23,2.51,.34,2),(2.32,-.18,-2.58,1.83,.31,0),(2.55,-.18,-2.7,1.38,.25,1),
                (3.05,-.20,-2.83,.60,.225,0),(3.26,-.20,-2.87,.30,.21,2),(4.66,-.3,-3.33,-1.72,.13,0),
                (4.95,-.31,-3.41,-2.1,.123,1),(5.42,-.28,-3.54,-2.76,.085,0),
                (5.61,-.25,-3.59,-3.04,.015,2)],)
        foil(s,[(4.81,-.32,-3.46,-2,.105,1),(4.91,.03,-3.61,-2.25,.095,0),
                (5.25,.79,-3.97,-3.37,.055,0),(5.3,.89,-4,-3.51,.001,2)])
        foil(s,[(1.64,.09,-2.66,1.02,.15,1),(1.76,.54,-2.83,.53,.13,0),
                (2.19,1.86,-3.38,-1.89,.095,0),(2.24,2.03,-3.49,-2.18,.095,2),
                (2.29,2.22,-3.59,-2.48,.075,1),(2.30,2.25,-3.6,-2.54,.001,0)])
        hull(1.86*s,-.1,[(-2.89,.84,.76,.0),(-2.48,.9,.81,.0),(-1.15,.93,.8,.02),
                        (.33,.83,.71,.01),(.45,.81,.70,0,2),(1.6,.59,.51,0),
                        (2.84,.22,.25,-.03),(3.1,.03,.03,0,1)],0,12)
        hull(4.77*s,-.25,[(-3.89,.11,.12,0),(-3.78,.18,.17,0,4),(-3.22,.19,.17,0),(-1.13,.01,.01,0)],1,10)
        box(5.28*s,.856,-3.95,.084,.082,.27,5)
        for j in range(7):
            box(s*.58,.762,-2.35+j*.145,.32,.1,.08,1)
        for j in range(7):
            box(s*2.34,.52,-1.99+j*.15,.21,.091,.071,1)
        box(s*1.10,.48,-2.04,.122,.09,1.42,4)
        box(s*1.10,.45,-1.23,.148,.15,.18,2)
        for x,z in [(3.7,-2.33),(3.96,-2.60),(4.22,-2.87)]:
            box(s*x,-.046,z,.103,.028,.51,1)
    # multi-stage ion motors
    for x,y,z,r in [(0,-.04,-3.92,1),(1.86,-.1,-3.18,.83),(-1.86,-.1,-3.18,.83)]:
        def section(a,b,c,d,m,N=44):
            ring(x,y,[(z+a*r,b*r),(z+c*r,d*r)],m,N)
        for a,b,c,d,m in [(.92,1.02,.55,1.08,1),(.55,1.08,.47,1.09,2),(.47,1.09,.37,1.05,0),(.37,1.05,.04,.98,1),
                            (.04,.98,-.02,.93,6),(-.02,.93,-.03,.81,1),(-.03,.81,.02,.78,4),(.02,.78,.28,.62,1),
                            (.28,.62,.28,.56,4),(.28,.56,.32,.42,6),(.32,.42,.36,.004,7)]:
            section(a,b,c,d,m)
        def circ(i,radius,dz):
            return (x+radius*r*math.sin(i*math.tau),y+radius*r*math.cos(i*math.tau),z+dz*r)
        for i in range(32):
            a=i/32
            b=a+.025
            quad(circ(a,1.001,.016),circ(b,1.001,.016),circ(b,1.082,.39),circ(a,1.082,.39),6 if i%4 else 0)
            quad(circ(a,.93,-.035),circ(b,.93,-.035),circ(b,.856,-.04),circ(a,.856,-.04),5 if i%8==0 else 6)
            quad(circ(a,.745,.048),circ(a+.013,.74,.05),circ(a+.012,.65,.21),circ(a,.65,.21),4)
    return np.array(mesh,dtype='f4')
