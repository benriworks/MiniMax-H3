"""Check that the shin clears the moving hem on the two near shoppers."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from trail_probe import *

def check(tag,step=1):
    bpy.ops.wm.open_mainfile(filepath=str(BUILD/tag/'13.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    parts=[]
    for n in (110,113):
        root=s.objects['Crowd • '+str(n)+' civilian']
        leg=Part([o for o in root.children if o.name.startswith('Cargo trousers')])
        skirt=Part([s.objects['Market • pleats '+str(n)]])
        parts.append((n,leg,skirt,skirt.objects[0].parent))
    flags=defaultdict(list)
    for f in range(1,121,step):
        s.frame_set(f)
        for n,p,q,b in parts:
            p.reset();q.reset()
            hit=p.overlap(q,dg)
            if hit:
                hits,pt=hit
                x=b.matrix_world.inverted()@Vector(pt*.001)
                flags[n].append((hits,f,*(np.rint(np.array(x)*1e3).tolist())))
    for n,h in flags.items():
        print(n,len(h),'range',h[0][1],h[-1][1],'peak',max(h),flush=True)
        print(h[::max(1,len(h)//8)])
    print('Checks',len(range(1,121,step))*len(parts),'Results',len(flags))
if __name__=='__main__':
    tag,*args=sys.argv[sys.argv.index('--')+1:]
    check(tag,*map(int,args))
