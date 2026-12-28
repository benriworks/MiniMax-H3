"""Reduce alternating sharp folds, retain the elbow and knee clearances."""
from cvplayer import *
from hall_wash import bounce,adjust,channel,set_value,regrade,dim

def fitted(o):
    yield o.data.vertices
    if o.data.shape_keys:
        for block in o.data.shape_keys.key_blocks:yield block.data
def blend_hem(s,n,level):
    coat=s.objects['Sweatshirt']
    assert len(coat.data.vertices)==109*96
    # Ease the broad front panel between the elbows but leave the clearance
    # behind the upper legs. The side seam at the elevated knee is taut.
    A=np.arange(-7,8)
    weights=np.exp(-.5*(A/3.19)**2);weights/=weights.sum()
    for v in fitted(coat):
        p=np.empty((109,96,3),'f')
        v.foreach_get('co',p.ravel())
        x,y,z=p.transpose(2,0,1)
        r=np.hypot(x,y)
        m=sum(w*np.roll(r,j,0) for j,w in zip(A,weights))
        avg=.61*m+.166*(np.roll(m,2,1)+np.roll(m,-2,1))+.029*(np.roll(m,4,1)+np.roll(m,-4,1))
        blend=cyc(z,.042,.166)*cyc(z,.463,.36)
        g=cyc(-y,.014,.096)
        h=.529*blend*(.63+.37*g)
        smooth=(avg-r)*h
        pressure=cyc(z,.166,.27)*cyc(z,.453,.372)*g
        radial=np.minimum(.00034,np.maximum(-.0048,smooth))-.00093*pressure
        p[:,:,:2]*=(1.+radial/np.maximum(.009,r))[:,:,None]
        v.foreach_set('co',p.ravel())
    coat.data.update()
    for o in s.objects:
        if o.hide_render or o.type!='MESH' or not o.name.startswith(('Crossed hood • fleece','Hood • rib')):continue
        for v in fitted(o):
            p=np.empty((len(v),3),'f')
            v.foreach_get('co',p.ravel())
            x,y,z=p.T
            shoulder=cyc(x,.04,.136)
            low=cyc(z,.578,.451)
            near=cyc(-y,.014,.114)
            back=cyc(y,.019,.081)
            # Redistribute cloth from the side of the neck towards the back.
            x-=.0129*shoulder*(1.-.72*back)
            z+=.01284*back+.00411*shoulder-.00957*low*near
            y+=.01731*near+.00319*shoulder*np.sin(64.5*z+19*x)
            y+=.01193*back
            v.foreach_set('co',p.ravel())
        o.data.update()

def lighting(s,n,level):
    c=s.objects
    if n==31:
        adjust('Ankle • wet',(.658,.614,.623),.794,.147,.007)
        dim(s,[('Sleeve • over the shallow pool',.749),('Sole • worn edges',.471),('Water along the lower leg',.637),
               ('Neon fog',.931),('The flash on wet shoes',.916)])
        b=channel(c['Ripples in the shallow pool'].data.materials[0].name)
        t=b.id_data
        # A broken strip reflected by the water. Frame-to-frame changes
        # follow the normal of the moving surface, not frame noise.
        for node in t.nodes:
            if node.type=='VECT_MATH' and abs(node.location.x+2483)<1.:node.inputs[1].default_value=(12.45,.318,0.)
            if node.type=='MIX_RGB' and abs(node.location.x+4628)<1.:node.inputs[0].default_value=.588
            if node.type=='MATH' and abs(node.location.x+2756)<1.:node.inputs[1].default_value=14.177
        socket(b,'Coat Roughness',.054)
        regrade(t,b.inputs['Coat Weight'],(.616,)*3,(-943,7789))
        bounce(s,'Skylight on the far fabric',(.556,.47,1.456),(.051,-.189,.58),'caecff',48.73,.081,(3,4),1.142,.711)
        bounce(s,'Pipe reflected in the leather',(.527,.187,.392),(.226,-.321,.074),'98d7ee',12.411,.033,(6,),.457,.992)
        bounce(s,'Tangled laces',(.039,-.627,.636),(.119,-.274,.091),'94bfd8',4.04,.082,(6,),.358,.971)
        c['Ceiling tube'].data.energy*=1.167
        c['Ceiling tube.001'].data.energy*=1.286
    else:
        dim(s,[('Top of the damp sleeve',.593),('Seam at the leading wrist',.649),
               ('The light under the raised arm',.809),('Pipes above the shooting arm',.892)])
        adjust('Cuff • rib knit',(.627,.676,.697),.901,.079,.003,.015)
        adjust('Cuff • catching the light',(.639,.729,.756),.837,.11,.002)
        adjust('Indigo • woven jersey',(.926,.893,.849),.848,.107,.004,.019)
        adjust('Hood • wet piping',(.417,.446,.475),.819,.107,.001)
        # Small bright overhead source and a soft reflected wash on the ear.
        bounce(s,'The corridor behind the raised hood',(.431,.512,1.489),(.067,-.167,.891),'dcf5e8',42.93,.138,(3,4),.631,.468)
        ears=[o for o in c if o.name.startswith('Pinna • modelled')]
        bounce(s,'A warm edge on the ear',(.388,-.092,1.403),(.037,-.271,1.08),'ddedbb',3.746,.341,ears,.267,.578)
        s.camera.data.dof.aperture_fstop=4.213
    s.frame_set(1)
