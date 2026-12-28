"""Dress the airborne shot, taking the wind guides from wind_jump.py."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from counterlight import principal
from neckline import readco,writeco

def stream(s,sim):
    skull=s.objects['Reconstructed skull • OpenCV']
    # Use the solved sweep in place of the previous thin tufts at the crown.
    for obj in list(skull.children_recursive):
        if obj.name.startswith(('Loose crown curl','Wind tips','Swept hair','Lock crossing the cheek')):
            hide(obj)
    root=empty('Diving • constrained guides',parent=skull)
    palette=[bpy.data.materials['Keratin • '+code] for code in
              ['07080b','080e12','0d1116','111720','1c222a','232c35','202630']]
    rng=np.random.default_rng(186895)
    rows=26
    a=np.linspace(0.,1.,rows)[None,:,None]
    for i,(path0,kind,count) in enumerate(zip(sim['guide'],sim['kind'],sim['cnt'])):
        # Parallel offset ribbons. The flow is resolved in skull coordinates
        # so the curl remains attached while the camera dives after her.
        path=curve(path0,rows)
        n=int(count)
        axis=unitv(np.gradient(path,axis=1))
        # A fixed spread at the roots and wave fronts that travel to the tips.
        spread=rng.uniform(.000067,.000187,(1,n,1))
        spread[:10]*=1.767
        broad=rng.normal(0.,[.00411,.00511,.00428],(1,n,1,3))
        tip=rng.normal(0.,[.00671,.00601,.00712],(1,n,1,3))
        phase=rng.uniform(-3.,3.,(1,n,1,3))
        phase[:,:10]*=.152
        t=a[None]
        time=np.arange(120)[:,None,None,None]/24.
        noise=rng.uniform(.00037,.0038,(1,n,1,1))
        noise[:,::11]*=2.67
        wave=noise*np.cos(8.61*t+phase-3.544*time)*(.26+t)
        w=.57+.56*np.sin(t*pi)-.451*t**2
        q=path[:,None]+broad*w+tip*t**1.43+wave
        if kind=='nape':spread*=1.42
        # Keep ribbon directions stable as the tip turns over.
        normal=unitv(np.cross(axis,np.array([-.29,-.94,.113])))
        roll=unitv(np.cross(axis,normal))
        phi=rng.uniform(-pi,pi,(1,n,1,1))+.726*t
        oriented=normal[:,None]*np.cos(phi)+roll[:,None]*np.sin(phi)
        half=(spread[:,:,:,None]*(.019+.981*(1.-t**2.61)))*oriented
        geo=np.stack([q-half,q+half],axis=3)
        ij=np.arange(n*rows*2).reshape(n,rows,2)
        fs=np.stack([ij[:,:-1,0],ij[:,:-1,1],ij[:,1:,1],ij[:,1:,0]],2).reshape(-1,4)
        hues=rng.choice(7,n,p=[.189,.231,.282,.146,.098,.043,.011])
        v=surface(f'Gust • {kind} {i+1:02d}',geo,fs,palette,root,
                  mid=np.repeat(hues,rows-1),step=2)
        v['rest arc mm']=float(sim['sizes'][i]*1000.)
        v.visible_shadow=False
    for mat0 in palette:
        bs=principal(mat0)
        socket(bs,'Anisotropic IOR Level',.691)
        socket(bs,'Specular IOR Level',.194)
        socket(bs,'Roughness',.396)
    print('Guide groups',len(sim['cnt']),'hairs',sim['cnt'].sum(),flush=True)

def spread(s):
    from windcoat import pocket_front
    o=s.objects
    shirt=o['Sweatshirt']
    body=shirt.parent
    from jump_tailor import frock
    fleece=frock(s)
    pocket_front(body,fleece,shirt.active_material,bpy.data.materials['Rib • double layer'])
    # Bring the lower sling in by the ribs before it joins the rear webbing.
    for obj in body.children_recursive:
        if obj.name.startswith('Shoulder strap'):
            p=readco(obj.data.vertices)
            x,y,z=p.T
            w=cyc(z,.404,.236)*cyc(y,.14,-.05)
            x*=1.-.118*w
            y+=.017*w
            writeco(obj.data.vertices,p)
            obj.data.update()
        if obj.name.startswith('Loose end • webbing'):
            obj.scale=(1.,.78,.771)
    # Round the flanks of the cover in and soften the protruding rings.
    pack=o['Pack • canopy']
    pack.scale=(.913,.74,.865)
    pack.location.y=.189
    from jump_tailor import rigging
    rigging(s)
    from jump_tailor import extremities
    extremities(s)
    for obj in o['Parachute • harness'].children:
        if obj.name.startswith('D-ring'):
            obj.scale*=.836

def fill(s):
    o=s.objects
    root=o['Motion • nagi']
    # Isolate the reflected sky on the folds, palms and underside of the chin.
    jersey=bpy.data.collections.new('C11 • twilight on cloth')
    glow=bpy.data.collections.new('C11 • peach rim')
    body=next(ob for ob in root.children if ob.name.startswith('Chest •'))
    for obj in root.children_recursive:
        if obj.type not in ('MESH','CURVE') or obj.hide_render:continue
        if obj.name.startswith(('Fleece •','Raglan','Rolled hood','Overlocked bias','Double row','Kangaroo','Relay pocket','Lockstitched','Fold piping','Worn edge','Pocket','Piping','Sweatshirt','Hood •',
                      'Knotted','Trousers','Raised','Soft shadow','Seam • facing','Knit • facing',
                      'Edge band','Bottom band','Rolled hood','Mastoid','Drawstring','Lined')):
            jersey.objects.link(obj)
        if obj.name.startswith(('Mastoid','Pinna','Auricle','Helix','Fleece •','Raglan','Rolled hood','Overlocked bias','Double row',
                    'Hood • shoulder','Knotted','Sweatshirt','Kangaroo','Relay pocket','Lockstitched','Fold piping','Pocket','Piping','Gust •','Layered','Fringe',
                    'Tarsal margin','Medial','Eyelash root','Supercilium')):
            glow.objects.link(obj)
    for name,tint,k,illum in [('Pullover • diagonal knit','42414b',.574,.048),
          ('Rib • double layer','363848',.491,.019),('Black cotton','151522',.48,.013),
          ('Clasp • gunmetal','403b42',.871,.017),('Flap • secondary','11151b',.641,.0),
          ('Ripstop • carbon black','0c0c12',.432,.0)]:
        mat0=bpy.data.materials[name]
        bs=principal(mat0)
        t=bs.id_data
        inlet=bs.inputs['Base Color']
        if inlet.links:
            mix=newnode(t,'ShaderNodeMixRGB',(-295,-873))
            mix.inputs[0].default_value=k
            t.links.new(inlet.links[0].from_socket,mix.inputs[1])
            mix.inputs[2].default_value=color(tint)
            t.links.new(mix.outputs[0],inlet)
        socket(bs,'Emission Color',color(tint))
        socket(bs,'Emission Strength',illum)
    for name,value in [('Temperature • fingertips',.043),('Nail • pearl',.053),
            ('Dermis • nagi',.838),('Cord • cotton',.157),('Skin nagi',.074)]:
        bs=principal(bpy.data.materials[name])
        if not bs.inputs['Emission Color'].links:
            socket(bs,'Emission Color',bs.inputs['Base Color'].default_value)
        socket(bs,'Emission Strength',value)
    socket(principal(bpy.data.materials['Clasp • gunmetal']),'Roughness',.461)
    bounce=area('Concrete bounce',(-1.,-1.2,.4),(0.,0.,.7),'ffddeb',23.43,1.91)
    under=area('Warm side of the horizon',(.9,-.96,.4),(0.,0.,.7),'ffcfb8',11.51,1.171)
    for ob,col in [(bounce,jersey),(under,glow)]:
        ob.light_linking.receiver_collection=col
        ob.visible_glossy=False
    # The front of the fleece catches light reflected by the wall below.
    inner=bpy.data.collections.new('C11 • inward folds')
    for ob in root.children_recursive:
        if ob.type not in ('MESH','CURVE') or ob.hide_render:continue
        if ob.name.startswith(('Raglan •','Kangaroo','Relay pocket','Lockstitched','Fold piping','Pocket','Cord','Knotted','Rib •','Hood • shoulder')):inner.objects.link(ob)
    fill0=area('On the lower ribs',(0.,-.37,.229),(0.,-.123,.36),'efd8d9',.752,.676,parent=body)
    aim(fill0,(0.,-.099,.344))
    fill0.light_linking.receiver_collection=inner
    fill0.visible_glossy=False
    for f in range(1,121):
        s.frame_set(f)
        p=body.matrix_world@V((0,0,.341))
        view=s.camera.matrix_world.to_quaternion()
        u=ease(f,37,58)
        for ob,local,energy in [(bounce,(-.567,.578,1.569),4.731+15.255*u),
                       (under,(.714,-.667,.982),9.87-1.351*u)]:
            put(ob,f,p+view@V(local))
            aim(ob,p)
            key(ob,f,'rotation_quaternion')
            ob.data.energy=energy
            key(ob.data,f,'energy')
        iris=s.camera.data.dof
        iris.aperture_fstop*=1.-.535*ease(f,25,43)*ease(f,91,70)
        key(iris,f,'aperture_fstop')
    s.frame_set(1)
    # The original sunset is muted violet above the blue-grey roofs.
    for node in s.world.node_tree.nodes:
        if node.type!='VALTORGB' or len(node.color_ramp.elements)!=11:continue
        for e,v in zip(node.color_ramp.elements,['292c3f','463945','914743','cd714d','e2966e','d58d70',
                            'a77e83','80728e','675a83','4c4f76','313454']):
            e.color=tuple(x*1.52 for x in color(v)[:3])+(1.,)

def main(tag,guide):
    path=BUILD/'roofA'/'11.blend'
    file=DATA/f'windguides11_{guide}.npz'
    d=dict(np.load(file))
    assert d['scene']==sha(path)
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    s.frame_set(1);Set.shot=11;Set.N=120;Set.group=s.collection
    with group('The first gust'):
        stream(s,d)
        spread(s)
        fill(s)
        from jump_tailor import orbit
        orbit(s)
    s['version']=tag
    s['hair_guides']=sha(file)
    configure(s,1080,47,'cpu')
    save(s,BUILD/tag/'11.blend')

if __name__=='__main__':main(*sys.argv[-2:])
