"""Hood clearance, fleece tension and free ankle before takeoff in C01."""
from cvplayer import *
from neckline import readco,writeco

def takeoff(s):
    # Cover the crown beneath the raised hood, soften its pointed end
    # and follow the volume of the skull. Preserve both folded states.
    from mathutils import Quaternion
    o=s.objects
    hood=o['Hood • pull back'].data
    block=hood.shape_keys.key_blocks['Basis'].data
    q=readco(block)
    assert q.shape==(19*72,3)
    x,y,z=q.T
    u=cyc(y,-.078,.084)
    top=cyc(z,.044,.126)
    phi=np.arctan2(x,z-.026)
    z+=.0106*top*u+.0047*np.sin(23.*y+phi*5.)*u
    y-=.0306*cyc(y,.071,.193)**1.68
    x*=1.+.132*cyc(y,.034,.122)
    z+=.0237*cyc(y,.052,.154)*cyc(.05-z,-.04,.095)
    writeco(block,q)
    writeco(hood.vertices,q)
    hood.update()
    # No loose strands above the closed cowl on this wide shot.
    for name in ('Groom foundation','Layered taper','Wind strands','Temple locks'):
        hide(o[name])
    # Back panels in tension between the shoulders and the knitted waistband.
    shirt=o['Sweatshirt'].data
    q=readco(shirt.vertices);x,y,z=q.T
    a=np.arctan2(y,x)
    side=cyc(y,-.051,.062)
    arch=cyc(z,-.04,.041)*cyc(z,.535,.34)
    pull=.0086*np.sin(4.*a-81.*z)+.0053*np.sin(53.*z+2.*a+np.sin(6.*a))
    cinch=.018*np.sin(71.*z+np.sin(a+1.134)+1.526*a)*np.exp(-((z-.119)/.124)**2)
    k=(pull+cinch)*arch*side
    x*=1.+.114*arch
    x+=k*np.cos(a)
    y+=((.018-.0094*np.sin(14.*z))+k)*side*arch
    z-=.023*cyc(z,.261,.041)*side
    writeco(shirt.vertices,q);shirt.update()
    for j,limb in enumerate('RL'):
        for name in ('Sleeve','Cargo trousers'):
            g=o[name+' • '+limb].data
            q=readco(g.vertices);x,y,z=q.T
            a=np.arctan2(y,x)
            if name=='Sleeve':
                k=cyc(z,-.051,.036)*cyc(z,.491,.319)
                bias=.135+.071*np.sin(81.*z-2*a+j)+.042*np.sin(119.*z+4*a)
            else:
                k=cyc(z,.008,.137)*cyc(z,.786,.563)
                bias=.099+.037*np.sin(79.*z+3*a-j)
            q[:,:2]*=(1.+bias*k)[:,None]
            writeco(g.vertices,q);g.update()
    # Dorsal profile of the trailing shoe seen below the hem.
    # Keep every planted key and the travel of the ankle in world space.
    instep=o['L • instep']
    turns=[]
    for f in range(1,78):
        s.frame_set(f)
        base=instep.rotation_quaternion.copy()
        pitch=(20.4+4.5*np.sin(.061*f-.53))*float(cyc(np.array(f),76.,53.))
        q=base@Quaternion((1,0,0),R(pitch))
        turns.append((f,q))
    for f,q in turns:
        instep.rotation_quaternion=q
        instep.keyframe_insert('rotation_quaternion',frame=f)
    s.frame_set(1)
    s['takeoff']='Crown, waist and free ankle. Support and camera preserved.'
