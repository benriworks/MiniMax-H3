"""Loose wet hairs, a moving hairline and a reflection in the discarded lens."""
from cvplayer import *
from weight_of_news import channel,regrade
from atmos import variation,ramp,blend

def comb(s,n):
    ob=s.objects['Swept crown • damp hairs']
    assert not ob.data.shape_keys
    count=156
    v=np.empty((count,39,22,2,3),'f')
    ob.data.vertices.foreach_get('co',v.ravel())
    # Keep each attachment in the existing groom. Split the broad highlights
    # into narrow clumps, with the damp ends breaking the old round contour.
    rng=np.random.default_rng(4757)
    t=np.linspace(0.,1.,22)[None,None,:,None]
    vec=unitv(v.mean(3)-np.array([0.,.0087,.036]))
    across=unitv(np.cross(vec,np.array([0.,0.,1.])))
    def rand(m,k=1):return rng.normal(0.,m,(count,k,1,1))
    phase=rand(1.11)+rand(.326,39)
    r=rand(.00287)+rand(.00086,39)
    loose=(rng.random((count,39,1,1))<.082).astype(float)
    cover=cyc(vec[:,:,:,2:3],-.032,.589)
    front=cyc(-vec[:,:,:,1:2],.276,.773)
    cheek=cyc(np.abs(vec[:,:,:,0:1]),.531,.713)*cyc(vec[:,:,:,2:3],.419,.011)
    rel=cyc(t,.0,.153)*(1.-cheek*.86)
    h=r+.00183*np.sin(t*16.237+phase)+.00129*np.sin(t*25.37-phase)
    h+=loose*(.00347+.0079*t**2)*(.534+.466*front)
    h+=.00087*np.sin(t*34.26+phase*2.)+.00234*np.sin(t*8.16-phase)
    h+=.0027*cover
    tilt=.00177*np.sin(13.263*t-phase)+.00139*np.cos(23.71*t+phase)
    tilt+=t*t*(rand(.0047)+.00341*np.sin(1.865*phase))
    pos=vec*h+across*tilt
    pos[:,:,:,2:3]+=(rand(.0027)+.00387)*t**3*front
    v+=((pos*rel)[:,:,:,None,:]).astype('f')
    center=v.mean(3,keepdims=True)
    v[:,:3]=center[:,:3]+(v[:,:3]-center[:,:3])*.831
    ob.data.vertices.foreach_set('co',v.ravel());ob.data.update()
    ob.shape_key_add(name='Break up the crown • rest')
    poses={26:[(1,.07),(25,-.62),(51,.47),(76,-.481),(92,.073),(109,-.587),(120,.09)],
           31:[(1,-.52),(17,.343),(39,-.281),(56,.881),(67,-.472),(79,.734),(85,-.556),(103,.026),(120,.031)],
           32:[(1,.031),(4,-.869),(9,.828),(18,-.354),(26,.187),(43,.04),(83,-.162),(120,.081)]}
    for j,name in enumerate(['Air moving through the doorway','Damp fringe • lag']):
        shape=ob.shape_key_add(name=name,from_mix=False)
        shape.slider_min=-1.
        a=(.52+.414*np.sin(phase))*(.531+.469*loose)
        wind=(np.array([.0063,.0021,.0009]) if j==0 else np.array([-.00146,.00368,-.00413]))
        dx=((t**2)*a*wind*(1.-cheek*.46)+across*(t**1.51)*np.sin(t*4.83+phase)*.00141)*rel
        shape.data.foreach_set('co',np.float32(v+dx[:,:,:,None,:]).ravel())
        for f,w in poses[n]:
            shape.value=w;key(shape,min(120,f+j*(2 if 1<f<120 else 0)),'value')
    for i,m in enumerate(ob.data.materials):
        bs=channel(m.name)
        power=(.084 if n==26 else .092)+.0183*i
        socket(bs,'Roughness',.316+.035*np.sin(i+1.3))
        socket(bs,'Specular IOR Level',power)
        socket(bs,'Coat Weight',.017)
        socket(bs,'Coat Roughness',.134)
        socket(bs,'Sheen Weight',.0083)
        socket(bs,'Anisotropic IOR Level',.454)
    from hall_wash import bounce
    light=bounce(s,'Cold slit across wet hair',(-.403,-.106,1.58),(.01,-.085,1.03),'8bc4df',
                 2.783 if n==26 else 2.619,.038,[ob],.529,.94)
    for f in [1,18,31,46,57,68,81,93,106,120]:
        s.frame_set(f)
        co=ob.matrix_world.translation.copy()
        light.location=co+V((-.334,-.144,.493))
        aim(light,co);key(light,f,'location','rotation_quaternion')
    s.frame_set(1)

