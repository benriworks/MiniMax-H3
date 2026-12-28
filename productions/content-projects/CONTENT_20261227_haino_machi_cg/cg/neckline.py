"""Ease the seated actor's neck, nape and lapels together at the last words."""
from cvplayer import *
def readco(block):
    z=np.empty((len(block),3),np.float32)
    block.foreach_get('co',z.ravel())
    return z
def writeco(block,z):
    block.foreach_set('co',np.ascontiguousarray(z,dtype=np.float32).ravel())

def anatomy(s):
    close=Set.shot==34
    neck=s.objects['Neck • sternomastoid']
    # Taper into the base of the head. Preserve the original top of the insert.
    # The sternomastoid is attached under the ear and descends to the sternum.
    # Warm folds compress on the near side of the tilted head. The front of the
    # throat picks up a little green bounce from the display.
    cols=115
    rows=47
    keys=neck.data.shape_keys.key_blocks
    for i,k in enumerate(keys):
        xyz=readco(k.data).reshape(rows,cols,3)
        x,y,z=xyz.transpose(2,0,1)
        centre=xyz.mean(axis=1)
        u=np.arctan2(x-centre[:,0:1],centre[:,1:2]-y)
        t=np.linspace(0,1,rows)[:,None]
        front=cyc(np.cos(u),-.24,.48)
        fade=cyc(t,.73,.43)*cyc(t,.01,.198)*front
        if close:
            # Let the extra length of visible throat fall inside the crew neck.
            lower=cyc(z,.52,.465)
            x*=1.-.194*lower
            y+=.0182*cyc(z,.522,.459)*front
            y+=.0103*cyc(t,.821,.477)
            x-=.00746*cyc(t,.824,.498)
        else:
            x*=1.-.148*cyc(t,.76,.29)
            x+=.0061*cyc(t,.759,.372)
            y+=.00767*cyc(t,.772,.548)*front
        # Paired raised strands, the thyroid cartilage and the two soft folds
        # at the base of the throat. Drift is driven by the changing surface.
        def bell(dist,width):return np.exp(-np.square(dist/width))
        q=np.abs(u+.017)-(.14+.885*t)
        q-=.042*np.sin(t*7.-u)
        joint=.00731*bell(q,.105)+.00209*bell(q-.125,.115)
        joint-=.00456*bell(q+.165,.104)+.00373*bell(q-.246,.105)
        tube=.00527*bell(u+.03,.173)*bell(t-.45,.102)
        fold=t+.031*np.cos(3.13*u+1.12)+.017*np.cos(6.*u-2.)
        skin=.00211*bell(fold-.403,.034)-.00308*bell(fold-.431,.021)
        skin+=.00248*bell(fold-.282,.031)-.00261*bell(fold-.315,.022)
        press=cyc(i/max(1,len(keys)-1),.676,.941)
        shift=fade*(joint+tube+skin*(1.+.632*press))
        x+=shift*np.sin(u)
        y-=shift*np.cos(u)
        if i==0:writeco(neck.data.vertices,xyz)
        writeco(k.data,xyz)
    neck.data.update()
    a=neck.data.attributes['Submental shadow']
    co=readco(keys[0].data).reshape(rows,cols,3)
    rel=co-co.mean(axis=1,keepdims=True)
    u=np.arctan2(rel[:,:,0],-rel[:,:,1])
    t=np.linspace(0,1,rows)[:,None]
    groove=np.abs(u+.017)-(.14+.885*t)-.042*np.sin(t*7.-u)
    wrinkle=t+.031*np.cos(3.13*u+1.12)+.017*np.cos(6.*u-2.)
    shadow=.606+.831*cyc(t,.626,.325)
    shadow=shadow*(.91-.33*bell(groove+.171,.095)+.29*bell(groove,.122)-.26*bell(groove-.224,.154))
    shadow*=1.-.184*bell(wrinkle-.427,.024)-.17*bell(wrinkle-.313,.022)+.104*np.sin(14.*u+5.34*t)
    shadow*=.83+.185*cyc(-u,-.7,1.3)
    a.data.foreach_set('value',np.float32(shadow).ravel())
    nt=neck.active_material.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    for slot in ['Base Color','Emission Color']:
        src=bs.inputs[slot].links[0].from_socket
        hue=newnode(nt,'ShaderNodeMixRGB',(-83,-521 if slot=='Base Color' else -779))
        hue.blend_type='MULTIPLY';hue.inputs[0].default_value=1.
        hue.inputs[2].default_value=(.819,1.143,1.079,1.)
        nt.links.new(src,hue.inputs[1]);nt.links.new(hue.outputs[0],bs.inputs[slot])
    socket(bs,'Emission Strength',.116*2.**(-s.view_settings.exposure))
    socket(bs,'Specular IOR Level',.124)

