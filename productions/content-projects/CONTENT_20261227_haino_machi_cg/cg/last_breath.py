"""The seated scientist, with a compressed pullover and cuffs resting on his trousers."""
from cvplayer import *
from anatomy import Skeleton
from canvas_sleeves import bend_fabric
from sleeve_drape import cubic

def boots(a,root):
    leather=mat('Boot • rubberised leather','161e23',.408,.097,
                grain=.247,scale=191,bump=.00045)
    thread=mat('Boot • wet seam','29313a',.591,.113,grain=.467,scale=217,bump=.00038)
    for side in 'RL':
        instep=next(o for o in root.children if o.name.startswith(side+' • instep'))
        shape=[]
        for j,z in enumerate(np.linspace(.019,.291,72)):
            r=np.interp(z,[.018,.064,.085,.107,.19,.245,.274,.291],
                [.044,.053,.057,.055,.065,.068,.073,.066])
            for q in angles(40):
                twist=z+.0069*sin(3.*q+13.*z)+.0041*sin(q-.498)
                gather=ease(z,.036,.102)*ease(z,.206,.117)
                ripple=.0044*cos(twist*177.)*gather+.00142*cos(9*q+z*22.5)
                ripple+=.00371*exp(-((z-.276)/.0043)**2)
                ripple+=.00271*cos(q)**78
                x=(r+ripple)*cos(q)
                y=(r*1.041+.003+ripple)*sin(q)
                shape.append((x,y,z+.0029*sin(q*4.+z)*gather))
        # The leg points away from the foot. Follow its axis in shoe space.
        leg=next(o for o in root.children if o.type=='ARMATURE')
        v=leg.pose.bones['Shin.'+side]
        ax=(instep.matrix_basis.inverted().to_3x3()@(v.head-v.tail)).normalized()
        xform=V((0,0,1)).rotation_difference(ax)
        pts=np.asarray([xform@V(p) for p in shape])
        # Compress the soft side of the rubber against the wet tiles.
        mat0=np.asarray(instep.matrix_basis)
        pos=pts@mat0[:3,:3].T+mat0[:3,3]
        pos[:,2]=np.maximum(pos[:,2],.00179+.0026*cyc(pts[:,2],.12,.288))
        q=(pos-mat0[:3,3])@np.linalg.inv(mat0[:3,:3]).T
        b=mesh('Rolled rubber • '+side,q,walls(72,40),leather,instep,smooth=True)
        b.data.materials.append(thread)
        for p in b.data.polygons:
            if p.index%40 in (0,20) or p.index//40 in (65,68):p.material_index=1
        subdiv(b,1)
        line('Top binding',q[-120:-80],.00141,thread,instep,bz=False,loop=True)
        for edge in (-1,1):
            line('Boot welt',[(edge*.043,-.102,-.036),(edge*.041,-.054,.003),(edge*.042,-.008,.024),
                 (edge*.045,-.003,.065)],.00178,thread,instep)
    # Preserve the proximal rings and skinning beneath the resting hand.
    # Only resample from the knee to the cuff.
    rig=next(o for o in root.children if o.type=='ARMATURE')
    proxy=Skeleton.__new__(Skeleton)
    proxy.dims={'leg':(.402,.405)};proxy.rig=rig
    for s,side in [(-1,'R'),(1,'L')]:
        ob=next(o for o in root.children if o.name=='Cargo trousers • '+side)
        name=ob.name
        ob.name='Reference • '+name
        hide(ob)
        grid0=np.asarray([v.co[:] for v in ob.data.vertices]).reshape(-1,24,3)
        v=np.r_[np.arange(13),np.linspace(13.,len(grid0)-1,125)]
        i=np.minimum(len(grid0)-2,np.int32(v))
        points=cubic(*[grid0[np.clip(i+k,0,len(grid0)-1)] for k in (-1,0,1,2)],(v-i)[:,None,None])
        p=points[:,:,2]
        phi=2.*pi*np.arange(24)[None,:]/24
        t=p+.0143*np.sin(phi*2.+15.13*p)-.00871*np.cos(phi*3.-8.964*p)
        weight=cyc(p,.389,.451)*cyc(p,.689,.594)
        pinch=.0101*np.cos(t*99.1+.131*s)-.0041*np.sin(t*193.5+1.3)
        pinch+=.0047*np.cos(p*172.9+2.3*phi+1.431*np.sin(phi*2.))
        gather=.0114*np.exp(-((p-.508-.0071*np.sin(phi))/.0147)**2)
        extra=(.0061+pinch+gather)*weight
        # Taper the two independent leg panels inside the waistband.
        points[:,:,0]*=1.-.262*cyc(p,.110,.033)
        points[:,:,:2]+=unitv(points[:,:,:2])*extra[:,:,None]
        points[:,:,:2]*=(1.-.369*cyc(p,.511,.552))[:,:,None]
        cloth=mesh(name,points.reshape(-1,3),walls(len(points),24),ob.active_material,root,smooth=True)
        proxy.bind(cloth,'leg',s)
        subdiv(cloth,1)
    for o in root.children:
        if o.name.startswith('Stitch • leg'):hide(o)

