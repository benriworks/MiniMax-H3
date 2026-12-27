"""Folded emergency blanket on cartons behind the actor in the storage room."""
from cvplayer import *

def folded(x,y,z,name,root,ma,edge,phase):
    # The cut edge of a quilt is a continuous, padded fold. All folds share the
    # camber of the carton and the trough below the free corner.
    x,y,z=np.broadcast_arrays(x,y,z)
    w=x+.008*np.sin(7*y+.3*phase)+.003*np.cos(28*y+33*z+phase)
    wave=np.sin(11*x+8*y+.44*phase)+.64*np.sin(43*x-6*y-.34*phase)
    wake=np.sin(14*z+65*x-8.*y+phase)+.45*np.cos(97*x-36*y+42*z+phase)
    v=y+.018*np.sin(28*z+8*x+.45*phase)+.011*wave+.007*wake
    h=z+.0141*wave+.0061*np.sin(16*x+21*y+24*z)+.0043*wake+.0041*np.sin(77*x+63*y+phase)
    h+=.04*(x-.21)-.021*cyc(x,.31,.429)
    h+=.0087*np.cos(13*x-19*y-3*z)*np.cos(9*x+.24*phase)
    h=.769+.883*(z-.769)+.37*(h-z)+.0031*np.sin(x*93.+y*37.+phase*1.73)
    h+=.0235*(x-.28)+.00522*np.cos(x*39.11+z*22.3+phase)
    h+= .00447*np.sin(71*x+phase*2.61)*np.cos(18.*x-3.11*z+phase*2.71)
    v+=.0065*np.cos(23.*x+phase)+.0043*np.cos(57.*x+y*8.47+phase*4.)
    w-=.0472
    p=np.stack((w,v,h),axis=2)
    R,C=w.shape
    surf=mesh(name,p.reshape(-1,3),grid(C,R),ma,root,smooth=True)
    subdiv(surf)
    thick(surf,.0061)
    for j,r in [(0,.00396),(1,.00185),(2,.00049)]:
        line('Blanket • folded binding',p[j],r,edge if j==1 else ma,root,bz=False)

