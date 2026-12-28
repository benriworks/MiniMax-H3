"""Finish the near glove and fill dark folds. The thumb keeps its nail on the dorsal surface."""
from cvplayer import *
from hall_wash import adjust,channel,regrade,dim,bounce,set_value
from hand_probe import region
import bmesh

def pad(s,tag):
    from reel import QC
    data=np.load(CACHE/f'cast/pad_32_{tag}.npz')
    source=BUILD/'stand24'/'32.blend'
    assert s['version']=='stand24' and str(data['base'])==sha(source)
    assert str(data['observed'])==sha(QC/'palm/source.csv') and str(data['initial'])==sha(QC/'palm/stand24.csv')
    hand=s.objects['Glove and fingertip • L']
    tags=region(hand);idx=data['index']
    assert np.array_equal(idx.ravel(),np.flatnonzero(tags==4))
    blocks=hand.data.shape_keys.key_blocks
    t=data['matrix'];h=data['thumb'].copy()
    assert np.max(np.abs(data['length']-82.4))<1.25
    ring=np.arange(h.shape[1])[None,:,None]
    x=h[:,:,:,0]
    x-=.506*cyc(ring,18,29)*cyc(44.-x,0.,8.)
    x[:]=np.maximum(x,32.928*cyc(ring,1.,5.))
    # Slight rise at the nail bed. Taper the sides at the cuticle.
    lip=cyc(ring,22.,25.)*cyc(ring,31.,29.)
    x[:,:,[10,11,0,1]]+=lip*np.array([.014,.159,.175,.087])
    # Round the base without moving the join to the glove.
    Y=np.zeros(len(tags),int)-1;Y[idx]=np.arange(idx.shape[0])[:,None]
    stop=int(data['stop'])
    for p in hand.data.polygons:
        a=np.array(p.vertices)
        j=min(Y[a])
        if j<7:continue
        k=(p.vertices[0]-idx[0,0])%12
        if j<stop-1:p.material_index=1
        elif j==stop-1:p.material_index=2
        else:
            p.material_index=0
            if j in (19,21) and 4<=k<=7:p.material_index=5
            if (24<=j<=30 and k in (11,0)) or (25<=j<=29 and k==10):
                p.material_index=4 if j==30 else 3
    out=transform(np.linalg.inv(t),h.reshape(120,-1,3)*.001)
    co=np.empty((len(tags),3),'f')
    for key0,v in zip(blocks,out,strict=True):
        key0.data.foreach_get('co',co.ravel())
        co[idx.ravel()]=v
        key0.data.foreach_set('co',co.ravel())
    hand.data.update()
    # Both light and nail colour are low in saturation in the reference.
    adjust('Temperature • fingertips',(.737,.899,.955),.618,.126,.105)
    n=adjust('Nail • pearl',(.666,.795,.853),.644,.197,.088)
    set_value(n,'Emission Color',color('846e62'))
    adjust('Edge of the nail',(.386,.439,.516),.678,.133,.064)
    adjust('Palm • cotton twill',(1.134,1.283,1.267),.766,.123,.027,.039)
    dim(s,[('Window on the thumb',.84)])
    bounce(s,'Glove over the knuckles',(.223,-.973,.856),(-.04,-.603,.738),
           'b6e2f2',3.56,.327,[hand],.248,.647)
    s['Thumb contour baseline']=str(data['observed'])

