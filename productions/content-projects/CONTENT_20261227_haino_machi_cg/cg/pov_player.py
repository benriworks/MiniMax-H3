"""C02/03. The landing seen through Nagi's eyes, with a common support solve."""
import sys
from types import SimpleNamespace
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from pullback import arm_rig
from sleeve_drape import overarm
from windcoat import marl
from road import trainers
from dexterity import tailor

def move(a,root,fit):
    rig=arm_rig(root)
    inverse=np.linalg.inv(fit['root'])
    for j,side in enumerate('RL'):
        sign=2*j-1
        w=a.s.objects[side+' • wrist']
        foot=a.s.objects[side+' • instep']
        hand=inverse@fit['hand'+side]
        boots=inverse@fit['boots'][:,j]
        keypose(w,hand)
        keypose(foot,boots)
        upper=fit['arms'][:,j]
        leg=fit['legs'][:,j]
        prior=fit['oldHands'][:,j]
        base=fit['oldFeet'][:,j]
        for i in range(120):
            g=hand[i,:3,3]
            pin=upper[i,1]+.516*(g-prior[i,:3,3])
            if a.n==2:pin[0]+=sign*.027*ease(i,40,47)*ease(i,56,51)
            pin[2]+=.0114*ease(i+120*(a.n-2),44,51)
            rig.pose(i+1,'arm',sign,upper[i,0],g,(sign,1,-1),pin)
            b=boots[i,:3,3]
            knee=leg[i,1]+.407*(b-base[i,:3,3])
            rig.pose(i+1,'leg',sign,leg[i,0],b,(0,-1,0),knee)
    a.s.frame_set(1)
    return rig

def wardrobe(a,body,rig):
    root=body.parent
    knit,rib,seam,lining=marl(a)
    jerseys=mat('At the ledge • ribbing','444852',.884,.014,grain=.581,scale=614,bump=.000441,luster=.033)
    pants=mat('Tapered cotton • weight on the knee','0e1015',.941,.022,grain=.632,scale=364,bump=.00061,luster=.053)
    for o in list(root.children):
        if o.name.startswith(('Elastic • sleeve','Stitch • leg')):hide(o)
        if o.name.startswith(('Cargo trousers','Seam • gaiter')):
            o.data.materials[0]=pants
            for v in o.data.vertices:
                x,y,z=v.co
                phi=atan2(y,x)
                b=ease(z,.532,.683)
                wrinkle=.062*cos(4*phi+84*z)+.047*sin(3*phi-67*z+.64*cos(4*phi))
                factor=(.891+.112*ease(z,.215,.386)-.093*b)*(1.+wrinkle*ease(z,.28,.413))
                v.co.x*=factor;v.co.y*=factor
                v.co.z+=.0073*b
        if o.name.startswith('Ankle'):
            for v in o.data.vertices:
                v.co.z-=.022*ease(v.co.z,.816,.718)
                v.co.x*=.974;v.co.y*=.975
    overarm(a,body,knit)
    for sign in [-1,1]:
        def bundle(i,t,p):
            grain=.000287*cos(t*67+3.17*p.z)+.000214*cos(37*t+2.41*p.z)
            gather=.00049*cos(5*t+p.z*39.03)+.000628*sin(3*t+p.z*63.)
            p.x+=(grain+gather)*cos(t)
            p.y+=(grain+gather)*sin(t)
            p.z=.479+(.535-.479)*(p.z-.441)/(.535-.441)
            p.x*=.954;p.y*=.954
            p.z+=.00085*cos(t*2+sign)+.00181*sin(3*t+1.07*sign)
            return p
        rings=[(.441,.031),(.448,.037),(.450,.0397),(.451,.0409),(.453,.041),(.456,.0406),(.458,.0392),
               (.464,.0384),(.477,.0373),(.502,.0349),(.518,.0327),(.528,.0316),(.532,.0317),(.534,.031),
               (.535,.0301),(.5355,.0289),(.533,.0269),(.526,.0261)]
        cuff=lathe('Stretched rib • '+str(sign),rings,jerseys,root,n=191,fn=bundle,caps=False)
        cuff.data.materials.append(seam)
        for p in cuff.data.polygons:
            if p.index//217 in (4,12,14):p.material_index=1
        rig.bind(cuff,'arm',sign);subdiv(cuff,1)
    trainers(a,body)
    sole=mat('Rubber • bone white','d7dadf',.648,grain=.684,scale=526,bump=.00041)
    seam=mat('Foxing • grey','aba8a3',.648,grain=.45,scale=411,bump=.000345)
    for side in 'RL':
        foot=a.s.objects[side+' • instep']
        rubber=next(o for o in foot.children if o.name.startswith('White midsole'))
        rubber.data.materials[0]=sole;rubber.data.materials[1]=seam

def build(n,tag,record,spp):
    old='r46e'
    p=BUILD/old/f'{n:02d}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    Set.N=s.frame_end;Set.group=s.collection;Set.shot=n;s.frame_set(1)
    root=s.objects['POV rig']
    h=SimpleNamespace(parent=SimpleNamespace(parent=root))
    a=SimpleNamespace(s=s,n=n,head=h,N=120,uid=sha(p),gain=1.064)
    sub=np.load(DATA/f'impact_{record}.npz')
    assert sub['uids'][n-2]==a.uid
    window=slice((n-2)*120,(n-1)*120)
    fit={k:(sub[k] if k.startswith('label') else sub[k][window]) for k in sub.files if k not in ('toes','uids')}
    d=dict(np.load(DATA/f'cloth_{n:02d}_{old}.npz'))
    assert d['sha']==a.uid
    fit['oldHands']=np.linalg.inv(d['root'])[:,None]@d['hands']
    feet=np.load(DATA/f'landingV2_{n:02d}_{old}.npz')['feet']
    fit['oldFeet']=np.linalg.inv(d['root'])[:,None]@feet
    with group('Jump • fabric under strain'):
        rig=move(a,root,fit)
        wardrobe(a,h.parent,rig)
        tailor(a,{**d,**fit})
    s.frame_set(1)
    s['underlying_scene']=old
    s['version']=tag
    s['actor_fit']='OpenCV contours, planted gloves and flight'
    s['impact']=record
    configure(s,1080,spp,'cpu')
    save(s,BUILD/tag/f'{n:02d}.blend')

if __name__=='__main__':
    tag,record=sys.argv[-2:]
    for n in (2,3):build(n,tag,record,39 if n==2 else 36)
