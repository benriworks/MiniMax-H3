"""Anatomical correction for the closed lids in the last shot of Nagi.

The low value on the open eye in the three pigment views must not be
dragged up onto the lid when the aperture vanishes. Measure the moving
rim from the original mesh. A procedural patch travels with the eyelid.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from ocular import arithmetic,mixrgb,shades

def field(p,mesh,pass_no):
    u=p['uv'][35]
    x,y=u.T
    z=p['points'][35,:,1]
    result=np.zeros((len(u),3),'f')
    fill=np.zeros((len(u),3),'f')
    for f,(upper,lower) in enumerate(EYES):
        # Normalise the distance to the lash line; both eyes remain separate.
        rim=(u[upper]+u[lower])*.5
        if f:rim=rim[::-1]
        along=(x-rim[0,0])/(rim[-1,0]-rim[0,0])
        offset=y-np.interp(x,rim[:,0],rim[:,1])
        score=(cyc(along,-.065,.129)*cyc(along,1.067,.879)*
              cyc(offset,-52.,-22.)*cyc(offset,10.,.02)*cyc(z,-.021,-.05))
        a=(z<-.014)&((x<644) if f==0 else (x>=644))
        result[a,0]=np.clip(along[a],-.55,1.55)
        result[a,1]=np.clip(.5-offset[a]/110.,-.4,1.51)
        result[a,2]=score[a]
        # A little soft light reaches the orbit even with the eyes open.
        fringe=cyc(along,-.22,.195)*cyc(along,1.26,.82)*cyc(z,-.021,-.05)
        reflected=cyc(offset,-78.,-39.)*cyc(offset,32.,15.)*fringe
        lower=cyc(offset,-2.,10.)
        bounce=(.026*lower+.018*(1.-lower)) if f else (.007*lower+.008*(1.-lower))
        if pass_no>=3:
            # The light from the doorway reaches the far eyelid from above.
            bounce=(.036*lower+.032*(1.-lower)) if f else (.009*lower+.011*(1.-lower))
            bounce+=cyc(offset,-68.,-43.)*cyc(offset,-14.,-31.)*(.031 if f else .007)
        fill[a,0]=(reflected*bounce)[a]
        fill[a,1]=f
        fill[a,2]=(fringe*cyc(offset,16.,7.)*cyc(offset,-3.,2.))[a]
    attr=mesh.attributes.new('Knit of the eyelids','FLOAT_VECTOR','POINT')
    attr.data.foreach_set('vector',result.ravel())
    ap=mesh.attributes.new('Orbit and cheek','FLOAT_VECTOR','POINT')
    ap.data.foreach_set('vector',fill.ravel())
    return result
def material(o,gain,pass_no):
    b=next(k for k in o.data.materials[0].node_tree.nodes if k.type=='BSDF_PRINCIPLED')
    t=b.id_data
    a=newnode(t,'ShaderNodeAttribute',(-2263,-2408));a.attribute_name='Knit of the eyelids'
    part=newnode(t,'ShaderNodeSeparateXYZ',(-2039,-2408))
    t.links.new(a.outputs['Vector'],part.inputs[0])
    angle,d,weight=part.outputs
    show=newnode(t,'ShaderNodeValue',(-1411,-3402))
    show.label='Eyes close • 25 to 46'
    for f,x in [(1,0),(22,0),(23,.06),(24,.399),(25,.986),(26,1.),(46,1.),(47,.718),(48,.184),(49,0.),(120,0.)]:
        show.outputs[0].default_value=x;key(show.outputs[0],f,'default_value')
    gate=arithmetic(t,'MULTIPLY',weight,show.outputs[0],-1186,-2741)
    gate=arithmetic(t,'MULTIPLY',gate,.962,-910,-2741)
    gate.node.use_clamp=True
    # A short warm-to-cool falloff across the tarsal plate.
    tone=shades(t,d,[(.383,'3b3532'),(.485,'5b5147'),(.531,'5f5b4c'),(.655,'747056'),(.776,'747057'),(.929,'585442')],-1593,-2122)
    s=newnode(t,'ShaderNodeTexNoise',(-1716,-2967))
    socket(s,'Scale',87.4);socket(s,'Detail',3.64);socket(s,'Roughness',.738)
    t.links.new(a.outputs['Vector'],s.inputs[0])
    speckle=arithmetic(t,'MULTIPLY',s.outputs[0],.44,-1397,-2913)
    speckle=arithmetic(t,'ADD',speckle,.783,-1189,-3034)
    tone=mixrgb(t,tone,speckle,1.,-1095,-2186,'MULTIPLY')
    light=arithmetic(t,'MULTIPLY',1.,gain,-1188,-2407)
    tone=mixrgb(t,tone,light,1.,-876,-2072,'MULTIPLY')
    if pass_no>=2:
        odb=newnode(t,'ShaderNodeAttribute',(-2280,-3675));odb.attribute_name='Orbit and cheek'
        part=newnode(t,'ShaderNodeSeparateXYZ',(-2060,-3675))
        t.links.new(odb.outputs['Vector'],part.inputs[0])
        shadow,side,edge=part.outputs
        # Continue the small brow scar across the upper fold as it unfurls.
        slant=arithmetic(t,'MULTIPLY',d,.371,-1995,-4066)
        line=arithmetic(t,'ADD',slant,angle,-1773,-4103)
        if pass_no>=3:
            # Blend the narrow continuation into the existing wider mark.
            noise=arithmetic(t,'MULTIPLY',s.outputs[0],.049,-2185,-4682)
            drift=arithmetic(t,'ADD',noise,-.209,-1975,-4697)
            line=arithmetic(t,'ADD',line,drift,-1778,-4326)
        fold=shades(t,line,[(.445,'ffffff'),(.489,'e4d4c7'),(.514,'615149'),(.526,'c8ac94'),
                            (.536,'fffeef'),(.546,'e6d9ca'),(.579,'ffffff')],-1512,-4212)
        spec=shades(t,line,[(.504,'000000'),(.522,'080605'),(.535,'c2a189'),(.547,'201201'),(.566,'000000')],-1516,-4566)
        if pass_no>=3:
            fold=shades(t,line,[(.427,'ffffff'),(.463,'d8bfaf'),(.489,'907773'),(.511,'635148'),(.526,'c8ac94'),
                                (.549,'faebea'),(.566,'eacbcc'),(.593,'ffffff')],-1474,-4846)
            spec=shades(t,line,[(.488,'000000'),(.514,'482726'),(.541,'bfaca0'),(.569,'583e31'),(.598,'000000')],-1502,-5284)
        one=arithmetic(t,'SUBTRACT',1.,side,-1278,-3933)
        fold=mixrgb(t,tone,fold,one,-847,-3896,'MULTIPLY')
        sky=arithmetic(t,'MULTIPLY',one,.375,-1221,-4258)
        if pass_no>=3:
            sky=arithmetic(t,'MULTIPLY',one,.263,-1141,-4562)
            lift=arithmetic(t,'SUBTRACT',1.16,side,-1027,-4825)
            fold=mixrgb(t,fold,(1.32,1.273,1.194,1.),lift,-835,-4853,'MULTIPLY')
            if pass_no>=4:
                # The old scar tapers before the lash follicles.
                screen=arithmetic(t,'SUBTRACT',d,.494,-1862,-6394)
                band=arithmetic(t,'MULTIPLY',screen,6.837,-1641,-6409)
                band.node.use_clamp=True
                band=arithmetic(t,'MULTIPLY',band,.527,-1407,-6362)
                band=arithmetic(t,'ADD',band,.234,-1175,-6405)
                fold=mixrgb(t,tone,fold,band,-849,-6098)
                sky=arithmetic(t,'MULTIPLY',sky,band,-696,-6246)
        tone=mixrgb(t,fold,spec,sky,-654,-3904,'ADD')
        # Shade the lower edge of the lash line a little in the closed pose.
        edge=arithmetic(t,'MULTIPLY',edge,show.outputs[0],-1838,-3749)
        dark=arithmetic(t,'MULTIPLY',edge,.531,-1668,-3712)
        if pass_no>=3:
            mul=arithmetic(t,'SUBTRACT',.715,side,-1471,-5688)
            dark=arithmetic(t,'MULTIPLY',mul,edge,-1262,-5622)
            dark.node.use_clamp=True
        inv=arithmetic(t,'SUBTRACT',1.,show.outputs[0],-1142,-3333)
        remain=arithmetic(t,'MULTIPLY',inv,.721,-907,-3326)
        if pass_no>=3:
            amount=newnode(t,'ShaderNodeValue',(-1210,-5879))
            amount.label='Soft fill above the eyes'
            for f,x in [(1,1.078),(23,1.023),(26,.546),(46,.57),(50,1.064),(54,1.048),(62,.733),(120,.725)]:
                amount.outputs[0].default_value=x;key(amount.outputs[0],f,'default_value')
            remain=amount.outputs[0]
        bounce=arithmetic(t,'MULTIPLY',remain,shadow,-611,-3402)
    for j,(name,k) in enumerate([('Emission Color',1.),('Base Color',.619)]):
        inp=b.inputs[name]
        prior=inp.links[0].from_socket
        new=mixrgb(t,tone,(k,k,k,1.),1.,-570,-2123-j*370,'MULTIPLY')
        new=mixrgb(t,prior,new,gate,-317,-2123-j*370)
        if pass_no>=2:
            new=mixrgb(t,new,(1*k,.866*k,.606*k,1.),bounce,-103,-3188-j*382,'ADD')
            new=mixrgb(t,new,(.161,.17,.115,1.),dark,133,-3177-j*382,'MULTIPLY')
        t.links.new(new,inp)

def lashes(s,strength,curve):
    for side in 'RL':
        ob=s.objects['Eyelashes • '+side]
        keys=ob.data.shape_keys.key_blocks
        raw=np.empty((113,6,2,3),'f')
        j=1 if side=='L' else -1
        rng=np.random.default_rng(827+j)
        t=np.linspace(0.,1.,6)[None,:,None]
        size=rng.uniform(.84,1.26,len(raw))[:,None,None]
        for b in list(keys)[1:]:
            f=int(b.name.split()[-1])
            w=cyc(f,22.,26.)*cyc(f,49.,46.)
            if not w:continue
            b.data.foreach_get('co',raw.ravel())
            center=raw.mean(2)
            root=center[:,0]
            delta=center-root[:,None]
            roll=np.clip(norm(delta[:,-1])[:,None,None],.0004,.006)
            length=roll*(.653+strength*.431)*size*w
            # Curl towards the cheek, with a few strands meeting in small groups.
            flutter=np.cos(3551.*root[:,0])[:,None,None]
            delta[:,:,0:1]+=j*length*t*(.094*flutter-.072)
            delta[:,:,1:2]-=length*(.317*t-.061*np.sin(pi*t))
            delta[:,:,2:3]-=length*(.524*t+curve*.268*t**2)
            width=1.+w*strength*(.42+.591*flutter)
            co=(root[:,None]+delta)[:,:,None]+(raw-center[:,:,None])*width[:,None]
            b.data.foreach_set('co',np.float32(co).ravel())
        ob.data.update()

def cornea(s,pass_no):
    # Soften the transition to the sclera while preserving the eye glints.
    for side in 'RL':
        ob=s.objects['Sclera and cornea • '+side]
        tree=ob.data.materials[0].node_tree
        ramp=next(q for q in tree.nodes if q.type=='VALTORGB')
        col=ramp.color_ramp
        t=tree
        # The reflected skylight changes when she lifts her face.
        for f,v in [(1,0.),(45,0.),(50,.083),(56,.299),(61,.88),(70,1.),(120,1.)]:
            for j,low,high in [
                (0,'060e0b','090709'),(1,'101a11','0d0b10'),(2,'151f15','160e16'),
                (3,'1d2117','231714'),(4,'131a10','140d11'),(5,'0a1010','0c0c11'),
                (6,'131711','15141a'),(7,'1d2926','383139'),
                (8,'2f3b31','51444e'),(9,'414e44' if side=='R' else '56645b','655963' if side=='R' else '766666'),
                (10,'2e372d','4b3e43')]:
                step=col.elements[j]
                if pass_no>=3 and side=='R' and j>=7:
                    low=['1c2521','29332d','36423b','25322b'][j-7]
                    high=['31282e','473945','594f59','40323c'][j-7]
                step.color=tuple(np.array(color(low))*(1.-v)+np.array(color(high))*v)
                key(step,f,'color')
        # Vary the relative widths and colour of the two caught windows.
        flash=next(k for k in t.nodes if k.type=='MIX_RGB' and abs(k.location.x+146)<1)
        flash.inputs[2].default_value=tint('9eb6bf',1.17)
        other=next(k for k in t.nodes if k.type=='MIX_RGB' and abs(k.location.x-89)<1)
        other.inputs[2].default_value=tint('b5b2a2',.935)
        for n in tree.nodes:
            if n.type=='MATH' and n.operation=='DIVIDE':
                socket1=n.inputs[1]
                if abs(socket1.default_value-.125)<.0001:socket1.default_value=.094
                if abs(socket1.default_value-.103)<.0001:socket1.default_value=.149
                if abs(socket1.default_value-.064)<.0001:socket1.default_value=.071
        if pass_no>=3:
            # Wet lower lid. A reflected narrow light, broken by the meniscus.
            mat0=s.objects['Tear lake • '+side].data.materials[0]
            b=next(k for k in mat0.node_tree.nodes if k.type=='BSDF_PRINCIPLED')
            socket(b,'Base Color',color('70474b'))
            socket(b,'Emission Color',color('78565c'));socket(b,'Emission Strength',.147)
            glow=next(k for k in s.objects['Lower glint • '+side].data.materials[0].node_tree.nodes if k.type=='BSDF_PRINCIPLED')
            socket(glow,'Alpha',.676)
            socket(glow,'Emission Strength',.687)
            if pass_no>=4:
                upper=s.objects['Lower glint • '+side]
                socket(b,'Base Color',color('613d43'))
                socket(b,'Specular IOR Level',.105)
                socket(b,'Roughness',.341)
                socket(b,'Emission Strength',.026)
                # Only small sections catch the light under the lashes.
                loc=np.linspace(0.,1.,49)
                band=cyc(loc,.14,.383)*cyc(loc,.843,.569)
                shape=band*(.26+.51*np.sin(17.*loc+.5)**2+.19*np.sin(157.*loc)**2)
                shape+=.127*band*np.sin(43.23*loc)
                attr=upper.data.attributes.new('Wet edge','FLOAT','POINT')
                attr.data.foreach_set('value',np.float32(.034+.773*np.repeat(shape,5)))
                ap=newnode(glow.id_data,'ShaderNodeAttribute',(-359,-817));ap.attribute_name='Wet edge'
                glow.id_data.links.new(ap.outputs['Fac'],glow.inputs['Alpha'])
                socket(glow,'Emission Strength',.382)
                socket(glow,'Specular IOR Level',.101)
                if side=='R':socket(b,'Alpha',.752)
            flash.inputs[2].default_value=tint('e4e5da',1.267)
            other.inputs[2].default_value=tint('b1d7e4',1.054)
            if pass_no>=4:
                flash.inputs[2].default_value=tint('edefdf',1.66)
                other.inputs[2].default_value=tint('a4d6ca',1.438)
            for k in t.nodes:
                if k.type=='MATH' and k.operation=='ADD' and abs(k.location.x+1554)<1:
                    socket1=k.inputs[1]
                    if abs(socket1.default_value-.368)<.0001:socket1.default_value=.108 if pass_no<4 else .033
                    elif abs(socket1.default_value+.328)<.0001:socket1.default_value=-.372
                    elif abs(socket1.default_value+.362)<.0001:socket1.default_value=-.416
                    elif abs(socket1.default_value+.194)<.0001:socket1.default_value=-.164 if pass_no<4 else -.141
def build(tag,gain=.897,length=1.,sag=1.,pass_no=1):
    src=BUILD/'still7'/'35.blend'
    p=np.load(DATA/'eyelid_35_still7.npz')
    assert p['scene']==sha(src)
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene;s.frame_set(1);Set.N=120;Set.shot=35;Set.group=s.collection
    o=s.objects['Performance • skin']
    stats=field(p,o.data,pass_no)
    material(o,gain,pass_no)
    if pass_no>=2:cornea(s,pass_no)
    lashes(s,length,sag)
    if pass_no>=5:
        from rain_iris import fit
        fit(s,pass_no)
    s['version']=tag
    s['Blink study']=str(p['scene'])
    s['Orbit test']=[float(x) for x in (pass_no,gain,length,sag)]
    s.frame_set(1)
    print('LIDS',tag,'pigment samples',(stats[:,2]>.0).sum(),'light',gain,'lashes',length,flush=True)
    configure(s,1080,54,'cpu')
    save(s,BUILD/tag/'35.blend')
if __name__=='__main__':
    tag,*opt=sys.argv[sys.argv.index('--')+1:]
    build(tag,*map(float,opt))
