"""C06. Fit the helmet roll, the eyes under curved glass and the light from the stair landing."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from breach import pickup
from patrol_probe import helmets,screen,centres,SPOT
from stage import *
from renderlib import configure,save

def align(s,actors,sockets):
    ref=np.load(SPOT/'rims.npz')['centres']
    assert ref.shape==(120,4,2)
    shots=[];corrections=[]
    for f in range(1,121):
        s.frame_set(f)
        xy=centres(s,sockets)
        ctrl=[]
        for i,a in enumerate(actors):
            centre=a.matrix_world.translation
            base=a.parent.matrix_world
            axis=unit(centre-s.camera.matrix_world.translation)
            image=s.camera.matrix_world.to_3x3()
            axisX,axisY=[image@u for u in (V((1,0,0)),V((0,1,0)))]
            p=np.stack([screen(s,centre+u)-screen(s,centre) for u in [axisX,axisY]],axis=-1)
            off=ref[f-1,2*i:2*i+2]
            rays=xy[2*i:2*i+2]
            d1=off[1]-off[0];d2=rays[1]-rays[0]
            twist=np.clip(atan2(d1[1],d1[0])-atan2(d2[1],d2[0]),R(-6.8),R(6.8))
            q0=base.to_quaternion()
            rot=q0.inverted()@Quaternion(axis,twist)@q0@a.rotation_quaternion
            t=np.linalg.solve(p,off.mean(0)-rays.mean(0))
            bias=axisX*t[0]+axisY*t[1]
            bias*=min(.936,.032/max(.00001,bias.length))
            ctrl.append((a,a.location+base.to_3x3().inverted()@bias,rot))
            corrections.append((twist,bias.length))
        shots.append(ctrl)
    for f,ctrl in enumerate(shots,1):
        for args in ctrl:put(args[0],f,*args[1:])
    da=np.array(corrections)
    print('ADJUST roll, mm',np.degrees(abs(da[:,0])).max(),1000*da[:,1].max(),flush=True)

def light_path(m,c,k):
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    socket(p,'Emission Color',color(c));socket(p,'Emission Strength',k)

def shield_material(side,i):
    # One transparent shell rather than two dyed surfaces. A compressed sky
    # gradient shares the curvature of the shield. It is lit by the same set.
    name='Evening reflected • '+str(i+1)+(' far' if side<0 else ' near')
    m=mat(name,'172637',.134,.21,alpha=.076 if side<0 else .164)
    t=m.node_tree
    p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    socket(p,'Specular IOR Level',.187)
    tc=newnode(t,'ShaderNodeTexCoord',(-1000,300))
    d=newnode(t,'ShaderNodeVectorMath',(-804,240));d.operation='DOT_PRODUCT'
    d.inputs[1].default_value=(8.03 if side>0 else -1.31,0.,12.)
    t.links.new(tc.outputs['Object'],d.inputs[0])
    u=newnode(t,'ShaderNodeMath',(-620,140));u.operation='ADD'
    u.inputs[1].default_value=.5-.012*i
    t.links.new(d.outputs['Value'],u.inputs[0])
    sky=newnode(t,'ShaderNodeValToRGB',(-366,120))
    ra=sky.color_ramp;ra.interpolation='EASE'
    stops=[(.015,'607990'),(.19,'384555'),(.284,'152131'),(.48,'090d14'),(.539,'050b12'),
           (.614,'f5af72'),(.745,'92aece'),(.95,'506d87')] if side>0 else [
           (.01,'5c7686'),(.32,'2c3749'),(.57,'161f28'),(.78,'1e2836'),(.98,'2c4358')]
    for j,(k,c) in enumerate(stops):
        el=ra.elements[j] if j<2 else ra.elements.new(k)
        el.position=k;el.color=color(c)
    t.links.new(u.outputs[0],sky.inputs[0])
    t.links.new(sky.outputs[0],p.inputs['Emission Color'])
    # The shell is shaded by the upper lip of the mask. Modulate the reflected
    # sky across the glass and animate its edge independently on each face.
    if side>0:
        across=newnode(t,'ShaderNodeVectorMath',(-788,-123));across.operation='DOT_PRODUCT'
        across.inputs[1].default_value=(16.4,0.,0.)
        t.links.new(tc.outputs['Object'],across.inputs[0])
        x=newnode(t,'ShaderNodeMath',(-565,-144));x.operation='ADD';x.inputs[1].default_value=.523
        t.links.new(across.outputs['Value'],x.inputs[0])
        coat=newnode(t,'ShaderNodeValToRGB',(-359,-285))
        stops=[(.0,.129),(.23,.169),(.467,.293),(.74,.72),(.93,1.33)]
        for j,(k,b) in enumerate(stops):
            el=coat.color_ramp.elements[j] if j<2 else coat.color_ramp.elements.new(k)
            el.position=k;el.color=(b,b,b,1.)
        t.links.new(x.outputs[0],coat.inputs[0])
        a=newnode(t,'ShaderNodeMath',(-41,-313));a.operation='MULTIPLY'
        t.links.new(coat.outputs[0],a.inputs[0]);t.links.new(a.outputs[0],p.inputs['Emission Strength'])
        trace=np.load(SPOT/'reflection.npz')
        assert trace['ref']==sha(SPOT/'rims.npz')
        for f,(bright,h) in enumerate(trace['envelope'][:,i],1):
            u.inputs[1].default_value=.47+float(h)*.803
            a.inputs[1].default_value=2.95*float(bright/141.)**1.58
            for v in [a,u]:v.inputs[1].keyframe_insert('default_value',frame=f)
    else:socket(p,'Emission Strength',1.16)
    return m

def disc(name,o,m,r,h,edge,N=72,rings=13):
    vs=[(0,-h*.001,0)];faces=[]
    for j in range(rings):
        a=(j+1)/rings
        for k in range(N):
            t=pi2*k/N
            vs.append((.001*a*r*cos(t),(-h+edge*a*a)*.001,.001*a*r*sin(t)))
            l=j*N+k+1;z=j*N+(k+1)%N+1
            faces.append((1+k,1+(k+1)%N,0) if j==0 else (l,z,z-N,l-N))
    return mesh(name,vs,faces,m,o,smooth=True)

def lids(o,i,side):
    # Millimetres in the ferrule's local frame. The lid margin, tarsal fold,
    # lower lid and outer face all share the same orbits.
    cx=-side*5.71;cz=1.41-.61*i
    xp=cx-side*1.11+(.28 if i else .56)
    light=.861 if side>0 else .685
    t=f'{i+1}/{"left" if side>0 else "right"}'
    def shade(key,c,g,rough=.59,grain=0):
        tint0=.76 if side>0 else .562
        if key=='Catchlight':tint0=.61
        m=mat(key+' • '+t,tint(c,tint0),rough,glow=g*light,grain=grain,scale=1042,bump=.000044 if grain else 0)
        p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        socket(p,'Specular IOR Level',.049)
        return m
    skin=shade('Malar skin',['a47869','9d7365'][i],.119,.646,.166)
    edge=shade('Lid margin','8c675a',.062,.546)
    crease=shade('Upper fold','795246',.073,.693)
    outer=shade('Lateral canthus','906c5b',.102,.665,.163)
    lash=shade('Lash line','2b201e',.029,.734)
    wet=shade('Waterline','b58b72',.096,.295)
    scl=shade('Sclera','908477',.182,.329)
    iris=shade('Radial iris','5f3c24' if not i else '5a422c',.101,.454)
    limbus=shade('Limbus','1a1817',.069)
    pupil=shade('Pupil','0c1015',.081,.304)
    high=shade('Catchlight','f3e6bd',.952,.23)
    # Four narrow bands define the eye and the wet edge. Height rolls over the
    # cornea. Keep a lip in front of the iris above and below the aperture.
    N=80
    def orbit(fold):
        v=[]
        for j in range(12):
            for k in range(N):
                a=k*pi2/N;u,w=cos(a),sin(a);upper=w>0
                arch=abs(w)**1.11
                step=(17.65,17.8,18,18.83,19.84,21.27,21.95,22.76,24,26.17,29.,32.31)[j]
                if upper:
                    z=(5.95,6.05,6.46,6.84,7.88,9.51,10.43,10.91,14.48,18.95,26.,32.5)[j]*arch
                    bulge=(25.5,25.58,25.72,25.83,25.34,24.5,23.59,24.98,24.82,23.75,21.88,19.55)[j]
                else:
                    z=-(4.73,4.96,5.26,5.95,6.38,7.61,9.25,10.13,13.51,18.33,25.86,32.5)[j]*arch
                    bulge=(25.3,25.8,25.75,25.4,25.2,24.35,23.74,23.65,22.67,21.94,20.87,19.55)[j]
                inner=1-smooth((j-2)/9)
                if j==11:arch=abs(w);z=w*32.5
                x=step*u+cx*inner
                z+=(cz+side*u*1.48+.36*side*u*w)*inner
                z+=fold*(-5.86 if upper else 3.63)*arch*inner
                depth=bulge-(2.75*u*u+.54*side*u)*inner-.92*ease(hypot(x,z),17.9,24.84)
                v.append(np.array([x,-depth,z])*.001)
        return v
    fs=[];ids=[]
    for j in range(11):
        for k in range(N):
            a=j*N+k;b=j*N+(k+1)%N
            fs.append((a,a+N,b+N,b))
            ids.append(([4,4,1,0,0,2,2,0,0,0,3] if k<N//2 else [5,1,0,0,0,0,3,0,0,0,3])[j])
    face=mesh('Orbital contour • '+t,orbit(0),fs,[skin,edge,crease,outer,lash,wet],o,smooth=True,mid=ids)
    # Local occlusion from the overhanging frame, nose bridge and brow.
    # A vertex field avoids a baked view or any dependency on a film texture.
    mask=[]
    for v in face.data.vertices:
        x,y,z=v.co*1000
        brow=.094+.89*ease(z,15,-3)
        orbital=ease(hypot(x*.83,z*.79),27.1,9.72)
        torus=.028+.924*orbital
        mask.append(max(.016,brow*torus*(.92+.143*sin(x*.253))))
    field=face.data.attributes.new('Under the lip','FLOAT','POINT')
    field.data.foreach_set('value',np.array(mask,dtype='f'))
    for m in face.data.materials:
        tr=m.node_tree
        attr=newnode(tr,'ShaderNodeAttribute',(-941,-335));attr.attribute_name='Under the lip'
        bs=next(v for v in tr.nodes if v.type=='BSDF_PRINCIPLED')
        for idx,socketname in enumerate(['Base Color','Emission Color']):
            dest=bs.inputs[socketname]
            mult=newnode(tr,'ShaderNodeMixRGB',(-265,188-312*idx));mult.blend_type='MULTIPLY'
            mult.inputs[0].default_value=1.
            if dest.links:tr.links.new(dest.links[0].from_socket,mult.inputs[1])
            else:mult.inputs[1].default_value=dest.default_value
            tr.links.new(attr.outputs['Fac'],mult.inputs[2])
            tr.links.new(mult.outputs[0],dest)
    face.shape_key_add(name='Alert')
    sq=face.shape_key_add(name='Narrow')
    sq.data.foreach_set('co',np.float32(orbit(1)).ravel())
    # Two different timings. No full blinks have been inferred from these small lenses.
    for f,w in ([(1,.23),(19,.18),(36,.11),(61,.25),(68,.29),(93,.14),(116,.17),(120,.16)] if not i else
                [(1,.29),(32,.14),(42,.19),(52,.22),(75,.08),(95,.17),(114,.18),(120,.14)]):
        sq.value=w;sq.keyframe_insert(data_path='value',frame=f)
    ball('Exposed sclera',(cx*.001,-.02031,cz*.001),(.02092,.00415,.01286),scl,o,n=56,k=28)
    eye=empty('Line of sight',(0,0,0),o)
    moves=[(1,0,.173),(24,.137,.115),(28,.603,.19),(43,.611,.14),(64,.394,.11),(83,.35,-.07),
           (90,-.312,.025),(113,-.394,.08),(120,-.29,.271)]
    for f,x,z in moves:put(eye,f,((xp+x*(1-2*i))*.001,0,(cz+z+.29)*.001))
    disc('Limbal ring',eye,limbus,6.425,24.69,.512,N=48,rings=6)
    ball('Radial iris',(0,-.02426,0),(.00592,.00062,.00604),iris,eye,n=48,k=16)
    ball('Pupil core',(0,-.02468,.0001),(.00332,.00037,.00348),pupil,eye,n=44,k=14)
    ball('Catchlight',(.00216,-.02517,.00247),(.00081,.00024,.00067),high,eye,n=14,k=7)
    for j in range(3):
        pts=[]
        for k in range(16):
            a=k/15
            x=side*(-17+38*a)-side*4.46
            pts.append((x*.001,-.02001+.00395*(a-.52)**2,(15.76+4.27*sin(a*pi*.847)+j*1.46)*.001))
        line('Brow • '+t,pts,.00119,lash,o,radii=[.28+.73*sin(pi*k/15)**.4 for k in range(16)])
    return face


def tune(s):
    for name,power,hex in [('Sinking sun • reflection',56.,'ffd6b8'),('Lamp edge',15.,'ffccb1'),
                           ('High clouds',21.,'d9e4fe'),('From the sky',15.,'a4c9f7'),
                           ('Inner spill',1.28,'f8c880'),('Pool of light',2.95,'ffc062')]:
        a=s.objects[name].data
        a.energy=power;a.color=color(hex)[:3]
    for name,fac in [('Helmet • field green',.42),('Inner coat',.29),('Door enamel',1.12),('Hardened concrete',.537),('Parge coat • stairwell',.74),('Field cloth',.749)]:
        m=bpy.data.materials[name]
        node=next(n for n in m.node_tree.nodes if n.type=='VALTORGB')
        for el in node.color_ramp.elements:el.color=tint(el.color,fac)
        if name.startswith('Helmet'):
            node=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            socket(node,'Roughness',.56);socket(node,'Specular IOR Level',.199)
    # Restore a warm rim on the right-hand cylindrical end and keep the
    # brushed fasteners separate from the overhanging enamel.
    light_path(bpy.data.materials['Can • enamel'],'d78449',.041)
    for obj in s.objects:
        if obj.name.startswith('Crown • lip'):obj.location.z-=.013
    for obj in s.objects:
        if obj.name.startswith('Bell groove') and obj.parent and obj.parent.location.x>0:
            if 'Flash of the landing' not in bpy.data.materials:
                mat('Flash of the landing','613e2d',.292,.391,glow=.227)
            obj.data.materials[0]=bpy.data.materials['Flash of the landing']
    area('Rim • last sunlight',(1.29,.004,1.927),(-1.29,-1.331,1.515),'ffccb1',84,.483)
    area('Soft evening',(-2.244,-2.61,2.699),(-.817,-1.32,1.161),'c5dfff',4.6,1.37)

def main(tag):
    s=Set.start(6)
    for old in list(bpy.data.scenes):
        if old!=s:bpy.data.scenes.remove(old)
    pickup(.043)
    actors,sockets=helmets(s)
    for j,o in enumerate(sockets):
        i=j//2;side=-1 if j%2==0 else 1
        for ob in list(o.children):
            if ob.name.startswith(('Recess','Under brow','Eye','Dark iris','Safety glass','Glint on glass')):
                bpy.data.objects.remove(ob,do_unlink=True)
        o.parent.location.x=side*(.0349 if i==0 else .0358)
        o.parent.rotation_euler.z=R(side*27.21)
        o.scale=(1.071,1.,1.049)
        with group('Gaze • '+str(j+1)):
            lids(o,i,side)
            disc('Curved shield',o,shield_material(side,i),33.37,30.12,10.3)
    for a in actors:
        for v in a.children_recursive:
            if v.name.startswith('Stamped steel shell'):
                for u in v.data.vertices:
                    x,y,z=u.co
                    w=smooth((abs(x)-.095)/.025)*smooth((.112-z)/.061)
                    u.co.z-=.0325*w
                    u.co.x*=1.+.0148*w
            elif v.name.startswith('Rolled edge'):
                for sp in v.data.splines:
                    for u in sp.points:
                        w=smooth((abs(u.co.x)-.095)/.025)
                        u.co.z-=.0325*w;u.co.x*=1.+.0148*w
            elif v.name.startswith('Side filter'):v.scale=(.781,.781,.781)
    align(s,actors,sockets)
    tune(s)
    s.frame_set(1)
    s['version']=tag
    s['Original • visor rims']=sha(SPOT/'rims.npz')
    s['Original • reflected sky']=sha(SPOT/'reflection.npz')
    configure(s,1080,42,'cpu')
    save(s,BUILD/tag/'06.blend')

if __name__=='__main__':main(sys.argv[-1])
