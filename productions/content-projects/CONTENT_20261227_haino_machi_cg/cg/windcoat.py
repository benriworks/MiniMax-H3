"""Nagi • fleece, overlocked seams, pocket, turned cuffs and a double lined hood."""
from cvplayer import *

def marl(a):
    from atmos import variation,blend,ramp
    night=a.n in (25,26)
    fleece=mat('Pullover • diagonal knit','292f32' if night else '35393d',.846,.023,
               grain=.17,scale=477,bump=.000313,luster=.043)
    t=fleece.node_tree
    bs=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED')
    tex=newnode(t,'ShaderNodeTexCoord',(-2461,1212)).outputs['Object']
    broad=variation(t,tex,7.07,4.83,.594,(-2214,1412),.53)
    chalk=variation(t,tex,234.,3.618,.691,(-2239,981),.39)
    p=ramp(t,broad,[(.24,'181e22'),(.374,'282e31'),(.55,'363d41'),(.688,'484f51'),(.788,'565957')],(-2001,1311))
    s=ramp(t,chalk,[(.28,'48494d'),(.537,'b1b6b8'),(.66,'ced5d2'),(.82,'e3e5e3')],(-1983,944))
    q=blend(t,p,s,.347,(-1511,1177),'MULTIPLY')
    colour='292f31' if a.n==25 else '282a2c' if a.n==26 else '383c40'
    base=blend(t,q,colour,.528 if night else .449,(-1171,1177))
    if a.n in (2,3,4,5,9,10,12,13,23,24,26,36):
        # The small loops of cotton catch the blue skylight between the folds.
        h=variation(t,tex,508.,3.71,.627,(-1864,584),.416)
        g=ramp(t,h,[(.305,'24282b'),(.467,'363f44'),(.57,'4b565e'),(.786,'868b8c')],(-1575,556))
        base=blend(t,base,g,.314 if a.n==26 else .429,(-941,773))
        socket(bs,'Sheen Weight',.069)
    if a.n in (5,36):
        base=blend(t,base,'403842' if a.n==5 else '3b393b',.394,(-711,1360))
        socket(bs,'Sheen Weight',.117 if a.n==36 else .076)
    if a.n in (4,9,13):
        base=blend(t,base,'4d5057' if a.n==13 else '434954',.231,(-623,1088))
    t.links.new(base,bs.inputs['Base Color'])
    socket(bs,'Specular IOR Level',.166)
    rib=mat('Rib • double layer','272c30' if night else '2d3339',.866,.021,grain=.593,scale=703,bump=.00054,luster=.034)
    seam=mat('Raised seam • hem','3c4447' if night else '454d4f',.843,.026,grain=.425,scale=814,bump=.000375)
    under=mat('Lined hood • interior','1b2024' if night else '20262a',.944,grain=.467,scale=405,bump=.00037)
    return fleece,rib,seam,under

