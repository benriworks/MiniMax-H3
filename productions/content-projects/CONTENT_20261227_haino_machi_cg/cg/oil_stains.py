"""Cloth and light pass for the scientist, preserving the animated body and jaw."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cotton_light import *

def move(o,op):
    if o.type=='MESH':return shape(o,op)
    assert o.type=='CURVE' and not o.data.shape_keys
    for spline in o.data.splines:
        if spline.bezier_points:
            points=spline.bezier_points
            v=op(np.array([p.co[:] for p in points]))
            for p,q in zip(points,v):p.co=q
        else:
            points=spline.points
            v=op(np.array([p.co[:3] for p in points]))
            for p,q in zip(points,v):p.co=(*q,p.co[3])
def collar(s,n,phase):
    body=s.objects['Chest • pitch, roll, twist']
    for o in body.children:
        if o.hide_render:continue
        folded=o.name.startswith(('Notched cotton','Lapel','Collar fold'))
        stand=o.name.startswith(('Weathered collar','Stitch • back','Collar •'))
        neck=o.name.startswith('Wool • fitted rib')
        if not (folded or stand or neck):continue
        assert max(abs(q) for q in o.location)<1.e-5
        def roll(p):
            x,y,z=p.T
            right=cyc(-x,.023,.089);left=cyc(x,.028,.108)
            front=cyc(-y,.036,.113);top=cyc(z,.273,.479)
            if folded:
                # Pull the near fold into the garment. Ease the far side
                # toward the loose wool seam. Both edges share this mapping.
                y+=.018*top-.0082*left*cyc(z,.428,.244)
                y+=.0042*np.cos(38.*z+21.*x)*top
                x-=.021*right*top+.012*left*top
                z-=.014*left*top+.006*top
                x+=.0124*left*cyc(z,.413,.254)
                y-=.00468*np.cos(59.*x+11.*z)*top
            if stand:
                z-=.006*top+.0089*left*top
                y+=.0066*front*top
            if neck:
                z-=.0101*front*left+.0038*front
                y+=.0058*front
            return p
        move(o,roll)

def panels(s,n,phase):
    rest=n!=30
    # Let the translucent rim retain a narrow burnt-out core, but remove
    # a competing line that points into the sleeve.
    for m,gain in [('Phosphor',.71),('Reservoir map',.816),('Minor streets',.842),('Street map',.783),
                   ('Water supply map',.858),('Light box rim',1.492)]:
        if m not in bpy.data.materials:continue
        b=channel(m)
        v=b.inputs['Emission Strength']
        if not v.is_linked:v.default_value*=gain if rest else (.745 if m!='Light box rim' else 1.057)
        if m in ('Reservoir map','Phosphor','Street map','Water supply map','Minor streets'):
            regrade(b.id_data,b.inputs['Emission Color'],(.763,1.172,.869) if rest else (.91,1.09,.975),(-235,1241))

def soft(s,n,obs,phase):
    def get(*ids):return [o for o in obs if section(o) in ids]
    gloves=get(7)
    cloth=get(5,6,9,10,11,13,14)
    panels(s,n,phase)
    if n in (33,34):
        collar(s,n,phase)
        dim(s,[('Map fill',.834),('Cool side',.933),('Edge',.786),('Ceiling tube',.89),
               ('Narrow glints',.861),('Catchlight',.914)])
        bounce(s,'Distant light on the boots',(-.36,.018,1.172),(-1.47,-.136,.139),'d9dacb',16.43,.68,
               get(8)+[o for o in obs if o.name.startswith('Rolled rubber')],.849,.57)
        bounce(s,'Desk reflected on the gloves',(-1.489,-.502,.937),(-1.832,-.193,.171),'d5e7ed',7.72,.331,gloves,.736,.986)
        bounce(s,'Warm return on the far arm',(-1.143,.282,.917),(-1.993,.149,.431),'ffe7cb',6.029,.714,
            get(6,10)+[o for o in obs if o.name.startswith(('Notched cotton lapel.001','Coat • forepart.001'))],.804)
        if phase>=2:
            floor=s.objects['Polished concrete']
            adjust('Oily floor',(1.34,1.43,1.76),.569,.247,coat=.153)
            bounce(s,'Floor return',(-.804,-.762,1.134),(-1.545,-.36,.0),'c4d9e3',
                28.886 if n==34 else 13.86,1.14,[floor],.767,.729)
            dim(s,[('Warm return on the far arm',.361)])
            bounce(s,'Raking light on cotton',(-1.984,-.419,1.219),(-2.166,-.233,.352),'b9d8ae',3.812,.541,
                 get(5,9,13),.286,.319)
            bounce(s,'Grazing reflection on gloves',(-2.181,.171,.609),(-1.846,-.166,.029),'a2d0d8',6.32,.166,gloves,.391,1.)
            if n==34:
                board=s.objects['Switchboard']
                board.scale.x*=.722 if phase==2 else .656
                board.location.y-=.12
                board.scale.y*=.869
                board.scale.z*=.904 if phase==2 else .949
                m=s.objects['District map • plant']
                m.location.z+=.128
                if phase>=4:
                    rail=s.objects['Across the switchboard']
                    for v in rail.data.vertices:
                        x,y,z=v.co
                        if -2.175<x<-1.918 and .503<y<1.49 and .66<z<.791:
                            v.co.y=.790+(y-.910)*.656
                            v.co.x=-2.427+(x+2.427)*.869
                            v.co.z=.949*z-.0093
                    rail.data.update()
                    m.location.z-=.041
                    m.location.y+=.016
        if phase>=3:
            adjust('Pilot light',(.838,.789,.743),.469,.254,glow=.174)
            adjust('Painted cabinets',(.822,.83,.936),.69,.227)
            adjust('Age • neck',(1.284,.912,.861),spec=.194)
            bounce(s,'Soft return from the far side',(-1.218,.271,1.071),(-2.109,-.017,.647),
                   'f7d8ae',4.828,.512,get(2,13),.834)
            bounce(s,'White fold at the throat',(-1.538,-.46,.94),(-2.111,-.108,.557),
                   'ecebd9',2.391,.712,get(13),.441)
            adjust('Protective latex',(.747,.785,.691),coat=.231)
            dim(s,[('Desk reflected on the gloves',.82),('Distant light on the boots',.674)])
        if n==34:
            s.camera.data.dof.aperture_fstop=1.865 if phase==1 else 2.658
    else:
        dim(s,[('Back light',.793),('Panel wash',.715),('Cool strip',.913)])
        bounce(s,'Window reflected on the gloves',(-1.187,-3.412,1.647),(-.867,-3.17,.691),'cedbe0',9.263,.347,gloves,.662,.939)
        bounce(s,'Controls reflected on the left',(.124,-3.387,.792),(-.318,-2.901,.731),'d2e3df',4.63,.367,gloves,.558,.839)
        bounce(s,'Wool and cotton under the light',(-.829,-3.761,1.182),(-.69,-2.69,.741),'d5e1ee',6.241,.844,cloth,.841)
        s.camera.data.dof.aperture_fstop=4.172

def make(n,tag,phase,label='linen1',grip='pad3'):
    base='chemE' if n==30 else 'carve5'
    path=BUILD/base/f'{n}.blend'
    which=34 if n==33 else n
    p=CACHE/'cast'/f'cloth_{which}_{label}.npz'
    data=np.load(p)
    assert str(data['scene'])==sha(BUILD/base/f'{which}.blend')
    assert n in (30,33,34) and tag.isalnum()
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    Set.N=s.frame_end;Set.shot=n;Set.group=s.collection
    s.frame_set(1)
    with group('The workroom in the afternoon'):
        obs=fit_coat(s,n,data,phase)
        soft(s,n,obs,phase)
        if phase>=4:
            from clear_shield import comb
            comb(s,n,phase)
        if n in (33,34) and phase>=5:
            from fading_light import coda
            coda(s,n,obs,phase)
            if phase>=6:
                from seated_posture import raised_knee
                raised_knee(s,n,phase)
                if phase>=7:
                    from seated_posture import weight
                    weight(s,n,phase)
        if n==30 and phase>=4:
            from polished_handle import apply
            apply(s,"lift2",grip,phase)
            if phase>=5:
                from surgeon_coat import adjust_workroom
                adjust_workroom(s,obs,phase)
    s['version']=tag
    s['Before the wash']=sha(path)
    s['Woven cloth measurements']=sha(p)
    s['Wash pass']=phase
    configure(s,1080,54,'cpu')
    save(s,BUILD/tag/f'{n}.blend')

if __name__=='__main__':
    for entry in sys.argv[sys.argv.index('--')+1:]:
        n,t,v,*r=entry.split(':')
        make(int(n),t,int(v),*r)
