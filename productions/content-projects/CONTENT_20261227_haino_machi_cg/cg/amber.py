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
        sx=.482-.201*ease(t,53,93)
        sy=np.clip(data[k,5]/(2.*radius[k]),.036,.169)*.939
        co=(co[0],co[1]+.0286,co[2])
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
               (.399,'0c1a17'),(.427,'17241e'),(.457,'1a3332'),(.479,'3e5845'),(.511,'80976c'),
               (.558,'c1d783'),(.635,'d6f38b'),(.709,'c4e29d'),(.842,'a3c1ac'),(.983,'a1bea5')],-1034,835)
    grade=dyn('Ambient green',np.clip((density/196.)**3.14,.453,1.437),-1196,451)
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
    col=mixrgb(t,col,fibre,.397,-411,1286,'MULTIPLY')
    col=mixrgb(t,col,color('ae7565'),red,-228,998)
    shade=mixrgb(t,col,attr.outputs['Fac'],1.,-207,733,'MULTIPLY')
    # Break up the thin second reflection under the bright strip with
    # tiny radial variations fixed in the iris rather than fixed on screen.
    rad=ell(x,y,-.418,-.118,.183,.317,-1964,77)
    w=op('SUBTRACT',1.,rad,-1002,94);w.node.use_clamp=True
    fibres=op('MULTIPLY',x,31.8,-1868,-1673)
    fibres=op('ADD',fibres,op('MULTIPLY',y,6.72,-1696,-1856),-1459,-1582)
    ripple=op('MULTIPLY',op('SINE',fibres,0.,-1297,-1596),.264,-1097,-1599)
    w=op('MULTIPLY',w,op('ADD',ripple,.921,-871,-1590),-541,-1511)
    shade=mixrgb(t,shade,color('586916'),w,-208,411,'ADD')
    # A softbox breaks up the high-frequency green reflections along the iris.
    u,v,_=loc(holder,-2519,-475)
    warp=op('MULTIPLY',v,-.174,-2396,-1124)
    shaft=op('MULTIPLY',u,warp,-2172,-1158)
    u=op('ADD',u,shaft,-2111,-1403)
    wobble=op('MULTIPLY',noise.outputs[0],.738,-2073,-1591)
    v=op('ADD',v,wobble,-1879,-1434)
    v=op('ADD',v,op('MULTIPLY',op('MULTIPLY',u,u,-2251,-1439),.213,-2022,-1547),-1772,-1614)
    u0=op('ABSOLUTE',u,0.,-2012,-491)
    v0=op('ABSOLUTE',v,0.,-2012,-708)
    u1=op('POWER',u0,7.7,-1816,-487)
    v1=op('POWER',v0,5.6,-1816,-714)
    d=op('ADD',u1,v1,-1609,-489)
    wing=op('MULTIPLY',d,.164,-1431,-513)
    bright=shades(t,wing,[(0.,'e6eec6'),(.042,'c3e5b4'),(.169,'96b46b'),(.314,'486f45'),(.581,'21332a'),(.923,'030709')],-1119,-486)
    stripe=op('MULTIPLY',u,22.174,-1558,-935)
    stripe=op('SINE',stripe,0.,-1331,-946)
    portion=op('MULTIPLY',stripe,.347,-1094,-933)
    portion=op('ADD',portion,.674,-911,-933)
    tubes=mixrgb(t,bright,portion,1.,-749,-448,'MULTIPLY')
    lighting=dyn('Reflection energy',np.clip((data[:,4]/203.)**2.71,.334,1.3),-675,-832)
    shine=mixrgb(t,tubes,lighting,1.,-453,-431,'MULTIPLY')
    spill=op('MULTIPLY',wing,.104,-737,-1245)
    bump=shades(t,spill,[(0.,'334824'),(.12,'1e2319'),(.33,'0b1711'),(.68,'020505'),(1.,'000001')],-541,-1215)
    final=mixrgb(t,shade,shine,1.,183,737,'ADD')
    final=mixrgb(t,final,bump,1.,432,532,'ADD')
    dark=mixrgb(t,final,(.237,.259,.286,1.),1.,826,839,'MULTIPLY')
    t.links.new(dark,bs.inputs['Base Color'])
    t.links.new(final,bs.inputs['Emission Color'])
    socket(bs,'Emission Strength',a.gain*.876)
    socket(bs,'Specular IOR Level',.013)
    socket(bs,'Coat Weight',.007)
    socket(bs,'Coat Roughness',.183)
    return m

def aperture(a,v):
    """Fit the opening to the reflected strip when the gaze goes up.

    The original reference at frames 11-41 shows much more of the lower
    sclera while the upper eyelid clears the iris. The reaction then tightens
    both canthi. Propagate the displacement across the edge, not the skull.
    """
    frame=a.age
    rise=cyc(frame,6.,16.)*cyc(frame,48.,22.)
    resolve=cyc(frame,52.,81.)
    right=cyc(frame,6.,12.)*cyc(frame,19.,16.)
    left=cyc(frame,19.,26.)*cyc(frame,44.,35.)
    for j,(up,lo) in enumerate(EYES):
        prev=v.copy()
        for k,line in enumerate((up,lo)):
            P=prev[:,line]
            cam=a.camera(P)
            xy=a.project(P)
            u=np.linspace(0.,1.,len(line))[None]
            arc=np.sin(np.pi*u)
            # Compress the temporal corner and make the medial corner slightly
            # deeper. The leading eyelid separates from the dark lash margin.
            dx=cyc(u,.317,.0)*(9.31+rise[:,None]*14.+resolve[:,None]*9.91)-cyc(u,.697,.998)*2.24
            dy=arc*(.62+.38*cyc(u,.09,.46))
            xy[:,:,0]+=dx*(1.-2.*j)
            uv=xy[:,:,1]
            margin=(2.1*j+2.9)*(-rise+left*.397-right*.717)
            if k==0:
                uv-=dy*(1.72+18.7*rise[:,None]+3.1*left[:,None]-4.719*resolve[:,None])
                uv-=np.sin(np.pi*u**1.573)*cyc(frame,64.,19.)[:,None]*2.97
                uv[:,1:-1]+=.252*(uv[:,2:]+uv[:,:-2]-2.*uv[:,1:-1])
            else:
                uv+=dy*(1.3-1.83*rise[:,None]+3.438*resolve[:,None])
            uv+=margin[:,None]*dy
            v[:,line]=a.unproject(xy,cam[:,:,2])
        # The fitted dark spot is biased towards the shadow of the top lid.
        # Keep the independent optical reflection fixed at its measured position.
        a.iris[:,j,1]-=2.3+rise*6.039+left*j*3.96-5.173*left+6.89*resolve*cyc(frame,113.,89.)
        a.iris[:,j,0]+=1.1-1.477*j+5.71*left
