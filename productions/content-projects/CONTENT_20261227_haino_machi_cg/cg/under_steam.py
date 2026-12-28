"""Small details and grazing light can be tested on the fitted action scenes."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from service_hair import locks,face
from service_wool import knit
from hall_wash import adjust,channel,regrade,dim,bounce,set_value
from atmos import variation,ramp,blend,mathop

def rubber(s,n,level):
    root=s.objects['Close-fitting shell']
    # Elasticity is confined to the webbing. The metal plates remain rigid.
    for ob in root.children:
        if ob.name.startswith(('Binding • brow','Binding • neck','Binding • selvedge','Binding • catch')):
            if ob.type=='CURVE':
                pts=[]
                for curve0 in ob.data.splines:
                    pts.extend(curve0.points)
                    pts.extend(curve0.bezier_points)
            else:pts=ob.data.vertices
            for v in pts:
                x,y,z=v.co[:3]
                w=cyc(x,.022,.061)*cyc(y,-.016,.022)*cyc(y,.101,.052)
                v.co.y+=w*(.0043+.493*max(.0,min(.054,z+.009)))
                v.co.x+=w*.0038
                v.co.z-=w*.00127
            if ob.type=='MESH':ob.data.update()
    rig=adjust('The worn seal • nitrile',(.783,.774,.783),.638,.136,.097,.003,.012)
    bs=adjust('Clip • satiny edge',(.818,.844,.871),.463,.239,.152,.005,.016)
    socket(bs,'Metallic',.478)
    adjust('Clip • pale edge',(.817,.844,.866),.369,.211,.234)
    adjust('Filter • black gauze',(1.179,1.143,1.111),.773,.169,.171)
    for name in ['Cartridge • blue steel','Cartridge • bevel','Cartridge • graphite','Cartridge • catchlight']:
        b=adjust(name,(.767,.737,.726),.453,.234,.111)
        if name=='Cartridge • graphite':adjust(name,(1.37,1.17,1.09),.412,.281,.374)
    for name in ['Latch • shaved edge','Latch • graphite edge','Ridge • binding','Binding • crimping ring']:
        adjust(name,(1.24,1.28,1.174),.547,.238,.281)
    adjust('Running through the clasp',(1.391,1.518,1.342),.797,.127,.172,.023)
    clamps=[o for o in root.children_recursive if o.name.startswith(('Slotted clasp','Latch •','High edge','Buckle socket',
                                    'Behind the slot','Binding •','Machined filter rim','Breathing screen'))]
    bounce(s,'A pale reflection from the faceplate',(.343,-.717,1.319),(-.076,-.311,.839),'cadce1',4.84,.441,clamps,.569,.71)
    if n==31:
        bounce(s,'Cool reflection from the floor',(-.513,-1.245,.837),(-.068,-.216,.917),'c0d6e0',5.747,.47,(9,),.922,.533)

def room(s,n,level):
    if n==31:
        dim(s,[('Fog reflector',1.246),('Neon fog',1.449),('End of plant',1.439),('Door light',1.21),
            ('Tank highlight',1.293),('Overhead strip in the water',.309),('Reflected strip light',.626),
            ('Practical reflected in the channel',.712),('Colour spill on wet concrete',.49)])
        ob=s.objects['Ripples in the shallow pool']
        b=channel(ob.data.materials[0].name);t=b.id_data
        for x in t.nodes:
            if x.type=='MIX_RGB' and abs(x.location.x+4628)<1:x.inputs[0].default_value=.419
            if x.type=='VECT_MATH' and abs(x.location.x+2483)<1:x.inputs[1].default_value=(10.47,.467,0.)
            if x.type=='MATH' and abs(x.location.x+2756)<1:x.inputs[1].default_value=12.317
        # Decrease the broad lobe in the shallow water and scatter the bright
        # amber light over a narrower part of the moving film on the floor.
        regrade(t,b.inputs['Coat Weight'],(.514,.514,.514),(-1254,7641))
        socket(b,'Specular IOR Level',.032)
        adjust('Oily floor',(1.277,1.14,.968))
        s.camera.data.dof.aperture_fstop=3.882
    else:
        dim(s,[('Ventilation',.812),('Window on the service panel',.374),('Residue',.922),
               ('Vent spill • back of hall',.749),('Gas bounce',1.107),('Vent reflection',.657)])
        L=s.objects['A pulse on the cheek']
        L.data.color=color('ffad66')[:3]
        L.location=(-.221,-1.073,1.037)
        for f,p in [(1,91.85),(2,0.),(120,0.)]:
            L.data.energy=p;key(L.data,f,'energy')
        for ob in s.objects:
            if ob.name.startswith(('Trailing gas','Volume • Trailing gas')):
                ob.scale.z*=.823
        s.camera.data.dof.aperture_fstop=4.776
        b=channel('Oily floor')
        regrade(b.id_data,b.inputs['Base Color'],(1.927,1.659,1.459),(114,4107))
        regrade(b.id_data,b.inputs['Coat Weight'],(.54,)*3,(342,4497))
        b=channel(s.objects['Ripples in the shallow pool'].data.materials[0].name)
        regrade(b.id_data,b.inputs['Base Color'],(1.73,1.443,1.369),(212,7896))
        socket(b,'Specular IOR Level',.052)
    s.frame_set(1)

def apply(s,n,level):
    rubber(s,n,level)
    knit(s,n,level)
    locks(s,n,level)
    face(s,n,level)
    room(s,n,level)
    if level>=7:
        from knit_shadows import lighting
        lighting(s,n,level)
        from sleeve_high import relief
        relief(s,n,level)
    if level>=8:
        from temple_glass import plate,edge
        plate(s,n,level)
        edge(s,n,level)
        if n==31:
            from sliver import glimmer
            glimmer(s,level)
    if n==32 and level>=9:
        import reflected_arc
        reflected_arc.apply(s,level)
    s.frame_set(1)

def take(n,tag,base,level):
    file=BUILD/base/f'{n}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene;Set.shot=n;Set.N=120;Set.group=s.collection
    s.frame_set(1)
    for v in bpy.data.volumes:
        if v.is_sequence:v.filepath=str(Path(bpy.path.abspath(v.filepath)).resolve(strict=True))
    with group('Woven cuffs and rain'):
        apply(s,n,level)
    s['version']=tag
    s['Shell fitting baseline']=sha(file)
    configure(s,1080,54,'cpu')
    save(s,BUILD/tag/f'{n}.blend')
if __name__=='__main__':
    tag,base,level,*numbers=sys.argv[sys.argv.index('--')+1:]
    for n in numbers:take(int(n),tag,base,int(level))
