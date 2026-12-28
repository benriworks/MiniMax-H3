"""Rebuild the soft indigo bag under the two existing shoulder-strap loops."""
from cvplayer import *

def satchel(parent):
    for item in list(parent.children):
        if not item.name.startswith('Steel loop'):hide(item)
    m=mat('Weekender • washed canvas','122943',.688,.018,grain=.513,scale=326,bump=.00049)
    base=mat('Weekender • rubber foot','0a1627',.569,.047,grain=.516,scale=183,bump=.00062)
    edge=mat('Weekender • worn piping','2d4562',.523,.058,grain=.456,scale=652,bump=.00036)
    band=mat('Weekender • webbing','182943',.66,.026,grain=.504,scale=361,bump=.000411)
    zipm=mat('Weekender • binding','131c2a',.647,.013,grain=.55,scale=453,bump=.000411)
    metal=mat('Weekender • gunmetal','6f7a84',.335,.824,grain=.243,scale=633,bump=.000251)
    # Rounded rectangular section. The weight of the contents holds the
    # base out, with side gussets collapsing inwards at the two high points.
    n=144
    angles=np.arange(n)*pi2/n
    def power(z,p):return np.sign(z)*np.abs(z)**p
    def pattern(theta,t):
        t,theta=np.broadcast_arrays(t,theta)
        u=power(np.cos(theta),.742)
        v=power(np.sin(theta),.719)
        k=[0,.03,.054,.073,.109,.172,.248,.343,.423,.51,.655,.811,.882,.938,.972,1.]
        h=[-.168,-.166,-.157,-.14,-.12,-.101,-.083,-.053,-.032,.003,.048,.093,.114,.124,.133,.135]
        a=[.018,.092,.121,.127,.124,.126,.13,.134,.131,.119,.115,.088,.065,.041,.023,.0061]
        b=[.071,.174,.199,.21,.212,.211,.215,.213,.212,.213,.202,.189,.182,.177,.173,.17]
        x=u*np.interp(t,k,a)
        y=v*np.interp(t,k,b)
        z=np.interp(t,k,h)
        gusset=cyc(t,.08,.49)*cyc(abs(v),.69,.985)*np.exp(-np.square(x/.042))
        cap=cyc(t,.67,.978)
        flex=cyc(t,.031,.167)*cyc(t,1.,.84)
        pull=cyc(t,.18,.95)
        y-=np.sign(v)*gusset*(.037-.021*cap)
        z+=(.0154*abs(v)**2-.023*np.cos(theta)**2)*pull
        z-=.021*cyc(t,.061,.831)*cyc(v,-.12,-.781)
        z+=np.maximum(0.,v)*.011*cap
        x+=.0083*cyc(v,.42,-.721)*cyc(t,.102,.607)*cyc(t,.995,.738)
        # Pull three tapered valleys down from each binding. Change the
        # pitch near the base, where horizontal wrinkles collect at the hem.
        valley=.0
        for lean,center,shift in [(-.161,-.131,.3),(.36,-.033,2.4),(-.237,.085,4.9),(.185,.137,2.93)]:
            d=y-lean*z-center-.013*np.sin(26.*z+shift)
            valley+=-.0183*np.exp(-(d/.0108)**2)+.00886*np.exp(-((d-.0137)/.013)**2)
        A=46.*t+2.53*np.sin(4.*theta+.284*t)+1.827*np.cos(3.*theta-7.6*t)
        wave=.00448*np.sin(A)*cyc(t,.73,.038)+.00311*np.cos(11.*theta+8.35*t)
        wave+=.00332*np.sin(17.*theta+t*9.12+.744*np.sin(A*.3))+.00241*np.sin(29*theta-8.78*t)
        x+=u*(wave+valley*(.47+.57*pull))*flex
        x*=1.-.169*cyc(x,.028,.122)*cyc(v,-.238,.883)
        y+=v*wave*flex
        z+=flex*(.0067*np.sin(8.12*t-6.*theta)+.0041*np.sin(10.*theta+15.*t))
        z+=.00485*np.sin(19.*v+.463)*cap
        return np.stack([x,y,z],-1)
    strata=np.linspace(0.,1.,78)
    rings=pattern(angles,strata[:,None])
    faces=grid(n,len(strata),True)
    ids=(np.arange(len(faces))//n<12).astype(int).tolist()
    faces.extend([tuple(reversed(range(n))),tuple(range(n*(len(strata)-1),n*len(strata)))])
    ids.extend([1,0])
    mesh('Weekender • folded body',rings.reshape(-1,3),faces,[m,base],parent,smooth=True,mid=ids)
    for j in (6,12):
        line('Weekender • bottom welt',rings[j].tolist(),.00313,edge,parent,bz=False,loop=True)
    for k in [19,53,91,125]:
        # Broad strips and double rows of stitching. The woven tapes
        # follow the fabric until they enter the upper binding.
        cols=(np.arange(-4,5)+k)%n
        panel=rings[8:76,cols].copy()
        panel[:,:,:2]*=1.021
        panel[:,:,2]+=.00138
        mesh('Weekender • load path',panel.reshape(-1,3),grid(9,len(panel)),band,parent,smooth=True)
        for j in [0,8]:
            line('Weekender • blue stitching',panel[:,j].tolist(),.00149,edge,parent,bz=False)
    end=np.linspace(-1,1,73)
    x=.0029*np.sin(11.*end)
    z=.1396+.014*end**2+.00485*np.sin(19.*end+.463)-.021*cyc(end,-.12,-.781)+.011*np.maximum(0.,end)
    pts=np.stack([x,.171*end,z],1)
    line('Weekender • folded zipper',pts.tolist(),.0093,zipm,parent,bz=False)
    line('Weekender • teeth',(pts+[.0,.0,.0086]).tolist(),.001286,metal,parent,bz=False)
    for j in (6,8):
        box('Weekender • slider',tuple(pts[j]+[.0,0.,.0097]),(.016,.012,.007),metal,parent,.0024)
        line('Weekender • tab',[pts[j]+[0.,0.,.0112],pts[j]+[.023,.003,.0024],
            pts[j]+[.047,.005,-.014]],.00361,edge,parent)
    for side in [-1.,1.]:
        box('Weekender • ring tape',(.0,side*.164,.125),(.034,.034,.045),band,parent,.007)
        for v in [-1.,1.]:
            line('Weekender • keeper',[(.024*v,.158*side,.103),(.017*v,.164*side,.133),(.006*v,.172*side,.137)],.0049,edge,parent)