def closeup(s):
    # A gentler silhouette in the near field prevents a flat, black rectangle
    # from cutting across the glove. Only round off the outside corners.
    pr=s.objects['Prop • rifle']
    for ob in pr.children:
        if not ob.name.startswith('Rib'):continue
        assert len(ob.data.vertices)==8
        if ob.data.users>1:ob.data=ob.data.copy()
        b=bmesh.new();b.from_mesh(ob.data)
        sides=[ed for ed in b.edges if abs(ed.verts[1].co.y-ed.verts[0].co.y)>.005]
        assert len(sides)==4
        bmesh.ops.bevel(b,geom=sides,offset=.024,segments=7,profile=.542,affect='EDGES',clamp_overlap=True)
        b.to_mesh(ob.data);b.free()
        for mod in ob.modifiers:
            if mod.type=='BEVEL':
                mod.width=.00123;mod.limit_method='ANGLE';mod.angle_limit=.446;mod.segments=3
        ob.data.update()
    def shade(o,gain,rough,spec,emit):
        m=o.data.materials[0].copy();m.name='Reflected water • '+o.name;o.data.materials[0]=m
        adjust(m.name,gain,rough,spec,emit)
    shade(s.objects['Barrel band'],(4.43,4.21,4.16),.476,.344,.005)
    shade(s.objects['Opening'],(.17,.28,.31),.862,.026,.0)
    adjust('Composite',(1.22,1.356,1.414),.574,.298,.004)
    adjust('Blued steel',(1.114,1.191,1.317),.486,.276,.006)
    ob=[o for o in pr.children if o.name.startswith(('Rib','Handguard','Top plane','Barrel','Handle','Receiver'))]
    bounce(s,'Glimmer across the hand',(.347,-1.431,1.207),(.0,-.847,.828),
           'b3e1f5',6.364,.346,ob,.439,.767)
    # Secondary splash of cool light on the torso below the elbow.
    bounce(s,'Backwash on the cotton',(-.421,-.923,.371),(.0,-.341,.572),
           '97d3e6',5.587,.42,(3,4,5),.618,.184)
    s.frame_set(1)

def cupped(s,weight):
    # Restore the ulnar side of the gloved palm where the camera looks up
    # into the turn. Follow the pad through the web to keep one closed skin.
    obj0=s.objects['Glove and fingertip • L']
    grip=s.objects['Prop • rifle']
    labels=region(obj0)
    assert len(labels)==2748
    frames=obj0.data.shape_keys.key_blocks
    matrix=[];points=np.zeros((120,len(labels),3),'f')
    for i,p in enumerate(frames):
        s.frame_set(i+1)
        matrix.append(np.array(grip.matrix_world.inverted()@obj0.matrix_world))
        p.data.foreach_get('co',points[i].ravel())
    t=np.asarray(matrix)
    v=transform(t,points)*1000.
    x,y,z=v.transpose(2,0,1)
    # Compress the upper surface, reshape the rounded pad under the folds,
    # and taper towards the end of the thumb and towards the wrist.
    a=cyc(x,-48.,-11.)*cyc(x,70.,42.)*weight
    lo=cyc(z,-4.,-23.)*a
    hi=cyc(z,-8.,15.)*cyc(z,39.,19.)*a*cyc(x,32.,44.)
    root=a*cyc(y,-213.,-265.)*cyc(z,29.,3.)
    d=y+227.-.179*x
    wrinkle=np.cos((d+3.*np.sin(.118*x))*.331)
    z-=lo*(9.65+1.97*wrinkle)
    z+=hi*(7.1-.746*wrinkle)
    y-=root*5.72
    x+=hi*2.42
    out=transform(np.linalg.inv(t),v*.001)
    for k,p in zip(frames,out,strict=True):
        k.data.foreach_set('co',np.float32(p.ravel()))
    obj0.data.update()
    s.frame_set(1)
    adjust('Grey piping • sleeve head',(.416,.438,.488),.831,.073,.0)
    adjust('Twin needle • faded cotton',(.339,.371,.43),.86,.081,.001)
    adjust('Cuff • catching the light',(.764,.821,.854),.827,.096,.002)
    adjust('Reflected water • Barrel band',(.486,.57,.599),.525,.256,.001)
    dim(s,[('Window on the thumb',.83),('Glove over the knuckles',.811),('Glimmer across the hand',.92)])
    adjust('Temperature • fingertips',(.952,.817,.779),.587,.156,.067)
    adjust('Nail • pearl',(.988,.793,.739),.579,.174,.049)
    # Lift just the dark space under the thumb and catch a warmer edge off
    # camera-right. The palm stays charcoal, even in the reflected light.
    bounce(s,'Skim across the palm',(-.17,-1.05,.64),(-.01,-.642,.748),
                 'b3d9fc',1.983,.285,[obj0],.176,.593)
    s.frame_set(1)
