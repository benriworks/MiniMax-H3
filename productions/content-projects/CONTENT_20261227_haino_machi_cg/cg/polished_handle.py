"""Carry the fitted lift on the hand, sleeve, cuff and controller together."""
from cotton_light import *
from neckline import readco,writeco

def apply(s,pose,fit,phase=4):
    source=CACHE/'cast'/'controller_chemE.npz'
    take=CACHE/'cast'/f'controller_pose_{pose}.npz'
    hand=CACHE/'cast'/f'glove_{fit}.npz'
    prev=np.load(source);new=np.load(take);p=np.load(hand)
    assert sha(BUILD/'chemE'/'30.blend')==str(prev['scene'])
    assert sha(source)==str(new['source'])==str(p['base']) and str(p['pose'])==sha(take)
    assert not bool(p['test']) and np.array_equal(p['solved'],np.arange(120))
    wrist=s.objects['R • wrist'];case=s.objects['Control pendant']
    gauntlet=s.objects['Rubber gauntlet'];sleeve=s.objects['Cotton • bent sleeve R']
    glove=s.objects['Hand • black latex R']
    s['Fastener measurements']=str(new['observations'])
    s['Hand model']=sha(hand);s['Case trajectory']=sha(take)
    keys=glove.data.shape_keys.key_blocks
    grip=p['hand']
    assert len(grip)==len(keys)
    writeco(glove.data.vertices,grip[0])
    for k,x in zip(keys,grip):writeco(k.data,x)
    glove.data.update()
    # Bring the wide cuff back to the original elbow from its new wrist.
    old=prev['frames'][:,2]
    arm=old.copy()
    actor=new['grip']
    if 'wrist_change' in p:
        actor[:,:3,3]+=np.einsum('fij,fj->fi',new['matrix'][:,:3,:3],p['wrist_change'])
    change=actor[:,:3,3]-prev['frames'][:,1,:3,3]
    for f,v in enumerate(old):
        z=V(v[:3,2]);tip=z*.243
        new_axis=tip-V(change[f])
        turn=z.rotation_difference(new_axis)
        arm[f,:3,:3]=np.asarray(turn.to_matrix())@v[:3,:3]
        arm[f,:3,2]*=np.clip(new_axis.length/tip.length,.853,1.169)
        arm[f,:3,3]+=change[f]
    # The fabric only follows the rubber close to the elbow, leaving the
    # tension at the shoulder and the raised collar intact.
    delta=arm@np.linalg.inv(old)
    for t,key0 in enumerate(sleeve.data.shape_keys.key_blocks):
        f=0 if t==0 else int(key0.name[-3:])-1
        p0=readco(key0.data)
        m=delta[f]
        d=p0@m[:3,:3].T+m[:3,3]-p0
        w=cyc(np.arange(len(p0))//48,42.,101.)
        co=p0+w[:,None]*d
        writeco(key0.data,co)
        if t==0:writeco(sleeve.data.vertices,co)
    sleeve.data.update()
    if phase>=8:
        from coat_contact import roll_cuff
        roll_cuff(s,sleeve,arm)
    keypose(gauntlet,arm)
    keypose(wrist,actor)
    keypose(case,new['matrix'])
    s.frame_set(1)
    # Turned, black edge and brushed aluminium with one reflected screw.
    edge=s.objects['Metal end plate']
    metal=mat('Switch • anodised end','59626b',.419,.401,grain=.133,scale=131.,bump=.000038)
    edge.data.materials[0]=metal
    edge.scale.x*=1.036;edge.scale.z*=1.063
    line('Switch • split along case',[(-.0345,-.06831,.00196),(.0345,-.06831,.00196)],
         .00092,'101316',case,bz=False)
    thread=mat('Reflector • switch','d4dfdd',.304,.623,glow=.15)
    s.objects['Fitting'].data.materials[0]=thread
    adjust('Black Bakelite',(1.081,1.201,1.262),.461,.184)
    adjust('Red button',(.798,.789,.821),.358,.236,glow=.171)
    bounce(s,'Reflection on raised fastener',(-1.143,-3.853,1.693),(-.712,-3.143,.962),
           'd6e9fa',6.346,.583,[edge,s.objects['Fitting']],.432,.924)
    # The brushed end only catches the lamp as the box leaves the desk.
    dim(s,[('Reflection on raised fastener',.192)])
    adjust('Switch • anodised end',(.568,.592,.618),.535,.187)
    # Original gloves have a soft uninterrupted highlight up the forearm.
    def ease(p):
        x,y,z=p.T
        v=cyc(z,.006,.056)*cyc(z,.169,.113)
        size=np.hypot(x,y)
        target=np.interp(z,[0,.026,.063,.116,.19],[.032,.041,.049,.055,.062])
        f=1.+(.54*(target/np.maximum(.003,size)-1.)-.057)*v
        x*=f;y*=f
        return p
    for g in [gauntlet,s.objects['Rubber gauntlet.001']]:shape(g,ease)
    b=adjust('Protective latex',(1.23,1.145,1.137),spec=.174,coat=.129,sheen=.025)
    set_value(b,'Coat Roughness',.291)
    bounce(s,'Window falling across the fingertips',(-.98,-3.977,.89),(-.771,-3.124,.853),'bfdbe5',4.201,.214,[glove],.693,.917)
    dim(s,[('Window reflected on the gloves',.573),('Controls reflected on the left',.713)])