def cloth(a,body,color):
    from sleeve_drape import cubic
    fleece,rib,seam,under=color
    old=next(o for o in body.children if o.name.startswith('Sweatshirt'))
    v=np.asarray([v.co[:] for v in old.data.vertices])
    cut=v.reshape(-1,48,3)
    assert len(cut) in (28,33)
    hide(old)
    U=144
    angle=np.arange(U)*48/U
    j=angle.astype(int)
    control=cubic(*[cut[:,(j+k)%48] for k in (-1,0,1,2)],(angle-j)[None,:,None])
    t=np.linspace(0.,len(cut)-1,197)
    h=np.minimum(len(cut)-2,t.astype(int))
    p=cubic(*[control[np.clip(h+k,0,len(cut)-1)] for k in (-1,0,1,2)],(t-h)[:,None,None])
    x,y,z=p.transpose(2,0,1).copy()
    a0=np.arange(U)[None,:]*pi2/U
    s=np.sin(a0);c=np.cos(a0)
    back=cyc(s,-.341,.457)
    zmin=-.017 if a.n==24 else .003
    close=cyc(z,zmin-.014,zmin+.024)
    border=cyc(z,.529,.431)
    # A crease from each shoulder converges to the small of the back.
    lean=.0194*s*np.cos(3.*a0+4.17*z)+.0151*np.sin(z*14.7+2.1*a0)
    wall=.00223*np.cos(15.*a0-11.64*z+.91*np.sin(7.7*a0))+.00164*np.cos(12.*a0+2.*z)
    drape=(.0059*np.cos(9.*a0+2.*s+8.8*z)+.00294*np.sin(12.*a0-8.1*z))*back
    d=.0029*np.cos((z+lean)*51.+4.1*a0+.93*np.sin(7.*a0+z*40.))
    d+=.00649*np.sin(89.*(z+lean)-2.*a0+.611*np.cos(9.292*a0))*np.exp(-((z-.066)/.071)**2)
    d+=.00387*np.sin(126.*z+8.*a0-1.3*np.sin(32.*z))*np.exp(-((z-.265)/.091)**2)*abs(c)**4
    d+=.00383*np.cos((a0-3.141)*4+31.*z)*cyc(z,.217,.361)
    d=(d+wall+drape)*border*close
    if a.n==24:
        # The broad planes are nearly smooth where the back catches the sky.
        # Suppress the old large-amplitude ring distortion before adding folds.
        mean_x=np.mean(x,1,keepdims=True)
        mean_y=np.mean(y,1,keepdims=True)
        rw=np.sqrt(np.mean((x-mean_x)**2,axis=1,keepdims=True)*2)
        rd=np.sqrt(np.mean((y-mean_y)**2,axis=1,keepdims=True)*2)
        def smooth_profile(a):
            a=np.pad(a,((10,10),(0,0)),mode='edge')
            return sum(a[i:len(a)-20+i] for i in range(21))/21
        waist=cyc(z,.012,.066)*cyc(z,.479,.379)
        x=.277*x+.723*(rw*c+mean_x)+.89*waist*(smooth_profile(rw)-rw)*c
        y=.214*y+.786*(rd*s+mean_y)+.951*waist*(smooth_profile(rd)-rd)*s
        x+=.0197*cyc(z,.32,.449)*cyc(z,.527,.457)*c
        y+=.0171*cyc(z,.302,.445)*cyc(z,.524,.456)*s*abs(c)**2
        x+=.0021*np.cos(8*a0+14.*z)*waist*c
        y+=.0053*np.cos(8*a0+13.*z)*waist*s
        d*=.294
        d+=.0057*cyc(z,.38,.21)*cyc(z,.021,.064)
        d+=.0043*cyc(z,.437,.241)*back*cyc(z,.009,.078)
        d+=.00383*np.cos(19.*a0+1.71*np.sin(14*z)+5.77*z)*back*close*border
        d+=.0037*np.cos(2.79*a0+14.2*z)*close*border
        z-=.0169*cyc(z,.161,.019)
        p[:,:,2]=z
        y*=1.-.029*cyc(z,.149,.44)
        x*=1.-.029*cyc(z,.292,.065)
    elif a.n==25:
        d*=.731*cyc(s,-1.,-.043)+.229
    else:
        # Join the shoulder cap, collar seam and front panel.
        d*=.709
        gather=cyc(z,.333,.449)*cyc(z,.528,.474)
        x+=.0121*c*gather
        y+=.0111*s*abs(c)**2*gather
        # Continuous, sloping shoulder line where the load-bearing seams ended.
        u=cyc(z,.363,.445)
        top=cyc(z,.391,.486)
        ix=.037*top*cyc(abs(x),.05,.206)
        sx=np.clip((z-.389)/.179,.0,.999)
        smooth_width=.2038*np.sqrt(np.maximum(.0,1.-sx**2))
        x+=.817*u*(smooth_width*c-x)
        smooth_depth=.129-.036*sx-.031*sx*sx
        y+=.713*u*((smooth_depth*s-.008)-y)
        z-=ix+.0066*cyc(s,.223,.832)*top
        z-=.0235*cyc(z,.089,.018)*cyc(s,.145,-.591)
        p[:,:,2]=z
        d+=.00269*np.cos(14.7*a0+11*z)*gather
        x*=1.-.024*cyc(z,.236,.021)
    if a.n==4:
        # The shoulder is already up against the wind. Bias the compression
        # ridges toward the axilla and away from her moving hand.
        u=cyc(z,.164,.265)*cyc(z,.549,.447)
        vfront=cyc(s,.0,-.82)*u
        d+=.00332*np.cos(89.3*(z+.379*x)+1.917*c)*vfront
        d+=.00271*np.sin((z-.211*x+.0114*np.cos(22.*x))*118.2)*vfront
        d+=.00385*np.sin(12.*a0+5.7*z)*close*border
        d+=.0083*cyc(z,-.017,.057)*cyc(z,.219,.13)*abs(c)**.817
        x+=.00361*c-.0068*u*(cyc(z,.324,.443))
        y+=.0021*s
        # Tension between the elevated shoulder and the opposite hem
        # flattens the centre panel. Keep most of the gathers at the sides.
        scale=cyc(z,-.066,.012)*cyc(z,.51,.398)
        def smooth_panel(a):
            return sum(np.roll(a,k,axis=1) for k in range(-6,7))/13.
        x+=.562*scale*(smooth_panel(x)-x)
        y+=.681*scale*(smooth_panel(y)-y)
        d*=.451+.178*abs(c)
        d+=.00313*np.cos(122.*(z+.287*x+.0218*c))*u*cyc(s,.01,-.812)
        z-=.00137*scale*np.sin(5.73*a0+21.*z)
        z+=.0348*cyc(z,.054,-.049)
        z+=.0095*cyc(z,.249,.018)*cyc(s,.213,-.736)
        from hood_tailor import fall
        fall(x,y,z,d,s,c)
        zmin=.013
    if a.n in (5,36):
        # These two backs need large, quiet planes and a roll at the hem.
        # Remove most of the transverse banding in the old sweatshirt.
        shoulder=cyc(z,.267,.457)
        mask=cyc(z,-.036,.049)*cyc(z,.469,.384)
        s0=cyc(s,-.063,.71)
        backpanel=cyc(s,-.513,.12)*mask
        line1=np.clip(np.abs(np.abs(c)-(.603+.17*z+.045*np.sin(17*z+2*a0))),.0,.746)
        side=cyc(abs(c),.417,.931)
        flap=np.exp(-np.square((z-.063+.018*np.sin(4*a0-1.22))/.024))
        tau=z+.021*np.cos(4.*a0+5.*z)+.012*np.sin(3.*a0+12.8*z)
        d*=.24
        w0=.143+.021*cyc(z,.172,.385)+.019*cyc(z,.224,.019)
        w0+=.00551*flap
        p0=.102+.012*cyc(z,.251,.414)+.027*cyc(z,.165,.036)
        x+=(w0*c-x)*.838*mask
        y+=((p0*s+.0004)-y)*.841*backpanel
        # Broad raglan seam and its compression folds.
        d+=.0093*backpanel*(.51+side)*np.sin(11.*a0+.88*np.sin(11.*z)+.93*z)
        d-=.0129*backpanel*cyc(z,.048,.109)*np.exp(-np.square(line1/.071))
        d+=.0054*np.sin(74*tau+1.177)*mask*cyc(z,.211,.036)
        d+=.0021*np.cos(112*tau+1.956*a0)*abs(c)**2*mask
        d+=.00983*flap
        x*=1.-.026*shoulder
        z-=.024*cyc(z,.166,-.059)
        z+=.00471*np.cos(4*a0+.371)*cyc(z,.161,.057)
        zmin=-.0184
    # Narrow waistband and a soft, overhanging fold just above it.
    d+=.00087*np.sin(71*a0+2.0*z)*(1.-close)
    p[:,:,0]=x+c*d
    p[:,:,1]=y+s*d
    p[:,:,2]=z+.0043*np.sin(7*a0+35*z+2.*s)*close*border
    p[:,:,2]-=(.01 if a.n==24 else .009 if a.n in (4,26) else .038)*cyc(z,.384,.528)*cyc(s,.149,-.869)
    # Turn the high points at the old neck inside the knitted collar.
    p[:,:,2]-=(.017 if a.n in (4,24,26) else .049)*cyc(z,.462,.526)
    md=(np.mean(z,1)[:,None]<zmin+.007)*np.ones((1,U),dtype=int)
    ids=np.r_[md[:-1].ravel(),[1,0]]
    fs=walls(len(p),U)
    ob=mesh('Pullover • shaped back',p.reshape(-1,3),fs,[fleece,rib],body,mid=ids,smooth=True)
    subdiv(ob,1)
    for j in (1,4):
        ii=np.argmin(np.abs(z.mean(1)-zmin-.006))+j
        b=p[ii]+np.c_[.00127*c[0],.00127*s[0],np.zeros(U)]
        line('Hem • folded over',np.vstack([b,b[0]]),.00134 if j==1 else .000731,rib if j==1 else seam,body,1,bz=False)
    # Visible seam from the dropped shoulder to the waist.
    for j in (0,U//2):
        ids=np.where((z[:,j]>zmin+.01)&(z[:,j]<.451))[0]
        guide=p[ids,j].copy()
        guide[:,0]+=.00172*np.sign(guide[:,0])
        line('Pullover • side seam',guide,.00147,rib,body,1,bz=False)
    return ob

def collar(a,body,color):
    fleece,rib,seam,under=color
    n=156
    u=np.arange(n)*pi2/n
    # Sample front, back, and two side points at the same thickness while
    # the band continuously changes slope round the neck.
    U=u[None,:];c=np.cos(U);s=np.sin(U)
    front=cyc(c,.032,.814)
    column=np.array([
         [.072,.076,.079,.461],
         [.088,.093,.098,.512],
         [.095,.104,.105,.531],
         [.103,.111,.114,.537],
         [.114,.119,.125,.535],
         [.123,.121,.131,.528],
         [.127,.121,.128,.517],
         [.13,.14,.124,.508],
         [.134,.142,.118,.492],
         [.135,.133,.126,.483],
         [.129,.13,.122,.472],
         [.119,.131,.119,.451],
         [.107,.124,.118,.442],
         [.094,.103,.091,.431],
         [.078,.086,.079,.438]])
    rx,ry,bk,z=curve(column[None],89)[0].T[:,:,None]
    v=np.linspace(.0,1.,len(z))[:,None]
    r=.0023*np.cos(9*U-.228+5.23*v)+.00181*np.sin(7*U+3.61*v)
    z0=z+.0196*(-c)+.00517*np.sin(2*U+.4)*np.sin(pi*v)
    z0-=front*(.0313+.0161*np.sin(v*pi)+.023*np.cos(U*3+v*1.68))
    z0+=.00671*np.sin(4.1*U+2.*v+.611*np.cos(7*v))+.00243*np.cos(9.*U+v*11.)
    if a.n==24:z0-=.0101*cyc(c,.59,-.255)+.0064*cyc(abs(s),.453,.991)
    if a.n==25:
        z0-=.0084*cyc(abs(s),.522,.937)
    if a.n==26:
        z0+=.0723*cyc(c,-.392,.63)*cyc(z,.437,.512)
        z0+=.018*cyc(c,-.453,.918)
    x=(rx+r)*s+.007*(v-.5)
    y=-(ry*front+bk*(1.-front)+r)*c-.0095+.0031*np.sin(5*U-3*v)
    if a.n==25:
        x*=1.-.174*cyc(abs(s),.515,.96)*cyc(z0,.421,.512)
    if a.n==26:
        y+=.0161*front*cyc(z0,.465,.543)
        x*=1.-.062*cyc(z0,.451,.531)
    p=np.stack([x,y,z0],axis=2)
    ids=np.repeat(np.where(np.arange(len(v)-1)<15,1,0),n)
    o=mesh('Cowl • double ply',p.reshape(-1,3),grid(n,len(v),True),[fleece,under],body,mid=ids,smooth=True)
    subdiv(o,1);thick(o,.0034)
    for j in [17,23,27]:
        points=p[j].copy()
        points+=np.c_[s[0],-c[0],np.ones(n)]*.0012
        line('Cowl • folded throat',np.vstack([points,points[0]]),.00161 if j==17 else .00069,fleece if j==17 else seam,body,1,bz=False)


def pulled_back(a,body,color):
    fleece,rib,seam,under=color
    # The hood is a bag normal to the back. Construct the folded shell from
    # the neck to the lower point and return the other side inside it.
    curves=np.array([ # half width, central rear depth, side y, centre z, side z
       [.052,.069,.008,.49,.48],[.09,.091,-.008,.555,.513],
       [.117,.117,-.016,.563,.533],[.129,.149,-.016,.558,.529],
       [.134,.162,-.016,.549,.517],[.131,.159,-.01,.533,.508],
       [.137,.165,-.004,.526,.507],[.138,.176,.012,.52,.504],
       [.144,.191,.023,.504,.497],[.144,.192,.027,.491,.497],
       [.143,.187,.028,.469,.5],[.137,.172,.024,.456,.493],
       [.138,.165,.015,.45,.486],[.142,.186,.016,.441,.482],
       [.145,.204,.022,.435,.48],[.144,.213,.025,.423,.474],
       [.141,.217,.029,.411,.471],[.138,.216,.032,.402,.468],
       [.135,.209,.032,.391,.464],[.123,.205,.031,.386,.455],
       [.116,.194,.046,.374,.451],[.073,.139,.042,.38,.439],
       [.04,.048,.018,.418,.423]])
    count=119
    w,d,y,z,h=curve(curves[None],119)[0].T[:,:,None]
    # Side seam falls below the outer edge of the shoulder.
    theta=np.linspace(-1.983,1.983,count)[None]
    u=np.linspace(0.,1.,len(z))[:,None]
    s=np.sin(theta);c=np.cos(theta)
    side=np.minimum(1.,np.abs(theta)/1.738)
    wrap=cyc(side,.66,1.)
    ripple=.0071*np.cos(3.57*theta+7.3*u)+.00311*np.sin(9.13*theta-6.91*u)
    ripple+=.00361*np.cos(10.76*theta+12.4*u)*np.sin(u*pi)
    roll=cyc(u,.183,.528)
    X=(w+ripple)*s+.0028*np.cos(11.*u+theta*2.71)+.009*u
    Y=y+(d-y)*c+(.00811*np.cos(9*u+2*theta)+.00422*np.sin(14.1*theta+3.*u))*np.sin(pi*u)
    Y-=.00676*np.cos(11.1*theta-3.9*u)*cyc(u,.398,.127)-.0057*np.sin(theta*5.1)
    Z=z+(h-z)*side**1.639
    Z+=.0093*np.sin(2.92*theta-4.61*u)+.00426*np.cos(3.72*theta-11.4*u)+ripple
    Z-=.0384*wrap*roll+.00891*np.sin(1.27*theta)
    Z-=.00711*cyc(u,.534,.909)*cyc(abs(theta),1.69,.11)
    if a.n==24:
        # Set the two rolls to one another. Take up excess wool at the nape.
        Z-=.0143+.0291*cyc(u,.311,.817)*cyc(abs(theta),1.586,.15)
        Z+=.0078*side-.0086*cyc(abs(theta),1.51,.231)*np.sin(2.4*pi*u)
        Z-=.0058*np.sin(2.92*theta-4.61*u)+.0029*np.cos(3.72*theta-11.4*u)+.546*ripple
        Y-=.0073*np.cos(9*u+2*theta)*np.sin(pi*u)
        Y-=.0061*cyc(u,.54,.826)*cyc(abs(theta),1.527,.317)
        Z-=.0131*np.exp(-((u-.32)/.17)**2)*side**1.161
        Y-=.011*cyc(u,.084,.232)*cyc(u,.881,.583)*c
        X*=.948
        Z+=.0041*np.sin(2*theta-13.13*u)*np.sin(pi*u)
        Y+=.00351*np.cos(2.7*theta+17.351*u)*c
    if a.n==25:
        # The hood flattens under the container. At the nape the shoulder
        # loops run outside the edge of the double layer.
        X*=.941-.132*cyc(Z,.451,.526)
        Y*=.917-.131*cyc(Z,.478,.405)
        Z-=.00681+.01063*wrap
    elif a.n==26:
        Z-=.0195+.0133*wrap;Y*=.969
    if a.n in (5,36):
        # Turn the top seam down and ease out the point between the shoulders.
        taper=cyc(u,.114,.289)*cyc(abs(theta),1.76,.331)
        X*=1.071 if a.n==36 else .972
        Y*=.897
        Y+=.00224*np.sin(theta*5.81+u*18.)+.0117*taper
        Z-=.0158+.059*cyc(u,.391,.782)*cyc(abs(theta),1.53,.23)
        Z+=.0122*cyc(u,.418,.184)*cyc(abs(theta),1.731,.911)
        if a.n==5:
            Z-=.0173*cyc(abs(theta),1.56,.219)
            Z-=.013*wrap
        else:
            Z+=.0081*np.cos(3.2*theta-2.44)*np.sin(u*pi)
    # Turn the front ends under the rolled neck.
    m=cyc(abs(theta),1.45,1.986)
    X*=1.-.298*m
    Y+=.0211*m
    Z-=m*(.0389+.0108*np.sin(10.*u))
    p=np.stack((X,Y,Z),2)
    ids=np.repeat(np.where(np.arange(len(u)-1)<13,1,0),count-1)
    o=mesh('Hood • slack and returned',p.reshape(-1,3),grid(count,len(u)),[fleece,under],body,mid=ids,smooth=True)
    thick(o,.0043);subdiv(o,1)
    for j,rad,tex in [(13,.00311,fleece),(14,.00112,seam),(18,.00134,fleece),(20,.000763,seam),(23,.00065,rib)]:
        points=p[j]+np.stack((s[0]*.00158,c[0]*.00148,c[0]*.00193),1)
        line('Turned hood • hem',points,rad,tex,body,1,bz=False)
    for k in (-1,0,1):
        points=p[:,count//2+k]
        delta=p[:,count//2+1,0]-p[:,count//2,0]
        points=points+np.stack([-.555*k*delta,np.ones(len(w))*.00253,np.cos(u[:,0]*11)*.00179],1)
        line('Overlocked seam',points,.00156 if not k else .000641,rib if not k else seam,body,1,bz=False)
    return o

def jacket(a):
    root=a.head.parent.parent
    chest=a.head.parent
    color=marl(a)
    top,rib,seam,under=color
    for q in list(chest.children):
        if q.name.startswith(('Cowl','Neck rib','Pooled hood','Fold binding','Seam','Rolled neckline',
                         'Shoulder stitch','Topstitch • raglan','Collar seam','Nape • gathered','Gathered collar')):
            hide(q)
        if q.name.startswith('Kangaroo pocket'):
            q.data.materials[0]=top
            q.scale.y*=.958 if a.n==25 else 1.044
        if q.name.startswith(('Piping','Pocket hem')):
            q.data.materials[0]=rib
            q.scale.y*=.958 if a.n==25 else 1.044
    shell=cloth(a,chest,color)
    if a.n==26:
        pocket_front(chest,shell,top,rib)
    collar(a,chest,color)
    pulled_back(a,chest,color)
    from dexterity import tailor
    from sleeve_drape import overarm
    d=np.load(DATA/f'cloth_{a.n:02d}_{a.input}.npz')
    assert d['sha']==a.data['sha']
    tailor(a,d)
    overarm(a,chest,top)
    for q in root.children:
        if q.name.startswith('Fleece • folds'):
            q.data.materials[1]=rib;q.data.materials[2]=rib
    if a.n==25:
        shoulder_pad(a,chest)
    if a.n==24:
        from anatomy import Q
        for w in root.children:
            if w.name.startswith(('L • wrist','R • wrist')):
                side=1. if w.name.startswith('L') else -1.
                n=96
                t=np.arange(n)[None,:]*pi2/n
                x=np.cos(t);z=np.sin(t)
                v=np.linspace(0.,1.,41)[:,None]
                edge=cyc(v,.381,.99)
                xx=.0366+.005*edge+.00121*np.cos(18.*v)
                zz=.036-.0068*edge+.0011*np.cos(18.*v)
                y=.044-.0934*v+.011*side*(-x)*v*v
                y+=.00147*np.cos(3.*t+7.*v)
                r=.000673*np.cos(43*t)+.000854*np.sin(6*t+7*v)
                X=(xx+r)*x-.0023*side*edge
                Z=(zz+r)*z-.0027*edge
                p=np.stack([X,y,Z],axis=2)
                ob=mesh('Long cuff • folded',p.reshape(-1,3),grid(n,len(v),True),rib,w,smooth=True)
                subdiv(ob,1);thick(ob,.00419)
                for j in (36,39):
                    line('Long cuff • welt',np.vstack([p[j],p[j,0]]),.00097,rib,w,1,bz=False)
        sole=next(q for q in root.children if q.name.startswith('L • instep'))
        for f in range(1,121):
            put(sole,f,rot=Q((0.,0.,40.33)))
    if a.n==26:
        from wet_lock import comb
        comb(a.skull)
        from wet_lock import crop_crown
        crop_crown(a)
        from sentry import place
        place(a)
    a.s.frame_set(1)

def shoulder_pad(a,body):
    """Conform the underside of the load straps to both shoulders before release."""
    from mathutils.bvhtree import BVHTree
    from sentry import evaluated
    s=a.s;s.frame_set(1)
    dg=bpy.context.evaluated_depsgraph_get()
    suit=[s.objects[n] for n in ('Cowl • double ply','Hood • slack and returned','Pullover • shaped back',
                                   'Fleece • folds -1','Fleece • folds 1')]
    co,fs=evaluated(dg,suit)
    inv=np.array(body.matrix_world.inverted())
    tree=BVHTree.FromPolygons(co@inv[:3,:3].T+inv[:3,3],fs)
    for name in 'RL':
        ob=s.objects['Load bearing pad • '+name]
        positions=ob.data.shape_keys.key_blocks
        m=body.matrix_world.inverted()@ob.matrix_world
        t=np.array(m)
        data=np.empty(len(ob.data.vertices)*3,dtype=np.float32)
        positions[0].data.foreach_get('co',data)
        p=data.reshape(-1,3)@t[:3,:3].T+t[:3,3]
        assert p.shape==(49*14,3)
        x,y,z=p.T
        slack=np.full(len(z),.051)
        for idx in np.flatnonzero(z>.456):
            q,_,_,_=tree.ray_cast(V((x[idx],y[idx],.715)),V((0,0,-1)),.614)
            if q is not None:slack[idx]=z[idx]-q.z
        allowed=np.maximum(slack-.0044,0.)
        weight=cyc(z,.457,.523)**.83*cyc(np.arange(len(z))//14,0,3)
        cap=.041*weight*cyc(y,.198,.069)
        # Follow the breadth of each strap. Its two edges contact the
        # cloth at different heights as it winds around the deltoid.
        fatigue=np.minimum(cap,allowed).reshape(-1,14)
        print('LOAD',name,'initial mean (mm)',np.round(fatigue.mean(1)[:15]*1000,1),flush=True)
        w=fatigue.copy()
        for j in range(12):
            adjacent=.5*(np.roll(w,1,0)+np.roll(w,-1,0))
            across=.5*(np.roll(w,1,1)+np.roll(w,-1,1))
            w=np.minimum(fatigue,w*.59+.21*adjacent+.2*across)
        # The rolled seam on her left is higher along the inward edge.
        # Tilt the support to meet the outer shoulder while leaving clearance.
        if name=='L':w*=.27+.73*cyc(abs(x).reshape(-1,14),.116,.146)
        sag=w.ravel()
        bodies=np.load(DATA/f'cloth_25_{a.input}.npz')['body']
        for k,b in enumerate(positions[:26]):
            up=np.asarray(ob.matrix_world.inverted())[:3,:3]@bodies[k,:3,2]
            b.data.foreach_get('co',data)
            p=data.reshape(-1,3).astype(float)
            p-=sag[:,None]*up*cyc(k,24.,15.)
            b.data.foreach_set('co',np.float32(p.ravel()))
        ob.data.update()
    s.frame_set(1)


def pocket_front(chest,shell,top,edge):
    """Cut a tapered pocket along the new chest instead of leaving a rigid flap."""
    from mathutils.bvhtree import BVHTree
    for ob in chest.children:
        if ob.name.startswith(('Kangaroo pocket','Pocket hem','Piping')):hide(ob)
    tree=BVHTree.FromPolygons([p.co for p in shell.data.vertices],[tuple(f.vertices) for f in shell.data.polygons])
    W=83;H=83
    v=np.linspace(0.,1.,H)[:,None];u=np.linspace(-1.,1.,W)[None,:]
    width=.131-.053*cyc(v,.409,.965)+.00116*np.sin(v*9.311)
    x=width*u
    z=.031+.178*v+.0022*np.cos(5*u+11*v)
    coords=np.zeros((H,W,3))
    for i,j in np.ndindex((H,W)):
        a=tree.ray_cast((x[i,j],-.336,z[i,j]),(0.,1.,0.),.35)
        assert a[0] is not None
        coords[i,j]=a[0]
    # The pocket follows broad folds, bridging small wrinkles underneath.
    y=coords[:,:,1]
    for j in range(12):y[1:-1,1:-1]=.25*(y[2:,1:-1]+y[:-2,1:-1]+y[1:-1,2:]+y[1:-1,:-2])
    coords[:,:,1]-=.00287+.0048*np.sin(pi*v)**2*np.cos(.57*pi*u)**2
    coords[:,:,1]-=.0023*np.cos(11.*u+3.*v)*np.sin(pi*v)
    coords[:,:,1]-=.0042*cyc(abs(u),.82,.98)*cyc(v,.27,.472)
    o=mesh('Relay pocket',coords.reshape(-1,3),grid(W,H),top,chest,smooth=True)
    subdiv(o,1);thick(o,.0019)
    for rail in (coords[:,0],coords[:,-1],coords[-1]):
        line('Lockstitched edge',rail,.00118,edge,chest,1,bz=False)
