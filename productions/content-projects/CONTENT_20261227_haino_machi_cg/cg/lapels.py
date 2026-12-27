"""Pattern for the scientist's rib-knit underlayer, shoulder line and turned collar."""
from cvplayer import *

def colouring(a,m):
    # The coat catches a cool reflected light once he has fallen behind the desk.
    shades=['47332a','826342','b8ad88','cfceba','e2dfce'] if a.n==28 else ['443f32','85745a','b8ae9b','c7c4b6','d1d3c9'] if a.n==30 else ['4d5043','7e8174','a7b5a8','b8bfb1','ced2c5']
    rr=next(p for p in m.node_tree.nodes if p.type=='VALTORGB').color_ramp
    while len(rr.elements)>2:rr.elements.remove(rr.elements[-1])
    for j,(p,c) in enumerate(zip([.045,.172,.306,.522,.792],shades)):
        e=rr.elements[j] if j<2 else rr.elements.new(p)
        e.position=p;e.color=color(c)
    t=m.node_tree
    bs=next(p for p in t.nodes if p.type=='BSDF_PRINCIPLED')
    # Fine seams should remain slightly visible even in the shadow of an arm.
    socket(bs,'Roughness',.803)
    grain=newnode(t,'ShaderNodeTexNoise',(-1120,1031));socket(grain,'Scale',224.2)
    socket(grain,'Roughness',.642)
    tc=newnode(t,'ShaderNodeTexCoord',(-1496,1112))
    t.links.new(tc.outputs['Object'],grain.inputs['Vector'])
    linen=newnode(t,'ShaderNodeBump',(-501,784));socket(linen,'Strength',.199);socket(linen,'Distance',.00057)
    if bs.inputs['Normal'].is_linked:t.links.new(bs.inputs['Normal'].links[0].from_socket,linen.inputs['Normal'])
    t.links.new(grain.outputs[0],linen.inputs['Height']);t.links.new(linen.outputs[0],bs.inputs['Normal'])

def crew_neck(a,body):
    wool=mat('Rolled wool • green grey','454c47' if a.n==28 else '505452',.885,grain=.71,scale=367,bump=.00061,luster=.082)
    stitches=mat('Vertical rib • yarn','616764' if a.n!=28 else '59625b',.884,grain=.651,scale=339,bump=.00087,luster=.101)
    h={28:.517,30:.493,33:.483,34:.452}[a.n]
    top={28:.561,30:.541,33:.534,34:.51}[a.n]
    back=top-.0091
    edge={28:-.112,30:-.119,33:-.141,34:-.143}[a.n]
    # A shallow circular opening with continuous front, back and underside.
    # Alternating raised ribs widen into the jumper over the sternum.
    profile=[(-.059,.089,.141),(-.042,.089,.142),(-.038,.089,.142),(-.035,.088,.141),
             (-.034,.087,.14),(-.028,.085,.137),(-.021,.082,.133),(-.015,.079,.129),
             (-.008,.075,.124),(-.004,.073,.122),(-.001,.071,.12),(.001,.069,.118),
             (.0015,.066,.116),(.0,.064,.114),(-.003,.062,.112),(-.008,.061,.111),(-.036,.06,.111)]
    size=448;v=[];tags=[]
    for i,(z,rx,ry) in enumerate(profile):
        for q in angles(size):
            x=sin(q);c=cos(q);front=max(.0,c)
            r=.00145*sin(112*q-.647*i*.188)+.00034*sin(11*q+1.)
            ripple=.00154*cos(7*q+.11*i)+.00136*cos(13*q-.382*i)
            radius=ry-.033+(-edge-.118)*(front**1.13 if a.n in (33,34) else 1.)
            y=-.033-(radius+r+ripple)*c
            ht=top-(top-h)*front**1.63-(top-back)*max(0.,-c)**2
            if a.n in (33,34):y+=.037*cyc(z,-.017,-.059)*front**1.31
            v.append((x*(rx+r+ripple),y,z+ht+.0023*sin(3.02*q+.238)+.000831*sin(11*q)))
            if i:tags.append(int((i in (2,10,11)) or (.377<cos(112.*q-1.) and i<12)))
    o=mesh('Wool • fitted rib opening',v,grid(size,len(profile),True),[wool,stitches],body,smooth=True,mid=tags)
    subdiv(o,1)
    return h

