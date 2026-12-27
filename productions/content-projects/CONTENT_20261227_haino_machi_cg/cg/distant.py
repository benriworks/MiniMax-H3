"""Finish the last step, the parachute opening, and the high camera by the pumps."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reverse import describe,finish
from cvplayer import *
from sleeve_drape import overarm
import rim_contact

def bridle(a):
    # Two loose ends of the hip strap. Keep the animated buckle and the
    # first bend under the pack; the tips flatten and take the gust later.
    weave=mat('Loose tab • nylon','1d2326',.731,.037,grain=.72,scale=639,bump=.000316)
    for j,name in enumerate(('Strap','Strap.001')):
        old=a.s.objects[name];hide(old)
        s=2*j-1
        t=np.linspace(0.,1.,53)
        def phase(q):
            z=-.221*t-.037*np.sin(1.3*pi*t)*t+.041*q*np.sin(1.41*pi*t)*t
            y=.336*t+.009*np.sin(4.6*t+.713)*t-.018*q*t*t
            x=.025*s*t+.012*np.sin(6.23*t-.581)*t+.01*q*t
            b=np.stack([x,y,z],axis=1)
            normal=unitv(np.stack([.51+.24*np.sin(6.5*t+q),-.19*np.cos(3.51*t),np.cos(3.7*t+.617*s+.374*q)],axis=1))
            side=unitv(np.cross(unitv(np.gradient(b,axis=0)),normal))
            return np.stack([b-.0095*side,b+.0095*side],axis=1).reshape(-1,3)
        base=phase(0.)
        ob=mesh('Tail of belt • '+str(j),base,grid(2,len(t)),weave,old.parent,smooth=True)
        thick(ob,.00241);bevel(ob,.00059)
        ob.shape_key_add(name='Flat hem')
        shape=ob.shape_key_add(name='Drag')
        shape.data.foreach_set('co',phase(1.).astype('f').ravel())
        shape.slider_min=-1.
        for f in a.age:
            shape.value=.463*sin(.168*f+1.86*j)+.396*sin(.096*f-.814*j)
            key(shape,int(f),'value')
    for o in a.s.objects:
        if o.name.startswith('Spark core'):
            o.delta_scale=(.587,.614,.496)
        if o.name.startswith('Flying ember'):
            o.delta_scale=(.756,.756,1.11)
    for o in a.skull.children_recursive:
        if o.name.startswith('Slipstream'):
            # Lift into the second half of the stride, with the breeze coming
            # from the camera-facing side of the roof.
            o.animation_data_clear()
            for f in a.age:
                t=(f-1.)/24
                q=.259+.319*ease(f,5,20)-.284*ease(f,42,68)+.501*ease(f,74,102)+.074*sin(t*7.61)
                put(o,int(f),rot=(3.2*sin(9*t)*q,3.11*sin(7.8*t)*q,4.21*cos(8.7*t)*q),sc=(.92,.315+.686*q,.413+.509*q))
        if o.name.startswith('Hair • lifted by the wind') and o.data.shape_keys:
            ks=o.data.shape_keys;ks.animation_data_clear()
            channel=ks.key_blocks['Rising gust']
            for f in a.age:
                channel.value=.213+.272*ease(f,3,18)-.302*ease(f,39,65)+.475*ease(f,77,103)+.071*sin(.237*f+.03)
                key(channel,int(f),'value')

def dress(a,d):
    from road import trainers,fit_waist
    from squall import loose
    from windcoat import marl
    from dexterity import tailor
    from nape import settle
    body=a.head.parent
    top,rib,seam,under=marl(a)
    for ob in list(body.children_recursive):
        if ob.hide_render or ob.type not in ('MESH','CURVE') or not ob.data.materials:continue
        if ob.name.startswith(('Sweatshirt','Hood • shoulder load','Hood • pull back')):
            ob.data.materials[0]=top
        elif ob.name.startswith(('Rolled hood seam','Bottom band','Knit • facing','Cowl')):
            ob.data.materials[0]=rib
        elif ob.name.startswith(('Seam • facing','Shoulder stitch','Drawstring','Worn edge')):
            ob.data.materials[0]=seam
    denim=mat('Indigo charcoal • trousers','1f2227',.851,.011,.004*a.gain,grain=.819,scale=293,bump=.0012,luster=.067)
    welt=mat('Indigo charcoal • welt','282c32',.891,.016,grain=.617,scale=346,bump=.000733)
    for ob in body.parent.children:
        if ob.hide_render or not ob.name.startswith(('Cargo trousers','Stitch • leg')):continue
        ob.data.materials[0]=denim if ob.name.startswith('Cargo trousers') else welt
        for v in ob.data.vertices:
            x,y,z=v.co;phi=atan2(y,x)
            w=ease(z,.16,.349)*ease(z,.81,.706)
            amount=.0131*cos(7*phi+27*z)*w+.039*cos(109*z+2.36*sin(3.66*phi+.61))*w*w
            amount+=.062*cos(181*z-1.655*sin(4.6*phi))*exp(-((z-.442)/.054)**2)
            amount+=.036*sin(102*z+.62*cos(5.*phi))*exp(-((z-.712)/.059)**2)
            v.co.x*=1.+amount;v.co.y*=1.+amount
    shirt=a.s.objects['Sweatshirt']
    shirt.data.materials[1]=rib
    for point in shirt.data.vertices:
        x,y,z=point.co
        edge=ease(z,.074,-.024)
        point.co.x=x*(1.+.039*edge)
        point.co.y=y*(1.+.028*edge)
        point.co.z-=.017*edge
    fit_waist(a,body)
    rim_contact.curve(a,d)
    tailor(a,d)
    overarm(a,body,top)
    trainers(a,body)
    for side in 'RL':
        ankle=next(o for o in body.parent.children if o.name.startswith(side+' • instep'))
        sole=next(o for o in ankle.children if o.name.startswith('White midsole'))
        sole.data.materials[0]=mat('Midsole • smoke','56595b',.846,.019,grain=.511,scale=495,bump=.00034)
        sole.data.materials[1]=mat('Midsole • salt','ded7ce',.78,.011,grain=.611,scale=551,bump=.000267,glow=.035)
    if a.n==10:bridle(a)
    if a.n==12:
        from canopy_links import install
        rim_contact.rigging(a,d)
        install(a)
        settle(a)
    loose(a)
    a.s.frame_set(1)
def doctor(a,d):
    from gloved_performance import make
    make(a)
    # Keep the bright rim of the silver hair and let the brow fall into shade.
    for ob in a.s.objects:
        if ob.type=='LIGHT':
            factor={'The wall light':.634,'Silver hair • rim':1.21,'Slate':.64,'Wet blue':.72,
                    'Under the lamp':.792,'On the drums':.766,'Low fog':.814}
            ob.data.energy*=factor.get(ob.name,.921)
    m=bpy.data.materials['Suspension in glass']
    bs=next(node for node in m.node_tree.nodes if node.type=='BSDF_PRINCIPLED')
    socket(bs,'Emission Strength',1.47)
    overarm(a,a.head.parent)
    a.s.frame_set(1)
def make(spec):
    from side_rig import wear
    n,tag,profile,spp=spec.split(':')
    n=int(n)
    a,d=describe(n,{10:'r52e',12:'r54d',27:'r68h'}[n])
    with group('At a distance • transferred performance'):
        if n in (10,27):wear(a,profile)
        if n==27:doctor(a,d)
        else:dress(a,d)
    finish(a,tag,int(spp))
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        make(arg)
