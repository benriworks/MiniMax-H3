"""Uniform and glazed facepiece in the reverse angles of the pursuit."""
from anatomy import *

def visor(root):
    rubber=mat('Butyl • seal','161c1e',.415,grain=.32,scale=167,bump=.00023)
    dark=mat('Butyl • deep','0b1014',.561,grain=.15,scale=155,bump=.00051)
    steel=mat('Dull ring','535853',.324,.732,grain=.21,scale=114,bump=.00023)
    enamel=mat('Can • enamel','3d493b',.466,.27,grain=.13,scale=85,bump=.0007)
    # A single elastomer facepiece and central intake. These are not separate eyes.
    lathe('Facial seal',[(-.102,.025,.023,-.083),(-.094,.053,.059,-.072),(-.05,.073,.07,-.075),
        (-.014,.094,.058,-.062),(.018,.098,.068,-.045),(.054,.092,.063,-.042),(.081,.064,.033,-.036)],
        rubber,root,n=40,soft=2)
    lathe('Respirator',[(-.088,.027,.031,-.116),(-.064,.044,.058,-.122),
        (-.032,.039,.067,-.119),(.004,.023,.032,-.115),(.042,.013,.022,-.094),(.056,.004,.006,-.087)],
        dark,root,n=32,soft=2)
    cyl('Filter lock',(0,-.172,-.051),.031,.044,rubber,root,32,(106,0,0),.003)
    cyl('Valve',(0,-.193,-.057),.024,.008,dark,root,36,(106,0,0),.002)
    for i,r in enumerate([.008,.012,.016,.02,.024,.028]):
        hoop('Circular grill',(0,-.197+i*.00052,-.058),r,.00137,rubber,root,(106,0,0))
    hoop('Buckle • steel',(0,-.18,-.052),.029,.0023,steel,root,(106,0,0))
    glass=mat('Smoke tinted glass • visor','688097',.084,.42,alpha=.391)
    inner=mat('Skin in shadow','914b33',.711,grain=.148,scale=255,bump=.00021)
    sheen=mat('Silver line','b6937b',.116,.68)
    for s in (-1,1):
        o=empty('Lens ferrule',(s*.0442,-.107,.022),root,(3,-5*s,28*s))
        p=empty('Lens and socket',parent=o)
        p.scale=(1.143,1,.902)
        cyl('Frame',(0,-.0032,0),.0403,.0248,rubber,p,48,(90,0,0),.0028)
        ball('Recess',(0,-.0155,0),(.035,.003,.0325),inner,p,n=32,k=15)
        ball('Under brow',(0,-.0181,.013),(.028,.0017,.009),dark,p,rot=(0,-9*s,0))
        ball('Eye',(0,-.018,.0004),(.0155,.0022,.0057),'847675',p,n=24,k=14)
        ball('Dark iris',(-s*.0041,-.0201,.0017),(.0054,.001,.0058),dark,p)
        ball('Eye glint',(-s*.0033,-.021,.0036),.0011,'ddc9ab',p,n=8,k=4)
        hoop('Lens mount',(0,-.0167,0),.0353,.0045,dark,p,(90,0,0))
        hoop('Crimp',(0,-.0159,0),.0392,.00126,steel,p,(90,0,0))
        ball('Safety glass',(0,-.019,0),(.034,.0091,.034),glass,p,n=40,k=27)
        line('Glint on glass',[(.031*cos(t),-.023,.031*sin(t)) for t in np.linspace(.16,1.64,14)],.00056,sheen,p)
        o=empty('Side filter',(s*.075,-.097,-.043),root,(22,-9*s,64*s))
        cyl('Filter',(0,-.019,0),.042,.053,dark,o,36,(90,0,0),.004)
        cyl('Filter bell',(0,-.043,0),.037,.017,enamel,o,36,(90,0,0),.004)
        for i in range(6):
            hoop('Bell groove',(0,-.052,0),.0056*(1+i),.0017,dark,o,(90,0,0))
        for i in range(3):
            hoop('Seal',(0,-.009-.006*i,0),.0418,.0018,rubber,o,(90,0,0))
        hoop('Lip',(0,-.035,0),.042,.0016,steel,o,(90,0,0))

def helmet_plate(parent):
    root=empty('Helmet • contour and facepiece',parent=parent)
    enamel=mat('Helmet • field green','3b5045',.46,.241,grain=.33,scale=78,bump=.00048)
    trim=mat('Rubber rim','1e2822',.419,.041)
    stud=mat('Old studs','485248',.31,.716)
    strap=texcloth('Jaw strap','202723',.739,139)
    ball('Balaclava',(0,.004,.037),(.095,.105,.131),strap,root)
    def outer(a):return .0215*max(-sin(a),0)**3-.0133*max(sin(a),0)+.0037*cos(2*a)
    def arc(i,a,p):
        p.z+=outer(a)*(1-ease(i,2,9));return p
    lathe('Stamped steel shell',[(.044,.103,.121),(.047,.112,.132),(.05,.121,.144,-.002),(.054,.122,.145,-.002),
          (.059,.117,.141,-.002),(.066,.114,.136,-.005),(.096,.109,.13,-.006),
          (.139,.10,.117,-.004),(.17,.076,.093),(.189,.052,.064),(.198,.025,.034),(.199,.006,.007)],
          enamel,root,n=64,soft=2,fn=arc)
    line('Rolled edge',[(.121*cos(a),.144*sin(a)-.002,.051+outer(a)) for a in angles(96)],
         .00357,trim,root,bz=False,loop=True)
    for side in (-1,1):
        for y in [-.083,.058]:
            q=asin((y+.005)/.135)
            x=.113*cos(q)
            ball('Rivet',(side*x,y,.089+outer(q)),(.005,.005,.0052),stud,root)
            ball('Vent',(side*x*1.032,y*1.028,.089+outer(q)),.00217,trim,root)
        box('Earpiece',(side*.089,.006,.006),(.03,.058,.08),trim,root,.015)
        line('Chinstrap',[(side*.098,-.051,.071),(side*.096,-.047,.019),(side*.068,-.036,-.041),(0,-.061,-.079)],
             .0079,strap,root)
        line('Chinstrap return',[(side*.098,.057,.066),(side*.097,.021,-.011),(side*.073,-.036,-.038)],.0061,strap,root)
        box('Clip',(side*.08,-.037,-.027),(.012,.023,.019),stud,root,.003,(0,-19*side,0))
        for k in range(2):
            line('Face seal ribbon',[(side*.08,-.102,.042-.062*k),(side*.094,.013,.018-.061*k),(0,.11,.013-.061*k)],.008,trim,root)
    visor(root)
    return root


