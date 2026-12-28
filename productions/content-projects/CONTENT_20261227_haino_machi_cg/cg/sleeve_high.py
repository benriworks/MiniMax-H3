"""Cold reflection over the formed metal and across the individual wet fringes."""
from cvplayer import *
from hall_wash import adjust,bounce,regrade,channel,dim,set_value
from atmos import variation,ramp,blend,vectorop

def line_light(m):
    # The gauze and the nickel clip catch a separate, narrow strip of light.
    bs=channel(m);t=bs.id_data
    uv=newnode(t,'ShaderNodeTexCoord',(-2437,5641)).outputs['Generated']
    col=vectorop(t,'DOT_PRODUCT',uv,(1.,.134,0.),(-2238,5644))
    shade=ramp(t,col,[(.01,'3c4d55'),(.111,'567582'),(.244,'84989d'),(.324,'60808b'),
         (.487,'8aa9b6'),(.511,'d9dcd3'),(.533,'aabaaf'),(.594,'75939a'),
         (.764,'91a4a6'),(.926,'93a1a3'),(.983,'babfb9')],(-1931,5527))
    dull=blend(t,shade,(.68,.681,.669),1.,(-1467,5626),'MULTIPLY')
    t.links.new(dull,bs.inputs['Base Color'])
    t.links.new(shade,bs.inputs['Emission Color'])
    set_value(bs,'Emission Strength',.387)
    set_value(bs,'Roughness',.412);set_value(bs,'Specular IOR Level',.218)

def cheeks(s,n):
    ob=s.objects['Performance • skin']
    p=np.empty((len(ob.data.vertices),3),'f')
    ob.data.vertices.foreach_get('co',p.ravel())
    x,y,z=p.T
    # Reduce the projected shadow behind the new fringe. The stain over
    # her left cheek and the vertical cut along the brow remain in the atlas.
    wet=cyc(-y,.021,.064)
    upper=cyc(z,.056,.085)*wet
    q=cyc(abs(x),.037,.059)*cyc(z,.052,.028)*cyc(z,-.062,-.024)*wet
    lower=cyc(z,.013,-.016)*cyc(z,-.051,-.027)*cyc(x,.025,.05)*wet
    vals=np.stack([upper,q,lower],1)
    att=ob.data.attributes.new('Dried ash on skin','FLOAT_VECTOR','POINT')
    att.data.foreach_set('vector',np.float32(vals).ravel())
    bs=channel('Dermis • nagi');t=bs.id_data
    m=newnode(t,'ShaderNodeAttribute',(-2391,-4915));m.attribute_name='Dried ash on skin'
    color0=newnode(t,'ShaderNodeSeparateXYZ',(-2146,-4834))
    t.links.new(m.outputs['Vector'],color0.inputs[0])
    top,edge,mark=color0.outputs
    v=newnode(t,'ShaderNodeTexCoord',(-2373,-5476)).outputs['Generated']
    patch=variation(t,v,42.23,3.77,.571,(-2171,-5626),.784)
    flecks=ramp(t,patch,[(.213,'160c07'),(.299,'352012'),(.397,'63492d'),(.444,'c69e71'),(.518,'fff7e5'),(.73,'ffffff')],(-1863,-5482))
    w=blend(t,(1.,1.,1.),flecks,mark,(-1432,-5191))
    for i,name in enumerate(['Base Color','Emission Color']):
        src=bs.inputs[name].links[0].from_socket
        neutral='865e4a' if i==0 else '996f58'
        tint=blend(t,src,neutral,.674,(-1638,-4556-366*i))
        target=blend(t,src,tint,top,(-1227,-4467-317*i))
        target=blend(t,target,(1.107,.884,.694),edge,(-927,-4483-i*317),'MULTIPLY')
        t.links.new(blend(t,target,w,.817,(-641,-4536-i*392),'MULTIPLY'),bs.inputs[name])
    for b in t.nodes:
        if b.type=='MIX_RGB' and abs(b.location.y+2912)<1.:b.inputs[0].default_value=.263

def relief(s,n,level):
    root=s.objects['Close-fitting shell']
    line_light('Clip • satiny edge')
    # Restrict broad silicone highlights to the nasal ridge and central vent.
    b=adjust('The worn seal • nitrile',(1.116,1.016,.929),.687,.086,.147,.003,.0)
    b=adjust('Cartridge • graphite',(1.53,1.487,1.513),.457,.263,.533)
    adjust('Cartridge • bevel',(1.316,1.291,1.262),.439,.276,.187)
    adjust('Cartridge • blue steel',(1.239,1.186,1.132),.446,.286,.176)
    adjust('Running through the clasp',(.778,.853,.872),.727,.114,.117)
    adjust('Latch • graphite edge',(1.364,1.388,1.361),.57,.191,.507)
    adjust('Latch • dark nickel',(1.693,1.58,1.633),.493,.214,.311)
    adjust('Latch • shaved edge',(1.167,1.172,1.136),.547,.276,.219)
    # The clasp sits flush with the front face of the retaining band.
    for ob in root.children:
        if not ob.name.startswith(('Slotted clasp','Latch •','High edge','Behind the slot','Buckle socket')):continue
        if ob.type=='MESH':xs=[v.co.x for v in ob.data.vertices]
        else:
            xs=[q.co.x for c in ob.data.splines for q in [*c.bezier_points,*c.points]]
        if not xs or np.mean(xs)<0.:continue
        ob.location+=V((.00264,-.00483,.00018))
    marks=np.array(root['Mould landmarks']).reshape(-1,3)
    marks[4]+=[.00264,-.00483,.00018]
    root['Mould landmarks']=marks.ravel().tolist()
    cheeks(s,n)
    for i,o in enumerate(s.objects['Swept crown • damp hairs'].data.materials):
        b=channel(o.name)
        set_value(b,'Specular IOR Level',.073+.012*i)
        set_value(b,'Roughness',.361+.041*cos(i*1.341))
        set_value(b,'Anisotropic',.19)
    for j,o in enumerate(s.objects['Fringe • 27'].data.materials):
        b=channel(o.name)
        set_value(b,'Anisotropic',.312)
        set_value(b,'Emission Color',(.0061,.0198,.0244,1.))
    if n==31:
        dim(s,[('Broken reflection • crown',1.162)])
    else:
        dim(s,[('Window on the service panel',.664),('Ventilation',.869)])
        # Move the axial light upwards to hit cheek and brow on the flash frame.
        L=s.objects['A pulse on the cheek']
        L.location=(-.312,-1.036,1.379)
        aim(L,(-.06,-.27,1.021))
        L.data.size=.371;L.data.size_y=.621
        for f,e in [(1,176.4),(2,0.),(120,0.)]:
            L.data.energy=e;key(L.data,f,'energy')
    s.frame_set(1)
