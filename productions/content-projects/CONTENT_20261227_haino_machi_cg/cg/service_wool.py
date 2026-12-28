"""Ribbed wet cuffs and rolled seams attached to the forearm bones."""
from cvplayer import *
from hall_wash import adjust,channel,regrade,dim,bounce,set_value
from atmos import variation,ramp,blend,vectorop
from counterlight import principal

def roll(s,suffix,inks,level):
    o=s.objects['Elastic • sleeve'+suffix]
    d=o.data
    assert len(d.vertices)==288 and len(o.vertex_groups)==2
    weights=[g.name for g in o.vertex_groups]
    assert all(len(v.groups)==1 and v.groups[0].group==1 and v.groups[0].weight>.999 for v in d.vertices)
    height=np.array([v.co.z for v in d.vertices]).reshape(-1,32).mean(1)
    assert abs(height[-1]-.541)<1.e-5
    H,W=49,216 if level>=7 else 214
    path=np.array([[.468,.04361],[.477,.04384],[.485,.04145],[.49,.03771],
            [.494,.0361],[.497,.0369],[.501,.03712],[.511,.03547],
            [.523,.03419],[.529,.03411],[.531,.03567],[.533,.03614],
            [.5344,.03607],[.536,.03552],[.538,.03452],[.5392,.03411],[.541,.03184]])
    z,r=curve(path[None],H)[0].T[:,:,None]
    phi=np.arange(W)[None]*pi2/W
    u=(z-.468)/.073
    angle=phi+.011*np.sin(2.81*phi+u*5.31)+.021*u
    ridge=np.cos(angle*46.)*.000553+np.cos(angle*92.)*.000087
    band=cyc(u,.279,.491)*cyc(u,.986,.912)
    swell=np.sin(phi*4.+2.8*u)*.00043+np.cos(phi*8.21-2.136*u)*.000167
    radius=r+band*(ridge+swell)
    radius-=.00051*cyc(u,.071,.293)*cyc(u,.954,.681)
    radius-=.00044*np.exp(-((z-.5303)/.00081)**2)
    radius+=.000316*np.exp(-((z-.5355)/.000673)**2)
    phase=.00063*np.sin(3.*phi+.15)+.00021*np.cos(8.*phi+u)
    h=z+phase*band
    coords=np.stack((radius*np.cos(phi),radius*np.sin(phi),h),-1)
    geo=bpy.data.meshes.new('Knit • turned tunnel')
    faces=walls(H,W,level<7)
    vertices=coords.reshape(-1,3)
    if level>=7:
        # Reduce the valence at the two hidden ends. Subdivision of one face
        # with over 200 edges forced an expensive limit-surface evaluation.
        for row,sign in ((0,-1),(H-1,1)):
            count=W;index=W*row
            local=[]
            for j in range(3):
                offset=len(vertices)
                q=vertices[index:index+count:2].copy()
                q[:,:2]*=.841 if j==0 else .674
                q[:,2]-=.000141*sign
                vertices=np.vstack([vertices,q])
                for i in range(count//2):
                    a=index+2*i;b=a+1;c=index+(2*i+2)%count
                    u=offset+i;g=offset+(i+1)%(count//2)
                    local.extend([(a,b,u),(b,c,g,u)])
                count//=2;index=offset
            local.append(tuple(range(index,index+count)))
            faces.extend(local if sign==1 else [tuple(reversed(q)) for q in local])
    geo.from_pydata(vertices,[],faces)
    for q in inks:geo.materials.append(q)
    ink=np.zeros(len(faces),np.int32)
    ink[:(H-1)*W]=np.where((h[:-1]>.5303)&(h[:-1]<.5319),1,
                   np.where((h[:-1]>.5337)&(h[:-1]<.5348),2,0)).ravel()
    geo.polygons.foreach_set('material_index',ink)
    geo.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
    geo.update()
    o.vertex_groups.clear()
    o.data=geo
    for name in weights:g=o.vertex_groups.new(name=name)
    g.add(list(range(len(vertices))),1.,'REPLACE')
    geo.update()
    for mod in o.modifiers:
        if mod.type=='SUBSURF':mod.levels=mod.render_levels=1

def knit(s,n,level):
    grey=mat('Cuff • rib knit','23292e',.818,.083,grain=.471,scale=1193,bump=.00037,glow=.008)
    edge=mat('Cuff • indigo binding','0e141a',.696,.074,grain=.438,scale=945,bump=.00021)
    rope=mat('Cuff • catching the light','3c4549',.871,.141,grain=.522,scale=1000,bump=.00031)
    for suffix in ('','.001'):roll(s,suffix,(grey,edge,rope),level)
    if level>=7:
        from knit_shadows import blend_hem
        blend_hem(s,n,level)
    b=principal(grey);socket(b,'Sheen Weight',.026);socket(b,'Sheen Roughness',.654)
    b=adjust('Indigo • woven jersey',(.913,.939,.942) if n==32 else (1.099,1.123,1.089),
             .83,.116,.009,.028,.0019)
    t=b.id_data
    for node in t.nodes:
        if node.type=='MIX_RGB' and abs(node.location.y+1276)<.01:node.inputs[0].default_value=.103
    q=newnode(t,'ShaderNodeTexCoord',(-3219,-4521)).outputs['Generated']
    loose=variation(t,q,43.174,3.226,.624,(-2843,-4446),.318)
    fine=variation(t,q,347.14,2.760,.498,(-2821,-4948),.637)
    # Give the darkest folds a gentle blue-grey return. Avoid the hard
    # alternating bands that made the ribs of the hood look rigid.
    mid=ramp(t,loose,[(.292,(.603,.612,.648)),(.431,(.913,.895,.894)),
                       (.541,(1.044,1.09,1.14)),(.71,(1.33,1.34,1.39))],(-2351,-4451))
    spots=ramp(t,fine,[(.236,(.461,.524,.541)),(.431,(.716,.74,.756)),
                       (.511,(1.121,1.162,1.177)),(.69,(1.571,1.559,1.521))],(-2334,-4911))
    grey=blend(t,mid,spots,.619,(-1914,-4571))
    z=b.inputs['Base Color']
    source=z.links[0].from_socket
    uniform=blend(t,source,'3a4246',.216,(-1519,-4337))
    surface=blend(t,uniform,grey,.694,(-1339,-4667),'MULTIPLY')
    t.links.new(surface,z)
    old=b.inputs['Normal']
    a=newnode(t,'ShaderNodeBump',(-1232,-4987))
    t.links.new(fine,a.inputs['Height'])
    if old.is_linked:t.links.new(old.links[0].from_socket,a.inputs['Normal'])
    socket(a,'Distance',.000419);socket(a,'Strength',.244)
    t.links.new(a.outputs['Normal'],old)
    # The original cuff is attached to the sleeve. Keep the fingers and
    # the contact surface of the palm unchanged.
    b=adjust('Palm • cotton twill',(1.18,1.226,1.18),.663,.233,.004,.063)
    t=b.id_data
    tc=newnode(t,'ShaderNodeTexCoord',(-2676,-1762))
    grain=variation(t,tc.outputs['Generated'],117.38,2.64,.521,(-2236,-1649),.338)
    flake=ramp(t,grain,[(.283,(.218,.249,.272)),(.486,(.854,.783,.822)),(.715,(2.14,2.19,2.26))],(-1841,-1732))
    regrade(t,b.inputs['Base Color'],flake,(-1481,-1637),.926)
    adjust('Worn glove',(1.21,1.248,1.321),.793,.144,.0,.026)
    adjust('Temperature • fingertips',(1.286,1.324,1.511),.618,.231)
    adjust('Hood • wet piping',(.531,.621,.688),.683,.137,.004)
    if n==31:
        bounce(s,'Sleeve • over the shallow pool',(-.264,-.081,1.731),(-.093,-.291,.72),'dff2ff',15.94,.261,(3,4),1.475,.511)
        bounce(s,'Sole • worn edges',(.077,-.988,.458),(.019,-.22,.097),'a8d8f1',7.631,.167,(6,),.411,.711)
        bounce(s,'Water along the lower leg',(-.046,-.947,.556),(.18,-.241,.294),'8ad3e7',6.658,.347,(6,7),.682,.671)
        for name in ['Toe • woven panel','Quarter • stitched','Nubuck • charcoal']:
            adjust(name,(.78,.824,.866),.386,.273,.001,.01,.253)
        adjust('Ankle • wet',(2.113,2.245,2.269),.763,.161,.055)
    else:
        dim(s,[('Pipes above the shooting arm',.768),('Rise of the left arm',.68),
                  ('The light under the raised arm',.917),('Thin light • coming through',.832)])
        bounce(s,'Top of the damp sleeve',(.228,-.08,1.927),(.024,-.268,.796),'b1d8f3',16.44,.201,(3,4),1.558,.792)
        bounce(s,'Seam at the leading wrist',(-.372,-1.198,1.31),(-.068,-.44,.874),'bcd3df',5.549,.218,(4,8),.611,.766)
        adjust('Charcoal • brushed cotton',(.761,.788,.82),.894,.084,.001,.006,.0)
        for k in ['Toe • woven panel','Quarter • stitched','Nubuck • charcoal']:
            adjust(k,(.782,.767,.771),.617,.207,.0,.01,.081)
