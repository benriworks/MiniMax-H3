"""Allow the shoulder to take the weight, soften the hood and put shadows in the jersey seams."""
from cvplayer import *
from hall_wash import regrade,bounce,adjust,set_value,channel,dim
from knit_shadows import fitted
from atmos import blend,ramp,variation

def tilt(s,level):
    for name in ['Hood • pull back','Rolled hood seam']:hide(s.objects[name])
    for o in s.objects:
        if o.hide_render or not o.name.startswith(('Crossed hood • fleece','Hood • rib')):continue
        for v in fitted(o):
            p=np.empty((len(v),3),'f')
            v.foreach_get('co',p.ravel())
            x,y,z=p.T
            side=cyc(x,.024,.097)
            back=cyc(y,-.061,.061)
            top=cyc(z,.444,.554)
            z-=top*back*(.043+.017*side)
            y+=.0083*side*back
            x+=.0098*side*cyc(y,.021,-.067)
            v.foreach_set('co',p.ravel())
        o.data.update()
    shell=s.objects['Hood • collapsed back']
    p=np.empty((46,134,3),'f')
    shell.data.vertices.foreach_get('co',p.ravel())
    # Smooth the deep corner behind the ear, rolling the facing down and
    # towards the scapula. The upper edge has two seams rather than a tube.
    x,y,z=p.transpose(2,0,1)
    u=np.linspace(-1.,1.,134)[None,:]
    v=np.linspace(0.,1.,46)[:,None]
    upper=cyc(v,.621,.013);side=cyc(u,.072,.61);anchor=cyc(u,1.,.718)
    h=side*upper
    slope=.514-.097*u+.0088*np.cos(u*8.)-.079*v-.051*v**.63
    z+=h*anchor*(slope-z)*.787
    z+=.0147*anchor*upper
    z+=.0032*np.sin(v*18.+u*8.)*side*anchor
    y+=side*upper*(.012+.0081*anchor)
    x-=.0131*side*cyc(v,.71,.312)*cyc(v,.01,.134)
    x+=.0112*h*anchor+.0047*side*np.cos(v*39.+u*3.)*cyc(v,.61,.181)
    if level>=16:
        # The old near corner produced a pointed silhouette behind her ear.
        # Let the top edge settle across the shoulder and curl back on itself.
        front=cyc(u,-.51,-.041)*cyc(u,1.,.71)
        height=.534+.0217*np.sin((u-.171)*3.31)-.0086*u-.0046*np.sin(11.7*u)
        height-=.083*cyc(u,.506,.849)
        desired=height-.243*v-.0122*np.sin(15.*v+.25*u)*v**.51
        flatten=cyc(v,.511,.048)*front
        z+=flatten*(desired-z)
        x+=.0091*flatten*cyc(u,.012,.416)*np.sin(37.*v+.21)
        y+=.021*flatten*cyc(u,.59,.011)*np.sin(27.*v+.37)
        y-=.0038*front*np.sin(37.*v+u*.781)*cyc(v,.471,.128)
        x-=.0141*side*cyc(v,.0,.244)*cyc(v,.636,.372)
        z+=.0016*np.sin(43.2*v+3*u)*side*anchor
    shell.data.vertices.foreach_set('co',p.ravel());shell.data.update()
    piping=bpy.data.materials['Hood • wet piping']
    outer=bpy.data.materials['Indigo • woven jersey']
    dark=bpy.data.materials['Interior of the hood']
    for o in list(s.objects):
        if o.name.startswith('Hood • rolled facing'):hide(o)
    for j,r,m in [(0,.00411,outer),(1,.00163,piping),(2,.00132,dark),(4,.00099,piping)]:
        line('Folded edge • channel',p[j].tolist(),r,m,shell.parent,1,bz=False)
    for i in range(75,126,2):
        a=p[4,i];b=p[4,i+1]
        line('Facing stitch',[a.tolist(),b.tolist()],.000394,outer,shell.parent,0,bz=False)