def cotton(a,body):
    root=body.parent
    wool=mat('Knitted waistband','343c3d',.891,grain=.599,scale=329,bump=.00083)
    shadow=mat('Fold at hip','182224',.843,grain=.694,scale=273,bump=.00069)
    # Dark trouser front under the gathered jumper.
    def pin(i,q,p):
        k=.0043*sin(3*q+32*p.z)+.0067*sin(8*q-43*p.z)
        p.y+=k;p.z+=.0064*sin(2*q+1.871)
        return p
    lathe('Sitting • slacks',[(-.044,.113,.116,-.094),(-.025,.134,.138,-.071),(.019,.151,.129,-.054),
            (.044,.143,.159,-.049),(.089,.13,.154,-.037),(.106,.124,.141,-.033),(.116,.109,.132,-.027)],
            shadow,body,n=61,soft=2,fn=pin)
    fly=mat('Seam • trouser fly','222b29',.819,grain=.581,scale=314,bump=.00039)
    for dx in (-.004,.018):
        row=[]
        for u in np.linspace(0,1,25):
            z=.117-.141*u
            y=-np.interp(z,[-.024,.019,.044,.089,.106,.116],[.211,.196,.212,.196,.176,.159])
            x=dx-.0074*cos(3.1*u)
            row.append((x,y-.0052*sin(z*32.)-.0014*cos(39*z),z))
        line('Press crease',row,.00151 if dx<0 else .00061,fly,body,bz=False)
    def ribs(i,q,p):
        p.y+=.0046*sin(q*5+p.z*21)+.00172*sin(91*q)
        p.z+=.00771*cos(q*3+.991)+.0049*sin(q*2-.83)
        return p
    lathe('Knitted hem',[(.101,.122,.131,-.036),(.108,.126,.141,-.036),(.115,.13,.144,-.036),
          (.129,.135,.142,-.036),(.143,.136,.128,-.032)],wool,body,n=276,soft=1,fn=ribs,caps=False)
    # Quiet the large stains, keep the smaller ones on the vent.
    rr=next(n for n in bpy.data.materials['Stained lab coat'].node_tree.nodes if n.type=='VALTORGB').color_ramp
    for e,c in zip(rr.elements,['533b24','745c46','96978a','aab3a9','c3c9bb']):e.color=color(c)
    # Preserve the large, faded rust marks under a soft layer of powdered
    # mineral dust, with a sharper stain on the lower coat front.
    t=bpy.data.materials['Stained lab coat'].node_tree
    for n in t.nodes:
        if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY' and not n.inputs[0].is_linked:n.inputs[0].default_value=.618
        if n.type=='BUMP' and n.inputs['Distance'].default_value>.01:
            socket(n,'Strength',.271);socket(n,'Distance',.00291)
        if n.type=='TEX_NOISE' and abs(n.inputs['Scale'].default_value-12.6)<.001:
            socket(n,'Scale',21.19);socket(n,'Distortion',.314)
        if n.type=='VALTORGB' and n.color_ramp!=rr:
            for e,c in zip(n.color_ramp.elements,['402116','633a23','ad8c6b','e1d9c4','ffffff']):e.color=color(c)
    # The sleeve cap is connected to the shoulder with a rolled edge.
    bend_fabric(a,body)

def settle(a,body):
    a.s.frame_set(1)
    cotton(a,body)
    boots(a,body.parent)
    from old_switchroom import atmosphere
    atmosphere(a)
    # Both views share the same physical lights, visor and garment.
    a.s.objects['Catchlight'].data.energy*=1.135
    a.s.objects['Cool side'].data.energy*=1.103
    m=bpy.data.materials['Protective latex']
    bs=next(p for p in m.node_tree.nodes if p.type=='BSDF_PRINCIPLED')
    socket(bs,'Coat Weight',.164);socket(bs,'Coat Roughness',.351)
    a.s.frame_set(1)
