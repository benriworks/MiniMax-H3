"""Break up the wet cut into fine locks. All displacement is head-local."""
from cvplayer import *
from hall_wash import bounce,channel,adjust,regrade,dim,set_value
from atmos import variation,blend,ramp

def attribute(o,name,x):
    v=o.data.attributes.new(name,'FLOAT','POINT')
    values=np.asarray(x,np.float32).ravel()
    assert len(values)==len(o.data.vertices)
    v.data.foreach_set('value',values)

def reflections(m,side,idx,n):
    b=channel(m.name)
    t=b.id_data
    o=newnode(t,'ShaderNodeAttribute',(-1314,-1492));o.attribute_name='Ribbon variation'
    regrade(t,b.inputs['Base Color'],o.outputs['Fac'],(163,-1416),.613)
    x=newnode(t,'ShaderNodeAttribute',(-1288,-1872));x.attribute_name='Cold fibre'
    set_value(b,'Emission Color',(.00537,.0217,.0264,1.) if n==32 else (.00891,.0287,.0314,1.))
    t.links.new(x.outputs['Fac'],b.inputs['Emission Strength'])
    set_value(b,'Specular IOR Level',(.158 if side else .088)*(.761+.119*idx))
    set_value(b,'Roughness',(.393 if side else .443)+.043*sin(idx*1.381+.683))
    set_value(b,'Anisotropic',.517 if side else .568)
    set_value(b,'Coat Weight',.032 if side else .012)
    set_value(b,'Coat Roughness',.389)

def locks(s,n,level):
    rng=np.random.default_rng(31947)
    # The older long fibres form the dark hair cap. Retain both animation keys.
    o=s.objects['Swept crown • damp hairs']
    cur=np.empty((156,39,22,2,3),'f')
    o.data.vertices.foreach_get('co',cur.ravel())
    g=cur.mean(3)
    v=unitv(g-np.array((0.,.0087,.036)))
    u=unitv(np.cross(v,[0.,0.,1.]))
    t=np.linspace(0.,1.,22)[None,None,:,None]
    def field(w=1):return rng.normal(0.,1.,(156,w,1,1))
    a=field();b=field(39);phase=field()*4.7
    ref=cyc(t,.0,.147)
    upper=cyc(g[:,:,:,2:3],.064,.159)
    temple=cyc(g[:,:,:,1:2],.031,-.068)*cyc(abs(g[:,:,:,0:1]),.105,.059)
    dr=(.0018*a+.00076*b+.0024*np.sin(t*19.02+phase)+.00171*np.cos(t*25.7-phase*2.))
    dr-=upper*.00293
    offset=(v*dr+u*(.00249*np.sin(phase+t*13.169)+.00128*np.cos(t*27.73+phase*.527)))*ref
    offset[:,:,:,2:3]-=upper*(.0045+cyc(g[:,:,:,0:1],-.047,.021)*.001714)
    offset[:,:,:,2:3]+=temple*(.00484+.00227*np.cos(phase))*t**2.4
    offset[:,:,:,0:1]-=.00217*upper
    width=np.clip(.87+.19*np.sin(phase*2.)+.04*b,.53,1.17)[:,:,:,None,:]
    delta=offset[:,:,:,None,:]+(cur-g[:,:,:,None,:])*(width-1.)
    for q in [o.data.vertices]+[x.data for x in o.data.shape_keys.key_blocks]:
        buf=np.empty_like(cur)
        q.foreach_get('co',buf.ravel())
        q.foreach_set('co',np.float32(buf+delta).ravel())
    p=.181+.103*np.sin(phase*3.)+.037*b
    q=.553+.093*np.cos(.821*phase)+.017*b
    h=.73*np.exp(-((t-p)/.082)**2)+.483*np.exp(-((t-q)/.136)**2)
    h*=np.clip(.842+1.028*b,.015,2.32)*(.633+.351*np.sin(phase+t*13.))
    h*=.297+.703*cyc(-g[:,:,:,1:2],-.061,.031)
    h*=.214+.786*cyc(g[:,:,:,2:3],.061,.133)
    attr=np.exp(np.clip(a*.348+b*.274,-.694,.853))*(.728+.282*np.sin(t*9.7+phase))
    attribute(o,'Ribbon variation',np.repeat(attr,2,axis=3))
    attribute(o,'Cold fibre',np.repeat(h,2,axis=3))
    for j,m in enumerate(o.data.materials):reflections(m,False,j,n)
    o.data.update()
    for k in range(42):
        ob=s.objects[f'Fringe • {k+1:02d}']
        a=np.empty((111,21,2,3),'f')
        ob.data.vertices.foreach_get('co',a.ravel())
        t=np.linspace(0.,1.,21)[None,:,None]
        q=(k-20.44)/21.
        r=rng.normal(0.,1.,(111,1,1))
        phase=(k*.783+t*3.41)
        m=cyc(abs(q),.987,.374)
        wave=.0049*np.sin(14.8*q+2.9*t)+.00173*np.cos(34.1*q-7.18*t)
        x,y,z=a.transpose(3,0,1,2)
        x+=wave*np.sin(t*pi*.872)+.00183*r*t**1.41
        x+=.00687*m*t**1.57+.00486*sin(1.214*k)*t
        y-=.00211*m*np.sin(phase*2.19)*np.sin(t*pi)+.00117*r*t
        z+=(-.00487+.00311*np.sin(k*1.882+10.9*t))*cyc(t,.717,.044)
        z+=(.00143*r+.00647*np.cos(k*1.267+.719)+.00227)*m*t**2.81
        mid=a.mean(2,keepdims=True)
        a=mid+(a-mid)*(.887+.274*sin(2.187*k+.7))
        centre=a.mean(2,keepdims=True)
        # Make individual strands converge towards clumped ends. Leave loose tips.
        f=(cyc(t,.391,1.)*(.116+.154*(1.+cos(k*1.432))))[...,None]
        a+=(centre.mean(0,keepdims=True)-centre)*f*cyc(abs(r),2.67,.41)[...,None]
        ob.data.vertices.foreach_set('co',np.float32(a).ravel())
        glint=.457+.113*np.cos(3.781*q+1.263)+.093*sin(k*2.638)+.024*r
        scatter=.56+.383*np.sin(2.68*k+4.162*t)
        shine=np.exp(-((t-glint)/.116)**2)+.287*np.exp(-((t-glint-.261)/.059)**2)
        shine*=np.clip(.87+.721*r,.015,2.81)*scatter
        shine*=.677+.32*np.sin(14.*t+2.511*k+.314*r)
        tone=np.exp(np.clip(r*.359+.228*sin(k*1.72),-.83,.91))*(1.167-.217*np.cos(phase*3.94))
        attribute(ob,'Cold fibre',np.repeat(shine*1.37,2,2))
        attribute(ob,'Ribbon variation',np.repeat(tone,2,2))
        ob.data.update()
    for j,m in enumerate(ob.data.materials):reflections(m,True,j,n)
    s.objects['Cold slit across wet hair'].data.energy*=.741
    s.objects['A trace of water in the hair'].data.energy*=.721
    if n==32:
        dim(s,[('Hairline from the overhead strip',.617),('Vent spill • cheek',.727)])
    else:
        bounce(s,'Broken reflection • crown',(-.117,-.57,1.731),(.016,-.207,1.023),'89bcd4',3.72,.109,(10,),.389,.868)

