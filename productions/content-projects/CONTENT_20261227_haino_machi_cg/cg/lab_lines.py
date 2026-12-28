"""Creases from the plate just above the seal, C28.
Fit the ridgelines in two views, measure in the neutral head domain and
drive a small signed displacement. Estimated depths are artistic choices.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from age_surface import SWATCH,ease
from config import *
import numpy as np
folder=SWATCH/'forehead'/'28'
width,height=768,384

def read(data):
    import cv2 as cv
    pic=SWATCH/data['path']
    assert sha(pic)==data['sha256']
    b,g,r=cv.split(cv.imread(str(pic)).astype('f'))
    power=np.log(27.+.257*r+.618*g+.125*b)
    f=data['frame']
    # The lamp casts a different gradient as he lowers his head. Keep
    # local troughs that stand above the coarse lighting change.
    a=cv.GaussianBlur(power,(0,0),2.839,sigmaY=1.173)
    g=cv.GaussianBlur(power,(0,0),6.027,sigmaY=5.687)-a
    h=cv.Sobel(a,cv.CV_32F,0,2)
    x=np.linspace(-56.,56.,351,dtype='f')
    px=x*(2.588 if f==2 else 2.717)+(179.71 if f==2 else 204.193)
    dy=np.arange(-8.,8.5,.5,dtype='f')
    path=[]
    # Corridors are marked on the two local swatches. A temporary guide
    # follows the arch across the temples. Run a regularized shortest path.
    for k,y0 in enumerate(([133.6,110.8,88.7] if f==2 else [176.83,151.03,121.8])):
        bend=(1.-np.exp(-((x+.661)/15.67)**2))
        x0=(-.138*x+.00051*x*x) if f==84 else .013*x
        guide=y0-(6.31 if k==0 else 12.97)*bend-x0
        if f==84:
            guide-=.023*x*x*(x<0.)
        u,v=np.broadcast_arrays(px,guide[None,:]+dy[:,None])
        F=cv.remap(g+.36*h,u,v,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT).T
        w=F-.00108*(dy[None,:]**2)
        cost=.031*(dy[:,None]-dy)**2
        net=w[0].copy()
        prev=[]
        for row in w[1:]:
            c=net[:,None]-cost
            prev.append(np.argmax(c,0))
            net=row+c.max(0)
        pick=[net.argmax()]
        for p in prev[::-1]:pick.append(p[pick[-1]])
        pick=pick[::-1]
        y=guide+dy[pick]
        score=F[np.arange(len(x)),pick]
        path.append(np.stack([x,y,score],1))
    return np.stack(path)

def bake(label):
    import cv2 as cv
    cv.setNumThreads(2)
    sub=jget(folder/'selected.json')
    a,b=[read(e) for e in sub]
    x=(np.arange(width)+.5)*144/width-72.
    z=128.-(np.arange(height)[:,None]+.5)*72./height
    out=np.zeros((height,width),'f')
    report=[]
    for k,(p,q) in enumerate(zip(a,b)):
        def line(u):
            val=np.interp(x,p[:,0],u)
            return cv.GaussianBlur(val[None],(0,0),3.897)[0]
        y=p[:,0]
        an=(np.array([133.6,110.8,88.7])[k]-p[:,1])/2.719
        bn=(np.array([176.83,151.03,121.8])[k]-q[:,1]+.173*y-.0126*y*y*(y<0.))/3.143
        score=line(.385*p[:,2]+.615*q[:,2])
        crest=([84.74,92.97,101.83][k]+line(.638*an+.362*bn))
        strength=[.814,.893,.439][k]*(.141+.859*ease(score,.019,.184))
        strength*=ease(abs(x+1.17),[49.,52.,46.][k],[33.,38.,23.][k])
        strength*=1.-.243*ease(abs(x-6.*k),7.,.0)
        d=z-crest[None]
        lip=.483*np.exp(-((d-1.799)/1.764)**2)+.263*np.exp(-((d+1.53)/1.372)**2)
        trough=np.exp(-((d+.157)/1.063)**2)
        out+=strength*(lip-trough)
        report.append(dict(z_mm=np.percentile(crest,[5,50,95]).round(3).tolist(),
                           weight=np.percentile(score,[5,50,95]).round(3).tolist()))
    # A light vertical pair where the brow tightens.
    for sign in (-1.,1.):
        v=x[None,:]-(5.34+.242*(z-79.))*sign-.82*np.sin(z*.34)
        out-=.194*np.exp(-(v/1.221)**2)*ease(z,64.,71.)*ease(z,88.,77.)
    bank=folder/label
    bank.mkdir(exist_ok=False)
    target=bank/'glabella.png'
    assert np.isfinite(out).all() and np.max(np.abs(out))<1.
    assert cv.imwrite(str(target),np.uint16(np.round((1.+out)*32767.5)),[cv.IMWRITE_PNG_COMPRESSION,6])
    assert cv.imread(str(target),cv.IMREAD_UNCHANGED).dtype==np.uint16
    info=dict(width=width,height=height,target=sha(target),version=cv.__version__,
        source=[(s['frame'],s['sha256']) for s in sub],measure=report)
    jput(bank/'creases.json',info)
    print(info,flush=True)

def apply(s,m,label):
    import bpy
    from cvplayer import newnode
    from counterlight import principal
    from neckline import readco
    bank=folder/label
    p=bank/'glabella.png'
    assert jget(bank/'creases.json')['target']==sha(p)
    co=readco(m.data.vertices)
    x,y,z=co.T
    ix=np.empty(len(m.data.loops),np.int32)
    m.data.loops.foreach_get('vertex_index',ix)
    active=ease(-y,.016,.053)*ease(z,.047,.065)
    coords=np.stack([x/.144+.5,(z-.056)/.072],1)
    layer=m.data.uv_layers.new(name='Forehead • visor')
    layer.data.foreach_set('uv',np.float32(coords[ix].ravel()))
    image=bpy.data.images.load(str(p),check_existing=True)
    image.colorspace_settings.name='Non-Color'
    image.pack()
    tex=bpy.data.textures.new('Furrows • forehead',type='IMAGE')
    tex.image=image;tex.extension='EXTEND'
    vg=m.vertex_groups.new(name='Corrugator')
    for j,w in enumerate(active):
        if w>0.:vg.add([j],float(w),'REPLACE')
    d=m.modifiers.new('Furrows at the brow','DISPLACE')
    d.texture=tex;d.texture_coords='UV';d.uv_layer=layer.name
    d.mid_level=.5
    d.strength=.00178
    d.vertex_group=vg.name
    mat=m.data.materials[0]
    t=mat.node_tree
    bs=principal(mat)
    group=m.data.attributes.new(name='Ciliary fold',type='FLOAT',domain='POINT')
    group.data.foreach_set('value',np.float32(active*.428))
    amount=newnode(t,'ShaderNodeAttribute',(-1562,-2353))
    amount.attribute_name='Ciliary fold'
    region=newnode(t,'ShaderNodeUVMap',(-1942,-2682))
    region.uv_map=layer.name
    file=newnode(t,'ShaderNodeTexImage',(-1729,-2682));file.image=image;file.extension='EXTEND'
    t.links.new(region.outputs[0],file.inputs[0])
    ramp=newnode(t,'ShaderNodeValToRGB',(-1249,-2674))
    rr=ramp.color_ramp
    for j,(at,c) in enumerate([(.214,(.372,.257,.219)),(.471,(.872,.856,.841)),
                               (.5,(1.,1.,1.)),(.687,(1.58,1.491,1.421))]):
        e=rr.elements[j] if j<2 else rr.elements.new(at)
        e.position=at;e.color=(*c,1.)
    t.links.new(file.outputs[0],ramp.inputs[0])
    for j,k in enumerate(('Base Color','Emission Color')):
        inlet=bs.inputs[k]
        if not inlet.links:continue
        mul=newnode(t,'ShaderNodeMixRGB',(-452+j*268,-2539))
        mul.blend_type='MULTIPLY'
        t.links.new(amount.outputs['Fac'],mul.inputs[0])
        t.links.new(inlet.links[0].from_socket,mul.inputs[1])
        t.links.new(ramp.outputs[0],mul.inputs[2])
        t.links.new(mul.outputs[0],inlet)

if __name__=='__main__':bake(sys.argv[1])
