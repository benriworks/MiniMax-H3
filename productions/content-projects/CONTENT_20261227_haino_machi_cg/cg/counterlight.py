"""Wardrobe and safety equipment seen in the chart's reflection and in the reverse view."""
from cvplayer import *

def principal(m):
    return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')

def finish(m,colour=None,metal=None,rough=None):
    bs=principal(m)
    if colour:
        x=bs.inputs['Base Color']
        if x.is_linked:
            t=m.node_tree
            b=newnode(t,'ShaderNodeMixRGB',(-319,681))
            b.blend_type='MIX';b.inputs[0].default_value=.681
            if m.name=='Stained lab coat':b.inputs[0].default_value=.214
            b.inputs[2].default_value=color(colour)
            t.links.new(x.links[0].from_socket,b.inputs[1]);t.links.new(b.outputs[0],x)
        else:x.default_value=color(colour)
    if metal is not None:socket(bs,'Metallic',metal)
    if rough is not None:socket(bs,'Roughness',rough)
    return bs

def visor(a):
    f=next(o for o in a.skull.children if o.name.startswith('Goggles'))
    raised=a.n==30
    if raised:
        f.location.z+=.0183
        f.rotation_euler.x=-.486
        f.location.y+=.00358
    else:
        f.location.z-=.0024
        f.scale.z*=.983
        # The lower stripe occludes the map at steep angles. Its centre
        # is anchored by the luminous plate reflected in the source film.
        bs=principal(bpy.data.materials['Map reflection'])
        for k in range(1,121):
            phase=ease(k,35,46)*ease(k,116,103)
            for channel,v in [('Alpha',.593-.589*phase),('Emission Strength',2.73-2.49*phase)]:
                p=bs.inputs[channel];p.default_value=v;key(p,k,'default_value')
        for o in f.children_recursive:
            if o.name.startswith(('Circular avenue','Radial streets','Grid','Watercourses')):
                o.visible_shadow=False
                if o.type=='CURVE':
                    if o.name.startswith('Watercourses'):o.data.bevel_depth*=.689
                    if o.name.startswith('Radial'):o.data.bevel_depth*=1.45
            if o.name.startswith('Supply map'):o.scale=(.843,1.,1.09)
    lens=bpy.data.materials['Goggle shield']
    bs=finish(lens,'919eaa' if raised else '798777',.116 if raised else .151,.284)
    socket(bs,'Alpha',.166 if raised else .096)
    if not raised:
        for o in f.children:
            if o.name.startswith('Plastic clip'):
                o.location.z+=.0037
                o.scale.z=1.683
                o.scale.x=.83
            if o.name.startswith('Shield hinge'):o.location.z+=.0024
    finish(bpy.data.materials['Moulded plastic'],'a0b1b6' if raised else '939f8e',.265,.218)
    finish(bpy.data.materials['Moulded corners'],'829095',.174,.291)
    for o in f.children_recursive:
        if o.name.startswith(('Lens glint','Goggles • fabric band')):
            if o.name.startswith('Lens glint'):hide(o)
    # Downturned seal wraps backwards to the skin, leaving a broad,
    # transparent strip of moulded acetate at the upper temple.
    wall=mat('Visor • polyurethane','a7bab7',.183,.165,alpha=.27)
    edge=mat('Visor • edge of foam','30433e',.433,.019)
    for s in [-1,1]:
        vs=[]
        for t in np.linspace(0.,1.,16):
            for u in np.linspace(0.,1.,49):
                angle=-.459+1.478*u
                x=s*(.073-.023*u**2+.0029*sin(pi*t))
                y=-.0052-.0092*u+(.042-.026*u)*t
                z=-.0118+.0372*sin(angle+.34)+t*(.016-.0057*u)
                vs.append((x,y,z))
        q=mesh('Curved temple',vs,grid(49,16),wall,f,smooth=True)
        thick(q,.00087);subdiv(q,1)
        line('Behind the lens',vs[-49:],.00138,edge,f,bz=False)