def shadow(s):
    ob=s.objects['Fleece • folds 1']
    p=np.empty((212,48,3),'f')
    ob.data.vertices.foreach_get('co',p.ravel())
    x,y,z=p.transpose(2,0,1)
    angle=np.arctan2(y,x)
    fold=np.zeros_like(z);mark=np.zeros_like(z)
    for j,(pos,dx,dy,sigma,amp) in enumerate([(.106,-.028,.033,.0069,.0033),(.145,-.018,-.012,.0049,.0041),
            (.174,-.022,-.013,.0061,.00291),(.217,-.014,.018,.0081,.0051),(.262,-.029,.030,.0084,.0057),
            (.284,-.039,.015,.0079,.0054),(.314,-.040,-.006,.0081,.00419),(.362,-.019,.016,.0062,.00423),
            (.404,.009,.017,.0061,.00362),(.432,.021,-.015,.0052,.00263)]):
        d=z-pos+dx*np.cos(angle)+dy*np.sin(angle)+.00381*np.sin(3*angle+.9*j)
        gate=(.776+.151*np.cos(angle+j*2.1)+.071*np.cos(3.*angle-.519*j))*cyc(z,.064,.127)*cyc(z,.45,.383)
        valley=np.exp(-(d/sigma)**2)*gate
        ridge=np.exp(-((d-.0117)/(sigma*1.47))**2)*gate
        fold+=amp*(ridge*.812-valley)
        mark+=valley-.521*ridge
    # Keep the contact clearances tested at the wrist and under the prop.
    fold=np.clip(fold,-.00487,.00214)
    x+=fold*np.cos(angle);y+=fold*np.sin(angle)
    ob.data.vertices.foreach_set('co',p.ravel())
    a=ob.data.attributes.new('Elbow crease','FLOAT','POINT')
    a.data.foreach_set('value',np.float32(mark.ravel()))
    ob.data.update()
    base=ob.data.materials[0].copy()
    base.name='Indigo • forearm'
    ob.data.materials[0]=base
    bs=channel(base.name);t=bs.id_data
    k=newnode(t,'ShaderNodeAttribute',(-2643,-6881));k.attribute_name='Elbow crease'
    shade=ramp(t,k.outputs['Fac'],[(.0,'ffffff'),(.218,'c6c2c1'),(.771,'68615c'),(.994,'554e46')],(-2388,-6724))
    src=bs.inputs['Base Color'].links[0].from_socket
    grain=newnode(t,'ShaderNodeTexCoord',(-2662,-7489))
    shade2=variation(t,grain.outputs['Generated'],74.1,5.2,.592,(-2345,-7535),.716)
    sheen=ramp(t,shade2,[(.128,'4a4748'),(.372,'8a8580'),(.649,'e3e2df'),(.974,'fffdfa')],(-2017,-7439))
    q=blend(t,src,sheen,.41,(-1528,-6957),'MULTIPLY')
    q=blend(t,q,shade,.867,(-1164,-6869),'MULTIPLY')
    t.links.new(q,bs.inputs['Base Color'])
    adjust(base.name,(1.173,1.087,1.086),.781,.173,.003,.031)
    adjust('Raised seam • hem',(.653,.639,.613),.847,.156,.006)
    adjust('Dark fleece • cuff',(.413,.442,.443),.874,.098,.002,.012)
    adjust('Hood • wet piping',(.693,.764,.713),.674,.237,.001)
    adjust('Cuff • rib knit',(.509,.562,.613),.842,.087,.002,.024)
    adjust('Cuff • catching the light',(.416,.472,.546),.774,.201,.002)
    adjust('Double lock • indigo',(.316,.391,.404),.821,.087,.003,.003)
    adjust('Palm • cotton twill',(.617,.674,.691),.801,.095,.004,.017)
    adjust('Temperature • fingertips',(.794,.778,.763),.508,.097,.074)
    adjust('Nail • pearl',(.724,.641,.625),.409,.221,.101)
    adjust('Charcoal • brushed cotton',(1.096,1.107,1.11),.812,.144,.012,.014)
    dim(s,[('The corridor behind the raised hood',.743),('The diffuse glow above the arch',.617)])
    bounce(s,'Scattered light • shoulder',(.08,.197,1.144),(.136,-.181,.821),'e2e5ef',10.48,.083,
           [ob,s.objects['Hood • collapsed back']],.411,.25)
    bounce(s,'Reflection • from the glass',(-.761,-.599,.93),(.016,-.321,.752),'daf4ff',3.24,.127,
           [s.objects['Glove and fingertip • R'],s.objects['Fleece • folds -1'],s.objects['Sweatshirt']],.611,.249)

def soften(s,level):
    # Larger apparent bevels are produced in the finish. The prop's contact
    # hull and its hand controls stay the same in both adjacent shots.
    pr=s.objects['Prop • rifle']
    for o in pr.children:
        if o.hide_render or o.type!='MESH':continue
        for m in o.modifiers:
            if m.type=='BEVEL' and o.name.startswith(('Handguard','Magazine','Receiver')):
                m.width*=1.617
                m.segments=max(m.segments,4)
                m.harden_normals=True
                m.use_clamp_overlap=True
    adjust('Composite',(.641,.72,.788),.506,.267,.003)
    adjust('Blued steel',(.698,.756,.801),.523,.251,.004)
    for name in ('Composite','Blued steel'):
        m=bpy.data.materials[name]
        bs=channel(name);t=bs.id_data
        bevel=newnode(t,'ShaderNodeBevel',(-1747,3751));bevel.samples=3
        socket(bevel,'Radius',.00112)
        if bs.inputs['Normal'].is_linked:t.links.new(bs.inputs['Normal'].links[0].from_socket,bevel.inputs['Normal'])
        t.links.new(bevel.outputs[0],bs.inputs['Normal'])
    s.camera.data.dof.aperture_fstop=8.748

def apply(s,level):
    tilt(s,level);shadow(s);soften(s,level)
    if level>=16:
        dim(s,[('Scattered light • shoulder',.231),('Top of the damp sleeve',.816)])
        adjust('Indigo • forearm',(.846,.873,.862),.847,.108,.004,.013)
        for name in ['Bore','Barrel band']:
            o=s.objects[name]
            m=o.data.materials[0].copy();m.name='Matte edge • '+name
            o.data.materials[0]=m
            adjust(m.name,(.211,.266,.273),.482,.126,.0)
        bounce(s,'Under the hood',(.416,.174,1.152),(.236,-.006,.921),'beccd2',3.83,.297,
               [s.objects['Hood • collapsed back'],s.objects['Crossed hood • fleece']],.067,.391)
        adjust('Temperature • fingertips',(.809,.754,.785),.578,.168,.052)
        adjust('Nail • pearl',(.787,.747,.765),.461,.187,.076)
        bounce(s,'The far fingertips',(-.217,-.859,.841),(-.126,-.39,.643),'d9d6c6',3.39,.219,
               [s.objects['Glove and fingertip • R']],.131,.317)
    s.frame_set(1)