def glass(s):
    from hall_wash import adjust,bounce
    adjust('Dark visor',(1.221,1.334,1.516),.178,.416,.062,.0,.227)
    adjust('Tube under the lamp',(1.14,1.342,1.368),glow=.479)
    adjust('Eyepiece rim',(.694,.729,.693),.338,.482,.191)
    adjust('Sentry • filter',(.747,.864,.881),.536,.402)
    adjust('Sentry • rubber',(.914,1.133,1.166),.473,.396)
    adjust('Army enamel',(.839,.884,.876),.514,.291)
    L=s.objects['Lens glint'];L.data.bevel_depth=.00174
    g=s.objects['Lower lens']
    # Soft irregular glint in the convex lens, parallel to the ceiling fixtures.
    haze=mat('Soft reflection on safety glass','497381',.326,.491,glow=.289,alpha=.693)
    line('Twin fluorescent reflection',[(.007,-.0136,-.009),(-.002,-.0136,.004),(-.025,-.0091,.029)],
        .00186,haze,g,2,radii=[.16,1.13,.38])
    lens=s.objects['Dislodged respirator']
    bounce(s,'Light from the nearest tube',(-.373,-1.814,.542),(.127,-1.216,.089),'c4eaf1',3.216,.124,
       list(lens.children_recursive),.456,.893)
    b=channel('Field cloth')
    t=b.id_data
    orig=b.inputs['Base Color'].links[0].from_socket
    co=newnode(t,'ShaderNodeTexCoord',(-2132,-1878)).outputs['Generated']
    dust=variation(t,co,36.54,5.712,.619,(-1854,-1716),.823)
    grit=variation(t,co,168.316,4.134,.644,(-1849,-2114),.623)
    shade=ramp(t,dust,[(.286,(.366,.419,.365)),(.417,(.77,.769,.746)),(.522,(1.018,1.029,.986)),(.783,(1.546,1.621,1.54))],(-1486,-1712))
    flecks=ramp(t,grit,[(.277,(.384,.448,.413)),(.453,(.796,.881,.834)),(.491,(.893,.921,1.031)),(.686,(1.647,1.774,1.883))],(-1457,-2179))
    z=blend(t,orig,shade,.754,(-881,-1697),'MULTIPLY')
    t.links.new(blend(t,z,flecks,.815,(-547,-1691),'MULTIPLY'),b.inputs['Base Color'])
    normal=b.inputs['Normal']
    prev=normal.links[0].from_socket if normal.is_linked else None
    for i,(q,d) in enumerate([(dust,.0063),(grit,.00121)]):
        box=newnode(t,'ShaderNodeBump',(-517+i*283,-2266-i*194))
        t.links.new(q,box.inputs['Height'])
        if prev:t.links.new(prev,box.inputs['Normal'])
        socket(box,'Strength',.58);socket(box,'Distance',d);prev=box.outputs['Normal']
    t.links.new(prev,normal)
    # Cooler shadows on the person in the foreground, without changing the hand contacts.
    adjust('runner | portrait albedo',(.837,.928,1.116),spec=.184)
    for o in s.objects:
        if o.type=='LIGHT' and o.name.startswith(('Sour spill','Yellow remnant')):
            o.data.color=color('c1d680')[:3];o.data.energy*=.738
    s.objects['Overhead strip • shoulders'].data.energy*=.605
    s.objects['Crown • hair light'].data.energy*=.781
    s.objects['Glint on the hair'].data.energy*=.808
    s.objects['Tube caught in the eyes'].data.energy*=1.249
    s.objects['Pale light on the valve'].data.energy*=1.19
    s.objects['Pale metal wall'].data.energy*=.688
    s.objects['Skylight in the corridor'].data.energy*=.864
    adjust('Black cotton',(.815,.814,.893),spec=.114,glow=.0)
    adjust('Graphite • rubber',(1.183,1.166,1.129))
    adjust('Breathing valve',(1.171,1.14,1.125))
    s.objects['Wet floor'].data.energy*=.884
    s.objects['Light from above the fallen man'].data.energy*=.987
    s.objects['Light beyond the leaking pipe'].data.energy*=1.19
