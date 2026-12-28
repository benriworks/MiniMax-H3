"""Editable directional sky colours in the opening and the sprint along the roof edge."""
from cvplayer import *
from rooftop_view import DIR
from atmos import mathop,blend,ramp,vectorop,variation

def twilight(s,n,label='glow1'):
    from reel import SOURCE_SHA
    file=DIR/f'{label}-world-{2 if n==3 else n}.npz'
    data=np.load(file)
    assert data['source']==SOURCE_SHA
    rgb=data['rgb']
    axis=tuple(data['axis'])
    spread=float(data['spread'])
    bands,z=data['bands'],data['heights']
    t=s.world.node_tree
    b=next(q for q in t.nodes if q.type=='BACKGROUND')
    q=b.inputs[0].links[0].from_node
    assert q.type=='MIX_RGB' and q.inputs[0].links[0].from_socket.name=='Is Camera Ray'
    assert not q.inputs[1].is_linked and abs(b.inputs[1].default_value-(.938 if n==10 else 1.))<1e-6
    tc=next(p for p in t.nodes if p.type=='TEX_COORD')
    ray=next(p for p in t.nodes if p.type=='VECT_MATH' and p.operation=='MULTIPLY' and p.inputs[0].links[0].from_node==tc)
    dr=ray.outputs['Vector']
    # A single field of directions as the lens tips towards the hands.
    rot=vectorop(t,'DOT_PRODUCT',dr,axis,(-971,1676))
    elev=vectorop(t,'DOT_PRODUCT',dr,(0.,0.,1.),(-972,2120))
    def mapping(pin,start,end,xy,title):
        node=newnode(t,'ShaderNodeMapRange',xy)
        node.clamp=True;node.label=title
        node.inputs[1].default_value=start;node.inputs[2].default_value=end
        node.inputs[3].default_value=0.;node.inputs[4].default_value=1.
        t.links.new(pin,node.inputs[0])
        return node.outputs[0]
    # The upper cloud layer is attached to the sky. Weak turbulence breaks
    # up the bright strip without changing the direction of the main light.
    wide=vectorop(t,'MULTIPLY',dr,(3.13,3.46,54.),(-960,1288))
    noise=variation(t,wide,1.94,5.,.613,(-737,1269),.264)
    noise2=mathop(t,'SUBTRACT',noise,.5,(-503,1271))
    wave=mathop(t,'MULTIPLY',noise2,.0336 if n==10 else .0186,(-260,1284))
    height=mathop(t,'ADD',elev,wave,(-32,1686))
    column=mapping(rot,-spread,spread,(-735,1717),'Bearing')
    prev=None
    for j,x in enumerate(bands):
        r=1480+335*j
        rows=[(float(h),tuple(map(float,color_at/6.))) for h,color_at in zip(z,rgb[j])]
        north=ramp(t,height,rows,(247,r))
        north.node.label='Sky • %d / %d'%(j+1,len(bands))
        if prev is not None:
            fac=mapping(column,float(bands[j-1]),float(x),(-282,r),'Transition %d'%j)
            north=blend(t,prev,north,fac,(633+236*(j-1),r-34))
        prev=north
    streak=mathop(t,'MULTIPLY',noise2,2.778 if n==10 else .82,(1056,1483))
    level=mathop(t,'ADD',streak,5.954,(1634,1633))
    power=newnode(t,'ShaderNodeVectorMath',(1925,1702))
    power.operation='SCALE';power.label='Twilight'
    t.links.new(prev,power.inputs[0]);t.links.new(level,power.inputs['Scale'])
    t.links.new(power.outputs['Vector'],q.inputs[2])
    q.location=(2215,463);b.location=(2510,447)
    next(a for a in t.nodes if a.type=='OUTPUT_WORLD').location=(2788,426)
    s['evening']='World-space azimuth and elevation stops. Camera only.'
    s['sky_input']=sha(file)