def ease_garment(s):
    close=Set.shot==34
    body=s.objects['Wool front'].parent
    def trim(pts,kind):
        x,y,z=pts.T
        if kind=='rib':
            ahead=cyc(y,.0,-.138)
            if close:
                v=cyc(z,.416,.474)
                y-=.00837*ahead*v
                z-=(.012+.0231*ahead)
                z+=.00368*np.sin(33.*x+39.*y)
                x*=1.+.156*cyc(y,-.007,-.126)
                x-=.00627
            else:
                z-=.016*cyc(y,-.11,-.014)+.0116*cyc(y,-.01,-.127)
                y-=.0118*cyc(y,-.061,-.117)
                x*=1.12
        if kind=='wool':
            t=cyc(z,.259,.481)
            if close:
                z-=.043*t
                y+=.01171*cyc(z,.36,.458)*cyc(np.abs(x),.139,.051)-.0128*cyc(x,.018,.059)*cyc(z,.319,.423)
                x-=.00627*t
            else:
                y-=.0045*t
            # A shallow diagonal bias follows the tension of the weave.
            y+=.00329*np.sin(14.*x+69.1*z+.861)*cyc(z,.283,.38)
            z+=.0042*np.sin(22.1*x+17.8*z)*t
        if kind=='stand':
            # Bring the folded cloth up into the space just behind the ear.
            weight=cyc(-x,.008,.072)
            front=cyc(y,-.01,-.122)
            hold=cyc(z,.451 if close else .477,.501 if close else .525)
            z+=((.0086 if close else .0212)*weight+(-.0021 if close else .0067))*hold
            z-=(.0194 if close else .0261)*(1.-hold)
            z-=(.0107 if close else .0165)*np.power(front,2.)*weight
            z+=.0053*weight*cyc(y,-.126,-.078)*hold
            x-=(.0057 if close else .0022)*weight*front
            y-=(.0078 if close else .0089)*weight*front*hold
        if kind=='lapel':
            lift=cyc(z,.348,.513)
            z-=.0099*lift*cyc(-x,.086,.155)
            y-=.0051*lift
            x*=1.-.048*lift
            z+=lift*(.0028 if close else .0089)
        return pts
    for o in list(body.children):
        if o.hide_render or o.type not in ('MESH','CURVE') or o.data.shape_keys:continue
        if o.name.startswith(('Stockinette','Wool front','Jumper • side','Faint rib •')):kind='wool'
        elif o.name.startswith('Wool • fitted'):kind='rib'
        elif o.name.startswith(('Weathered collar','Stitch • back')):kind='stand'
        elif o.name.startswith(('Notched cotton','Lapel','Collar fold','Stitched edges')):kind='lapel'
        else:continue
        M=np.asarray(o.matrix_basis)
        inv=np.linalg.inv(M)
        def change(p):
            a=trim(p@M[:3,:3].T+M[:3,3],kind)
            return a@inv[:3,:3].T+inv[:3,3]
        if o.data.users>1:o.data=o.data.copy()
        if o.type=='MESH':
            writeco(o.data.vertices,change(readco(o.data.vertices)))
            o.data.update()
        else:
            for spline in o.data.splines:
                if len(spline.points):
                    pts=np.array([v.co[:] for v in spline.points])
                    pts[:,:3]=change(pts[:,:3])
                    for v,p in zip(spline.points,pts):v.co=tuple(p)
                if len(spline.bezier_points):
                    for v in spline.bezier_points:v.co=V(change(np.array([v.co[:]]))[0])

def neckline(s):
    anatomy(s)
    ease_garment(s)
    return_collar(s)


def return_collar(s):
    # Turn the lower edge of the standing collar into the coat. It has to
    # stay closed all the way across the visible back seam.
    stand=s.objects['Weathered collar • stand']
    v=readco(stand.data.vertices).reshape(-1,153,3)
    p=v[-2:,-1::-1,:].copy()
    out=p[-1]
    up=p[-2]
    v=np.linspace(0.,1.,13)[:,None,None]
    next0=out[None]+(out-up)[None]*3.*np.sin(v*pi)
    back=next0.copy()
    back[:,:,0]*=1.-.152*v[:,:,0]**1.69
    back[:,:,1]+=.0121*v[:,:,0]**1.34
    back[:,:,2]-=.0432*v[:,:,0]**1.07
    back[:,:,2]+=.00145*np.sin(np.linspace(0.,94.,153))[None,:]*np.sin(v[:,:,0]*pi)
    o=mesh('Collar • turned return',back.reshape(-1,3),grid(153,len(back)),stand.active_material,stand.parent,smooth=True)
    subdiv(o,1);thick(o,.00187)
    # Use the same dirty seam colour as the stitch running around the neck.
    line('Collar • bottom stitch',back[1],.00094,bpy.data.materials['Seam • washed ecru'],stand.parent,bz=False)
