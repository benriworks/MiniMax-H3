"""C27. Model the scientist following the end of the stream with his chin."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from effects import vapor_material,plume

def polish(s):
    # The window is an opening into the reservoir. Its hinged steel
    # cover receives much less spill light than the inside of the tank.
    cover=mat('Cast iron • inside of the hatch','29281b',.661,.133,grain=.708,scale=144,bump=.00025)
    socket(next(v for v in cover.node_tree.nodes if v.type=='BSDF_PRINCIPLED'),'Specular IOR Level',.042)
    for o in s.objects['Hatch • open'].children:
        if o.type=='MESH' and o.name.startswith(('Lid','Hatch liner')):
            if o.name=='Lid':continue
            o.data.materials[0]=cover
    for name,level in [('Hose • oxidised soft PVC',.012),('Translucent drum',.042)]:
        m=bpy.data.materials[name]
        bs=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
        socket(bs,'Emission Strength',level)
    # Let the folds on the unlit side read against the backlit tank.
    for m in bpy.data.materials:
        if m.name not in ('Stained lab coat','Pinna • skin','Dermis • doctor','Skin doctor','Skin doctor.001') and not m.name.startswith('Filament + '):continue
        coat=m.name=='Stained lab coat'
        t=m.node_tree
        bs=next(v for v in t.nodes if v.type=='BSDF_PRINCIPLED')
        src=bs.inputs['Base Color']
        value=.362 if coat else .439 if m.name.startswith('Filament + ') else .692
        socket(bs,'Specular IOR Level',.208 if coat else .154)
        if src.is_linked:
            source=src.links[0].from_socket
            node=newnode(t,'ShaderNodeMixRGB',(-249,828))
            node.blend_type='MULTIPLY'
            node.inputs[0].default_value=1.
            node.inputs[2].default_value=(value,value*1.058,value*1.031,1.)
            t.links.new(source,node.inputs[1])
            t.links.new(node.outputs[0],src)
        else:src.default_value=tint(src.default_value,value)
    # Extend the loose cuff of his coat into the turned edge of the
    # protective glove. Its inner edge stays tucked inside the upper arm.
    sleeve=bpy.data.materials['Stained lab coat']
    for o in s.objects:
        if o.name!='Rubber gauntlet':continue
        o.data.materials.append(sleeve)
        for p0 in o.data.polygons:
            if p0.index>=7*42 and p0.index!=len(o.data.polygons)-2:
                p0.material_index=1
        for p0 in o.data.vertices:
            h=p0.co.z
            a=atan2(p0.co.y,p0.co.x)
            u=ease(h,.056,.092)*ease(h,.202,.169)
            w=1.+(.167+.098*sin(3.*a+.18)+.064*cos(8.*a-26.*h))*u
            w+=.036*cos(163.*h+3.11*cos(a*2.81))*u
            p0.co.x*=w
            p0.co.y*=w
            p0.co.z+=.0052*cos(4.71*a+52.*h)*u
            # The underside presses flat against the moulded ridge at
            # maximum tilt. Keep the raised seam and the grip stationary.
            xx,yy,zz=p0.co
            pad=ease(-yy,.024,.051)*exp(-((xx+.012)/.031)**2-((zz-.086)/.031)**2)
            p0.co.y+=.0127*pad
            p0.co.z+=.0049*pad
    # A cold shaft of light catches the moving folds on his right arm.
    profile=bpy.data.collections.new('Key • scientist')
    doc=s.objects['Motion • doctor']
    for o in doc.children_recursive:
        if o.type in ('MESH','CURVE') and not o.hide_render:
            profile.objects.link(o)
    for o in s.objects:
        if o.type=='MESH' and o.name.startswith('White sleeve') and o.name not in profile.objects:
            profile.objects.link(o)
    key0=area('Rake the sleeve',(-1.548,-.544,2.007),(-.646,-.243,1.541),'e4eaf0',87.84,.319)
    key0.light_linking.receiver_collection=profile
    sweep=bpy.data.collections.new('Glint • white bristles')
    for o in s.objects['Face • doctor'].children_recursive:
        if o.type=='MESH' and not o.hide_render and o.active_material and o.active_material.name.startswith('Filament + '):
            sweep.objects.link(o)
    glint=area('Crown • narrow backlight',(-1.03,.253,2.114),(-.775,-.151,1.877),'d9f5f5',27.31,.123)
    glint.light_linking.receiver_collection=sweep
    # Mottle the reflected light at ground level. The pipe remains the
    # brightest source; the reflected wash falls across the floor to frame left.
    haze=vapor_material('Draft from the grille','a5bdbe',.728,.463,4.583,.424,(-.152,-.079,.132))
    plume('Cool draft',(-1.38,-.905,.214),(2.997,3.351,.734),haze)
    haze=vapor_material('Secondary rolling vapour','d3e68e',1.787,.834,5.421,.412,(.159,-.131,.106))
    for j,p in enumerate([(-1.82,-1.487,.216),(-.025,-1.525,.243),(.561,-.826,.41),(-.117,.692,.522)]):
        o=plume('Backwash',p,(1,1,1),haze)
        for f in Set.frames(6):
            t=timeat(f)
            density=.81+.228*cos(1.379*t+j*1.823)+.175*ease(t,1.898,4.821)
            put(o,f,V(p)+V((.217*sin(.791*t+1.31*j),-.244*sin(.661*t),.103*cos(t*1.171+j))),sc=(1.795*density,1.457*density,.673*density))
    # The smoke is carried past the boots and gathers in the air on
    # the far side of the open tank. Leave the shoe contacts legible.
    for o in s.objects:
        if o.name.startswith('Volume • Mist'):
            o.delta_location=(-.464,-.344,-.068)
        elif o.name.startswith('Volume • Low cloud'):
            o.delta_location=(.153,.0,-.048)
    point('Foam • pale return',(-.132,-1.341,.409),'eaffaa',6.79,.386)
    area('Bright line on wall',(-1.116,.233,2.38),(-.134,1.827,1.737),'b1d1de',69.56,.344)

def pour(tag):
    path=BUILD/'view4'/'27.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    Set.group=s.collection;Set.shot=27;Set.N=120;Set.scene=s
    face=s.objects['Face • doctor']
    turns=[]
    for f in range(1,121):
        s.frame_set(f)
        pt=face.matrix_world.translation
        # Her overhead point of view is nearly perpendicular to the pour.
        orig=face.matrix_world.to_quaternion()
        t=(f-1)/24.
        goal=V((.027+.017*cos(t*4.96),.019,1.208+.019*sin(3.348*t)))
        d=goal-pt
        aim=(orig@V((0,-1,0))).rotation_difference(d.normalized())@orig
        tilt=orig.slerp(aim,.319+.047*cos(2.562*t+.913))
        q=Quaternion((0,0,1),R(13.8+1.21*sin(t*1.46)))@tilt
        turns.append(face.parent.matrix_world.to_quaternion().inverted()@q)
    for f,q in enumerate(turns,1):
        put(face,f,rot=q)
    dim={'The wall light':.652,'Blue vault':1.221,'Under the lamp':.483,
         'Crosslight':.584,'Silver hair • rim':1.202,'Low yellow':.651,
         'Reflected blue':.711,'Lower concrete':.639,'Map fill':.732,'Low fog':1.562,
         'Ceiling tube':.76,'From ceiling':.641,'Wet blue':1.487,
         'On the drums':1.19,'On tank':1.728,'Edge on pipes':1.134}
    for o in s.objects:
        if o.type=='LIGHT' and o.name in dim:o.data.energy*=dim[o.name]
        if o.name.startswith('Volume • Low cloud'):
            o.scale.y*=1.166
            o.scale.z*=1.175
    for m in ('Thin sulphur','Rising from the pipe'):
        mat0=bpy.data.materials['Plume '+m]
        t=mat0.node_tree
        p=next(o for o in t.nodes if o.type=='PRINCIPLED_VOLUME')
        factor=p.inputs['Density'].links[0].from_node.inputs[1]
        factor.default_value*=1.386 if m.startswith('Thin') else 1.262
        strength=p.inputs['Emission Strength'].links[0].from_node.inputs[1]
        strength.default_value*=1.292
    s.frame_set(1)
    with group('Service lighting • process tank'):
        polish(s)
    s['version']=tag
    s['pose_base']=sha(path)
    configure(s,1080,46,'cpu')
    save(s,BUILD/tag/'27.blend')
if __name__=='__main__':pour(sys.argv[-1])
