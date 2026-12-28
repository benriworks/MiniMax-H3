"""Complete the wet floor, shirt lining and soles visible in the two-shot."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from switch_probe import samples

def relax(s):
    # The legs point towards the camera, but the leather toes turn out.
    # Keep the right heel on the ground, without forcing the padding flat.
    for side in 'RL':
        o=s.objects[side+' • instep']
        dg=bpy.context.evaluated_depsgraph_get()
        ankle=o.matrix_world
        right=side=='R'
        turn,tilt=(-46,29.) if right else (62,43.)
        rot=Matrix.Rotation(np.radians(turn),3,'Z')@Matrix.Rotation(np.radians(tilt),3,'X')
        keep=[v for v in o.children if not v.name.startswith(('Rolled rubber','Top binding'))]
        points=np.concatenate([samples(v,dg,ankle.inverted()) for v in keep if v.type=='MESH' and not v.hide_render])*.001
        h=ankle@rot.to_4x4()
        xyz=points@np.asarray(h)[:3,:3].T+np.asarray(h)[:3,3]
        dz=.00086-xyz[:,2].min()
        shift=ankle.inverted().to_3x3()@V((0.,0.,dz))
        pivot=empty('Leather • ease at ankle '+side,shift,o)
        pivot.rotation_mode='QUATERNION'
        pivot.rotation_quaternion=rot.to_quaternion()
        for child in keep:child.parent=pivot
        print(side,'Heel correction',round(dz*1000.,3),'mm',flush=True)
        # Break the long highlight where old rubber wrinkles under the knee.
        foot=s.objects['Rolled rubber • '+side]
        ring=foot.data.vertices
        p=np.asarray([v.co[:] for v in ring]).reshape(72,40,3)
        c=np.mean(p,axis=1,keepdims=True)
        q=np.arange(40)[None,:]*pi2/40
        t=np.arange(72)[:,None]/71
        w=cyc(t,.0,.193)*cyc(t,1.,.859)
        ripple=.027*np.sin(t*42.+2.*np.cos(q-.461)+.738*np.sin(2.*q))+.021*np.sin(57*t+4*q)
        ripple+=.034*np.exp(-((t-.783+.023*np.cos(q*3.))/.0313)**2)
        p+=(p-c)*((ripple+.013*np.cos(q*6.35))*w)[:,:,None]
        wld=p@np.asarray(ankle)[:3,:3].T+np.asarray(ankle)[:3,3]
        wld[:,:,2]=np.maximum(wld[:,:,2],.00176)
        p=(wld-np.asarray(ankle)[:3,3])@np.linalg.inv(np.asarray(ankle)[:3,:3]).T
        ring.foreach_set('co',np.float32(p).ravel());foot.data.update()

def lining(s):
    # A second piece extends the edge of the sweater into the coat. Retain the
    # direction of individual knit columns in the moving, compressed area.
    ob=s.objects['Wool front'];body=ob.parent
    knit=ob.active_material
    tex=s.objects['Stockinette'].active_material
    arr=np.asarray([p.co[:] for p in ob.data.vertices]).reshape(-1,37,3)
    h=len(arr)
    v=np.linspace(0.,1.,22)[None,:]
    front=arr[:,-7:-6]
    x=front[:,:,0]+.068*v
    y=front[:,:,1]+.011+.024*v+.027*v*v+.0031*np.sin(15*v+front[:,:,2]*61.)
    z=front[:,:,2]+.00436*np.sin(6.*v+3.3)
    pts=np.stack([x,y,z],-1)
    b=mesh('Jumper • side seam',pts.reshape(-1,3),grid(22,h),knit,body,smooth=True)
    thick(b,.00157);subdiv(b,1)
    for i in range(2,21):
        p=pts[:,i].copy()
        p[:,1]-=.00046
        line('Faint rib • lining',p,.00045,tex,body,bz=False)
    # Round the far lapel below the elbow, retaining its top stitching.
    far=s.objects['Coat • forepart.001']
    pts=np.asarray([p.co[:] for p in far.data.vertices]).reshape(66,26,3)
    h0=pts[:,:,2].copy()
    u=cyc(h0,.334,.183)*cyc(h0,.019,.107)
    pts[:,:,0]-=.0123*u
    pts[:,:,1]-=.0081*u
    for _ in range(4):
        pts[1:-1]+=u[1:-1,:,None]*(pts[2:]+pts[:-2]-2.*pts[1:-1])*.206
    far.data.vertices.foreach_set('co',np.float32(pts).ravel())
    far.data.update()
    hide(s.objects['Front edge.001'])
    edge=pts[:,0].copy();edge[:,1]-=.00172
    line('Seam • worn edge',edge,.0024,far.active_material,body,bz=False)
    inner=pts[:,1].copy();inner[:,1]-=.00127
    line('Faint stitch',inner,.000716,bpy.data.materials['Seam • washed ecru'],body,bz=False)
    # Shift dark tone towards the wool and mute the orange of the neck.
    mat0=bpy.data.materials['Age • neck']
    bs=next(n for n in mat0.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    socket(bs,'Emission Strength',.069*(2.**-s.view_settings.exposure))
    if Set.shot==33:
        # The same knitted collar catches more light in the wider view.
        v=s.objects['Wool • fitted rib opening'].data.vertices
        for q in v:
            z=q.co.z
            q.co.z+=.0128*ease(z,.426,.52)
        s.objects['Wool • fitted rib opening'].data.update()
        s.objects['Cool side'].data.energy*=.834
        s.objects['Map fill'].data.energy*=.924
        s.objects['Near shoulder'].data.energy*=.774
        s.camera.data.dof.aperture_fstop=2.147

def floor(s):
    m=bpy.data.materials['Oily floor'];t=m.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    co=newnode(t,'ShaderNodeNewGeometry',(-1731,3382)).outputs['Position']
    grain=newnode(t,'ShaderNodeTexNoise',(-1419,3417))
    socket(grain,'Scale',23.37);socket(grain,'Detail',6.173);socket(grain,'Roughness',.681)
    t.links.new(co,grain.inputs['Vector'])
    dust=newnode(t,'ShaderNodeValToRGB',(-984,3384))
    rr=dust.color_ramp
    for i,(p,c) in enumerate([(.298,'344e54'),(.431,'78969a'),(.492,'bdc9cb'),(.537,'e4edeb'),(.697,'78868c')]):
        e=rr.elements[i] if i<2 else rr.elements.new(p);e.position=p;e.color=color(c)
    t.links.new(grain.outputs[0],dust.inputs[0])
    mult=newnode(t,'ShaderNodeMixRGB',(-376,3384))
    mult.blend_type='MULTIPLY';mult.inputs[0].default_value=.728
    t.links.new(bs.inputs['Base Color'].links[0].from_socket,mult.inputs[1])
    t.links.new(dust.outputs[0],mult.inputs[2]);t.links.new(mult.outputs[0],bs.inputs['Base Color'])
    socket(bs,'Coat Weight',.331);socket(bs,'Coat Roughness',.197)
    if Set.shot==33:
        # A reflected bar is visible below the rifle as she lowers it.
        area('Cold light • falls on floor',(-1.94,1.152,.571),(-1.468,-1.452,.0),'96dbff',12.61,.346)
        area('Pale reflection',(-1.483,.469,.512),(-1.49,-.523,.012),'add2eb',4.27,.181)
        s.objects['A pool behind him'].data.energy*=.725
        s.objects['Hatch illumination'].data.energy*=.731

def main(args):
    for p in args:
        n,old,tag=p.split(':');n=int(n)
        src=BUILD/old/f'{n}.blend'
        bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
        s=Set.scene=bpy.context.scene
        Set.shot=n;Set.N=s.frame_end
        Set.group=s.collection
        s.frame_set(1)
        with group('Last details • bench and floor'):
            relax(s)
            lining(s)
            from neckline import neckline
            neckline(s)
            floor(s)
        s['resting_take']=old;s['resting_sha']=sha(src)
        s['version']=tag
        configure(s,1080,54,'cpu')
        save(s,BUILD/tag/f'{n}.blend')
if __name__=='__main__':main(sys.argv[sys.argv.index('--')+1:])
