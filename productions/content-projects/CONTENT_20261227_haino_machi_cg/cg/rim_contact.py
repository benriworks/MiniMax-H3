"""Fitted grip for the decanter and transfer from a short toggle to the steering cords."""
from cvplayer import *
from effects import line_between
from mathutils import Euler

def flex(d,j,delta,a):
    for digit,angles in enumerate(delta):
        for k,x in enumerate(angles):
            if x==0:continue
            m=d['bones'][:,j,digit,k,:3,:3]
            angle=np.broadcast_to(np.asarray(x*a),(len(m),))
            m[:]=m@np.array([Euler((R(q),.0,.0)).to_matrix() for q in angle])

def curve(a,d):
    from road import curve_little
    curve_little(d,9)
    if a.n==12:
        # Space left for the red release bar in the closing fingers.
        pressure=cyc(a.age,57.,45.)
        flex(d,0,[[-3,-6,-7],[-4,-9,-8],[-7,-14,-10],[-1.,-1.,-2.],[-5,-3,-3]],pressure)
        for j in (0,1):
            flex(d,j,[[-5,-4,-3],[-5,-5,-4],[-6,-6,-4],[0,0,0],[-3,-3,-1]],cyc(a.age,65.,81.))

def rubber(d,j):
    if j==0:
        # Thumb opposed. First and second pads bear on the wall beyond the handle.
        flex(d,j,[[6,6,2],[8,8,4],[9,9,3],[14,14,9],[6,2,2]],1.)
    else:
        # Press into the bottom edge with the four fingers spread beneath it.
        flex(d,j,[[19.,9.1,4.8],[20.,9.,3.7],[24.,13.,8.],[32.,17.,9.],[.0,.0,.0]],1.)

def vessel(a,j,v,frames,tags):
    from pail import PROFILE
    from gloved_performance import matrices
    jar=a.s.objects['Pour • drum']
    clasp=jget(SOURCE/'grip27.json')
    h,r=np.transpose(PROFILE)
    local=np.linalg.inv(matrices(a,jar))@frames
    q=transform(local,v)
    print('Hand-to-drum range (mm)',j,np.max(np.ptp(local[:,:3,3],axis=0))*1000,flush=True)
    x0,z0,rr=clasp['-1']['handle']
    # A short, softly rounded handle compresses the rubber. Measure on the
    # cylindrical surface, including the curved underside of the vessel.
    for k in range(3):
        x,y,z=q.transpose(2,0,1)
        radius=np.hypot(x,y)
        can=np.interp(z,h,r)
        wall=radius-can
        floor=-z
        d0=np.maximum(.0,np.minimum(.00111-wall,.00111-floor))
        active=(wall>=floor)
        gain=np.where(active,d0/np.maximum(radius,.043),.0)
        x+=gain*x;y+=gain*y;z-=d0*(~active)
        if j==0:
            rad=np.hypot(x-x0,z-z0)
            push=np.maximum(0.,rr+.00096-rad)
            x+=push*(x-x0)/np.maximum(rad,.0001)
            z+=push*(z-z0)/np.maximum(rad,.0001)
    gap=np.maximum(np.hypot(x,y)-np.interp(z,h,r),-z)
    print('Drum gap by region',j,np.round([np.min(gap[:,tags==i])*1e3 for i in range(6)],3),flush=True)
    return transform(np.linalg.inv(local),q)

def rigging(a,d):
    s=a.s
    root=a.head.parent.parent
    wrist=[next(x for x in root.children if x.name.startswith(side+' • wrist')) for side in 'RL']
    toggle=s.objects['Red toggle']
    # Rebuild the red webbing with its loop on the index-finger side. Keep
    # the colour, the release time and the original two cord endpoints.
    for ob in list(toggle.children):hide(ob)
    red=bpy.data.materials['Ripcord red']
    toggle.location=(0.,-.069,-.023)
    cyl('Release • finger bar',(0,0,0),.00826,.153,red,toggle,24,rot=(0,90,0))
    loop=[(.073,.0,.0),(.077,-.011,.0),(.08,-.033,-.013),(.078,-.058,-.008),
          (.072,-.060,.021),(.071,-.031,.033),(.074,-.009,.015),(.073,.0,.0)]
    line('Release • webbing',loop,.00691,red,toggle,roundness=3)
    cyl('Ripcord • keeper',(.073,-.008,.006),.0061,.012,'b19679',toggle,24,rot=(0,90,0))
    cables=[s.objects['Release lanyard'],s.objects['Brake thread'],s.objects['Brake thread.001']]
    anchors=[]
    # Slide the tape away along the outside of the thumb. Isotropic scaling
    # through the palm during release would pinch the webbing in the fingers.
    toggle.animation_data_clear()
    for f in a.age:
        k0=max(.00001,1.-ease(float(f),43.,49.))
        put(toggle,int(f),sc=(1. if f<49 else k0,k0,k0))
    for f in a.age:
        s.frame_set(int(f))
        anchors.append([(ob.matrix_world@V((0,0,.5)))[:] for ob in cables])
    s.frame_set(1)
    for ob in cables:ob.animation_data_clear()
    brown=mat('Webbing • woven grip','442f21',.698,.019,grain=.561,scale=277,bump=.000419)
    grips=[cyl('Steering • '+side,(0.,-.072,-.026),.00962,.158,brown,wrist[i],n=18,rot=(0,90,0)) for i,side in enumerate('RL')]
    for f,goal in enumerate(anchors,1):
        s.frame_set(f)
        end=toggle.matrix_world@V((.078,-.058,-.008))
        line_between(cables[0],end,goal[0],f,.0049*max(.0001,1-ease(f,43,49)))
        for j,g in enumerate(grips):
            u=max(.00001,ease(f,66,81))
            depth=-.001*float(np.interp(f,[66,70,72,74,76,78,80,81],[105.,94.,87.,82.,78.,75.,72.62,72.]))
            put(g,f,loc=(0.,depth,-.026),sc=(u,u,1. if f>66 else u))
            c=wrist[j].matrix_world@V((.076*(1-2*j),depth,-.026))
            line_between(cables[1+j],c,goal[1+j],f,max(.00001,.0046*ease(f,68,79)))
    s.frame_set(1)