def webbing(parent):
    from wardrobe import camo
    cloth=camo()
    binding=texcloth('Edge • carrier','202620',.53,82)
    dark=texcloth('Ripstop belt','1d2625',.426,133)
    buckle=mat('Scuffed buckle','374238',.448,.323,grain=.531,scale=66,bump=.00033)
    canvas=texcloth('Pouch canvas','353e2d',.911,33)
    def seam(i,a,p):
        # Soft wrap at the ribs, rounded sides at the waist.
        sg=lambda t:copysign(abs(t)**.619,t)
        p.x*=sg(cos(a))/cos(a) if abs(cos(a))>1e-5 else 1
        p.y*=sg(sin(a))/sin(a) if abs(sin(a))>1e-5 else 1
        p.z+=.008*sin(3*a+i*.419)+.004*cos(a*7-.971*i)
        p.y+=.0051*sin(6*a+i*.473)
        return p
    lathe('Carrier • soft back',[(.088,.16,.139),(.096,.18,.146),(.127,.186,.15),(.141,.181,.151),
          (.213,.181,.164),(.334,.17,.155),(.391,.159,.151),(.411,.151,.151),
          (.439,.121,.129),(.449,.089,.114)],cloth,parent,n=48,soft=2,fn=seam)
    lathe('Belt',[(.051,.172,.135),(.054,.182,.152),(.063,.182,.152),(.098,.184,.164),(.101,.185,.155)],
          binding,parent,n=48,soft=1,fn=seam)
    for i in range(23):
        a=pi2*(i+.133)/23;c,s=cos(a),sin(a)
        p=(.182*copysign(abs(c)**.642,c),.158*copysign(abs(s)**.642,s),.081+.006*cos(3*a))
        box('Loop',p,(.022,.018,.056),canvas,parent,.004,(0,0,degrees(a)-90))
    box('Belt • buckle',(0,-.164,.08),(.087,.024,.042),dark,parent,.008)
    box('Buckle tooth',(.01,-.175,.08),(.034,.01,.033),buckle,parent,.003)
    for s in (-1,1):
        for j in range(3):
            z=.14+j*.061
            line('Side strap',[(s*.151,-.134,z),(s*.179,-.091,z+.01),(s*.189,.009,z+.01),(s*.171,.1,z)],
                 .0135,dark,parent)
        line('Radio tie',[(s*.158,-.142,.28),(s*.149,-.119,.367),(s*.135,-.088,.431),(s*.116,-.022,.492),
                          (s*.109,.093,.456),(s*.141,.142,.317)],.023,canvas,parent)
        line('Strap piping',[(s*.152,-.158,.28),(s*.141,-.129,.369),(s*.119,-.097,.438),
                               (s*.096,-.027,.496),(s*.101,.094,.454)],.0038,binding,parent)
        box('Keeper',(s*.133,-.128,.393),(.066,.022,.044),binding,parent,.006,(-22,s*-8,s*12))
        for j in range(2):
            x=s*(.042+.086*j); q=empty('Field pouch',(x,-.169+.026*j,.132),parent,(4.1+2.77*j,s*(3.14-j*1.891),s*(6.774+16.262*j)))
            lathe('Folded pocket',[(.001,.02,.018),(.007,.04,.031),(.015,.042,.034),(.041,.039,.033),
                    (.06,.043,.032),(.096,.046,.031),(.141,.038,.028),(.173,.04,.03),(.184,.032,.027)],
                    canvas,q,n=28,soft=1,fn=seam)
            box('Flap',(0,-.024,.137),(.083,.035,.082),cloth,q,.012,(5,0,0))
            line('Stay',[(0,.004,.185),(.001,-.032,.171),(.002,-.041,.134),(.007,-.04,.074)],.0097,binding,q)
            box('Clip',(.007,-.043,.086),(.032,.012,.033),buckle,q,.004)
            cyl('Snap',(.006,-.051,.093),.006,.005,buckle,q,12,(90,0,0),.0013)
        box('Waist pack',(s*.177,.041,.072),(.091,.138,.151),cloth,parent,.022,(4,-6*s,4*s))
        box('Waist flap',(s*.208,.038,.105),(.055,.141,.105),canvas,parent,.016,(4,-6*s,4*s))
        for i in range(4):
            box('Radio badge',(s*.069,-.154,.308+i*.032),(.124,.022,.018),binding,parent,.005)
        line('Belt sling',[(s*.175,.009,.187),(s*.209,-.03,.143),(s*.199,-.023,.05),(s*.212,-.007,-.045)],
             .009,binding,parent)
    box('Field pack',(0,.127,.282),(.337,.103,.341),canvas,parent,.041)
