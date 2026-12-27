"""Prepare a small editable library of head rigs from the remade close shots.

Use the two-pose running profile and the high visor from after the pour.
Retain the authored hair motion while retiming expressions separately.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *

LIBRARIES={10:(11,'roofA','11_safe'),27:(30,'dr09','30')}
def rig_file(n,edition):
    return DATA/'rigs'/f'profile_{n}_{edition}.blend'
def retime(action,guide):
    knots=guide['source'];time=guide['target']
    def new(q):
        if q<knots[0]:return time[0]+(q-knots[0])*(time[1]-time[0])/(knots[1]-knots[0])
        if q>knots[-1]:return time[-1]+(q-knots[-1])*(time[-1]-time[-2])/(knots[-1]-knots[-2])
        return float(np.interp(q,knots,time))
    for layer in action.layers:
        for strip in layer.strips:
            for group0 in strip.channelbags:
                for ch in group0.fcurves:
                    for pt in ch.keyframe_points:
                        pt.co.x=new(pt.co.x)
                        pt.interpolation='LINEAR'
                    ch.update()
def bake(n,edition):
    src,tag,base=LIBRARIES[n]
    path=BUILD/tag/f'{src:02d}.blend'
    guide=np.load(DATA/f'profile_{n:02d}_{edition}.npz')
    assert guide['rig']==sha(DATA/f'wrap_{base}.npz')
    dest=rig_file(n,edition)
    if dest.is_file():raise FileExistsError(dest)
    dest.parent.mkdir(exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;s.frame_set(1)
    skull=s.objects['Reconstructed skull • OpenCV']
    current=[ob for ob in [skull,*skull.children_recursive] if not ob.hide_render]
    valid=set(current)
    for ob in current:
        if ob==skull:continue
        while ob.parent not in valid:
            if ob.parent is None:raise ValueError(ob.name+' disconnected')
            valid.add(ob.parent)
    skull.parent=None
    skull.name=f'Continuity • from {src:02d}'
    skull.animation_data_clear()
    skull.matrix_basis=Matrix.Identity(4)
    skull['closeup_sha256']=sha(path)
    skull['guide']=sha(DATA/f'profile_{n:02d}_{edition}.npz')
    group0=bpy.data.collections.new(f'Head • {person(n)} • {n}')
    processed=set()
    labels=[]
    for ob in sorted(valid,key=lambda item:item.name):
        group0.objects.link(ob)
        # Comb wind moves at full speed. Only expression, eye and skin
        # animation are transferred to the independent performance clock.
        if ob.name.startswith(('Breeze','Slipstream','Fringe','Crown lock','Hair','Groom','Fine ',
                       'Cleared','Sideburn','Temple curl','Asymmetric parting','Salt & silver',
                       'Crown • lifted','Temple loop','Overhead','Nape','Flagged lock','Fitted hairline',
                       'Wisps above','Locks •','Loose locks','Temples •','Underpaint')):continue
        data=ob.data
        for control in (ob,data,getattr(data,'shape_keys',None)):
            animation=getattr(control,'animation_data',None)
            if not animation or not animation.action:continue
            action=animation.action
            if action in processed:continue
            processed.add(action);retime(action,guide)
            labels.append(ob.name)
    s.frame_set(1)
    print('PROFILE',n,'rig',len(valid),'actions',len(processed),'controls',len(labels),flush=True)
    bpy.data.libraries.write(str(dest),{group0},path_remap='NONE',fake_user=False,compress=True)
    print('STORE',dest.name,dest.stat().st_size,flush=True)
def wear(a,version):
    n=a.n
    guide=DATA/f'profile_{n:02d}_{version}.npz'
    fitted=np.load(guide)
    assert fitted['uid']==a.data['sha']
    for ob in list(a.head.children):hide(ob)
    source=rig_file(n,version)
    with bpy.data.libraries.load(str(source),link=False) as (data,result):
        result.collections=[c for c in data.collections if c.startswith('Head • ')]
    assert len(result.collections)==1
    layer=result.collections[0]
    Set.group.children.link(layer)
    rig=next(o for o in layer.objects if o.name.startswith('Continuity •'))
    assert rig['guide']==sha(guide)
    rig.parent=a.head
    keypose(rig,fitted['transform'])
    a.skull=rig
    a.s.frame_set(1)
    print('FIT',n,rig.name,len(rig.children_recursive),'from',source.name,flush=True)
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        n,tag=arg.split(':')
        bake(int(n),tag)
