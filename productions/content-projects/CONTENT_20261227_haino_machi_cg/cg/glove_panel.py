"""Quilted leather palm panel for the fingerless knit glove in the close-up.

The mitten sits over a single connected articulated hand. It shares the
wrist's space and covers the web while leaving the distal pad and nail free.
"""
from cvplayer import *
from hall_wash import adjust,channel,regrade,dim,bounce,set_value
import bmesh

def lattice(scale):
    # Sections through the bent palm. Follow the underside of the hand then
    # roll around the base of the thumb. Distances in the local pose in mm.
    rows=np.array([
        # y     ulnar  heel   outer    root   height  rise   softness
        [-296.,   37.,   23.,   46.,   36.,    31.,   22.,    .10],
        [-290.,   34.,   10.,   51.,   35.,    39.,   13.,    .17],
        [-285.,   29.,    1.,   56.,   34.,    41.,   10.,    .26],
        [-279.,    9.,  -11.,   58.,   34.,    40.,    9.,    .48],
        [-275.,  -14.,  -26.,   62.,   34.,    40.,    9.,    .79],
        [-266.,  -29.,  -39.,   64.,   34.,    40.,    9.,   1.02],
        [-259.,  -32.,  -41.,   67.,   34.,    38.,    9.,   1.01],
        [-254.,  -31.,  -40.,   67.,   34.,    38.,    9.,   1.04],
        [-250.,  -28.,  -37.,   66.,   34.,    35.,    9.,    .97],
        [-246.,  -33.,  -42.,   69.,   34.,    37.,    9.,   1.04],
        [-240.,  -33.,  -44.,   71.,   34.,    36.,    9.,   1.08],
        [-232.,  -31.,  -43.,   70.,   34.,    32.,    9.,   1.08],
        [-229.,  -30.,  -39.,   70.,   34.,    30.,    9.,    .98],
        [-225.,  -31.,  -42.,   71.,   34.,    33.,    9.,   1.04],
        [-214.,  -29.,  -41.,   70.,   34.,    29.,    8.,   1.00],
        [-208.,  -24.,  -37.,   67.,   34.,    24.,    8.,    .94],
        [-204.,  -27.,  -38.,   67.,   34.,    21.,    8.,    .89],
        [-199.,  -14.,  -32.,   64.,   34.,    20.,    7.,    .77],
        [-194.,    3.,  -18.,   60.,   34.,    15.,    6.,    .46],
        [-192.,   21.,   -6.,   50.,   34.,    11.,    4.,    .18],
    ])
    surface=[]
    for i,(y,a,b,x,r,t,u,w) in enumerate(rows):
        # Contour of a padded glove, from the upper ridge to the heel.
        if a>r:
            r=a+1
        if i<=1:u=max(b+.6,u)
        elif i==2:u=8.
        else:u=max(u,b+3.)
        b-=scale*2.66*w
        x+=scale*5.67*w
        t+=scale*1.53*w
        q=.573*a+.427*r
        mid=.5*(a+x)
        curve=[
          (a+.06*(r-a),u-2.*w),(q,u+.22),(r-.32*(r-a),u-.72),(r,u),
          (r,u+.174*(t-u)),(r+.29,u+.611*(t-u)),(r+.65,t-.151*(t-u)),
          (r+.19*(x-r),t-.034*(t-u)),(r+.405*(x-r),t),
          (r+.623*(x-r),t-.038*(t-b)),(r+.847*(x-r),t-.162*(t-b)),
          (x-.052*(x-r),t-.289*(t-b)),(x,t-.433*(t-b)),
          (x-.041*(x-r),t-.59*(t-b)),(x-.124*(x-a),b+.221*(t-b)),
          (x-.236*(x-a),b+.071*(t-b)),(mid+.11*(x-a),b+.039*(t-b)),
          (mid-.107*(x-a),b),(a+.192*(x-a),b+.018*(t-b)),
          (a+.054*(x-a),b+.18*(u-b)),(a,b+.412*(u-b)),(a,b+.689*(u-b))]
        row=[]
        for j,(xx,zz) in enumerate(curve):
            # Knuckles shift the seam diagonally. Ends converge inside the glove.
            roll=.31*np.cos(zz*.217+i*.482)*w
            yy=y+(.133*w*(zz+14.))+roll
            row.append((xx,yy,zz))
        surface.append(row)
    return np.array(surface)
