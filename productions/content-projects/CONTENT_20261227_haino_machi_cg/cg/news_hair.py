"""The news presenter's tucked bob. A side part, layered crown and tapered ends."""
from stage import *

def tucked(head):
    root=empty('Side part',parent=head)
    rng=random.Random(1900)
    shades=[mat('Blow dry '+c,c,.422,.062,grain=.23,scale=152,bump=.000117,luster=.041)
              for c in ('1f1a1b','322325','3f2f2d','473530','513c36','655047','705348')]
    # Front hairline peaks on the left, descends above the ear lobes.
    def line_at(a):
        side=sin(a);fr=cos(a)
        return -.022+.099*ease(fr,.318,.883)+.034*exp(-((a+.368)/.627)**2)-.015*max(0,side)**2*max(0,fr)-.014*max(0,-fr)
    def crown(a,t):
        side=sin(a);fr=cos(a)
        l=line_at(a)
        phi=acos(max(-.86,min(.997,(l-.049)/.108)))*t
        x=-.003+.088*side*sin(phi)-.026*(1-t)**2+.008*ease(side,.4,.991)-.009*ease(t,.742,1.071)*side
        y=.021-.118*fr*sin(phi)+.038*ease(abs(side),.569,.937)*ease(t,.613,1.)
        z=.049+.106*cos(phi)+.0136*ease(side,-.617,.884)*sin(pi*t)+.007*cos(a*5)*sin(pi*t)
        return V((x,y,z))
    pts=[crown(a,t) for t in np.linspace(.004,1,22) for a in np.linspace(-pi,pi,101)[:-1]]
    o=mesh('Bob | base',pts,walls(22,100,False),shades[1],root,smooth=True);thick(o,.004)
    def strand(co,v,f,index,scale,tint,fine):
        start=len(v);n=len(co)
        for k,p in enumerate(co):
            t=k/(n-1)
            vdir=unit(co[min(k+1,n-1)]-co[max(0,k-1)])
            norm=unit(p-V((0,.014,.044)))
            r=unit(vdir.cross(norm))
            w=scale*(.037+sin(pi*t)**.571)*(1.-.813*t**5)
            v.extend([p-r*w,p+norm*(w*.296),p+r*w])
            if k:
                j=start+3*k
                f.extend([(j-3,j-2,j+1,j),(j-2,j-1,j+2,j+1)])
                index.extend([tint,tint])
    # The part runs front to back. Each lock combs out from the part, not from
    # the centre of a sphere. The last few centimetres tuck behind the ears.
    for fine,count in [(False,634),(True,5073)]:
        vs=[];fs=[];mi=[]
        for i in range(count):
            s=-1 if i%3==2 else 1
            a=rng.uniform(-2.979,-.432) if s<0 else rng.uniform(-.37,3.11)
            angle=a
            width=rng.uniform(.000083,.000311) if fine else rng.uniform(.00136,.00397)
            tint=rng.choices(range(7),[2,3,3,3,2,1,.23] if fine else [3,4,4,3,2,1,.1])[0]
            lift=rng.uniform(.0029,.0096) if fine else rng.uniform(-.0002,.0045)
            phase=rng.uniform(-pi,pi);end=rng.uniform(.973,1.086)
            cut=rng.uniform(.892,.995)
            points=[]
            for k in range(17):
                t=k/16
                a0=mix(-.45 if s>0 else -.36,angle,t**.692)
                a0+=.201*s*sin(pi*t)+.038*sin(5*t+phase)*t*t
                u=t*end
                if cos(angle)>.762:u*=cut
                p=crown(a0,u)
                p.y+=.014*(1-t)*sin(phase)
                p.x+=s*.0073*sin(pi*t)**2+.0025*sin(8.*t+phase)*t
                p.z+= .0067*cos(phase+3.5*t)*sin(pi*t)+.0026*sin(4*phase+7.7*t)*sin(pi*t)
                p.x+=.0095*sin(7.2*t+phase)*sin(pi*t)+.016*sin(2*t)*cos(angle)*ease(t,0.,.71)
                p.y-=.0064*sin(pi*t)**2+.008*ease(cos(a0),.728,.977)*ease(t,.731,1.12)
                p+=unit(p-V((0,.011,.037)))*lift*(.337+.662*sin(pi*t))
                if cos(angle)<.58:
                    p.x*=1.0-.131*ease(t,.89,1.)
                    p.y+=.012*ease(t,.862,1.)
                points.append(p)
            strand(points,vs,fs,mi,width,tint,fine)
        o=mesh('Tucked bob | '+('strays' if fine else 'locks'),vs,fs,shades,root,smooth=True,mid=mi)
        if fine:o.visible_shadow=False
    return root
