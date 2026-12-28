"""The close-up of the two hands: a recessed armhole, relief at the cuff,
two rows of stitching and the warm light coming through the storage doors.
"""
from weight_of_news import *

def piping(s):
    for i,side in enumerate('RL'):
        o=s.objects['Sleeve • '+side]
        v=np.empty((123,76,3),'f')
        o.data.vertices.foreach_get('co',v.ravel())
        attr=o.data.attributes['Compression in the weave']
        shade=np.empty((123,76),'f')
        attr.data.foreach_get('value',shade.ravel())
        x,y,z=v.transpose(2,0,1)
        u=np.arange(123)[:,None]
        t=np.arange(76)[None,:]*pi2/76.
        a=t if i==0 else pi-t
        # The topstitch reaches its lowest point where the biceps turns
        # towards the breast. The inside edge disappears under the torso.
        radius=np.sqrt(x*x+y*y)
        course=31.948+9.31*np.cos(a-.831)+.977*np.cos(2.*a+.77*i)
        groove=u-course
        axis=1.338-.02631*(u-30.)-.123*np.sin((u-37.)*.156)
        gap=(np.sin((a-axis)*.5)*2.)
        d=cyc(u,12.7,21.)*cyc(u,47.,39.)
        fold=d*np.exp(-(gap/.105)**2)
        bolster=d*np.exp(-((gap-.198)/.142)**2)
        shift=-.0081*fold+.00431*bolster
        shift-=.00324*np.exp(-(groove/.682)**2)
        shift+=.00277*np.exp(-((groove-1.571)/1.184)**2)
        ripple=u-course-3.-1.451*np.sin(a*2+.821)
        shift-=.00371*np.exp(-(ripple/1.242)**2)*d
        # A few pinches meet at the junction of the shoulder and elbow.
        shade*=1.-.724*fold+.191*bolster
        shade*=1.-.713*np.exp(-(groove/.88)**2)
        shade*=1.+.296*np.exp(-((groove-1.137)/.9834)**2)-.363*np.exp(-(ripple/1.272)**2)
        for k in range(3):
            bottom=course+5.84+4.87*k+2.27*np.cos(a*2.+3.84*k+i)
            weight=.29+.713*cyc(np.sin(a+.46*k),-.15,.572)
            ridge=np.exp(-((u-bottom)/(1.162+.264*k))**2)*weight
            crest=np.exp(-((u-bottom+1.812)/1.271)**2)*weight
            shift+=.0036*crest-.00498*ridge
            shade*=1.-.379*ridge+.263*crest
        v[:,:,:2]*=(1.+shift/np.maximum(.019,radius))[:,:,None]
        o.data.vertices.foreach_set('co',v.ravel())
        attr.data.foreach_set('value',np.clip(shade,.127,1.551).astype('f').ravel())
        o.data.update()
        # Reuse the three armature bindings in the fitting file, with a new
        # smooth centre line from the deformed sleeve control grid.
        for num,(h,r,ink) in enumerate([(0.,.001297,'151c22'),(.435,.00067,'2f3539'),(-.483,.000561,'34383e')]):
            n=3*i+num
            edge=s.objects['Inset seam • shoulder'+(f'.{n:03}' if n else '')]
            assert len(edge.data.vertices)==76*7
            j=np.arange(76)
            row=course[0]+h
            k=row.astype(int)
            p=v[k,j]+(v[k+1,j]-v[k,j])*(row-k)[:,None]
            ax=unitv(np.roll(p,-1,axis=0)-np.roll(p,1,axis=0))
            normal=unitv(np.cross(ax,v[k+1,j]-v[k,j]))
            normal*=np.where(np.sum(normal[:,:2]*p[:,:2],-1,keepdims=True)<0.,-1.,1.)
            lateral=unitv(np.cross(normal,ax))
            p=p+(.000634+r*.643)*normal
            d=np.arange(7)[None,:,None]*pi2/7.
            pos=p[:,None]+r*(normal[:,None]*np.cos(d)+lateral[:,None]*np.sin(d))
            edge.data.vertices.foreach_set('co',np.float32(pos).ravel())
            edge.data.update()
            m=mat('Felled seam '+side+str(num),ink,.816,grain=.446,scale=636.,bump=.000193,luster=.0177)
            edge.data.materials[0]=m
            edge.hide_render=False
            edge.hide_viewport=False
        cuff=s.objects['Cotton sleeve • '+side]
        for data in [cuff.data.vertices]+[k.data for k in cuff.data.shape_keys.key_blocks]:
            p=np.empty((21,192,3),'f')
            data.foreach_get('co',p.ravel())
            u=np.arange(len(p))[:,None]
            a=np.arange(192)[None,:]*pi2/192.
            center=p.mean(1,keepdims=True)
            ridge=.038*np.exp(-((u-3.4)/1.142)**2)-.0359*np.exp(-((u-6.31)/.94)**2)
            band=.0179*np.exp(-((u-13.4)/1.4)**2)+.0118*np.sin(5.*a+.337*u)
            p[:]+=(p-center)*(ridge+band)[:,:,None]
            data.foreach_set('co',p.ravel())
        cuff.data.update()
        wrist=cuff.data.materials[0].copy()
        wrist.name='Heather at the wrist '+side
        cuff.data.materials[0]=wrist
        rib=channel(wrist.name)
        regrade(rib.id_data,rib.inputs['Base Color'],(.985,.972,.943),(505,-277))
        socket(rib,'Sheen Weight',.106)
        socket(rib,'Sheen Roughness',.492)
        socket(rib,'Roughness',.854)

