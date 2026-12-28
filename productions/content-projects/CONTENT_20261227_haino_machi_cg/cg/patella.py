"""Refine the airborne knee arc and taper the soles. Preserve planted palms."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from pullback import arm_rig
from anatomy import ax
from jacket_peak import placket,edge_light
from math import degrees

def pantleg(s):
    # The woven outer layer bunches up around the flexed part of the thigh.
    from neckline import readco,writeco
    from counterlight import principal
    for name,j in [('R',-1.),('L',1.)]:
        leg=s.objects['Cargo trousers • '+name]
        v=readco(leg.data.vertices)
        x,y,z=v.T
        a=np.arctan2(y,x)
        knee=cyc(z,.158,.321)*cyc(z,.669,.473)
        shin=cyc(z,.316,.507)*cyc(z,.721,.634)
        t=z+.00758*np.sin(a*2.+j)+.0191*np.sin(a*1.-14.*z)
        ridge=.048*np.cos(111.*t+2.321*np.sin(2.*a+21.*t))-.0291*np.sin(155.*t-3.384*np.cos(2.*a+.326))
        ridge-=.0791*np.exp(-((t-.327)/.0162)**2)+.0643*np.exp(-((t-.464)/.01729)**2)
        ridge+=.0267*np.cos(a*6.+z*16.)
        support=cyc(z,-.018,.128)
        w=1.-.211*knee-.0361*shin-.043*support+.838*ridge*cyc(z,.114,.263)*cyc(z,.758,.619)
        w+=.16*cyc(z,.316,.159)
        w-=.106*cyc(z,.473,.687)
        x*=w
        y*=w+.0172*knee
        z-=.0249*cyc(z,.567,.731)
        writeco(leg.data.vertices,v)
        leg.data.update()
    bs=principal(bpy.data.materials['Tapered cotton • weight on the knee'])
    for leg in s.objects['POV rig'].children:
        if leg.name.startswith(('Seam • gaiter','Ankle')):
            v=readco(leg.data.vertices)
            if leg.name.startswith('Ankle'):
                v[:,:2]*=1.027
                v[:,2]-=.0249*cyc(v[:,2],.783,.709)
            else:
                v[:,:2]*=1.027
                v[:,2]-=.0249
            writeco(leg.data.vertices,v)
            leg.data.update()
    socket(bs,'Sheen Weight',.037)
    edge=principal(bpy.data.materials['Rubber • bone white'])
    socket(edge,'Emission Strength',.421)
    sub=principal(bpy.data.materials['Foxing • grey'])
    socket(sub,'Emission Strength',.33)
    # Wet edges catch the cold light at the toe and heel, leaving the
    # unlit side of each upper dark.
    for side in 'RL':
        for ob in s.objects[side+' • instep'].children:
            if ob.name.startswith('White midsole'):
                v=readco(ob.data.vertices)
                x,y,z=v.T
                ext=cyc(y,-.086,-.143)+cyc(y,-.037,.021)
                x*=1.+(.137*ext-.0719)*cyc(z,-.079,-.061)
                y+=.0093*cyc(y,.009,.051)
                # Round the heel and pull in the edge under the arch.
                arch=np.exp(-((y+.042)/.037)**2)
                x*=1.-.134*arch-.071*cyc(y,.029,.071)
                y-=.014*(np.abs(x)/.056)**2*cyc(y,.007,.053)
                z+=.0048*arch*cyc(z,-.082,-.065)
                z+=.0127*cyc(z,-.078,-.058)*ext
                writeco(ob.data.vertices,v)
                ob.data.update()
    socket(bs,'Specular IOR Level',.078)

def stretch(s,root):
    # The hem rides up with the knee. Keep the old relaxed outline at
    # launch and immediately after the landing.
    from neckline import readco,writeco
    for ob in root.children:
        if not ob.name.startswith(('Cargo trousers','Seam • gaiter','Ankle')):continue
        assert not ob.data.shape_keys
        ob.shape_key_add(name='Neutral',from_mix=False)
        key=ob.shape_key_add(name='Knee raised',from_mix=False)
        v=readco(key.data)
        x,y,z=v.T
        if ob.name.startswith('Ankle'):
            z-=.0549*cyc(z,.777,.693)
            x*=1.+.079*cyc(z,.794,.703)
            y*=1.+.137*cyc(z,.794,.701)
        else:
            rise=cyc(z,.529,.673)
            z-=.0541*rise
            drape=.077*cyc(z,.616,.671)-.075*cyc(z,.531,.6)*cyc(z,.659,.621)
            x*=1.+drape
            y*=1.+drape
        writeco(key.data,v)
        for f,k in [(1,0.),(11,0.),(19,.173),(26,.689),(35,1.),(42,.982),(48,.728),(54,.336),(63,.0),(120,.0)]:
            key.value=k
            key.keyframe_insert(data_path='value',frame=f)
        ob.data.update()

def boot(s,f,sign,src):
    edge=s.objects[('L' if sign>0 else 'R')+' • instep']
    old=edge.matrix_basis.copy()
    t=ease(f,17.,34.)*ease(f,53.,48.)
    now=old.to_quaternion()
    # Roll toward the medial seam as she draws her legs up. Retain the
    # footprint and sole height at the first contact with the roof.
    a=-sign*(.026+.414*t)*ease(f,53.,48.)
    out=ease(f,38.,46.)*ease(f,50.,46.)
    rot=now@ax(1,degrees(-a))@ax(2,sign*(-2.58*t+4.74*out))
    span=(.0133-.019*ease(f,19.,35.))*ease(f,46.,43.)+.0181*out
    change=V((sign*span+.0099*ease(f,22.,34.)*ease(f,49.,44.),-.0187*t+.0152*ease(f,46.,49.)*ease(f,52.,49.),.00197*t))
    clear=(.0092 if sign>0 else .0029)*ease(f,45.,48.5)*ease(f,53.,51.)
    change.x-=sign*clear
    p=src+change
    if f<=52:
        edge.location=p
        edge.rotation_quaternion=rot
        edge.scale=old.to_scale()*(1.-.143*t)
        edge.scale.x*=1.-.221*ease(f,53.,47.)
        for h in ('location','rotation_quaternion','scale'):
            edge.keyframe_insert(data_path=h,frame=f)
    return p

def apply(tag,label):
    p=BUILD/'brick1'/'02.blend'
    capture=DATA/f'patella_{label}.npz'
    d=np.load(capture)
    assert d['source']==sha(p)
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    s.frame_set(1);Set.N=120;Set.shot=2;Set.group=s.collection
    root=s.objects['POV rig']
    rig=arm_rig(root)
    pantleg(s)
    stretch(s,root)
    with group('Jacket in flight'):
        placket(s,root)
        edge_light(s,root,2)
    # Carry the original roll about the thigh forward. Outside the arc the
    # original matrices are left intact, particularly at the cut to C03.
    for i in range(52):
        f=i+1
        s.frame_set(f)
        for j,side in enumerate('RL'):
            sign=j*2-1
            thigh=rig.rig.pose.bones['Thigh.'+side]
            src=V(d['hip'][i,j])
            dst=boot(s,f,sign,V(d['ankle'][i,j]))
            pos=V(d['knee'][i,j])
            old=V(d['base'][i,j])
            if (pos-old).length<1.e-7 and (dst-V(d['ankle'][i,j])).length<1.e-7:continue
            assert (thigh.tail-old).length<.0003
            assert (thigh.head-src).length<.0003
            rest=rig.q[thigh.name]
            rot=rest@thigh.rotation_quaternion@rest.inverted()
            rig.prev['leg',sign]=rot
            rig.pose(f,'leg',sign,src,dst,(0.,-1.,0.),pin=pos)
    for f in [1,22,37,41,49,52]:
        s.frame_set(f)
        for j,side in enumerate('RL'):
            thigh=rig.rig.pose.bones['Thigh.'+side]
            assert (thigh.tail-V(d['knee'][f-1,j])).length<.00039
    s['version']=tag
    s['patella']=label
    s['patella_input']=sha(capture)
    configure(s,1080,39,'cpu')
    save(s,BUILD/tag/'02.blend')
def rise(tag):
    path=BUILD/'brick1'/'03.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    s.frame_set(1);Set.N=120;Set.shot=3;Set.group=s.collection
    pantleg(s)
    root=s.objects['POV rig']
    rig=arm_rig(root)
    with group('Dawn on the sleeves'):
        edge_light(s,root,3)
    for f in range(52,97):
        weight=ease(f,52.,64.)*ease(f,97.,84.)
        s.frame_set(f)
        for j,side in enumerate('RL'):
            sign=j*2-1
            thigh=rig.rig.pose.bones['Thigh.'+side]
            src=thigh.head.copy()
            dst=s.objects[side+' • instep'].location.copy()
            pin=thigh.tail.copy()
            rest=rig.q[thigh.name]
            rig.prev['leg',sign]=rest@thigh.rotation_quaternion@rest.inverted()
            pin.x+=sign*.0533*weight
            rig.pose(f,'leg',sign,src,dst,(0,-1,0),pin=pin)
    s['version']=tag
    s['patella_input']=sha(path)
    configure(s,1080,36,'cpu')
    save(s,BUILD/tag/'03.blend')

if __name__=='__main__':
    if sys.argv[-1]=='rise':rise(sys.argv[-2])
    else:apply(*sys.argv[-2:])