def cartridges(a,body):
    f=next(o for o in body.children if o.name.startswith('Respirator • lanyard'))
    up=a.n==30
    f.location.y-=.0119
    f.location.z+=.008 if up else -.0031
    f.rotation_euler.x=-.151 if up else .061
    f.scale.x*=1.022
    f.scale.z*=1.106 if up else .887
    band=mat('Anodised turquoise • filters','2a7a9c' if up else '357687',.301,.412,.108*a.gain,grain=.273,scale=193,bump=.00014)
    cap=bpy.data.materials['Mask • cartridge cap']
    finish(cap,'929d9d' if up else '8d9280',.272,.388)
    for o in list(f.children):
        if o.name.startswith('Cartridge'):
            sign=-1 if o.location.x<0 else 1
            o.rotation_euler.z=sign*(1.143 if up else 1.106)
            o.location.x*=1.038
            o.location.z-=.00173
            cyl('Enamel strip',(0,0,.005),.0311,.0097,band,o,52,bev=.00061)
            for p in o.children:
                if p.name.startswith(('Radial grille','Guard')):
                    p.scale*=.995
        if o.name.startswith('Moulded triangle'):
            if up:hide(o)
            else:o.data.bevel_depth*=.663
    rubber=bpy.data.materials['Mask • olive rubber']
    finish(rubber,'3a484e' if up else '44534b',.046,.612)
    latex=bpy.data.materials['Mask • gasket']
    outlet=empty('Exhalation valve',(0.,-.024,-.014),f,(60,0,0))
    for h,r,z,m in [(0.,.016,.011,rubber),(.0054,.018,.009,latex),(.0122,.016,.006,cap),(.0168,.014,.006,latex)]:
        cyl('Outlet ring',(0,0,h),r,z,m,outlet,40,bev=.00164)
    if not up:
        hide(outlet)
        for o in f.children:
            if o.name.startswith('Moulded triangle'):
                o.location.y-=.013
                o.location.z+=.0037
    # A soft asymmetric edge where the mask bends over his sternum.
    for o in f.children:
        if o.name.startswith('Bellows'):
            for v in o.data.vertices:
                x,y,z=v.co
                v.co.z+=.0173*ease(z,.006,.033)*ease(abs(x),.008,.048)-.0043*ease(z,.006,.033)
                v.co.y-=.008*ease(-y,.008,.02)
    for o in body.children:
        if o.name.startswith('Mask • tie'):hide(o)
    for sign in [-1,1]:
        h=f.location.z
        line('Elastic harness',[(sign*.036,-.198,h+.019),(sign*.048,-.159,h+.066),
             (sign*.054,-.121,h+.089),(sign*.053,-.064,h+.106),
             (sign*.064,-.014,h+.115),(0,.065,h+.115)],.00321,latex,body)

def seated(a,body):
    root=body.parent
    o=a.s.objects['Seat back']
    o.scale.z*=.568;o.location.z-=.115
    for arm in o.parent.children:
        if arm.name.startswith('Arm rest tube'):
            for spline in arm.data.splines:
                for p in spline.bezier_points:p.co.z-=.083*ease(p.co.z,.388,.624)
        elif arm.name.startswith('Arm rest'):arm.location.z-=.083
    m=bpy.data.materials['Slacks • silt']
    finish(m,'171d1f',.031,.709)
    dark=mat('Seat • twill waistband','14191a',.821,grain=.461,scale=116,bump=.00066)
    lathe('Belt and slacks',[(-.071,.121,.102,-.063),(-.022,.154,.142,-.055),(.036,.15,.134,-.061),
        (.064,.143,.125,-.052),(.082,.137,.122,-.045),(.097,.134,.126,-.025),
        (.115,.12,.114,-.023)],dark,body,n=58,soft=2)
    # Let the trousers show under a curved, asymmetric vent. Rebuild the
    # original continuous seam from the same profile at the cut edge.
    cotton=bpy.data.materials['Stained lab coat']
    for o in list(root.children):
        if o.name.startswith('Seam over leg'):hide(o)
        if not o.name.startswith('Hem over thighs'):continue
        points=[]
        for i,v in enumerate(o.data.vertices):
            u=(i//21)/16;w=(i%21)/20
            x,y,z=v.co
            if x<0:
                shift=ease(u,.0,.723)*ease(w,.997,.0)
                x-=.129*shift
                z-=.119*shift**1.93+.032*ease(u,.612,.95)
                y+=.056*shift
            else:
                x-=.046*ease(u,.017,.39)*ease(w,.775,.053)
                z-=.014*ease(u,.076,.689)*ease(w,.504,.016)
            z+=.0139*ease(u,.004,.36)*sin(19.*w+6.*u)
            v.co=(x,y,z)
            if i%21==0:points.append((x,y,z))
        line('Slit over thigh',points,.0022,cotton,root,bz=False)
        o.data.update()
    finish(bpy.data.materials['Protective latex'],'050c0e',.091,.359)
    for o in body.children:
        if o.name.startswith('Stitched edges'):hide(o)
        if o.name=='Tunic':
            for v in o.data.vertices:
                x,y,z=v.co
                if z<.263:
                    v.co.y+=.068*ease(z,.27,.031)*ease(-y,.014,.104)*ease(abs(x),.134,.055)

def lit(a,body):
    visor(a)
    cartridges(a,body)
    if a.n==30:
        seated(a,body)
        from upright import sit
        sit(a,body)
    from bloom_hall import dress
    dress(a,body)
    if a.n==28:
        a.s.objects['Cool hair'].data.energy*=1.34
        a.s.objects['Frontal window'].data.energy*=1.371
        m=bpy.data.materials['Stained lab coat']
        finish(m,'aab499',None,.891)
    finish(bpy.data.materials['Charcoal roll neck'],'565d5b' if a.n==30 else '464f48')
    finish(bpy.data.materials['Raised wool loop'],'798380' if a.n==30 else '56645a')
