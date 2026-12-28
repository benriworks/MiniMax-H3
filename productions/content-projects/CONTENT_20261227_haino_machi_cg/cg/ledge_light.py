"""C02 + C03. Make the ribbed wrists compress together in the landing pose.
Work on the same spring4 supports and camera. The warmer return is limited to
the sunlit side of each sleeve and shoe, leaving the dark rooftop intact.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from counterlight import principal
from neckline import readco,writeco

def visible(s,n,tag):
    root=s.objects['POV rig']
    receiver=bpy.data.collections.new('Bounce light on the ledge')
    for ob in root.children_recursive:
        if ob.type not in ('CURVE','MESH') or ob.hide_render:continue
        if ob.name.startswith(('Glove and fingertip','Fleece • folds','Stretched rib',
                               'White midsole','Binding on the last','Toe box','Bow','Knot • woven','Foxing')):
            receiver.objects.link(ob)
        if ob.name.startswith('Stretched rib'):
            v=readco(ob.data.vertices)
            x,y,z=v.T
            ap=np.arctan2(y,x)
            d=z-.481-.0027*np.sin(ap*3.+.84)
            r=.0026*np.exp(-((d-.00532)/.005)**2)
            r-=.0016*np.exp(-((d-.0173)/.0073)**2)
            r+=.00184*np.cos(7*ap+.861*np.sin(67*z))+.000418*np.cos(41*ap+.32)
            dist=np.maximum(.008,np.hypot(x,y))
            w=(1.+r*cyc(z,.535,.508)/dist)
            x*=w;y*=w
            z+=.00279*np.sin(ap*2.+.532)*cyc(z,.534,.519)
            writeco(ob.data.vertices,v)
            ob.data.update()
        if ob.name.startswith('Fleece • folds'):
            sgn=-1 if '-1' in ob.name else 1
            v=readco(ob.data.vertices)
            x,y,z=v.T
            ap=np.arctan2(y,x)
            offset=z+.00932*np.cos(.533+ap*2.)+.0051*np.sin(ap*3.+sgn*.68)
            # Compressive drape. Two high folds in front of a small ridge
            # climb the twisting sleeve and close under the stretched rib.
            bump=.0056*np.exp(-np.square((offset-.424)/.013))
            bump-=.00481*np.exp(-np.square((offset-.443)/.0076))
            bump+=.00433*np.exp(-np.square((offset-.466)/.0097))
            bump+=.00315*np.sin(81.11*z+ap*2.+.681*np.cos(ap*3.021+z*37.))
            bump-=.00314*np.cos(4.*ap-33.19*z+.444)
            bump+=.00237*np.cos(7.*ap+14.493*z+sgn*1.017)
            r=cyc(z,.282,.37)*cyc(z,.482,.463)
            d=np.maximum(.009,np.hypot(x,y))
            gain=1.+(bump+.00203)*r/d
            x*=gain;y*=gain
            z+=.0031*r*np.sin(2.*ap+6.54*z+sgn*.451)
            writeco(ob.data.vertices,v)
            ob.data.update()
        if ob.name.startswith('White midsole'):
            v=readco(ob.data.vertices).reshape(9,20,3)
            xyz=v.mean(axis=1,keepdims=True)
            # The low extension has the same tread height. Extend under
            # the heel and lace panel, keeping the medial inside edge clear.
            width=1.+.173*cyc(v[:,:,2],-.079,-.066)
            v[:,:,0]=xyz[:,:,0]+width*(v[:,:,0]-xyz[:,:,0])
            v[:,:,1]-=.0057*cyc(v[:,:,1],-.14,-.19)*cyc(v[:,:,2],-.092,-.071)
            writeco(ob.data.vertices,v.reshape(-1,3))
            ob.data.update()
    for name,base in [('Rubber • bone white','dfe4ee'),('Foxing • grey','bababe')]:
        m=bpy.data.materials[name]
        bs=principal(m)
        socket(bs,'Emission Color',color(base));socket(bs,'Emission Strength',.187)
        socket(bs,'Roughness',.697)
    # Herringbone is rougher on the inside of the cuff. A low frequency
    # mottled yarn keeps the rib from reading as hard grey armour.
    m=bpy.data.materials['At the ledge • ribbing']
    bs=principal(m)
    t=m.node_tree
    uv=newnode(t,'ShaderNodeTexCoord',(-1551,-1129))
    fleck=newnode(t,'ShaderNodeTexNoise',(-1263,-1129))
    socket(fleck,'Scale',102.)
    socket(fleck,'Detail',5.11)
    socket(fleck,'Roughness',.793)
    t.links.new(uv.outputs['Object'],fleck.inputs[0])
    ramp=newnode(t,'ShaderNodeValToRGB',(-976,-1129))
    t.links.new(fleck.outputs[0],ramp.inputs[0])
    a,b=ramp.color_ramp.elements
    a.color=color('393347');a.position=.287
    b.color=color('fff1e9');b.position=.674
    mixed=newnode(t,'ShaderNodeMixRGB',(-611,-983))
    mixed.blend_type='MULTIPLY';mixed.inputs[0].default_value=.647
    before=bs.inputs['Base Color']
    if before.links:t.links.new(before.links[0].from_socket,mixed.inputs[1])
    else:mixed.inputs[1].default_value=before.default_value[:]
    t.links.new(ramp.outputs[0],mixed.inputs[2])
    t.links.new(mixed.outputs[0],before)
    lamp=area('Far brickwork',(.407,-.987,.223),(.068,-.594,-.368),'ffccaa',4.831,.654,parent=root)
    lamp.light_linking.receiver_collection=receiver
    for f,ratio in [(1,.873),(29,.927),(46,1.931),(54,4.039),(120,4.039)] if n==2 else [(1,4.039),(80,4.039),(120,2.872)]:
        lamp.data.energy=4.831*ratio
        lamp.data.keyframe_insert(data_path='energy',frame=f)
    lamp.visible_glossy=False
    s['version']=tag

def build(n,tag):
    src=BUILD/'spring4'/f'{n:02d}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    s.frame_set(1)
    Set.shot=n;Set.N=120;Set.group=s.collection
    with group('Return from the far wall'):
        visible(s,n,tag)
    s['ledge_source']=sha(src)
    configure(s,1080,39 if n==2 else 36,'cpu')
    save(s,BUILD/tag/f'{n:02d}.blend')

if __name__=='__main__':
    for n in (2,3):build(n,sys.argv[-1])