def tailor(a,body):
    for o in list(body.children):
        if o.name.startswith(('Collar • back of neck','Collar • ecru','Rib collar','Turned collar • roll')):hide(o)
    m=bpy.data.materials['Stained lab coat']
    colouring(a,m)
    # The high lapels lie on the curve of the shoulders. The centre-front
    # of the jersey sits lower and ends inside the rolled edging.
    z0=crew_neck(a,body)
    lift={28:.041,30:.007,33:.006,34:.004}[a.n]
    draped=a.n in (33,34)
    def pattern(p,name):
        x,y,z=p.T
        t=cyc(z,.263,.51)
        side=cyc(np.abs(x),.047,.163)
        if name.startswith(('Stockinette','Wool front')):
            zmax=z0-(.0285 if draped else .018)
            z[:]=np.minimum(z,zmax+.932*np.minimum(.051,np.abs(x))**1.25+.0007*np.cos(100.*x))
            y[:]-=(.001 if draped else .015)*cyc(z,z0-.113,z0-.028)
        elif name=='Tunic':
            z+=lift*t
            y+=.026*cyc(z,.409,.481)*cyc(-y,.042,.104)*cyc(np.abs(x),.104,.031)
            z-=.038*cyc(z,.354,.47)*cyc(-y,.019,.12)*cyc(np.abs(x),.154,.041)
        elif name.startswith(('Coat • forepart','Front edge','Front stitch','Notched cotton','Collar fold','Lapel','Stitched edges','Pocket','Patch pocket')):
            z+=lift*t
            high=cyc(z,.275,.454)
            if draped:
                x*=1.+.138*high
                y+=.005*high
            if name.startswith(('Lapel','Notched cotton','Collar fold')):
                z-=.023*cyc(z,.396,.553)
                x*=1.+.197*high
                y-=.00634*high
        elif name.startswith('Folds behind'):z+=lift*t
        return p
    for o in list(body.children):
        if o.hide_render or o.type not in ('MESH','CURVE') or o.data.shape_keys:continue
        if o.name.startswith(('Wool •','Respirator','Filter','Mask','Flask','Neck')):continue
        H=o.matrix_basis;inv=H.inverted()
        if o.type=='MESH':
            co=np.empty(len(o.data.vertices)*3,np.float32)
            o.data.vertices.foreach_get('co',co)
            pts=co.reshape(-1,3)@np.array(H)[:3,:3].T+np.array(H)[:3,3]
            mapped=pattern(pts,o.name)
            q=mapped@np.array(inv)[:3,:3].T+np.array(inv)[:3,3]
            o.data.vertices.foreach_set('co',np.float32(q).ravel())
            o.data.update()
        else:
            for spline in o.data.splines:
                for p in spline.points:
                    q=inv@V(pattern(np.array([H@p.co.xyz]),o.name)[0])
                    p.co=(q.x,q.y,q.z,p.co.w)
                for p in spline.bezier_points:p.co=inv@V(pattern(np.array([H@p.co]),o.name)[0])
    # One piece around the back of the neck and down towards both lapels.
    sideheight={28:.571,30:.538,33:.542,34:.518}[a.n]
    wool=bpy.data.materials['Seam • washed ecru']
    vs=[];lines=[]
    for u in np.linspace(0.,1.,18):
        row=[]
        for q in np.linspace(-2.631,2.631,153):
            sn=sin(q);cs=cos(q)
            term=ease(abs(q),1.731,2.631)
            spread=.0748+.048*u+.0043*sin(12*u+q)+.017*term
            x=sn*spread+.0206*term*np.sign(sn)
            y=-.036+cs*(spread-.006)-.026*term
            z=sideheight-.046*u**1.4-.023*term+.00291*cos(5*q+.28*u)+.00345*sin(q+.571)*sin(5*u)
            x+=term*u*.014*np.sign(sn)
            y+=.031*term*u
            if draped:
                y-=.021*term*(1.-u)
                z-=.017*term+.014*term*u
                x+=.009*abs(np.sin(q))*np.sign(sn)*term
            z-=.009*sin(q*3.7)*sin(u*pi)
            row.append((x,y,z))
        vs+=row;lines.append(row)
    g=mesh('Weathered collar • stand',vs,grid(153,18),m,body,smooth=True)
    subdiv(g,1);thick(g,.00265)
    for i,clr,r in [(0,m,.00217),(2,wool,.00063)]:
        line('Stitch • back collar',lines[i],r,clr,body,bz=False)
    if draped:
        from restcoat import refit
        refit(a,body)
        panel=a.s.objects.get('Switchboard')
        if panel:
            panel.location.y+=.148
            panel.scale.z*=.887
            rivets=a.s.objects.get('Across the switchboard')
            if rivets:
                for v in rivets.data.vertices:
                    x,y,z=v.co
                    if .37<y<1.281 and .814<z<.952:
                        v.co.y+=.148;v.co.z*=.887
        return
