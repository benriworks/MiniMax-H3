"""Lip contact and a curved upper dental arcade, sitting behind the animated rim."""
from cvplayer import *
def mouth(a):
    curve0=curve(a.live[:,TOP],101)
    curve1=curve(a.live[:,BOTTOM],101)
    # Recess the teeth behind the articulated lip line. The incisors are short,
    # gently convex, and shade progressively towards the corners of the mouth.
    x=np.linspace(0,1,101)
    up=a.camera(curve0)
    dn=a.camera(curve1)
    contour=up*.71+dn*.29
    offset=norm(a.proj[:,2,:3])
    material=[]
    for i,c in enumerate(['67534f','564144','3c2b28','332527']):
        if a.doctor:
            c=(['a49671','a39063','79684d','715d48'] if a.n==28 else ['b0a391','a89882','8d7d70','645147'] if a.n==30 else ['626653','524e47','3c3c31','33342b'])[i]
        elif a.n==18:c=['333034','2b2628','241c1b','201717'][i]
        elif a.n==22:c=['696775','605960','4d474f','3f2d3a'][i]
        shader=mat('Enamel • '+str(i),c,.417,.047,glow=a.gain*(.352 if a.n==22 else .63))
        socket(next(g for g in shader.node_tree.nodes if g.type=='BSDF_PRINCIPLED'),'Specular IOR Level',.119)
        material.append(shader)
    black=mat('Occluded mouth','1a1014',.738)
    full=[];faces=[];mid=[]
    boundaries=[.09,.16,.243,.349,.497,.65,.757,.848,.91]
    upper=.149 if a.n==18 else .762 if a.n==22 else .529 if a.n==7 else .647 if a.n==28 else .756 if a.n==30 else .382 if a.doctor else .63
    for idx,(left,right) in enumerate(zip(boundaries,boundaries[1:])):
        g=3-idx if idx<4 else idx-4
        trim=(right-left)*.033
        # Joint at crown. Contract the sides slightly near the biting edge.
        w=9
        t=np.linspace(0,1,w)
        h=np.array([-.0014,-.0001,0,.00071,.0016,.00211,.00234])
        arr=[]
        for k,phi in enumerate([-.16,-.024,.078,.348,.67,.891,1.]):
            pol=(t-.5)*2
            q=(t-.5)*(1-.026*phi-.071*phi**6)
            at=(left+right)*.5+q*(right-left-trim)
            u=at*100;ids=u.astype(int);prop=(u-ids)[None,:,None]
            c=up[:,ids]*(1-prop)+up[:,ids+1]*prop
            d=dn[:,ids]*(1-prop)+dn[:,ids+1]*prop
            gap=norm((d-c)[:,:,:2])
            ratio=(upper-.114*g+.031*(idx%2)-.073*pol**4)*phi
            if a.n in (28,30):
                ratio=(upper-.071*g+.013*(idx%2)-.081*pol**4)*phi
                ratio*=1.+.041*sin(idx*1.31-.324)
            else:ratio*=1.0+.21*sin(idx*1.31-.324)
            F=c+(d-c)*ratio[None,:,None]
            F[:,:,1]-=offset[:,None]*.00026*(phi+.21)*(1.+.374*pol)
            F[:,:,2]+=offset[:,None]*(.00116+.00085*pol**2+.00091*(phi-.61)**2)
            arr.append(F)
        ids=grid(w,len(arr))
        count=len(full)*len(arr)*w
        faces.extend([tuple(int(v)+count for v in p) for p in ids])
        mid.extend([g]*len(ids))
        full.append(transform(a.undone,np.stack(arr,axis=1).reshape(a.N,-1,3)))
    teeth=surface('Enamel • arc',np.concatenate(full,axis=1),faces,material,a.skull,mid=mid,level=1)
    # The upper lip shadows the enamel. Side-to-side irregularities in the
    # contacts keep the dental row from reading as evenly spaced white blocks.
    for shader in material:
        t=shader.node_tree;bs=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED')
        rgb=bs.inputs['Base Color'].default_value[:]
        attr=newnode(t,'ShaderNodeAttribute',(-518,684));attr.attribute_name='Bite shadow'
        mult=newnode(t,'ShaderNodeMixRGB',(-201,533));mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1.
        t.links.new(attr.outputs['Fac'],mult.inputs[1]);mult.inputs[2].default_value=rgb
        t.links.new(mult.outputs[0],bs.inputs['Base Color']);t.links.new(mult.outputs[0],bs.inputs['Emission Color'])
    v=teeth.data.attributes.new(name='Bite shadow',type='FLOAT',domain='POINT')
    cover=np.outer([.07,.23,.539,.973,1.12,.87,.58],[.451,.739,.946,1.018,.991,.947,.863,.765,.351])
    v.data.foreach_set('value',np.float32(np.tile(cover.ravel(),len(full))))
    for shader in material:
        if a.doctor:
            v=a.silver['enamel'][:,2]
            kern=np.exp(-.5*(np.subtract.outer(a.age,a.age)/1.094)**2)
            light=(kern/kern.sum(1,keepdims=True))@v
            val=teeth.data.materials[material.index(shader)]
            shade=next(g for g in val.node_tree.nodes if g.type=='BSDF_PRINCIPLED')
            energy=shade.inputs['Emission Strength']
            for f in a.age:
                energy.default_value=a.gain*(.027+min(.676,float(light[f-1]/201.)**1.88))
                if a.n==30:energy.default_value*=1.219
                key(energy,int(f),'default_value')
    mouthshade=up[:,None]*(1.-np.linspace(0,1,5)[None,:,None,None])+dn[:,None]*np.linspace(0,1,5)[None,:,None,None]
    mouthshade[:,:,:,2]+=.0034*offset[:,None,None]
    surface('Oral cavity',transform(a.undone,mouthshade.reshape(a.N,-1,3)),grid(101,5),black,a.skull)
