"""Detailed rim, nose vent, straps, condensation and grazing light in shot 35."""
from cvplayer import *
from atmos import variation,ramp,blend
from mathutils.bvhtree import BVHTree

def adjust(a,m):
    shell=next(o for o in m.children if o.name=='Silicone nose')
    for p in shell.data.vertices:
        x,y,z=p.co
        low=ease(z,.015,-.059)
        g=ease(-y,.012,.045)
        p.co.z-=.00517*low+.00123*exp(-((z+.028)/.017)**2)
        p.co.y+=.00242*g*low-.00268*g*exp(-(x/.00873)**2)*ease(z,.022,.009)
        p.co.y+=.00289*g*exp(-((z+.031)/.0061)**2-(x/.0089)**2)
        p.co.x*=1.-.082*low+.032*ease(z,.019,.033)
    shell.data.update()
    soft=shell.data.materials[0];t=soft.node_tree
    bs=next(p for p in t.nodes if p.type=='BSDF_PRINCIPLED')
    socket(bs,'Specular IOR Level',.432)
    socket(bs,'Metallic',.173)
    socket(bs,'Coat Weight',.29)
    socket(bs,'Coat Roughness',.291)
    old=bs.inputs['Base Color'].links[0].from_socket
    uv=newnode(t,'ShaderNodeTexCoord',(-1419,1138)).outputs['Object']
    p=variation(t,uv,83.671,4.137,.632,(-1143,1472),.276)
    patina=ramp(t,p,[(.298,'353739'),(.399,'777777'),(.46,'aebcbe'),(.623,'e4e8e6')],(-842,1183))
    light=blend(t,old,patina,.281,(-568,1211),'MULTIPLY')
    t.links.new(light,bs.inputs['Base Color'])
    damp=ramp(t,p,[(.339,(.461,)*3),(.41,(.218,)*3),(.47,(.287,)*3),(.65,(.343,)*3)],(-871,1689))
    t.links.new(damp,bs.inputs['Roughness'])
    steel=mat('Tarnished steel • valve','78908e',.243,.62,.071*a.gain,grain=.281,scale=435,bump=.0000528)
    black=mat('Inset • airflow','0b1214',.501,.15)
    dim=mat('Rubber • edge of vent','3e4b50',.327,.093,grain=.143,scale=791,bump=.000104)
    for o in list(m.children):
        if o.name.startswith('Filter assembly'):
            o.location.z-=.00183
            o.location.y-=.00122
            o.scale.x*=1.072;o.scale.z*=1.026
            hoop('Steel bezel around mesh',(0,-.018522,0),.0146,.000624,steel,o,(90,0,0),n=96)
        if o.name.startswith('Embossed breathing slots'):hide(o)
        if o.name.startswith('Tempered nose clip'):
            for v in o.data.vertices:
                v.co.y-=.00035+.00071*ease(abs(v.co.x),.008,.0216)
        if o.name.startswith(('Bright rivet','Dimple','Rivet shadow')):
            o.location.y-=.00091
        if o.name.startswith('Slotted plate'):
            o.data.materials[0]=bpy.data.materials['Phosphated buckle']
    shell.modifiers[0].levels=2
    bpy.context.view_layer.update()
    geo=shell.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    tree=BVHTree.FromPolygons([p.co for p in geo.vertices],[p.vertices[:] for p in geo.polygons])
    def front(x,z,depth=0.):
        p=tree.ray_cast((x,-.127,z),(0.,1.,0.),.227)[0]
        if p is None:return None
        return p+V((0.,-depth,0.))
    def contour(label,arc,r,thick,material):
        ok=[p for x,z in arc if (p:=front(x,z,r)) is not None]
        if len(ok)>=2:line(label,ok,thick,material,m,2,bz=False)
    for side in [-1,1]:
        contour('Mould parting line',[(side*(.00462+.00034*cos(z*107.)),z) for z in np.linspace(-.0541,.00945,55)],.000088,.000161,dim)
        contour('Mould • turned edge',[(side*x,.0479-.0553*(x/.05)**1.397) for x in np.linspace(.001,.049,73)],.000137,.000257,dim)
    for k in range(6):
        z=-.0128-.00193*k
        contour('Embossed airflow • cut',[(x,z-.000173*cos(414*x)) for x in np.linspace(-.00264,.00264,16)],.00019,.000415,black)
        contour('Embossed airflow • lip',[(x,z+.000588-.000173*cos(414*x)) for x in np.linspace(-.00272,.00272,16)],.00029,.000318,dim)
    # Small patches of condensed moisture along the low seam.
    gloss=mat('Condensation • specks','405861',.097,.128)
    bs=next(o for o in gloss.node_tree.nodes if o.type=='BSDF_PRINCIPLED')
    socket(bs,'Coat Weight',.81);socket(bs,'Coat Roughness',.093)
    rng=np.random.default_rng(913604)
    for i in range(77):
        x=rng.uniform(-.037,.019)
        z=rng.uniform(-.0581,.0124)
        if z>-.034 and abs(x)>.009:continue
        p=front(x,z)
        if p is None:continue
        r=rng.uniform(.000101,.000508)
        ball('Beaded moisture',p,(r,.618*r,r*rng.uniform(1.,1.62)),gloss,m,n=8,k=6)
    # Rake the ends of the hair and ear with cool light from over the shoulder.
    pose=a.head.parent.matrix_world
    lamp=area('Gallery • hair light',pose@V((-.214,.171,.831)),pose@V((-.069,-.085,.594)),'91d6dc',1.123*a.gain,.159)
    lamp.data.shape='RECTANGLE';lamp.data.size_y=.26
    a.s.objects['Above'].data.energy*=1.341
    a.s.objects['Cloudy window'].data.energy*=1.134
    a.s.objects['Green bounce'].data.energy*=1.177
    lamp0=bpy.data.materials.get('Chemical glimmer')
    if lamp0:
        t0=lamp0.node_tree;bs0=next(p for p in t0.nodes if p.type=='BSDF_PRINCIPLED')
        uv0=newnode(t0,'ShaderNodeTexCoord',(-1741,1181)).outputs['Object']
        stain=variation(t0,uv0,12.71,4.118,.736,(-1323,971),.531)
        haze=ramp(t0,stain,[(.241,'314637'),(.382,'565326'),(.484,'b7c35d'),(.548,'d8e59c'),(.651,'a8b858')],(-984,1013))
        t0.links.new(haze,bs0.inputs['Emission Color'])
        socket(bs0,'Emission Strength',1.691)
    a.s.camera.data.dof.aperture_fstop=12.6
    lamp=area('Gallery • nose reflection',pose@V((-.222,-.371,.634)),pose@V((-.011,-.201,.614)),'b3dce4',.312*a.gain,.106)
    lamp.data.shape='RECTANGLE';lamp.data.size_y=.268
