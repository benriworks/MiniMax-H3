"""Carry the lamp along the jaw, glove creases and the floor of the last room."""
from cotton_light import *

def coda(s,n,obs,phase):
    rib=s.objects['Wool • fitted rib opening']
    def collar(p):
        x,y,z=p.T
        front=cyc(-y,.03,.132)
        lift=cyc(z,.391,.453)
        z+=lift*(.0093+.0083*front-.00471*cyc(x,.011,.054))
        y-=.00452*front*lift
        return p
    shape(rib,collar)
    # Warm, shaded skin, with the tendons disappearing under the chin.
    neck=s.objects['Neck • sternomastoid']
    t=np.arange(47)[:,None]
    v=np.empty((47,115),'f')
    a=neck.data.attributes['Submental shadow']
    a.data.foreach_get('value',v.ravel())
    m=np.array([q.co[:] for q in neck.data.vertices]).reshape(47,115,3)
    m-=m.mean(1,keepdims=True)
    u=np.arctan2(m[:,:,0],-m[:,:,1])
    strip=np.abs(u-.07)-(.371+.0128*t)
    q=t-.78*np.cos(3.04*u+1.)+.251*np.sin(4.1*u)
    bands=1.+.26*np.exp(-(strip/.089)**2)-.295*np.exp(-((strip-.123)/.118)**2)
    bands+=.137*np.cos(1.41*q)*cyc(t,27.,20.)
    value=v*(.91+.341*cyc(t,29.,20.))*bands
    value*=1.-.482*cyc(t,24.,32.)-.416*cyc(t,18.,11.)
    a.data.foreach_set('value',np.float32(value).ravel())
    adjust('Age • neck',(.968,1.15,1.55),.644,.213,glow=.043*(2.**-s.view_settings.exposure))
    adjust('Rolled wool • green grey',(.796,.851,.747),.873,.179)
    adjust('Vertical rib • yarn',(.807,.856,.842),.884,.193)
    # Only the edges of the folds catch the luminous green map. The rest
    # of the front face of the coat is shaded by the bent arm.
    for name in ('Weave • Coat • resting front','Weave • Cotton • bent sleeve R'):
        adjust(name,(.931,.873,.899),.85,.179,sheen=.019)
    adjust('Protective latex',(.734,.746,.752),spec=.177,coat=.197)
    adjust('Age • neck',(1.13,1.046,.979))
    s.objects['Narrow glints'].data.energy*=.731
    # Fingers, heel and angle of the wrist are unchanged.
    bounce(s,'Skim on fingertips',(-1.774,-.736,.289),(-2.211,-.217,.038),
           'b3dcf6',.811,.216,[s.objects['Hand • black latex R']],.471,.926)
    if n==34:
        dim(s,[('Catchlight',.907),('Cool side',.834),('Edge',.763),
               ('Warm return on the far arm',.733),('Soft return from the far side',.813)])
        s.camera.data.dof.aperture_fstop=2.243
        bounce(s,'Last reflection on his cheek',(-1.418,-.755,1.164),(-2.013,-.12,.724),
           'ffe6d3',3.671,.836,[o for o in obs if section(o) in (1,2,3,16)],.487,.561)
        bounce(s,'Fading band on sleeve',(-2.273,-.707,.436),(-2.219,-.155,.338),'b7eee0',
               3.063,.227,[s.objects['Cotton • bent sleeve R']],.681,.382)
        adjust('Painted cabinets',(.768,.746,.834),.749,.206)
        dim(s,[('Map fill',.922),('From above the panel',.842)])
    if n==33:
        # One warm reflection from the hatch and a cool side-light to
        # separate the listening figure from the painted metal in shadow.
        actor=s.objects['Motion • nagi']
        group0=list(actor.children_recursive)
        dim(s,[('Nagi shoulder',1.33),('Near shoulder',.795),('Pale reflection',.416),
               ('Cold light • falls on floor',.494),('Between canisters',1.34)])
        bounce(s,'Stray light across the back',(-1.552,-3.086,1.207),(-1.891,-1.911,.722),
            'c1ddde',15.141,.918,(3,4,5,6,7,8,10),1.32,.623)
        bounce(s,'Pale hatch on gloves',(-1.047,-2.414,.721),(-1.812,-1.716,.337),
            'cbdded',7.82,.488,[o for o in group0 if classify(o) in (5,7,8,11)],.926,.563)
        bounce(s,'Hair at the lower edge',(-2.164,-2.731,1.419),(-1.961,-1.867,.836),
            '91c4d4',2.196,.314,(9,10),.569,.387)
        bounce(s,'Shadows on the concrete',(-1.815,.128,.982),(-1.67,-1.617,.0),
               'bdd7df',29.23,.252,[s.objects['Polished concrete']],.413,.467)
        adjust('Oily floor',(.947,1.007,.884),rough=.623,coat=.094)
        s.camera.data.dof.aperture_fstop=1.932
