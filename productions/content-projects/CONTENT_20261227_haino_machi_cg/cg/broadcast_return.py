"""Refit the parting after the added locks of hair have been rendered."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from on_air import *
from weight_of_news import regrade

def change(s,d,upper,edge,skin,light):
    roots=s.objects['Side part']
    xx=np.arange(218,355)
    top=blur1(d['crown'],5.3)
    line=blur1(d['fringe'],5.6)
    line[:30]=line[30]*cyc(xx[:30],218,247)
    # Extend the measured forward slant to both sides of the part.
    for ob in roots.children_recursive:
        if ob.hide_render or ob.type!='MESH' or ob.name.startswith('Tucked nape'):continue
        assert not ob.data.shape_keys
        p=readco(ob.data.vertices)
        x,y,z=p.T
        film=matrix(s,ob)
        u,v=project(p,film).T
        rho=(project(p+[0.,0.,.001],film)[:,1]-v)
        assert rho.max()<-.37
        rise=(np.interp(u,xx,top)/rho)*upper
        hair=(np.interp(u,xx,line)/rho)*edge
        upright=cyc(z,.071,.144)
        swept=cyc(z,.03,.083)*cyc(-y,.023,.079)
        forward=cyc(z,.15,.109)
        push=(rise*upright*(1.-forward*swept)+hair*forward*swept)*.001
        z+=push
        y-=.00272*forward*swept
        y-=.0034*cyc(z,.104,.153)*cyc(-y,.021,.071)*cyc(abs(x-.017),.084,.013)
        # Break the crest of the central forelock with an oblique ridge.
        if skin:
            dist=np.exp(-((u-287.)/23.)**2)
            z+=cyc(z,.101,.157)*(.00249-.00419*dist+.0039*cyc(u,300.,331.)*cyc(u,358.,337.))
            z+=.00247*cyc(z,.084,.123)*cyc(z,.155,.127)*cyc(-y,.047,.09)
            if light:
                z+=cyc(z,.108,.161)*(.00493*np.exp(-((u-288.)/12.04)**2)+.00294*cyc(u,302.,326.)*cyc(u,353.,337.))
                if light>=1.1:
                    right=cyc(u,283.,311.)*cyc(u,349.,315.)
                    z-=.00613*cyc(z,.114,.157)*right
                    z+=cyc(z,.106,.157)*(.00259*np.exp(-((u-301.)/9.6)**2)-.00238*np.exp(-((u-289.)/5.84)**2))
                    z-=.00284*cyc(z,.068,.133)*cyc(abs(u-264.),21.,5.)
                if light>=1.2:
                    hold=cyc(z,.113,.156)*cyc(abs(u-307.),34.,12.)
                    z+=hold*.00372*np.sin(.223*(u-290.)-1.439)
                    z-=hold*.00457*cyc(u,306.,322.)*cyc(u,343.,326.)
                    z+=cyc(z,.077,.124)*cyc(z,.159,.137)*cyc(-y,.048,.084)*.0016
                if light>=1.23:
                    # The back of one lock of the old bob clipped through the
                    # forehead on the first nod. Bury only the supporting hair.
                    if ob.name.startswith(('Tucked bob','Bob |')):
                        bend=cyc(z,.079,.106)*cyc(z,.144,.121)*cyc(-y,.019,.056)*cyc(abs(u-262.),34.,12.)
                        y+=bend*.01375
                        x-=bend*.0039
                    if ob.name.startswith('Ear tuck'):
                        advance=cyc(z,.062,.099)*cyc(z,.124,.113)*cyc(-y,.056,.071)*cyc(abs(u-261.),18.,6.)
                        x+=advance*.00326
                        z-=.0038*advance
                    z+=cyc(z,.126,.16)*(.00231*np.exp(-((u-296.)/8.02)**2)-.00193*np.exp(-((u-281.)/9.75)**2))
                x+=.0017*cyc(z,.116,.159)
            x-=.00164*cyc(z,.103,.158)
        else:z+=.00232*cyc(z,.115,.161)*np.sin(99.*x+14.*y+2.09)
        writeco(ob.data.vertices,p)
        ob.data.update()
    for m in bpy.data.materials:
        if not m.name.startswith(('Chestnut •','Blow dry ')):continue
        b=principal(m)
        regrade(b.id_data,b.inputs['Base Color'],(1.214,1.16,1.112),(161,-977))
        socket(b,'Roughness',.443)
        socket(b,'Specular IOR Level',.223)
    # A lightly lit temporal region and visible throat beneath the chin.
    b=principal(s.objects['Performance • skin'].material_slots[0].material)
    regrade(b.id_data,b.inputs['Base Color'],(.953,.963,1.047),(71,-2134))
    regrade(b.id_data,b.inputs['Emission Color'],(1.01,1.015,1.103),(81,-2686))
    ink=bpy.data.collections.new('Bounce • anchor')
    for o in s.objects['Reconstructed skull • OpenCV'].children_recursive:
        if o.type=='MESH' and not o.hide_render:ink.objects.link(o)
    light=area('Portrait • studio softbox',(-.731,-.615,1.798),(-.39,-.071,1.479),'ffefdf',1.247,.39)
    light.light_linking.receiver_collection=ink
    light.data.specular_factor=.247
    light.data.volume_factor=.0
    s.camera.data.dof.aperture_fstop=9.87

def run(tag,upper=1.,edge=1.,skin=0.,light=0.):
    source=BUILD/'read8'/'19.blend'
    file=DATA/'studio_read8.npz'
    d=np.load(file)
    assert d['scene']==sha(source)
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    s.frame_set(1);Set.shot=19;Set.N=120;Set.group=s.collection
    change(s,d,upper,edge,skin,light)
    if skin:
        from anchor_finish import portrait
        portrait(s,d,skin)
        if light:
            from anchor_finish import balance
            balance(s,light)
        if light>=1.2:
            from anchor_finish import complexion
            complexion(s,light)
    s['version']=tag
    s['Projection of rendered locks']=sha(file)
    s['Lift in pixels']=[float(upper),float(edge)]
    configure(s,1080,46,'cpu')
    save(s,BUILD/tag/'19.blend')
if __name__=='__main__':
    name,*val=sys.argv[sys.argv.index('--')+1:]
    run(name,*map(float,val))