def afterglow(s,n):
    """Rebalance the blue light on the roofs and dress the landing area."""
    from counterlight import principal
    def paint(name,rgb,strength,mode='MIX'):
        m=bpy.data.materials[name]
        t=m.node_tree
        bs=principal(m)
        base=bs.inputs['Base Color']
        before=base.links[0].from_socket
        out=blend(t,before,rgb,strength,(54,917),mode)
        out.node.label='Dusk reflection'
        t.links.new(out,base)
        return bs

    # Bring back the relief of the far side, especially in contrast to the
    # near roofs. The original atmospheric curve still separates the planes.
    for m in bpy.data.materials:
        if not m.get('haze') or m.node_tree is None:continue
        for p in m.node_tree.nodes:
            if p.type=='MAP_RANGE' and abs(p.inputs[1].default_value-27.464)<.01:
                p.inputs[1].default_value=31.
                p.inputs[4].default_value=.328
        if m.name.startswith('Tile '):
            bs=principal(m)
            socket(bs,'Roughness',.634)
            socket(bs,'Specular IOR Level',.378)
    m=paint('Baked white enamel','9dacbf',.196)
    socket(m,'Roughness',.57)
    m=paint('Vermilion tank','693b3d',.419)
    socket(m,'Roughness',.695)
    socket(m,'Specular IOR Level',.157)
    # Dim the specular peaks of the small reflectors while keeping their
    # edge light and contact shadows. Match the complement of the sunset.
    paint('Cold membrane • sealed','3a506a',.347)
    if n==1:
        for name in ['Panel • pale','Panel • concrete']:
            paint(name,'c1babc',.21)
        # Sky through the alley catches the two vertical walls.
        sky=area('Alley • open sky',(5.55,-1.875,.765),(5.55,-1.875,-3.923),'ebeefe',85.,1.07)
        sky.data.shape='RECTANGLE'
        sky.data.size_y=4.716
        sky.visible_glossy=False
        # A row of small scuppers catches thin crescent highlights under the lip.
        iron=mat('Rainheads • stainless','919395',.371,.526,grain=.372,scale=33,bump=.00081)
        pan=mat('Rainheads • reveal','313436',.589,.121)
        for y in (-3.834,-2.442,-1.064,.319,1.721,3.103):
            cyl('Scupper • recess',(4.619,y,-.451),.108,.041,pan,None,32,(0,90,0),bev=.005)
            cyl('Scupper • flange',(4.644,y,-.451),.094,.044,iron,None,32,(0,90,0),bev=.008)
            cyl('Scupper • hole',(4.672,y,-.451),.062,.021,pan,None,24,(0,90,0))
            hoop('Scupper • rolled edge',(4.686,y,-.451),.064,.008,iron,None,(0,90,0),24)
        for y in np.linspace(-4.12,4.12,10):
            box('Panel joint',(4.608,y,-.392),(.016,.014,.757),pan,bev=.003)
        box('Flashing',(4.623,0.,-.069),(.056,8.419,.132),iron,bev=.014)
        # Broad low-angle light skims the creases on the back of the hood.
        area('Raking sunset',(10.514,.451,2.812),(7.456,-1.827,2.18),'ffe3c4',42.,2.439)
        paint('Heather • graphite','67605a',.217)
        s.objects['Sun'].data.angle=R(7.68)
        return
    hide(s.objects['Patch repairs • asphalt'])
    # Seam rows and stains follow the roof, never the viewer. Use long
    # weathering marks to distinguish rolled bitumen from loose gravel.
    m=bpy.data.materials['Black EPDM • landing']
    bs=principal(m);t=m.node_tree
    old=bs.inputs['Base Color'].links[0].from_node
    assert old.type=='MIX_RGB' and old.blend_type=='ADD'
    old.inputs[0].default_value=.061
    tc=next(a for a in t.nodes if a.type=='TEX_COORD').outputs['Object']
    streak=vectorop(t,'MULTIPLY',tc,(.316,2.28,1.),(-1216,1560))
    rain=variation(t,streak,3.62,6.1,.628,(-950,1513),.181)
    stain=ramp(t,rain,[(.237,'201f23'),(.393,'2a2c31'),(.532,'38383a'),(.693,'4b443f'),(.842,'282735')],(-609,1421))
    body=blend(t,old.outputs[0],stain,.423,(-112,1414))
    t.links.new(body,bs.inputs['Base Color'])
    bump=bs.inputs['Normal'].links[0].from_node
    socket(bump,'Strength',.273)
    socket(bs,'Specular IOR Level',.135)
    # A little warm reflected light in the foreground. Keep the palms and
    # the two different foot trajectories intact in the flying shot.
    s.objects['Far brickwork'].data.energy*=1.133
    s.objects['Condensers • reflected sky'].data.energy*=.569
    s.objects['Sun'].data.angle=R(10.08)
    paint('Joint creases','c78e79',.668)
    s['roof finish']='Rolled roofing. Oriented procedural grain with reduced specular flecks.'
