"""Under the filtration room lamp. C28 close-up of the visor and coat."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from age_surface import bind
from switch_lens import attach
from neckline import readco,writeco
from counterlight import principal

def crown(s):
    root=s.objects['Reconstructed skull • OpenCV']
    for o in root.children_recursive:
        if o.type!='MESH' or not o.parent.name.startswith('Salt & silver'):continue
        M=np.asarray(root.matrix_world.inverted()@o.matrix_world)
        T=np.linalg.inv(M)
        for block in [o.data.vertices]+([q.data for q in o.data.shape_keys.key_blocks] if o.data.shape_keys else []):
            v=readco(block)
            p=v@M[:3,:3].T+M[:3,3]
            x,y,z=p.T
            high=cyc(z,.067,.178)
            centre=cyc(np.abs(x),.106,.034)
            edge=cyc(np.abs(x),.031,.09)
            # Blow the two temples outward and lift the curls from the
            # forehead. The centre of the hairline stays swept off the brow.
            x*=1.-.018*edge+.023*high
            x+=.0109*high*cyc(-x,-.037,.082)
            z+=.00817*cyc(-x,.041,.086)*cyc(z,.184,.134)
            y+=cyc(-y,.032,.091)*.0067*centre
            z+=.0131*cyc(-y,.031,.084)*centre*cyc(z,.176,.127)
            z-=.0031*high+.0018*edge*cyc(z,.134,.073)
            z+=.0049*centre*cyc(z,.09,.14)
            z-=.0079*cyc(z,.168,.208)*cyc(abs(x),.027,.078)
            z+=.0037*high*np.cos(x*68.-1.83)
            contour=cyc(z,.141,.209)
            z-=.0118*contour*cyc(abs(x),.018,.069)
            x+=.0054*contour*np.cos(38.*x+11.17*y)
            z-=.0048*contour*np.sin(x*39.4+1.72)
            y+=.0048*high
            writeco(block,p@T[:3,:3].T+T[:3,3])
        o.data.update()

def fringe(s):
    root=s.objects['Reconstructed skull • OpenCV']
    palette=s.objects['Crown • lifted'].data.materials[:]
    rng=np.random.default_rng(426749)
    n=32
    strands=[];pigment=[];widths=[]
    def curl(c,filaments,base,width,frizz,tilt):
        u=np.linspace(0.,1.,n)
        c=np.array(c,float)
        # Piecewise cardinal splines, with the two end points clamped.
        knots=np.clip(u*(len(c)-1),0.,len(c)-1.000001)
        j=knots.astype(int)
        r=(knots-j)[:,None]
        v=np.vstack([c[0],c,c[-1]])
        a,b,e,g=v[j],v[j+1],v[j+2],v[j+3]
        p=.5*(2*b+(e-a)*r+(2*a-5*b+4*e-g)*r*r+(3*b-3*e+g-a)*r**3)
        for k in range(filaments):
            phase=rng.uniform(-pi,pi)
            spin=rng.uniform(5.5,13.3)*u+phase
            bias=rng.normal(size=(1,3))*[.881,1.617,1.93]*frizz
            q=p+bias
            q[:,0]+=frizz*(.911+.87*u)*np.cos(spin)
            q[:,1]+=frizz*(1.35*np.sin(spin)-.657*np.sin(1.534*spin))
            q[:,2]+=frizz*.849*np.cos(spin*1.331)
            strands.append(q*.001)
            pigment.append(np.clip(np.rint(base+rng.normal(0.,1.157)+tilt*(1.-u[:-1])+.541*np.cos(spin[:-1])),0,len(palette)-1))
            widths.append(width*rng.uniform(.691,1.272))
    # Hairs combed toward the side above both temples. The smaller wave
    # at the end exposes the ear and maintains a receding hairline.
    for i in range(132):
        k=rng.choice([-1,1])
        h=rng.uniform(-.83,.78)
        base=rng.uniform(5.7,9.2)
        x=rng.uniform(4.,48.)
        y=rng.uniform(0.,23.)+2*h
        sway=rng.uniform(-9.,8.)
        top=157.+rng.normal(0.,5.3)+h*9
        lift=rng.uniform(-6.5,8.7)
        dist=rng.uniform(87.,105.)-h*5.
        curl([(k*x,-45+y,134.-x*.171),(k*(x+4.),-73+y,top-23.),
              (k*(40+sway),-71+y,top),(k*(74+.3*sway),-63+y,145.+lift),
              (k*(91.+.74*sway),-51+y,111.+lift*1.731+h*17.),
              (k*dist,-24+y*.46,98.+lift*1.87+h*17.)],
              int(rng.integers(2,6)),base,.000154,rng.uniform(1.23,2.873),-2.)
    # Several thin flyaways break the top outline rather than lifting
    # the entire mass. Long fine curls turn back toward the hairline.
    for i in range(98):
        x=rng.uniform(-63.,57.)
        along=rng.uniform(-23.,18.)
        j=x+along
        h=rng.normal(189.1,7.61)-.0072*(j-7.)**2
        d=rng.uniform(-21.,8.)
        turn=rng.uniform(-4.5,14.)
        curl([(x,-12.,138.),(x+turn,-23.+d,166.-.003*x*x),
             (j+9.73+turn*.27,-33.+d,h-6.69),(j,-42.+d,h+2.39),
             (j-5.-.43*turn,-46.+d,h-8.27),(j-9.,-54.+d,h-29.)],
             int(rng.integers(1,4)),rng.uniform(7.682,10.776),.000115,2.661,-1.)
    for i in range(106):
        off=rng.uniform(-.81,1.)
        x=44.*off
        z=97.1+6.7*np.cos(.104*x)+rng.uniform(-6.,13.)
        if i<80:z+=17.61
        z+=7.16
        curve=rng.uniform(3.815,14.871)
        t=rng.uniform(-7.,6.)
        m=6.*off**2
        wave=rng.uniform(-14.,9.)
        thick=i%4==1
        curl([(x-8.,-29.,144.),(x+wave,-53.,169.+t),
              (x+curve,-73.+m,162.-m+t),(x+curve*.561,-84.+m,139.+t),
              (x-.38*wave,-89.+m,.64*z+48.),(x+wave*.821+1.61,-88.+m,z)],
              2 if i<36 else 1,rng.uniform(2.37,7.016),.000163 if thick else .000108,2.564,1.916)
    p=np.array(strands)
    u=np.linspace(0.,1.,n)
    tangent=unitv(np.gradient(p,axis=1))
    width=unitv(np.cross(tangent,[.017,-1.,.029]))*np.asarray(widths)[:,None,None]*(.079+.921*np.sin((u*.771+.229)*pi)**.735)[None,:,None]
    coords=np.stack([p-width,p+width],axis=2).reshape(-1,3)
    q=2*np.arange(n*len(p)).reshape(-1,n)[:,:-1].ravel()
    faces=np.column_stack([q,q+1,q+3,q+2])
    name='Flyaways • saline light'
    part=mesh(name,coords.tolist(),faces.tolist(),palette[0],root,smooth=True)
    for m in palette[1:]:part.data.materials.append(m)
    part.data.polygons.foreach_set('material_index',np.asarray(pigment,np.int32).ravel())
    part.visible_shadow=False
    part['hairs']=len(p)
    part.shape_key_add(name='Fall')
    key=part.shape_key_add(name='Draft',from_mix=False)
    co=readco(key.data)
    t=np.repeat(np.tile(u,len(p)),2)
    co[:,0]+=.0013*np.sin(56.78*co[:,0]+5.732*t)*t**2
    co[:,2]-=.0021*t**1.27*np.sin(71.1*co[:,0]+t)
    writeco(key.data,co)
    for f,w in [(1,.316),(27,.576),(43,.233),(53,.036),(62,.861),(71,.583),(83,.432),(99,.396),(113,.851),(120,.417)]:
        key.value=w
        key.keyframe_insert(data_path='value',frame=f)

def dentistry(s):
    for m in s.objects['Enamel • arc'].data.materials:
        link=principal(m).inputs['Base Color'].links[0].from_node
        color0=link.inputs[2].default_value
        for k,g in enumerate([.888,.879,.832]):color0[k]*=g
    matte=principal(s.objects['Oral cavity'].active_material)
    socket(matte,'Base Color',color('432821'))
    socket(matte,'Emission Color',color('451b1c'))
    socket(matte,'Emission Strength',.129*2.**(-s.view_settings.exposure))

def exposure(s):
    doc=s.objects['Motion • doctor']
    for name,g in [('Frontal window',1.273),('Sodium from below',1.254),('Spill',1.161),
         ('Cool hair',.818),('Blue vault',1.294),('Soft rim',1.127),('Skylight',1.377),
         ('Cool line on glove',1.337),('Left meters',1.263),('Steam light',1.237)]:
        s.objects[name].data.energy*=g
    for name in ['Shield rim','Rear seal']:
        p=s.objects[name]
        if p.type=='CURVE':p.data.bevel_depth*=.712
        bs=principal(p.active_material)
        socket(bs,'Metallic',.197)
        socket(bs,'Roughness',.161)
        socket(bs,'Base Color',color('adb5bb' if name=='Shield rim' else '3a4140'))
    skull=s.objects['Reconstructed skull • OpenCV']
    link=bpy.data.collections.new('Return on the face')
    for p in skull.children_recursive:
        if p.type in ('MESH','CURVE') and p.name.startswith(('Pinna','Performance • skin','Eyelashes','Tarsal','Supercilium','Sclera')):
            link.objects.link(p)
    light=area('Chart • bounce',(-.066,-.29,-.121),(-.003,-.081,.037),'dcf4e5',1.053,.251,parent=skull)
    light.light_linking.receiver_collection=link
    rim=area('Lamp • brow',( .121,-.206,.038),(-.033,-.063,.041),'d9f5d5',.727,.141,parent=skull)
    rim.light_linking.receiver_collection=link
    fill=area('Under glass',(-.027,-.222,.059),(.0,-.065,.085),'e7dfa3',1.478,.14,parent=skull)
    fill.light_linking.receiver_collection=link
    # Expose more of the temples and let him play into the key.
    for obj in skull.children_recursive:
        if obj.name.startswith('Temple curls'):
            obj.scale.z*=.919
            obj.location.z+=.0148
    # Water stains collect around the old pocket flap, buttons and lapels.
    # Project in the local cloth frame. Coefficients are attached to vertices.
    body=s.objects['Wool front'].parent
    coat=bpy.data.materials['Stained lab coat']
    for p in body.children:
        if p.type!='MESH' or p.hide_render:continue
        if p.name.startswith('Bakelite button'):
            bs=principal(p.active_material)
            if not bs.inputs['Base Color'].is_linked:socket(bs,'Base Color',color('756758'))
        if not p.name.startswith(('Coat • forepart','Patch pocket','Notched cotton lapel',
                 'Weathered collar','Cotton','Folds behind')):continue
        v=np.asarray([p.matrix_local@pt.co for pt in p.data.vertices])
        x,y,z=v.T
        d=np.zeros(len(x))
        for u,h,w,r,a in [(-.114,.201,.054,.064,1.37),(-.061,.262,.029,.05,.72),
                          (.095,.493,.026,.087,.926),(-.094,.495,.028,.064,.881),(-.153,.472,.027,.023,.924),
                          (.112,.398,.039,.047,1.35),(.116,.347,.024,.072,.982),(.149,.216,.033,.077,.72),
                          (.073,.145,.018,.102,.86),(-.109,.153,.061,.092,.73)]:
            d+=a*np.exp(-((x-u+.081*(z-h))/w)**2-((z-h)/r)**2)
        attr=p.data.attributes.new(name='Water stain • pocket',type='FLOAT',domain='POINT')
        attr.data.foreach_set('value',np.float32(np.clip(d,.21,1.)))
    t=coat.node_tree;bs=principal(coat)
    q=newnode(t,'ShaderNodeAttribute',(-1423,-1981))
    q.attribute_name='Water stain • pocket'
    tc=newnode(t,'ShaderNodeTexCoord',(-1648,-2461))
    noise=newnode(t,'ShaderNodeTexNoise',(-1397,-2261))
    socket(noise,'Scale',121.7);socket(noise,'Detail',6.8);socket(noise,'Roughness',.692)
    t.links.new(tc.outputs['Object'],noise.inputs['Vector'])
    ramp=newnode(t,'ShaderNodeValToRGB',(-1062,-2171))
    rr=ramp.color_ramp
    for i,(pos,c) in enumerate([(.319,'130e08'),(.424,'674630'),(.485,'cbac8a'),(.566,'e8dec9'),(.61,'ffffff')]):
        e=rr.elements[i] if i<2 else rr.elements.new(pos);e.position=pos;e.color=color(c)
    t.links.new(noise.outputs[0],ramp.inputs[0])
    mult=newnode(t,'ShaderNodeMixRGB',(-581,-2167));mult.blend_type='MULTIPLY'
    t.links.new(q.outputs['Fac'],mult.inputs[0])
    t.links.new(bs.inputs['Base Color'].links[0].from_socket,mult.inputs[1])
    t.links.new(ramp.outputs[0],mult.inputs[2])
    t.links.new(mult.outputs[0],bs.inputs['Base Color'])
    socket(bs,'Sheen Weight',.081)
    mult.inputs[0].default_value=.8
    gain=newnode(t,'ShaderNodeMath',(-897,-1854));gain.operation='MULTIPLY'
    gain.inputs[1].default_value=.726
    t.links.new(q.outputs['Fac'],gain.inputs[0]);t.links.new(gain.outputs[0],mult.inputs[0])
    s.camera.data.dof.aperture_fstop*=1.131

def gasket(s):
    shield=s.objects['Goggles']
    shield.scale.x*=1.027
    shield.delta_location.z+=.00051
    clear=mat('Clear gasket • pressed acetate','8d9e97',.25,.122,alpha=.094)
    wall=mat('Goggles • foam seal','5e635c',.407,.047,alpha=.318)
    glint=mat('Worn shield • rim','a3aaa4',.257,.363,alpha=.857)
    groove=mat('Grey rubber • buckle','383533',.78,.019,grain=.478,scale=488,bump=.000271)
    verts=[]
    for v in np.linspace(0.,1.,11):
        for a in np.linspace(-1.,1.,109):
            u=abs(a)
            x=.071*a-.0031*a*v
            z=.0265-.0128*u**9+.0131*v+.0071*v*u**3
            y=-.021+.014*a*a+.002*(z/.026)**2+.0091*v-.00293*sin(pi*v)-.00114*(1.-a*a)*v
            verts.append((x,y,z))
    visor=mesh('Pressed shield • forehead',verts,grid(109,11),clear,shield,smooth=True)
    thick(visor,.00082);subdiv(visor,1)
    line('Pressed shield • top',verts[-109:],.00134,wall,shield,bz=False)
    line('Flex rim • top',verts[109:218],.000611,glint,shield,bz=False)
    for p in list(shield.children):
        if p.name.startswith('Plastic clip'):
            for m in p.data.materials:
                bs=principal(m)
                socket(bs,'Alpha',.513)
                socket(bs,'Roughness',.173)
            p.scale.x*=.774
            p.scale.z*=.662
            p.location.z+=.0018
            p.location.z+=.00343
        if p.name.startswith('Goggles • fabric'):
            for slot in p.material_slots:slot.material=groove
        if p.name.startswith('Shield hinge'):
            p.scale.y*=.883
            p.scale.z*=.849
            p.location.z+=.0077
    for sign in [-1.,1.]:
        pts=[]
        for j in range(9):
            for i in range(41):
                t0=i/40.;v=j/8.
                a=-.935+1.772*t0
                x=sign*(.0717-.00567*(2.*t0-1)**4-.003*v+.00113*sin(pi*v))
                z=.0271*sin(a)+.0148*v+.00215*t0
                y=-.007+.028*v+.0032*sin(2.*a)
                pts.append((x,y,z))
        part=mesh('Pressed shield • return',pts,grid(41,9),clear,shield,smooth=True)
        thick(part,.000851);subdiv(part,1)
        line('Pressed shield • side',pts[-41:],.00151,wall,shield,bz=False)
        line('Rim glint',[p for p in pts[46:73]],.00058,glint,shield,bz=False)

def fit(s):
    # Soften the lobule where the returning strap compresses the skin.
    for sign,side in [(-1.,'R'),(1.,'L')]:
        ear=s.objects['Pinna • modelled '+side]
        v=readco(ear.data.vertices)
        x,y,z=v.T
        pad=cyc(z,.031,-.012)
        x-=np.sign(x)*(.0027+.0043*pad+.00374*pad*cyc(-y,-.004,.022))
        z+=.0061+.0029*pad
        y+=.00383*pad
        writeco(ear.data.vertices,v)
        ear.data.update()
    # Draw the elastic back into the coat at the side of the throat.
    body=s.objects['Respirator • lanyard'].parent
    for p in body.children:
        if p.name.startswith('Elastic harness'):
            for line0 in p.data.splines:
                for j,a in enumerate(line0.bezier_points):
                    if j not in (1,2,3):continue
                    a.co.x*=(1.067,1.247,1.21)[j-1]
                    a.co.y+=(.001, .007,.009)[j-1]
                    a.co.z-=(.0034,.0071,.0047)[j-1]
            p.data.bevel_depth*=.871
    # Enlarge the outside of the index knuckle. Leave the striking pad
    # and its path untouched and do not change the thumb web.
    o=s.objects['Gauntlet • continuous']
    att=o.data.attributes['Anatomical region']
    region=np.empty(len(o.data.vertices),np.float32)
    att.data.foreach_get('value',region)
    ii=np.flatnonzero(region==0).reshape(-1,12)
    h=np.arange(len(ii))[:,None,None]
    weight=cyc(h,2.,10.)*cyc(h,29.,22.)
    for verts in [o.data.vertices,*[k.data for k in o.data.shape_keys.key_blocks]]:
        v=readco(verts)
        finger=v[ii]
        center=finger.mean(1,keepdims=True)
        width=finger-center
        # The web is tighter on the side of the middle finger.
        axis=unitv(v[ii[8,9]]-v[ii[8,3]])
        a=cyc((unitv(width)*axis).sum(-1,keepdims=True),-.81,.21)
        v[ii]+=weight*width*(.061+.081*a)
        # The loose end of the glove crumples over the forearm.
        cuff=np.flatnonzero(region==6).reshape(-1,36)
        t=np.arange(36)[None,:,None]*(2.*pi/36.)
        p=v[cuff]
        u=np.arange(len(p))[:,None,None]
        q=.057*np.sin(2.351*u+1.538*np.sin(t*2.))+.038*np.cos(u*3.673+4.*t+.631)
        v[cuff]+=(p-p.mean(1,keepdims=True))*q*cyc(u,.0,3.)*cyc(u,11.,7.)
        writeco(verts,v)
    o.data.update()
    bs=principal(o.active_material)
    socket(bs,'Coat Weight',.136)
    socket(bs,'Coat Roughness',.303)
    socket(bs,'Roughness',.374)

def build(tag,chart):
    path=BUILD/'chemG'/'28.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    Set.shot=28;Set.N=120;Set.group=s.collection
    s.frame_set(1)
    with group('Reflection • control room'):
        fit(s)
        crown(s)
        attach(s,chart)
        m=bind(s,'r2',2.098,3)
        from lab_lines import apply
        apply(s,m,'crease2')
        dentistry(s)
        fringe(s)
        from whiskers import add
        add(s,m)
        exposure(s)
        gasket(s)
    s['version']=tag;s['visor_base']=sha(path)
    configure(s,1080,54,'cpu')
    save(s,BUILD/tag/'28.blend')
if __name__=='__main__':build(*sys.argv[sys.argv.index('--')+1:])
