"""Rest each wrist over the copy. Deform the grasp and the two pads in a common frame.
Motion retained from the wrists and fingers already timed in the radio4 scene.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from on_mic import pts,tone
from weight_of_news import regrade
def gate(x,l,h):
    a=np.clip((x-l)/(h-l),0.,1.)
    return a*a*(3.-2.*a)
def adjust_hand(v,left,tilt,drop,rise,curve):
    x,y,z=v.T
    # Upper fingers and the skin below them move together. The table and the
    # sleeve are stationary at the base of the gesture.
    peak=lambda u:np.exp(-u*u)
    reach=gate(x,-382.,-322.)*gate(x,-268.,-302.)
    z-=tilt*reach*peak((y+590.)/16.8)*gate(z,841.,856.)
    z+=curve*gate(x,-398.,-340.)*gate(x,-305.,-334.)*gate(y,-610.,-626.)
    z+=3.14*peak((x+369.)/23.)*peak((y+590.)/22.)*gate(z,864.,884.)
    if left:
        # A broad thenar pad, narrow over the carpus. The sole of the
        # hand softens and flattens before the 0.8 mm paper clearance.
        c=gate(x,-342.,-299.)*gate(x,-245.,-282.)
        underside=gate(z,858.,840.)
        c*=gate(y,-534.,-568.)
        low=z-c*drop*underside
        z+=.5*(low+829.61+np.hypot(low-829.61,.34))-z
        # Two shallow, unequal bony landmarks at the wrist.
        bump=peak((x+283.)/15.3)*gate(x,-310.,-292.)
        z+=rise*bump*gate(z,854.,867.)*(1.-.43*peak((y+554.)/11.))
        y-=.092*rise*bump*(.6+.4*gate(z,864.,849.))
        z+=1.48*peak((x+270.)/16.61)*gate(z,856.,870.)
    else:
        # Narrow the spread at the distal joints, while keeping depth between fingers.
        y+=.297*reach*gate(z,866.,878.)
        z-=2.417*peak((x+418.)/17.8)*peak((y+609.)/17.)*gate(z,869.,840.)
    # Settle into the paper together. Preserve the small rounded gaps at the
    # pads instead of clipping all the distal phalanges to one plane.
    sag=gate(x,-463.,-417.)*gate(x,-262.,-327.)
    height=z-829.54
    z+=np.maximum(-height*.46,-sag*(4.713+1.72*gate(z,849.,874.)))
    fade=gate(y,-585.,-621.)*gate(x,-410.,-373.)
    z+=1.68*fade*gate(z,831.,839.)*gate(z,866.,850.)
    return v
def fit(s,tilt,drop,rise,curve):
    # Use one basis at the desk for every keyframe. The wrist's world
    # rotation continues to lift the fitted hand away from the desktop.
    for ix,m in enumerate(['Glove and fingertip • R','Glove and fingertip • L']):
        o=s.objects[m]
        T=np.array(o.matrix_world);R=T[:3,:3].T
        t=T[:3,3]*1000.
        keys=o.data.shape_keys.key_blocks
        V=np.stack([pts(block.data) for block in keys])
        posed=(V.reshape(-1,3)*1000.)@R+t
        q=adjust_hand(posed,ix,tilt,drop,rise,curve)
        coords=np.float32(((q-t)@np.linalg.inv(R)).reshape(len(keys),-1)*.001)
        for f,block in enumerate(keys):block.data.foreach_set('co',coords[f])
        o.data.vertices.foreach_set('co',coords[0])
        o.data.update()
    for name,g in [('Edge of the nail',(.694,.521,.481)),('Nail • pearl',(1.016,.826,.761))]:
        b=tone(bpy.data.materials[name])
        regrade(b.id_data,b.inputs['Base Color'],g,(67,-811))
        socket(b,'Specular IOR Level',.131)
def run(tag,*p):
    src=BUILD/'radio4'/'19.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene;Set.N=120;Set.shot=19;Set.group=s.collection
    s.frame_set(1)
    fit(s,*p)
    s['version']=tag
    s['Hand basis']=sha(src)
    configure(s,1080,46,'cpu')
    save(s,BUILD/tag/'19.blend')
if __name__=='__main__':
    tag,*arg=sys.argv[sys.argv.index('--')+1:]
    run(tag,*map(float,arg))
