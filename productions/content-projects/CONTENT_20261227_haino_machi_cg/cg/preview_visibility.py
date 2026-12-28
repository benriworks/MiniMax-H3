"""Check what an editor sees in solid camera view against render visibility."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reel import *
import bpy
from collections import Counter
FIELDS=('hide_render','hide_viewport')
def curves(o):
    act=o.animation_data
    if not act:return {}
    found={}
    for d in act.drivers:
        if d.data_path in FIELDS:raise ValueError('Check visibility driver '+o.name)
    if not act.action:return {}
    for layer in act.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                if bag.slot_handle!=act.action_slot_handle:continue
                for c in bag.fcurves:
                    if c.data_path not in FIELDS:continue
                    assert c.data_path not in found and not c.mute
                    found[c.data_path]=c
    return found

def drift(s):
    labels={}
    for o in s.objects:
        if o.type not in ('MESH','CURVE','VOLUME','SURFACE','FONT','CURVES','POINTCLOUD'):continue
        # Include short-lived effects even when the state agrees on frame 1.
        ch=curves(o)
        if not ch:
            if o.hide_render and not (o.hide_get() or o.hide_viewport):labels[o.name]='extra'
            if not o.hide_render and (o.hide_get() or o.hide_viewport):labels[o.name]='absent'
        else:
            state=lambda k,f:bool(ch[k].evaluate(f)>.5) if k in ch else bool(getattr(o,k))
            if any((o.hide_get() or state('hide_viewport',k))!=state('hide_render',k) for k in range(1,s.frame_end+1)):
                labels[o.name]='animated'
    return labels

def check(label,start,end):
    root=QC/'portable'/label
    root.mkdir(parents=True,exist_ok=True)
    for n in range(start,end+1):
        c=CUTS[n]
        f=PROJ/'Shots'/f'C{c.ident}.blend'
        if not f.is_file():continue
        bpy.ops.wm.open_mainfile(filepath=str(f),use_scripts=False,load_ui=False)
        s=bpy.context.scene
        result=drift(s)
        jput(root/f'{c.code}.json',dict(label=label,file=f.name,sha=sha(f),items=result))
        print('EDITOR',c.ident,dict(Counter(result.values())),flush=True)
if __name__=='__main__':
    label,a,b=sys.argv[sys.argv.index('--')+1:]
    check(label,int(a),int(b))


def sync_scene(s):
    fixes=drift(s)
    if not fixes:return {}
    frame=s.frame_current
    for name,op in fixes.items():
        o=s.objects[name]
        if op=='extra':
            o.hide_set(True)
        elif op=='absent':
            raise ValueError('Inspect editor-only hiding: '+name)
        else:
            fc=curves(o)
            if 'hide_viewport' in fc or 'hide_render' not in fc:raise ValueError(name)
            assert not len(o.animation_data.nla_tracks)
            line=fc['hide_render']
            pairs=[(k,line.evaluate(k)>.5) for k in range(1,s.frame_end+1)]
            if o.animation_data.action.users>1:
                o.animation_data.action=o.animation_data.action.copy()
            o.hide_set(False)
            last=None
            for k,hidden in pairs:
                if last is None or last!=hidden:
                    o.hide_viewport=hidden
                    assert o.keyframe_insert(data_path='hide_viewport',frame=k)
                last=hidden
            fc=curves(o)
            for k in fc['hide_viewport'].keyframe_points:k.interpolation='CONSTANT'
            assert all((fc['hide_render'].evaluate(k)>.5)==hidden for k,hidden in pairs)
    s.frame_set(frame)
    after=drift(s)
    if after:raise ValueError(list(after.items())[:3])
    s['studio_visibility_repairs']=len(fixes)
    print('Applied editor visibility',dict(Counter(fixes.values())),flush=True)
    return fixes