def dusk(s):
    lights=('Day • top strip','Day • far shoulder','Day • ceiling reflection','Day • frame','Day • lower bounce')
    for lamp,factor in zip(lights,(.849,.854,.62,1.26,.601)):
        item=s.objects[lamp]
        item.data.energy*=factor
    # The brightest sliver on a wet cheek is barely a millimetre wide.
    # Attach the reflection to the two drops instead of boosting the whole face.
    for item in s.objects:
        if item.name.startswith(('Lower window','Thin catchlight')):
            item.delta_scale*=1.29
            item.delta_location.y-=.00028
        if item.name.startswith('Rounded tear'):item.delta_scale*=1.086
    def brush(n,loc,aim,tone,power,width,targets):
        lamp=area(n,loc,aim,tone,power,width)
        coll=bpy.data.collections.new(n+' • receivers')
        for ob in list(s.objects):
            if not ob.hide_render and ob.name.startswith(targets):coll.objects.link(ob)
        assert len(coll.objects)
        lamp.light_linking.receiver_collection=coll
        return lamp
    # A narrow diagonal strip picks out the right half of the forehead and
    # the separate fibres over the parting. Another warms the lifted fingers.
    hair=brush('Skylight • parting',(-.297,-.548,1.42),(-.05,-.174,.826),'c5d8df',4.37,.387,
             ('Fringe • ','Tuft •','Parting','Root •','Occipital','Fitted hairline'))
    hair.data.shape='RECTANGLE';hair.data.size_y=.116
    bounce=brush('From the landing • reflected',(.564,-.811,.682),(.11,-.34,.431),'f7ede4',1.213,.443,
             ('Hand • L','Cotton sleeve • L','Ankle'))
    for f,g in [(1,1.048),(79,1.329),(99,1.276),(105,.876),(113,.416),(120,.396)]:
        bounce.data.energy=g;key(bounce.data,f,'energy')
    for name,factor in [('Brushed cotton • warm grey',(1.14,1.16,1.18)),('Nail • pearl',(1.057,1.033,1.023)),
                        ('Fine rib knit',(.936,.936,.951)),('Raised seam • hem',(.781,.74,.736)),
                        ('Quilted canvas • frayed',(1.26,1.239,1.227)),('Quilted canvas • inner fold',(1.49,1.471,1.463))]:
        bs=channel(name)
        regrade(bs.id_data,bs.inputs['Base Color'],factor,(1021,-2163))
    for j,label in enumerate('RL'):
        o=s.objects['Hand • '+label]
        p=np.empty((len(o.data.vertices),3),'f')
        o.data.vertices.foreach_get('co',p.ravel())
        x,y,z=(p*1000.).T
        v=np.empty(len(p),'f');o.data.attributes['Road dust'].data.foreach_get('value',v)
        shade=np.exp(-((x-7.+1.8*j)/2.43)**2-((y+38.)/2.68)**2)*cyc(z,4.,14.)
        grain=.5+.3*np.sin(x*1.37-y*.457)*np.cos(y*.816+z*.235)+.2*np.sin(x*.644+y*1.08)
        v[:]=np.clip(.982*v+.162*grain+(.91-.493*j)*shade,.0,.966)
        o.data.attributes['Road dust'].data.foreach_set('value',v)
        o.data.update()
def execute(s):
    piping(s)
    with group('Reflectors • locker'):
        dusk(s)
