"""Bind a corrective garment in the leg's rest coordinates. No playback script."""
from cvplayer import *
from balance_set import soft_contact

def garment(s,n,style):
    file=DATA/f'trouser_{style}.npz'
    a=np.load(file)
    assert s['Footfalls']==sha(DATA/('balance_fit_'+str(a['match'])+'.npz'))
    assert str(a['source'])==sha(MASTER)
    press=soft_contact(True)
    tagged=[]
    seam=mat('Double lock • indigo','161e26' if n==31 else '17232c',.758,grain=.43,scale=369,bump=.000282,luster=.012)
    for c in 'LR':
        coat=s.objects['Cargo trousers • '+c]
        ctrl=coat.modifiers[0].object
        indigo=coat.data.materials[0]
        target=a['b'+str(n)+c]
        frames,height,width,_=target.shape
        target=target.reshape(frames,-1,3)
        assert frames==120
        faces=grid(width,height,True)
        tags=((a['seam'][:-1]>.6)&(a['rows'][:-1,None]>25.)&(a['rows'][:-1,None]<701.)).ravel().astype(int)
        d=bpy.data.meshes.new('Folded cotton • '+c)
        d.from_pydata(target[0],[],faces)
        for v in (indigo,seam):d.materials.append(v)
        d.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
        d.polygons.foreach_set('material_index',tags.astype(np.int32))
        ret=d.attributes.new('Distance from hip','FLOAT','POINT')
        ret.data.foreach_set('value',np.float32(np.repeat(a['rows']*.001,width)))
        d.update()
        coat.data=d
        coat.vertex_groups.clear()
        g=[coat.vertex_groups.new(name=part+'.'+c) for part in ('Thigh','Shin')]
        for i,z in enumerate(a['rows']*.001):
            w=float(cyc(z,.315,.489))
            row=list(range(width*i,width*i+width))
            if w<1.:g[0].add(row,1.-w,'REPLACE')
            if w>0.:g[1].add(row,w,'REPLACE')
        assert coat.modifiers[0].type=='ARMATURE' and ctrl and coat.modifiers[0].use_deform_preserve_volume
        morph(coat,target)
        coat.modifiers[-1].node_group=press
        tagged.append((coat,a['p'+str(n)+c].reshape(frames,-1,3)))
    for o,_ in tagged:
        for m in list(o.modifiers)[1:]:m.show_viewport=False
    dg=bpy.context.evaluated_depsgraph_get()
    mx=0.
    for i in [1,11,27,33,48,73,107,120]:
        s.frame_set(i)
        for o,t in tagged:
            obj=o.evaluated_get(dg)
            v=np.zeros_like(t[0])
            obj.data.vertices.foreach_get('co',v.ravel())
            errors=norm(v-t[i-1])*1000.
            mx=max(mx,errors.max())
            if i in (1,48):print('DRAPE',n,o.name,len(v),i,np.round(np.percentile(errors,[50,95,100]),4),flush=True)
    for o,_ in tagged:
        for m in list(o.modifiers)[1:]:m.show_viewport=True
    s.frame_set(1)
    s['Knee folds']=sha(file)
    print('BIND',n,round(mx,5),flush=True)
    assert mx<.027


def shoulder(s,n,style):
    file=DATA/f'knit_{style}.npz'
    a=np.load(file)
    assert s['Knee folds']==str(a['sha'])
    coat=s.objects['Sweatshirt']
    p=a['v'+str(n)]
    frames,h,w,_=p.shape
    old=list(coat.data.materials)
    assert len(old)==2 and not coat.data.shape_keys
    d=bpy.data.meshes.new('Pooled cotton • gathered at the waist')
    faces=grid(w,h,True)+[tuple(reversed(range(w))),tuple(range((h-1)*w,h*w))]
    d.from_pydata(p[0].reshape(-1,3),[],faces)
    d.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    for m in old:d.materials.append(m)
    tag=np.zeros(len(faces),'i');tag[:12*w]=1
    d.polygons.foreach_set('material_index',tag)
    d.update()
    coat.data=d
    coat.modifiers[0].levels=1;coat.modifiers[0].render_levels=1
    morph(coat,p.reshape(frames,-1,3))
    s['Compression at the waist']=sha(file)
    s.frame_set(1)
