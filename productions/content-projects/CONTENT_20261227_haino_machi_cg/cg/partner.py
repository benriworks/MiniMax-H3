"""Bring Nagi's wet sleeves and gesture into the over-the-shoulder two-shot."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from types import SimpleNamespace
from kneecap import damp

def listening(a):
    # Retain the motion of the first performance. Azimuth is measured in
    # Nagi's original skull coordinates before adding the compensating turn.
    from anatomical import pinna
    s=a.s
    doctor=s.objects['Expression | doctor'].parent
    head=a.head
    sight=[]
    for f in a.age:
        s.frame_set(int(f))
        q=head.matrix_world.inverted()@doctor.matrix_world.translation
        sight.append([atan2(q.x,-q.y),-atan2(q.z,(q.x*q.x+q.y*q.y)**.5)])
    s.frame_set(1)
    objects=list(head.children)
    aim=a.skull=empty('Attend to the speaker',parent=head)
    for ob in objects:ob.parent=aim
    a.doctor=False
    pinna(a)
    # Small part of the turn is performed by the eyes. Let the nod in the
    # original performance show through. Do not make a rigid look-at track.
    for f,(theta,tilt) in enumerate(sight,1):
        turn=theta*.589-.0226*sin(pi*f/96)
        dip=.616*tilt-.0231
        put(aim,f,rot=(dip*180/pi,-.83,turn*180/pi))
    s.frame_set(1)
    print('Eyeline before turn',np.degrees(np.percentile(sight,[0,50,100],axis=0)).round(2))
    for o in aim.children_recursive:
        if o.name.startswith(('Back of mask','Topstitched strap','Band near ear','Slide buckle','Mask elastic')):
            hide(o)
    straps(a)

def straps(a):
    # Both ribbons rest on the hair. The lower one slips behind the ear.
    band=mat('Respirator harness • webbing','3e5156',.726,grain=.47,scale=687,bump=.000411)
    welt=mat('Webbing • stitched','718283',.477,grain=.495,scale=577,bump=.000342)
    clasp=mat('Slider • gunmetal','24333a',.396,.448)
    for high in (False,True):
        knots=[(.056,-.089,-.006),(.069,-.074,-.004),(.081,-.046,.029),(.086,-.034,.052),
            (.099,-.019,.071),(.104,.008,.078),(.095,.063,.078),(.077,.091,.078),(.054,.116,.078),(.028,.125,.078),(.0,.13,.078)] if high else [
            (.056,-.089,-.009),(.068,-.076,-.011),(.077,-.048,-.013),(.076,-.019,-.019),(.078,.004,-.021),
            (.084,.026,-.022),(.085,.059,-.021),(.067,.084,-.016),(.039,.109,-.013),(.0,.117,-.013)]
        path=np.array(knots)
        pts=curve(np.vstack([path,path[-2::-1]*[-1,1,1]])[None],143)[0]
        tangent=unitv(np.gradient(pts,axis=0))
        normal=unitv(pts*np.array([1.,.82,.0]))
        across=unitv(np.cross(normal,tangent))
        w=.007 if high else .00554
        t=np.linspace(-1,1,9)
        offset=(.0011-.00183*t**4+.00073*np.cos(4*pi*t))
        strips=pts[:,None]+(w*t[None,:,None])*across[:,None]+offset[None,:,None]*normal[:,None]
        ob=mesh('Continuous tension band',strips.reshape(-1,3),grid(9,len(pts)),band,a.skull,smooth=True)
        thick(ob,.00232);subdiv(ob,1)
        for j in (1,7):
            line('Braid on strap',strips[:,j]+.00064*normal,.00037,welt,a.skull,1,bz=False)
        for sign in (1,-1):
            box('Mask • loop',(.069*sign,-.072,-.007),(.008,.009,.017),clasp,a.skull,.00166,(17,0,-27*sign))
            if high:
                box('Mask • ring',(.101*sign,-.009,.075),(.006,.009,.016),clasp,a.skull,.00143,(8,0,-14*sign))

def finish(source,tag,spp=54):
    film=BUILD/source/'33.blend'
    bpy.ops.wm.open_mainfile(filepath=str(film),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene
    Set.shot=33
    Set.N=s.frame_end
    Set.group=s.collection
    s.frame_set(1)
    head=s.objects['Expression | nagi'].parent
    parent=s['underlying_scene']
    a=SimpleNamespace(s=s,head=head,n=33,skull=head,N=s.frame_end,age=np.arange(1,s.frame_end+1),
        input=parent,gain=2.**-s.view_settings.exposure,data={'sha':sha(BUILD/parent/'33.blend')})
    with group('Second actor • reverse angle'):
        listening(a)
        damp(a)
    s['companion_take']=source
    s['version']=tag
    configure(s,1080,spp,'cpu')
    save(s,BUILD/tag/'33.blend')

if __name__=='__main__':
    finish(*sys.argv[sys.argv.index('--')+1:])
