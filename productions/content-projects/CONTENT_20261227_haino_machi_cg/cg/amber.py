"""The factory window and its lower row of fluorescent tubes in the eyes of shot 29."""
from cvplayer import *
from ocular import arithmetic,mixrgb,shades

def coral(a,target,side):
    j=int(side=='L')
    data=a.data['spectrum'][:,j]
    source=a.iris[:,j]
    position=data[:,2:4]-source[:,:2]
    radius=source[:,2]
    density=data[:,1]
    # The reflection moves independently from the black centre of the iris.
    # Its position is stored on a separate optical frame in cornea coordinates.
    holder=empty('Reactor window • '+side,parent=target)
    for k in range(a.N):
        x,y=position[k]/radius[k]
        t=(k+1)
        # Squash the highlight into a sliver beneath the descending eyelid.
        co=(np.clip(x,-.385,.555),-np.clip(y,-.713,-.154),0.)
        sx=.425-.13*ease(t,53,93)
        sy=np.clip(data[k,5]/(2.*radius[k]),.038,.176)*.884
        put(holder,t,co,rot=(0,0,(2*j-1)*(3.5+.931*sin(t*.122))),sc=(sx,sy,1.))
    m=mat('Iris • reactor '+side,'27311d',.247)
    t=m.node_tree;bs=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED')
    bs.location=(1700,431)
    next(q for q in t.nodes if q.type=='OUTPUT_MATERIAL').location=(1989,477)
    def op(typ,u,v,x,y):return arithmetic(t,typ,u,v,x,y)
    def loc(o,x,y):
        q=newnode(t,'ShaderNodeTexCoord',(x,y));q.object=o
        sp=newnode(t,'ShaderNodeSeparateXYZ',(x+217,y))
        t.links.new(q.outputs['Object'],sp.inputs[0]);return sp.outputs
    def dyn(name,values,x,y):
        w=newnode(t,'ShaderNodeValue',(x,y))
        w.name=w.label=name
        for f,val in enumerate(values,1):
            w.outputs[0].default_value=float(val);key(w.outputs[0],f,'default_value')
        return w.outputs[0]
    def ell(x,y,X,Y,rx,ry,L,A):
        u=op('ADD',x,-X,L,A);v=op('ADD',y,-Y,L,A-181)
        u=op('DIVIDE',u,rx,L+192,A);v=op('DIVIDE',v,ry,L+192,A-181)
        u=op('MULTIPLY',u,u,L+385,A);v=op('MULTIPLY',v,v,L+385,A-181)
        s=op('ADD',u,v,L+579,A)
        return op('SQRT',s,0,L+766,A)
    x,y,z=loc(target,-2467,682)
    r=ell(x,y,0,0,.465**-1,.465**-1,-1991,636)
    # The exposed white includes a cool penumbra and warm medial canthus.
    sclera=shades(t,r,[(.001,'030608'),(.153,'040607'),(.249,'040809'),(.294,'0c1514'),(.358,'0d1916'),
               (.399,'091717'),(.427,'11231c'),(.457,'183b35'),(.479,'335c4a'),(.511,'689467'),
               (.555,'aed481'),(.618,'d9f58e'),(.706,'d7ed9e'),(.842,'b4dcc4'),(.983,'98babc')],-1034,835)
    grade=dyn('Ambient green',np.clip((density/194.)**3.13,.506,1.593),-1196,451)
    col=mixrgb(t,sclera,grade,1.,-623,764,'MULTIPLY')
    attr=newnode(t,'ShaderNodeAttribute',(-583,417));attr.attribute_name='Shadow of eyelid'
    edges=newnode(t,'ShaderNodeAttribute',(-593,115));edges.attribute_name='Corneal redness'
    red=edges.outputs['Fac']
    relief=newnode(t,'ShaderNodeTexCoord',(-2696,1547));relief.object=target
    noise=newnode(t,'ShaderNodeTexNoise',(-2252,1444))
    socket(noise,'Scale',7.671);socket(noise,'Detail',4.381);socket(noise,'Roughness',.543)
    socket(noise,'Distortion',1.36)
    t.links.new(relief.outputs['Object'],noise.inputs[0])
    fibre=shades(t,noise.outputs[0],[(.311,'a7a591'),(.507,'ebf2e8'),(.761,'e0e4ef')],-1897,1537)
    col=mixrgb(t,col,fibre,.753,-411,1286,'MULTIPLY')
    col=mixrgb(t,col,color('ae6d58'),red,-228,998)
    shade=mixrgb(t,col,attr.outputs['Fac'],1.,-207,733,'MULTIPLY')
    rad=ell(x,y,-.471,-.062,.119,.253,-1964,77)
    w=op('SUBTRACT',1.,rad,-1002,94);w.node.use_clamp=True
    shade=mixrgb(t,shade,color('5b6816'),w,-208,411,'ADD')
    # A softbox breaks up the high-frequency green reflections along the iris.
    u,v,_=loc(holder,-2519,-475)
    warp=op('MULTIPLY',v,.157,-2396,-1124)
    shaft=op('MULTIPLY',u,warp,-2172,-1158)
    u=op('ADD',u,shaft,-2111,-1403)
    wobble=op('MULTIPLY',noise.outputs[0],.429,-2073,-1591)
    v=op('ADD',v,wobble,-1879,-1434)
    u0=op('ABSOLUTE',u,0.,-2012,-491)
    v0=op('ABSOLUTE',v,0.,-2012,-708)
    u1=op('POWER',u0,7.7,-1816,-487)
    v1=op('POWER',v0,5.6,-1816,-714)
    d=op('ADD',u1,v1,-1609,-489)
    wing=op('MULTIPLY',d,.164,-1431,-513)
    bright=shades(t,wing,[(0.,'efffc4'),(.042,'c8e98c'),(.169,'96b46b'),(.314,'486f45'),(.581,'21332a'),(.923,'030709')],-1119,-486)
    stripe=op('MULTIPLY',u,24.391,-1558,-935)
    stripe=op('SINE',stripe,0.,-1331,-946)
    portion=op('MULTIPLY',stripe,.476,-1094,-933)
    portion=op('ADD',portion,.65,-911,-933)
    tubes=mixrgb(t,bright,portion,1.,-749,-448,'MULTIPLY')
    lighting=dyn('Reflection energy',np.clip((data[:,4]/193.)**2.71,.334,1.3),-675,-832)
    shine=mixrgb(t,tubes,lighting,1.,-453,-431,'MULTIPLY')
    spill=op('MULTIPLY',wing,.104,-737,-1245)
    bump=shades(t,spill,[(0.,'334824'),(.12,'1e2319'),(.33,'0b1711'),(.68,'020505'),(1.,'000001')],-541,-1215)
    final=mixrgb(t,shade,shine,1.,183,737,'ADD')
    final=mixrgb(t,final,bump,1.,432,532,'ADD')
    dark=mixrgb(t,final,(.237,.259,.286,1.),1.,826,839,'MULTIPLY')
    t.links.new(dark,bs.inputs['Base Color'])
    t.links.new(final,bs.inputs['Emission Color'])
    socket(bs,'Emission Strength',a.gain*.926)
    socket(bs,'Specular IOR Level',.013)
    socket(bs,'Coat Weight',.007)
    socket(bs,'Coat Roughness',.183)
    return m
