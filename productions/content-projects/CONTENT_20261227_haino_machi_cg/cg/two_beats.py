"""C32. Carry the two-frame reflection from the original into the 3D set."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from renderlib import still
from hall_wash import adjust,channel,regrade,dim,bounce,set_value

EFFECT=('Volume • Flash','Amber','Incandescent gas')
def turn(o,n):
    for frame in [1,2,3,120]:
        o.hide_render=o.hide_viewport=frame>n
        key(o,frame,'hide_render','hide_viewport')
def energy(L,power,ratio=1.018):
    for frame,x in [(1,power),(2,power*ratio),(3,0.),(120,0.)]:
        L.data.energy=x;key(L.data,frame,'energy')
def timing(s,cheek,returning,area):
    from reel import SOURCE_SHA
    obs=jget(ROOT/'qa/v01/light/source.json')
    assert obs['sha256']==SOURCE_SHA and obs['bright']==obs['warm_first10']==[1,2]
    pattern=[o for o in s.objects if o.name.startswith(EFFECT)]
    assert len(pattern)==60 and not any(o.hide_render for o in pattern)
    for i,o in enumerate(pattern):
        turn(o,2)
        if o.name.startswith('Volume • Flash'):
            # A small change in the ragged edge. Keep the socket stationary.
            v=o.scale.copy()
            o.scale=(v.x*area,v.y*area,v.z*area);key(o,1,'scale')
            o.scale=(v.x*area*(1+.079*sin(7.36*i)),v.y*area*(1-.056*cos(1.742*i)),
                     v.z*area*(.983+.085*sin(i*3.77)))
            key(o,2,'scale')
    L=s.objects['A pulse on the cheek']
    L.data.color=color('ffad73')[:3]
    energy(L,cheek)
    energy(s.objects['Burst'],63.1)
    spill=bounce(s,'Afterlight on the respirator',(-.15,-1.324,1.108),(-.042,-.278,.841),
                 'ff914d',.1,.361,(3,4,5,8,9,11),.553,.571)
    energy(spill,returning,.989)
    for f in [1,2,3,119,120]:
        s.frame_set(f)
        assert all(o.hide_render==(f>2) and o.hide_viewport==(f>2) for o in pattern)
        assert (L.data.energy>0)==(f<=2)
    s.frame_set(1)
def fill(s,mask,eye,haze,fstop):
    # Fill the lower seal from the water, preserving the edge at the brow.
    bounce(s,'Soft reflection in the wet seal',(.264,-1.319,.654),(-.046,-.234,.766),
           'b5e4f5',mask,.484,(9,),.433,.171)
    adjust('The worn seal • nitrile',(.977,1.115,1.147),.684,.113,.103)
    # A sliver of the near thumb is in direct light in some poses.
    adjust('Temperature • fingertips',(.955,1.13,1.22),.71,.143,.123)
    adjust('Nail • pearl',(.796,.909,.987),.603,.101,.123)
    adjust('Raised seam • hem',(.725,.779,.81),.84,.118,.001,.009)
    adjust('Indigo • forearm',(.929,1.018,1.159),None,None,.007)
    dim(s,[('Vent spill • cheek',eye),('Grey light in the eye sockets',1.097),
           ('Thumb and binding',1.321),('Ventilation',.862),
           ('Vent spill • back of hall',1.173),('Gas bounce',haze),
           ('Hairline from the overhead strip',.697),('Top of the damp sleeve',.841)])
    bounce(s,'Window on the thumb',(.428,-1.034,1.245),(-.04,-.651,.774),
           'e1fbff',4.17,.467,(8,),.738,.415)
    s.objects['Gas bounce'].data.color=color('d1f3dd')[:3]
    s.objects['Residue'].data.color=color('edf5d1')[:3]
    s.camera.data.dof.aperture_fstop=fstop
    s.frame_set(1)
def take(tag,ss,width,spp,handle,thickness,panel,fold,*values):
    file=BUILD/'stand24'/'32.blend'
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene;Set.shot=32;Set.N=120;Set.group=s.collection
    s.frame_set(1)
    assert s['version']=='stand24'
    for v in bpy.data.volumes:
        if v.is_sequence:v.filepath=str(Path(bpy.path.abspath(v.filepath)).resolve(strict=True))
    with group('Flash reflected by the room'):
        timing(s,*values[:3])
        fill(s,*values[3:])
        if handle!='-':
            from support_pad import pad,closeup
            pad(s,handle)
            closeup(s)
            if thickness:
                from support_pad import cupped
                cupped(s,thickness)
                if panel:
                    from glove_panel import finish
                    finish(s,panel)
                    if fold:
                        from glove_panel import folds
                        folds(s,fold)
    s['version']=tag
    s['Camera exposure baseline']=sha(file)
    s['Observed pulse • original local frames']='1,2'
    configure(s,1080,54,'cpu')
    save(s,BUILD/tag/'32.blend')
    if ss!='-':
        configure(s,int(width),int(spp),'cpu')
        still(s,list(map(int,ss.split(','))),DAILY/tag/'32')
if __name__=='__main__':
    tag,ss,w,spp,*args=sys.argv[sys.argv.index('--')+1:]
    take(tag,ss,w,spp,args[7] if len(args)>7 else '-',float(args[8]) if len(args)>8 else 0.,float(args[9]) if len(args)>9 else 0.,float(args[10]) if len(args)>10 else 0.,*map(float,args[:7]))
