"""Compare light groups and occlusion for a saved frame. No mainfile writes."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from config import *

def main(tag='r43c'):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'36.blend'),use_scripts=False,load_ui=False)
    s=bpy.context.scene
    s.frame_set(37)
    s.render.resolution_x=234;s.render.resolution_y=416;s.render.resolution_percentage=100
    s.cycles.samples=4;s.cycles.device='CPU';s.cycles.use_denoising=True
    lights=[o for o in s.objects if o.type=='LIGHT' or o.name.startswith('Volume ')]
    print('Lights',[(o.name,tuple(round(z,2) for z in o.location)) for o in lights],flush=True)
    dst=DAILY/(tag+'_groups')/'36'
    dst.mkdir(exist_ok=True,parents=True)
    for i,keys in enumerate([('Volume',),('Sun',),('Light well','Front of the building','Backlight'),
          ('Shaft','Warm','Cold','Afterlight','Floor','By the track','Rim','Courtyard'),('Door','Faint','Particles')]):
        for o in lights:o.hide_render=any(k in o.name for k in keys)
        p=dst/f'{i+1:04d}.png'
        s.render.filepath=str(p)
        print('EXCLUDE',keys,flush=True)
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':main(sys.argv[-1])
