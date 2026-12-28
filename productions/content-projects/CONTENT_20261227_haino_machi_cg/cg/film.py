"""Headless production entry point. One independent, self-contained Blender file per shot."""
import sys, argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from renderlib import *
from config import *
from stage import Set

def make(n):
    s=Set.start(n)
    for old in list(bpy.data.scenes):
        if old!=s:bpy.data.scenes.remove(old)
    if n<=4:from opening import opening as action
    elif n<=12:from pursuit import pursuit as action
    elif n<=18:from streets import streets as action
    elif n<=24:from report import report as action
    elif n<=30:from plant import plant as action
    else:from aftermath import aftermath as action
    action(n)
    s.frame_set(s.frame_start)
    if not s.camera:raise ValueError('camera missing')
    print('SCENE',n,s.name,len(s.objects),len(s.timeline_markers),flush=True)
    return s

def main(args):
    a=argparse.ArgumentParser()
    a.add_argument('shot',type=int)
    a.add_argument('edition')
    a.add_argument('-w','--width',type=int,default=396)
    a.add_argument('-s','--samples',type=int,default=8)
    a.add_argument('-e','--engine',default='gpu')
    a.add_argument('-f','--frames',default='1,25,49,73,97,120')
    a.add_argument('--save',action='store_true')
    a.add_argument('--open',action='store_true')
    a.add_argument('--full',action='store_true')
    a.add_argument('--mb',type=float,default=0)
    a.add_argument('--output')
    a.add_argument('--region',help='x0,y0,x1,y1 relative to top left, for details in a test render')
    z=a.parse_args(args)
    name=f'{z.shot:02d}'
    project=BUILD/z.edition/f'{name}.blend'
    if z.open and z.output and Path(z.output)==FRAMES/z.edition/name and z.frames=='all':
        from reel import CUTS
        current=CUTS[z.shot]
        if current.tag!=z.edition and current.scene.is_file():
            raise RuntimeError('Superseded shot. Restart at '+current.ident)
    if z.open:
        bpy.ops.wm.open_mainfile(filepath=str(project),load_ui=False,use_scripts=False)
        s=bpy.context.scene
        assert s['v08_inclusive_start']==limits(z.shot)[0]
        missing=[x.name for x in bpy.data.images if x.source=='FILE' and not x.packed_file and x.filepath and not Path(bpy.path.abspath(x.filepath)).is_file()]
        assert not missing,missing
        print('OPEN',s.name,len(s.objects),len(bpy.data.images),flush=True)
    else:s=make(z.shot)
    if z.mb:
        s.render.use_motion_blur=True;s.render.motion_blur_shutter=z.mb
    if z.save:
        configure(s,1080,max(z.samples,12),z.engine)
        s['version']=z.edition
        save(s,project)
    if z.frames in ('none','-'):return
    configure(s,z.width,z.samples,z.engine)
    if z.frames=='all':
        frames=range(1,s.frame_end+1)
    else:
        frames=sorted(set(min(s.frame_end,int(x)) for x in z.frames.split(',')))
    dst=((FRAMES if z.full else DAILY)/z.edition/name) if z.output is None else Path(z.output)
    if z.region:
        if z.full or z.output:raise ValueError('Preview only')
        x0,y0,x1,y1=map(float,z.region.split(','))
        assert 0<=x0<x1<=1 and 0<=y0<y1<=1
        r=s.render;r.use_border=True;r.use_crop_to_border=True
        r.border_min_x=x0;r.border_max_x=x1
        r.border_min_y=1-y1;r.border_max_y=1-y0
        dst=DAILY/(z.edition+'_detail_'+z.region)/name
    still(s,frames,dst)
if __name__=='__main__':main(sys.argv[sys.argv.index('--')+1:])