def face(s,n,level):
    bs=channel('Dermis • nagi')
    t=bs.id_data
    xyz=newnode(t,'ShaderNodeTexCoord',(-1587,-3327)).outputs['Generated']
    speckle=variation(t,xyz,98.1,3.68,.637,(-1333,-3477),.53)
    grain=ramp(t,speckle,[(.262,(.511,.424,.391)),(.378,(.648,.522,.511)),(.491,(1.08,.997,.964)),(.674,(1.41,1.24,1.16))],(-917,-3488))
    regrade(t,bs.inputs['Base Color'],grain,(273,-2912),.463)
    regrade(t,bs.inputs['Emission Color'],grain,(287,-3183),.215)
    if n==32:
        adjust('Lower lid • wet tissue',(1.247,.831,.873),.291,.216)
        adjust('Lid • warm edge',(1.231,.876,.854),.529,.172)
        adjust('Pinna • skin',(1.21,1.19,1.137),.716,.237)
        bounce(s,'Refraction from the lower eyelid',(-.359,-1.074,1.118),(-.112,-.366,.966),'fde6da',1.376,.423,(1,2),.126,.579)
    else:
        bounce(s,'Light reflected in the dark eyes',(-.038,-1.119,1.216),(-.117,-.196,.988),'b9dfeb',1.72,.324,(1,2),.146,.706)
    for name in ['Brow • 151418','Brow • 211815','Brow • 3d3029']:
        b=adjust(name,(1.283,1.132,1.064),.517,.213)
        if 'Alpha' in b.inputs and not b.inputs['Alpha'].is_linked:b.inputs['Alpha'].default_value*=.891
    s.frame_set(1)
