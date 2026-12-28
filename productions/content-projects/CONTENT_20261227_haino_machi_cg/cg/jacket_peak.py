"""Recreate the small ridge of the anorak in the first person view."""
from cvplayer import *
from counterlight import principal

def placket(s,root):
    # Low camera. A standing seam buckles up between the knees as Nagi
    # draws them towards her chest and falls out of view on the down beat.
    cloth=bpy.data.materials['Pullover • diagonal knit']
    tape=mat('Facing • dusk','414458',.866,.042,grain=.554,scale=614,bump=.000317,luster=.042)
    vs=[];fs=[];mid=[]
    nu=173;nv=61
    for j,z in enumerate(np.linspace(-.036,.057,nv)):
        for i,x in enumerate(np.linspace(-.096,.096,nu)):
            w=x+.00088*sin(z*171.2)
            side=sqrt(w*w+.00256**2)-.00256
            r=z+.00127*sin(163.2*x)+.00083*sin(52.*x+23.82*z)
            y=.629*r+.548*(sqrt(r*r+.0028**2)-.0028)
            y+=.386*side
            y+=.00148*(1.-exp(-((w-.00019)/.00301)**2))
            y+=.000378*cos(781.*w)*exp(-(w/.009713)**2)
            y+=.00056*cos(z*331.-w*102.)*ease(side,.004,.042)
            vs.append((x,y,z))
            if i*j:
                k=j*nu+i
                fs.append((k-nu-1,k-nu,k,k-1))
                mid.append(int(abs(w)<.00269))
    o=mesh('Jacket • centre fold',vs,fs,[cloth,tape],root,smooth=True,mid=mid)
    subdiv(o,1)
    o.visible_shadow=False
    # Local postures anchored to the head rig. The reference ridge is only
    # visible at the start (against the sill) and at the top of the tuck.
    cam=s.camera
    dg=bpy.context.evaluated_depsgraph_get()
    for f in range(1,47):
        s.frame_set(f)
        t=float(np.interp(f,[1,12,14,17,22,26,28,30,33,36,39,40,41,42,44,46],
                              [19.,19.,14.,-15.,-24.,-6.,8.,17.,35.,63.,89.,93.,52.,-21.,-144.,-292.]))
        dx=float(np.interp(f,[1,19,29,38,41,46],[518.,523.,510.,512.,511.,534.]))
        M=cam.calc_matrix_camera(dg,x=1080,y=1920)@cam.matrix_world.inverted()@root.matrix_world
        apex=M.inverted()@V((dx/540.-1.,t/960.-1.,-.23,1.))
        p=apex.xyz*(-.144/apex.z)
        put(o,f,p)
    o.hide_render=False;o.keyframe_insert(data_path='hide_render',frame=46)
    o.hide_render=True;o.keyframe_insert(data_path='hide_render',frame=47)
    s.frame_set(1)
    return o

def edge_light(s,root,n):
    shins=bpy.data.collections.new('Window • edge of the leg')
    for o in root.children:
        if o.name.startswith(('Cargo trousers','Seam • gaiter')):shins.objects.link(o)
    skin=principal(bpy.data.materials['Leg • exposed above the tongue'])
    socket(skin,'Emission Color',color('dda48c'))
    glow=skin.inputs['Emission Strength']
    if n==2:
        for f,k in [(1,.009),(19,.02),(29,.195),(37,.324),(45,.238),(54,.013),(120,0.)]:
            glow.default_value=k
            glow.keyframe_insert(data_path='default_value',frame=f)
    bs=principal(bpy.data.materials['Tapered cotton • weight on the knee'])
    socket(bs,'Sheen Weight',.044)
    for j,(location,c,t,g) in enumerate([((-.51,-.69,-.142),'ff9a7b',(-.139,-.268,-.337),8.78),
                                          ((.657,-.61,-.519),'789aff',(.105,-.324,-.393),4.73)]):
        q=area('Dawn on cotton '+str(j),location,t,c,1.,.357,parent=root)
        q.data.shape='RECTANGLE'
        q.data.size_y=.701
        q.light_linking.receiver_collection=shins
        if n==2:
            for f,k in [(1,1.),(26,.973),(37,.827),(46,.75),(53,.04),(120,.04)]:
                q.data.energy=k*g
                q.data.keyframe_insert(data_path='energy',frame=f)
        else:q.data.energy=.04*g
