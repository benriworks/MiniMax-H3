"""Fit changing window reflections to the corneal material in C35."""
from cvplayer import *
from ocular import arithmetic,mixrgb

def spots(s,i,track,shot=35):
    tag='RL'[i]
    ob=s.objects['Sclera and cornea • '+tag]
    t=ob.material_slots[0].material.node_tree
    xy=next(q for q in t.nodes if q.bl_idname=='ShaderNodeSeparateXYZ')
    first=next(k for k in t.nodes if k.type=='MIX_RGB' and abs(k.location.x+146)<1)
    last=next(k for k in t.nodes if k.type=='MIX_RGB' and abs(k.location.x-89)<1)
    prev=first.inputs[1].links[0].from_socket
    pins=[e.to_socket for e in last.outputs[0].links]
    for j in range(3):
        # The original highlights are measured in the frame plane. The shader
        # receives coordinates on the curved cornea in local limbus radii.
        y=-2031-j*1127
        x0=-2098
        q=track[:,j]
        scale=np.array([1.034 if not i else 1.11,1.,1.86,1.909])
        a=np.copy(q)
        a[:,0:4]*=scale
        a[:,1]-=np.interp(np.arange(120),[0,23,48,68,119],[.032,.028,.061,.087,.066])
        a[:,2:4]=np.clip(a[:,2:4],.062,.197)
        a[:,4]=1.638*(np.clip(a[:,4]/220.,0.,1.15)**1.94)
        if shot==35:a[24:46,4]=0.
        elif shot==32:
            a=np.copy(q)
            a[:,:2]*=np.array([1.021,.956])
            a[:,1]-=.039
            a[:,2:4]=np.clip(a[:,2:4]*2.016,.037,.224)
            a[:,4]=1.936*np.clip(q[:,4]/218.,0.,.94)**1.793
            a[7:13,4]=0.
        else:raise ValueError(shot)
        values=[]
        for k,what in enumerate(('horizontal','vertical','width','height','gain')):
            val=newnode(t,'ShaderNodeValue',(x0,y-k*168))
            val.label=f'Window {j+1} • {what}'
            pin=val.outputs[0]
            for f,value in enumerate(a[:,k],1):
                pin.default_value=float(value)
                key(pin,f,'default_value')
            values.append(pin)
        sides=[]
        for k in range(2):
            delta=arithmetic(t,'SUBTRACT',xy.outputs[k],values[k],x0+302,y-342*k)
            delta=arithmetic(t,'DIVIDE',delta,values[k+2],x0+518,y-342*k)
            sides.append(arithmetic(t,'MULTIPLY',delta,delta,x0+746,y-342*k))
        sq=arithmetic(t,'ADD',*sides,x0+961,y-132)
        ring=arithmetic(t,'SUBTRACT',1.,sq,x0+1136,y-211)
        ring.node.use_clamp=True
        gain=arithmetic(t,'MULTIPLY',ring,values[4],x0+1314,y-367)
        col=('dbe1d9','e2ede9','bbf6e4')[j]
        if i:col=('c5d5d2','b8e5e3','91cdce')[j]
        if shot==32:col=('fff1dd','d5ddd5','b7e5e9')[j]
        spot=mixrgb(t,color(col),gain,1.,x0+1567,y-263,'MULTIPLY')
        prev=mixrgb(t,prev,spot,1.,x0+1798,y-175,'ADD')
    for pin in pins:t.links.new(prev,pin)



def sheen(s,i,light,width):
    # Alter the radii of the tubes and leave their rays of attachment intact.
    # Use a small persistent base to keep the liquid continuous.
    for j,name in enumerate(['Track of moisture','Track • edge light']):
        layers=[o for o in s.objects if o.name==name or o.name.startswith(name+'.')]
        layers.sort(key=lambda o:o.name)
        ob=layers[i]
        keys=ob.data.shape_keys.key_blocks
        geometry=np.empty((46,5 if j else 6,3),'f')
        arc=np.arange(46.)
        ceiling=.831+.169*np.cos(arc*.476-i*.356)
        for f,b in enumerate(keys):
            b.data.foreach_get('co',geometry.ravel())
            mid=geometry.mean(1,keepdims=True)
            fresh=(.937+.217*cyc(f,44.,64.))
            broken=.572+.428*np.cos(arc*.896+.131*f+.72*i)**2
            weight=.36+.81*light[f]+.125*np.clip(width[f],0.,3.)
            if j:
                size=(.067+.31*weight+.855*light[f])*ceiling*broken*fresh
                if i:size+=.201*cyc(f,45.,69.)*broken
            else:
                size=(.556+.927*weight)*ceiling*(.777+.223*broken)*fresh
                if i:size+=.314
            new=mid+(geometry-mid)*size[:,None,None]
            b.data.foreach_set('co',np.asarray(new,'f').ravel())
            if f==0:ob.data.vertices.foreach_set('co',np.asarray(new,'f').ravel())
        ob.data.update()
    for name,scale in [('Tear • meniscus',.658),('Reflection in the drop',.906)]:
        mat0=bpy.data.materials[name]
        b=next(q for q in mat0.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
        if i==0:
            socket(b,'Emission Strength',b.inputs['Emission Strength'].default_value*scale)
            if 'meniscus' in name:
                socket(b,'Alpha',.169)
                socket(b,'Roughness',.184)
                socket(b,'Coat Weight',.414)
def fit(s,version):
    src=DATA/'window_track_35.npz'
    data=np.load(src)
    s['C35 lights']=sha(src)
    for j in range(2):
        spots(s,j,data['reflections'][:,j])
        sheen(s,j,data['light'][:,j],data['width'][:,j])