def dressing():
    from mobile import crate
    scene=bpy.context.scene
    for ob in list(scene.objects):
        if ob.name.startswith('Folded sheet'):hide(ob)
    fabric=mat('Quilted canvas • frayed','686b64',.853,.0,.0,grain=.621,scale=35,bump=.0034,luster=.053)
    hem=mat('Quilted canvas • bias tape','525852',.849,.0,.0,grain=.619,scale=67,bump=.0031,luster=.068)
    dusk=mat('Quilted canvas • inner fold','454c4a',.844,.0,.0,grain=.571,scale=21,bump=.004,luster=.051)
    crate((.316,.232,.335),(.301,.277,.321),-6,False,3)
    q=empty('Shelter supplies')
    # The outside two layers are one curved fold. Its return hangs down and
    # covers the free ends of the second and third blanket.
    v=np.r_[0,.0041,.0093,np.linspace(.017,.27,40)][:,None]
    for k,(cx,cz,r,dy) in enumerate([(.359,.777,.097,.07),(.347,.776,.067,.093),(.369,.761,.034,.094)]):
        h=np.linspace(-np.pi/2,np.pi/2,34)
        u=np.linspace(0.,1.,47,endpoint=False)
        x=np.r_[.044+u*(cx-.044),cx+r*np.cos(h),.06+(cx-.06)*u[::-1]][None,:]
        z=np.r_[cz-r+.018*u[::-1]**2,cz+r*np.sin(h),cz+r-.006*u**2][None,:]
        y=v+dy+.0096*np.cos(x*23+k)+.0134*np.sin(z*37.-k*3)
        folded(x,y,z,'Quilt • turned edge',q,[fabric,hem,dusk][k],hem,k*.548)
    for k,(h,dy) in enumerate([(.728,.067),(.809,.071),(.821,.074),(.708,.08),(.77,.109),(.741,.068),(.782,.089),(.837,.073),(.688,.073),(.765,.081),(.853,.092),(.797,.068),(.752,.077),(.754,.079)]):
        u=np.linspace(.076,.401-.012*(k%3),67)[None,:]
        folded(u,v+dy+.0081*np.sin(u*44.+k),h+.01*np.sin(20.*u+2.31*k),
               'Coarse cotton • exposed pleat',q,hem if k%2 else fabric,dusk,k*.353)
    box('Rolled core',(.245,.234,.768),(.315,.251,.158),dusk,q,.023)
    for name,tone,sheen,lum in [('Brushed case','e3eef2',.823,.116),('Graphite back','374545',.289,.017),
                                ('Phone flash','e4edf1',.178,.461),('Optical glass','12191c',.39,.0),
                                ('Lens seat','1b2427',.266,.0)]:
        m=bpy.data.materials.get(name)
        if not m:continue
        tree=m.node_tree;bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
        socket(bs,'Emission Color',color(tone))
        socket(bs,'Emission Strength',lum)
        socket(bs,'Metallic',sheen)
        base=bs.inputs['Base Color']
        if base.is_linked:
            ramp=base.links[0].from_node.color_ramp
            for h,gain in zip(ramp.elements,(.65,1.24)):h.color=tint(tone,gain)
        else:base.default_value=color(tone)
    phone=next(o for o in scene.objects if o.name.startswith('Phone |'))
    # The connector and the row of six holes come into view during the turn.
    graphite=mat('Connector • recess','050609',.686,.019)
    steel=mat('Socket chamfer','728087',.334,.711,.073,grain=.349,scale=3168,bump=.00008)
    box('Charging port • lip',(0,0,-.07508),(.012,.00346,.00043),steel,phone,.000209)
    box('Charging port • slot',(0,0,-.07526),(.01043,.00251,.00041),graphite,phone,.000209)
    for side in (-1,1):
        for j in range(6):
            cyl('Speaker • perforation',((.0121+.00239*j)*side,0.,-.07511),.000696,.00031,graphite,phone,15)
    # The only coloured reflection on the back is from the doorway. It is
    # occluded as the top of the case turns between her forearms.
    for name in ['Graphite back','Brushed case','Phone flash','Optical glass']:
        m=bpy.data.materials[name]
        t=m.node_tree;bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        col=bs.inputs['Base Color']
        dark=newnode(t,'ShaderNodeMixRGB',(-171,458));dark.blend_type='MULTIPLY'
        if col.is_linked:t.links.new(col.links[0].from_socket,dark.inputs[1])
        else:dark.inputs[1].default_value=col.default_value
        dark.inputs[2].default_value=(.187,.214,.229,1.) if name=='Brushed case' else (.05,.047,.042,1.)
        t.links.new(dark.outputs[0],col)
        glow=bs.inputs['Emission Strength']
        rms=glow.default_value
        for frame,gain in [(1,0.),(105,0.),(110,.268),(114,.943),(118,1.),(120,.995)]:
            dark.inputs[0].default_value=gain;key(dark.inputs[0],frame,'default_value')
            glow.default_value=rms*(1.-gain);key(glow,frame,'default_value')
    # Worn paper, baling tape, folded lip of the open boxes.
    ticket=mat('Strawboard edge','957f59',.852,grain=.421,scale=107,bump=.00062)
    tape=mat('Paper parcel tape','564b36',.491,.13,grain=.537,scale=176,bump=.00061)
    for x,y,h in [(-.303,-.188,.319),(-.371,-.386,.269),(.338,-.359,.348),(-.293,-.004,.605)]:
        s=1 if x>0 else -1
        a=empty('Carton • folded down',(x,y,h),rot=(1.,-1.7*s,7.*s))
        box('Shipping carton',(s*.127,.157,-h*.482),(.246,.308,h),ticket,a,bev=.0028)
        box('In shadow',(s*.127,.157,.006),(.246,.311,.014),'241e17',a,bev=.0018)
        for j in (-1,1):
            flap=empty('Carton • hinge',(s*.127,.158+j*.154,.011),a,rot=(-43*j,0.,0.))
            box('Bent flap',(0,0,.048),(.247,.005,.101),ticket,flap,bev=.0018)
            line('Paper hinge',[(-.12,-.002,.095),(.009,-.002,.095),(.118,-.002,.095)],.00189,tape,flap)
        box('Gummed seam',(s*.13,-.001,-h*.226),(.038,.004,.171),tape,a,bev=.0007)
    print('Dressed the storage room',flush=True)
