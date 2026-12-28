"""C19. Match the desk projection to the original over the news window."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from neckline import readco,writeco
from counterlight import principal

def blur1(d,k):
    u=np.arange(len(d))
    q=np.exp(-.5*((u-u[:,None])/k)**2)
    return q@d/q.sum(1)

def matrix(s,obj):
    cam=s.camera
    dg=bpy.context.evaluated_depsgraph_get()
    return np.array(cam.calc_matrix_camera(dg,x=1080,y=1920)@cam.matrix_world.inverted()@obj.matrix_world)

def project(q,P):
    h=q@P[:,:3].T+P[:,3]
    return h[:,:2]/h[:,3:]*[540.,-960.]+[540.,960.]

def haircut(s,d):
    # Fit a single, head-local hairstyle across the entire reading.
    # The measured crown is lower but more of the hairline is visible.
    root=s.objects['Side part']
    top=blur1(d['crown'],4.2)
    line=blur1(d['fringe'],5.31)
    sides=[blur1(v,8.) for v in d['side'].T]
    xs=np.arange(218,355)
    for obj in [*list(root.children_recursive),s.objects['Hairline']]:
        if obj.type!='MESH':continue
        p=readco(obj.data.vertices)
        x,y,z=p.T
        film=matrix(s,obj)
        u,v=project(p,film).T
        dx=np.where(u<284,np.interp(v,np.arange(758,875),sides[0]),np.interp(v,np.arange(758,875),sides[1]))
        weight=cyc(np.abs(x),.019,.094)
        x+=weight*dx*.000934
        x+=.0021*cyc(z,.052,.163)
        near=cyc(-y,-.013,.071)
        up=cyc(z,.097,.165)
        skin=near*cyc(z,.044,.083)*cyc(z,.151,.117)
        z-=.00127*(up*np.interp(u,xs,top)+.683*skin*np.interp(u,xs,line))
        y-=.0074*skin*cyc(v,805.,775.)
        # Take the hard ridge off the centre part and give the parting
        # a diagonal, just behind the lifted locks at the temple.
        z-=.0036*cyc(z,.118,.151)*np.exp(-((x+.021)/.023)**2)
        x+=.0042*cyc(z,.116,.153)
        z-=.0113*cyc(z,.138,.166)*cyc(y,-.066,-.006)*cyc(x,.067,.017)
        y+=.0026*cyc(x,-.053,-.086)*cyc(z,.061,.012)
        x+=.0034*cyc(x,-.052,-.078)*cyc(z,.062,.003)
        z-=.0043*cyc(x,.061,.108)*cyc(z,.059,.011)
        if obj.name.startswith('Fan •'):
            z+=.00141*np.cos(136*x+53*y)*cyc(-y,.015,.071)
            y-=.0053*cyc(x,-.019,.018)*cyc(-y,.021,.082)
        writeco(obj.data.vertices,p)
        obj.data.update()
    for m in bpy.data.materials:
        if not m.name.startswith(('Chestnut •','Blow dry ')):continue
        bs=principal(m)
        socket(bs,'Specular IOR Level',.171)
        socket(bs,'Anisotropic IOR Level',.493)
        socket(bs,'Coat Weight',.016)
    for o in s.objects['Reconstructed skull • OpenCV'].children:
        if o.name.startswith('Ear stud'):
            o.scale*=.793;o.location.z-=.0027
            o.location.y+=.00213

def comb(s):
    # Separate the frontal clumps from the bob. The part leans back above
    # the forehead and the longer right lock follows the rim of the ear.
    hide(s.objects['Hairline'])
    root=s.objects['Side part']
    for o in root.children:
        if o.name.startswith('Fan •'):hide(o)
    rng=np.random.default_rng(19082)
    mats=[bpy.data.materials['Chestnut • '+c] for c in
          ['1a1310','221c18','2f2720','352a21','413530','513f2e','604f42','86715a']]
    for m in mats:
        bs=principal(m)
        socket(bs,'Specular IOR Level',.237)
        socket(bs,'Roughness',.47)
        socket(bs,'Anisotropic IOR Level',.57)
    def bundle(label,edge,cap,n,noise=1.):
        levels=36
        t=np.linspace(0.,1.,levels)[None,:,None]
        guide=curve(np.array([edge,cap],float)*.001,levels)
        # A continuous cap under the individual locks prevents the varying
        # density near the part from opening a hole on a nod or a blink.
        def groom(u):
            arch=4*u*(1.-u)
            p=guide[0]+u*(guide[1]-guide[0])
            p[:,:,1:2]-=.0074*arch*(.411+.589*np.sin(t*pi))
            p[:,:,2:3]+=.00283*arch*np.sin(pi*t)
            return p
        p=groom(np.linspace(0.,1.,29)[:,None,None])
        p[:,:,1]+=.0037
        hold=mesh(label+' • underlayer',p.reshape(-1,3),grid(levels,len(p)),mats[1],root,smooth=True)
        thick(hold,.002)
        # Taper both ends of every ribbon. Small ridges gather and resolve
        # into a few larger locks rather than parallel strands of equal width.
        h=rng.uniform(.004,.997,(n,1,1))
        p=groom(h)
        u=np.sin(pi*t)
        phase=rng.normal(0.,4.4,(n,1,1))
        wave=noise*(.0013*np.cos(4.7*t+phase)+.00087*np.cos(9.12*t+phase))*u
        p[:,:,0:1]+=noise*(.0022*rng.normal(size=(n,1,1))+.0023*np.sin(h*19.+6.1*t)*u)
        p[:,:,1:2]-=noise*(.00116*rng.normal(size=(n,1,1))+.0021*np.cos(23.72*h+.934*t)+.00126*np.cos(46.91*h+3.*t))
        p[:,:,1:2]+=wave
        p[:,:,2:3]+=noise*(.0012*rng.normal(size=(n,1,1))+.00211*np.sin(35*h+t*1.861))+wave
        direction=unitv(np.gradient(p,axis=1))
        lateral=unitv(np.cross(direction,unitv(p-np.array([0.,.012,.041]))))
        spread=rng.uniform(.000091,.000314,(n,1,1))*(.037+.963*u**.57)
        spread[::13]*=3.77
        coords=np.stack([p-lateral*spread,p+lateral*spread],axis=2)
        ij=np.arange(n*levels*2).reshape(n,levels,2)
        fs=np.stack([ij[:,:-1,0],ij[:,:-1,1],ij[:,1:,1],ij[:,1:,0]],2).reshape(-1,4)
        hues=rng.choice(8,n,p=[.127,.186,.22,.19,.157,.09,.026,.004])
        hues=np.clip(hues+np.int32(np.cos(h[:,0,0]*24.2)*1.058),0,6)
        o=mesh(label,coords.reshape(-1,3),fs,mats,root,smooth=True,mid=np.repeat(hues,levels-1))
        o.visible_shadow=False
    bundle('Broad sweep',
        [(-31,-82,108),(-21,-94,107),(-4,-101,104),(13,-101,98),
         (34,-97,87),(52,-82,69),(66,-73,42),(78,-48,25),(91,-17,16),(93,16,21),(86,38,34)],
        [(-27,-33,139),(-19,-37,148),(-2,-49,153),(23,-55,148),
         (49,-56,137),(71,-51,118),(87,-47,93),(96,-29,73),(96,6,61),(91,33,55),(81,58,49)],2931)
    bundle('Ear tuck',
        [(-26,-77,108),(-38,-83,101),(-51,-78,89),(-60,-66,71),(-67,-51,51),
         (-71,-34,31),(-78,-10,16),(-79,1,3),(-78,12,-14),(-68,27,-32),(-52,42,-39)],
        [(-23,-39,144),(-42,-44,142),(-66,-42,128),(-84,-40,105),(-95,-37,81),
         (-103,-34,61),(-106,-21,41),(-105,3,17),(-95,16,-3),(-83,45,-25),(-56,59,-48)],1561,.794)

    # Shadowed undercut behind the earrings. Close the view between the
    # lower locks and the nape, under the narrow edge of the lobe.
    ear=s.objects['Pinna • modelled R']
    ear.location.y-=.0138
    ear.location.x-=.0036
    for ob in s.objects['Reconstructed skull • OpenCV'].children:
        if ob.name.startswith('Ear stud') and ob.location.x<0:
            ob.location.x-=.0058
            ob.location.y-=.0176
            ob.location.z-=.00162
    bs=principal(ear.active_material)
    socket(bs,'Emission Color',color('d6a794'))
    socket(bs,'Emission Strength',.073)
    for side in (-1,1):
        o=ball('Tucked nape',(.058*side,.037,.006),(.027,.052,.045),mats[1],root,n=24,k=17)
        o.rotation_euler.y=.394*side
    # Comb the highest locks into a flatter side part. Keep the front ridge
    # over the new hairline, including the small gap between the two sweeps.
    for hair in root.children:
        if hair.type!='MESH' or hair.hide_render:continue
        q=readco(hair.data.vertices)
        x,y,z=q.T
        z+=cyc(z,.107,.145)*(.00443*np.exp(-((x-.043)/.0231)**2)-.00961*cyc(z,.142,.166)*np.exp(-((x-.017)/.0431)**2))
        z+=.00331*cyc(z,.079,.109)*cyc(z,.147,.113)*cyc(-y,.047,.096)*cyc(np.abs(x),.077,.041)
        x-=.00145*cyc(x,-.019,.026)*cyc(z,.118,.147)
        writeco(hair.data.vertices,q)
        hair.data.update()

def tailor(s,d):
    # Follow the neckline down to the blazer. The front extends over the
    # throat, and its shaded collar ends just under the camera-left ear.
    body=s.objects['Chest • pitch, roll, twist']
    for name in ('Neck','Neckline'):
        o=s.objects[name]
        p=readco(o.data.vertices)
        x,y,z=p.T
        fade=cyc(z,.504,.56)*cyc(z,.614,.579)
        x*=1.+fade*(.162 if name=='Neckline' else .079)
        x-=.00584*fade
        if name=='Neckline':
            # Turn the side of the neckline back under the facing.
            x*=1.-.154*cyc(abs(x),.041,.07)*cyc(z,.558,.519)
            y-=.0033*fade
            y+=.0166*cyc(abs(x),.039,.059)*cyc(z,.571,.521)
            x*=1.-.0461*cyc(z,.512,.535)*cyc(z,.574,.543)*cyc(abs(x),.039,.053)
            y+=.0131*cyc(z,.515,.543)*cyc(z,.584,.544)*cyc(abs(x),.041,.053)
            z-=.0019*cyc(abs(x),.015,.049)*cyc(z,.569,.491)
        else:y-=.0086*fade
        writeco(o.data.vertices,p)
        o.data.update()
    under=principal(bpy.data.materials['Warm undertone'])
    socket(under,'Base Color',color('dca889'))
    socket(under,'Emission Color',color('d7a880'))
    socket(under,'Emission Strength',.052)
    def panel(p):
        x,y,z=p.T
        inside=cyc(abs(x),.132,.046)
        f=cyc(z,.486,.553)*inside
        rotation=cyc(z,.447,.548)
        z-=.00921*f+.00793*cyc(z,.481,.537)
        x-=.00211*f
        x+=np.sign(x)*(.00913*f+.0021*rotation)
        x-=.0062*cyc(z,.367,.452)*cyc(abs(x),.055,.18)
        x*=1.+.027*cyc(abs(x),.096,.18)*cyc(z,.376,.431)
        y-=.0221*inside*cyc(z,.427,.496)*cyc(z,.578,.533)
        # Gradually turn the facing towards the neck, with the right
        # line of the collar nearly vertical as in the original.
        side=np.sign(x)
        lapel=cyc(abs(x),.104,.061)*cyc(z,.369,.457)*cyc(-y,.027,.072)
        goal=.0428+np.where(side<0.,.0132,.0042)*cyc(z,.447,.558)
        x+=(side*goal-x)*lapel
        z+=.00593*cyc(z,.519,.542)*cyc(abs(x),.103,.056)
        z+=.0027*cyc(z,.539,.553)*cyc(-y,.101,.079)
        # Round the upper corner towards the back of the collar.
        x-=side*.00115*cyc(z,.532,.557)*cyc(abs(x),.084,.055)
        y+=.0066*cyc(z,.531,.556)*cyc(abs(x),.094,.06)
        y-=.0064*cyc(z,.519,.542)*cyc(abs(x),.099,.056)
        z-=.0096*cyc(abs(x),.126,.19)*cyc(z,.433,.481)
        x+=side*.00811*cyc(abs(x),.129,.172)*cyc(z,.41,.51)
        z+=.00571*cyc(abs(x),.116,.173)*cyc(z,.426,.486)
        x*=1.-.0377*cyc(abs(x),.107,.19)*cyc(z,.464,.495)
        return p
    for o in body.children:
        if o.name.startswith('Jacket panel •'):
            a=panel(readco(o.data.vertices))
            writeco(o.data.vertices,a)
            o.data.update()
        if o.name.startswith(('Binding • turned','Shadow • inside facing')):
            q=o.data.splines[0]
            b=panel(np.array([tuple(p.co[:3]) for p in q.points]))
            for v,x in zip(q.points,b):v.co=(*x,1.)
    # Narrow the elbow without shifting the cuffs on the wrists or the desk.
    for j,side in enumerate(('-1','1')):
        o=s.objects['Navy sleeve '+side]
        edge=blur1(np.clip(d['shoulder'][:,j],-12.,13.),9.)
        q=matrix(s,o)
        for block in [o.data.vertices,*[k.data for k in o.data.shape_keys.key_blocks]]:
            a=readco(block).reshape(103,52,3)
            centre=a.mean(1)
            u,v=project(centre,q).T
            delta=np.interp(v,np.arange(921,1103),edge)
            arc=np.arange(103)
            amount=cyc(arc,3.,14.)*cyc(arc,81.,55.)
            shrink=1.-.143*amount
            a[:,:,:2]=centre[:,None,:2]+(a[:,:,:2]-centre[:,None,:2])*shrink[:,None,None]
            a[:,:,0]+=(amount*delta*.000446)[:,None]
            a[:,:,0]+=(1. if j else -1.)*(.0031*cyc(arc,.0,5.)*cyc(arc,23.,12.))[:,None]
            a[:,:,0]+=(1. if j else -1.)*(.0081*cyc(arc,47.,67.)*cyc(arc,96.,81.))[:,None]
            # Give the inner fold a little pull at the cuff.
            sweep=.027*np.cos(133.4*arc[:,None]/103.+np.arange(52)[None]*.631)
            a[:,:,:2]+=(a[:,:,:2]-centre[:,None,:2])*(sweep*cyc(arc,43.,63.)[:,None]*cyc(arc,98.,87.)[:,None])[:,:,None]
            writeco(block,a.reshape(-1,3))
        o.data.update()
    for name,base in [('Suit • marine serge','2b3051'),('Tonal welt • jacket','292f51'),('Thin knit • cobalt','2a3252')]:
        bs=principal(bpy.data.materials[name])
        inlet=bs.inputs['Base Color']
        if inlet.links:
            t=bs.id_data
            mix0=newnode(t,'ShaderNodeMixRGB',(-409,-411))
            mix0.inputs[0].default_value=.652
            t.links.new(inlet.links[0].from_socket,mix0.inputs[1])
            mix0.inputs[2].default_value=color(base)
            t.links.new(mix0.outputs[0],inlet)
        else:socket(bs,'Base Color',color(base))
        socket(bs,'Specular IOR Level',.164)
        socket(bs,'Sheen Weight',.021)
        socket(bs,'Emission Color',color('392e58'))
        socket(bs,'Emission Strength',.143)
    s.objects['Seat'].scale.x*=.955
    s.objects['Seat'].location.z-=.073
    s.objects['Seat'].location.x-=.0391
    # Soften the iris highlights that otherwise read as bright dots at
    # this distance. The gaze and asynchronous blinks are retained.
    for side in 'RL':
        t=s.objects['Sclera and cornea • '+side].active_material.node_tree
        lens=principal(s.objects['Sclera and cornea • '+side].active_material)
        socket(lens,'Coat Weight',.017)
        socket(lens,'Specular IOR Level',.021)
        for mix0 in t.nodes:
            if mix0.type=='VALTORGB' and len(mix0.color_ramp.elements)>6:
                ramp=mix0.color_ramp.elements
                for key,c in zip(range(2,8),['17100d','32201b','301d18','170f0d','171313','49403a']):
                    ramp[key].color=color(c)
            if mix0.type=='MIX_RGB' and mix0.blend_type=='ADD' and not mix0.inputs[2].links:
                c=mix0.inputs[2].default_value
                c[:3]=[a*.102 for a in c[:3]]

def atmosphere(s):
    # Keep the roofs legible through the dust on the far side of the glass.
    count=0
    for m in bpy.data.materials:
        if not m.get('haze') or not m.node_tree:continue
        for node in m.node_tree.nodes:
            if node.type=='MAP_RANGE' and abs(node.inputs['From Max'].default_value-327.)<.01:
                node.inputs['From Min'].default_value=120.
                node.inputs['From Max'].default_value=348.
                node.inputs['To Max'].default_value=.778
                count+=1
    print('Haze materials',count)
    sleeve=principal(bpy.data.materials['Warm undertone'])
    t=sleeve.id_data
    pos=newnode(t,'ShaderNodeTexCoord',(-1036,-1125))
    xyz=newnode(t,'ShaderNodeSeparateXYZ',(-806,-1116))
    t.links.new(pos.outputs['Object'],xyz.inputs[0])
    fade=newnode(t,'ShaderNodeMapRange',(-614,-1098))
    fade.interpolation_type='SMOOTHSTEP'
    fade.inputs[1].default_value=.489
    fade.inputs[2].default_value=.582
    t.links.new(xyz.outputs[2],fade.inputs[0])
    tone=newnode(t,'ShaderNodeMixRGB',(-367,-971))
    tone.inputs[1].default_value=color('ddb298')
    tone.inputs[2].default_value=color('af8972')
    t.links.new(fade.outputs[0],tone.inputs[0])
    # Sculpt a shallow highlight over each clavicle, under the softbox.
    v=s.objects['Neckline']
    q=readco(v.data.vertices)
    x,y,z=q.T
    shade=1.-.216*np.exp(-((z-.531-.08*abs(x))/.012)**2)
    shade+=.11*np.exp(-((z-.504-.147*abs(x))/.009)**2)
    shade-=.072*np.exp(-(x/.013)**2)*cyc(z,.482,.532)
    y-=.0047*np.exp(-((z-.503-.113*abs(x))/.011)**2)*cyc(abs(x),.006,.021)*cyc(abs(x),.051,.038)
    writeco(v.data.vertices,q)
    v.data.update()
    att=v.data.attributes.new('Collarbone','FLOAT','POINT')
    att.data.foreach_set('value',np.asarray(shade-1.,np.float32))
    node=newnode(t,'ShaderNodeAttribute',(-897,-1386))
    node.attribute_name=att.name
    val=newnode(t,'ShaderNodeMath',(-612,-1412))
    val.operation='ADD'
    val.inputs[1].default_value=1.
    t.links.new(node.outputs['Fac'],val.inputs[0])
    tint=newnode(t,'ShaderNodeMixRGB',(-212,-1164))
    tint.blend_type='MULTIPLY'
    tint.inputs[0].default_value=.784
    t.links.new(tone.outputs[0],tint.inputs[1])
    t.links.new(val.outputs[0],tint.inputs[2])
    for inlet in ('Base Color','Emission Color'):
        t.links.new(tint.outputs[0],sleeve.inputs[inlet])
    socket(sleeve,'Emission Strength',.13)
    sole=principal(bpy.data.materials['Thin knit • cobalt'])
    socket(sole,'Roughness',.805)
    # Slight up-light from the glass desk, restricted to the base of the neck.
    ink=bpy.data.collections.new('Bounce • studio desk')
    for n in ('Neck','Neckline'):ink.objects.link(s.objects[n])
    key=area('Back of the copy',(-.267,-.46,.931),(-.397,-.126,1.11),'ffe4d7',.123,.36)
    key.light_linking.receiver_collection=ink
    key.visible_glossy=False

def run_scene(tag):
    source=BUILD/'desk4'/'19.blend'
    file=DATA/'studio_desk4.npz'
    d=np.load(file)
    assert d['scene']==sha(source)
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    s.frame_set(1);Set.shot=19;Set.N=120;Set.group=s.collection
    haircut(s,d)
    with group("News • side swept hair"):
        comb(s)
    tailor(s,d)
    with group('Desk bounce'):
        atmosphere(s)
    s['version']=tag
    s['news_correction']=sha(file)
    configure(s,1080,46,'cpu')
    save(s,BUILD/tag/'19.blend')

if __name__=='__main__':run_scene(sys.argv[-1])