def finish(s,weight):
    s.frame_set(1)
    hand=s.objects['Glove and fingertip • L']
    prop=s.objects['Prop • rifle']
    T=hand.matrix_world.inverted()@prop.matrix_world
    M=np.asarray(T)
    raw=lattice(weight)
    # Redistribute the front and rear caps inside the fleece.
    for j in [0,1,-1]:
        raw[j]=raw[j].mean(0,keepdims=True)+(raw[j]-raw[j].mean(0,keepdims=True))*(.42 if j!=1 else .91)
    # Keep the cloth wrinkles continuous with the rounded underside.
    ny,nx=raw.shape[:2]
    p=raw.reshape(-1,3)*.001@M[:3,:3].T+M[:3,3]
    faces=grid(nx,ny,True)+[tuple(reversed(range(nx))),tuple(range((ny-1)*nx,ny*nx))]
    mats=[]
    for j in range(ny-1):
        for i in range(nx):mats.append(1 if i==14 or j==7 and i in (8,9,10,11,12) else 0)
    mats.extend([0,0])
    main=mat('Palm gusset • worn canvas','10151c',.789,.017,.006,grain=.739,scale=563,bump=.000561,luster=.017)
    seam=mat('Palm gusset • knit welt','0d1114',.731,.012,.007,grain=.782,scale=873,bump=.00054,luster=.033)
    base=mesh('Glove • gathered palm',p.tolist(),faces,[main,seam],hand,smooth=True,mid=mats)
    b=bmesh.new();b.from_mesh(base.data);bmesh.ops.recalc_face_normals(b,faces=b.faces[:])
    b.to_mesh(base.data);b.free();base.data.update()
    subdiv(base,2)
    base['construction']='Sewn pad on wrist-bound fingerless glove'
    bounce(s,'Fabric and soft folds',(.331,-1.087,.964),(-.021,-.634,.742),
           '8fcbdc',3.21,.274,[base],.171,.312)
    # The bright edge on the black prop is narrower than the pale knit.
    adjust('Reflected water • Barrel band',(.342,.423,.43),.603,.167,.0)
    adjust('Palm • cotton twill',(.858,.899,.854),.851,.071,.004,.006)
    adjust('Edge • jersey',(.653,.712,.712),.842,.064,.003,.007)
    dim(s,[('Skim across the palm',.796),('Glove over the knuckles',.733)])
    s.frame_set(1)


def folds(s,strength):
    base=s.objects['Glove • gathered palm']
    p=s.objects['Prop • rifle'];hand=s.objects['Glove and fingertip • L']
    T=np.array(p.matrix_world.inverted()@hand.matrix_world)
    dg=bpy.context.evaluated_depsgraph_get()
    item=base.evaluated_get(dg)
    cloth=bpy.data.meshes.new_from_object(item,depsgraph=dg)
    base.modifiers.clear();base.data=cloth
    raw=np.empty((len(cloth.vertices),3),'f');cloth.vertices.foreach_get('co',raw.ravel())
    pp=(raw@T[:3,:3].T+T[:3,3])*1e3
    x,y,z=pp.T
    # A double fold across the heel. Four soft knuckle ridges run around
    # the outside. Keep the enclosed top and contact edges clear.
    centre=y.copy();q=x.copy()
    left=cyc(x,36.,-24.)*cyc(z,10.,-1.)
    lane=(centre+239.5-.22*z+.058*x)*(.303)
    x-=left*(5.23+2.27*np.sin(lane+.55))
    lift=cyc(x,-5.,-30.)*cyc(y,-236.,-266.)
    z+=lift*cyc(z,-38.,3.)*2.74
    # Extend the knit towards the index, and over the thumb web.
    mid=cyc(centre,-249.,-283.)*cyc(z,26.,3.)
    y-=mid*(9.33+.15*(15.-z))*cyc(x,66.,22.)
    j=cyc(x,34.,46.)*cyc(centre,-227.,-269.)
    z+=j*cyc(z,-6.,32.)*4.508
    u=centre+228. -.347*z+.137*q+.0087*(q-22.)**2
    face=cyc(z,6.,-28.)*cyc(centre,-191.,-212.)
    outside=cyc(q,24.,56.)*cyc(z,48.,13.)
    value=np.zeros(len(x));roll=np.zeros(len(x))
    for i,(anchor,height,width) in enumerate([(-44.,1.3,4.72),(-21.,2.89,2.63),(-11.,2.26,3.84),(5.,2.518,2.62),(12.,1.43,2.13)]):
        d=u-anchor+np.sin(z*.126-q*.146+.7*i)*2.83
        main=np.exp(-(d/width)**2)
        side=np.exp(-((d+width*1.38)/(width*1.43))**2)
        value+=height*(main-.726*side)
        roll+=main-.463*side
    bottom=value*strength
    z+=face*(bottom+1.474*np.cos(lane))
    x-=outside*bottom
    active=cyc(z,10.,-12.)*cyc(x,6.,-12.)
    x+=active*(.88*value)
    y+=active*2.85*np.cos(lane+.93)
    v=(pp*.001-T[:3,3])@np.linalg.inv(T[:3,:3]).T
    cloth.vertices.foreach_set('co',v.astype('f').ravel())
    shading=np.ascontiguousarray(np.maximum(face,outside)*np.clip(roll,0,1),dtype='f')
    attr=cloth.attributes.new('Palm folds','FLOAT','POINT')
    attr.data.foreach_set('value',shading)
    cloth.update()
    for mat0 in cloth.materials:
        mat0=mat0.name
        b=adjust(mat0,(1.264,1.53,1.672),.701,.156,.006,.034)
        tree=b.id_data
        attr=newnode(tree,'ShaderNodeAttribute',(-2121,4653));attr.attribute_name='Palm folds'
        fall=newnode(tree,'ShaderNodeMixRGB',(-1758,4406))
        tree.links.new(attr.outputs['Fac'],fall.inputs[0])
        fall.inputs[1].default_value=(1.,1.,1.,1.)
        fall.inputs[2].default_value=(.117,.142,.162,1.)
        regrade(tree,b.inputs['Base Color'],fall.outputs[0],(-1241,4248))
    dim(s,[('Fabric and soft folds',1.482)])
    for side in 'RL':
        eye=s.objects['Sclera and cornea • '+side]
        b=channel(eye.data.materials[0].name)
        for k,port in enumerate(('Base Color','Emission Color')):
            regrade(b.id_data,b.inputs[port],(1.014,1.177,.746),(314,-1472-237*k))
    s.frame_set(1)
