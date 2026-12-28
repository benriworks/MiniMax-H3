"""Longitudinal cloth gathers in local bone space. Retain both old attachment lines."""
from cvplayer import *

def cubic(a,b,c,d,t):
    return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))

def overarm(a,body,material=None):
    rig=next(r for r in body.parent.children if r.type=='ARMATURE')
    outer=material or bpy.data.materials['Stained lab coat']
    if a.n==28:
        a.s.objects['Rubber gauntlet.001'].scale.z*=.789
    for ob in list(body.parent.children):
        if ob.hide_render:continue
        if ob.name.startswith('Stitch • arm'):
            hide(ob);continue
        if not ob.name.startswith('Sleeve • '):continue
        s=-1 if ob.vertex_groups[0].name.endswith('.R') else 1
        # Fit a smooth pattern through sleeve control sections, then corrugate
        # the white cotton near the contracted side and the rim of the glove.
        ns=24 if len(ob.data.vertices)==720 else 48
        data=np.array([v.co[:] for v in ob.data.vertices]).reshape(-1,ns,3)
        assert len(data) in (30,87,88),(len(data),ns,ob.name)
        zbar=data[:,:,2].mean(1)
        Q=np.arange(48)*(ns/48.)
        j=np.int32(Q)
        loops=cubic(*[data[:,(j+k)%ns] for k in (-1,0,1,2)],(Q-j)[None,:,None])
        fine=np.interp(np.linspace(-.055,.538,184),zbar,np.arange(len(data)))
        fine=np.unique(np.r_[np.arange(0.,len(data)),fine])
        i=np.minimum(len(data)-2,np.int32(fine))
        points=cubic(*[loops[np.clip(i+k,0,len(data)-1)] for k in (-1,0,1,2)],(fine-i)[:,None,None])
        A=Q[None,:]*pi2/ns
        Z=points[:,:,2]
        phi=A*s
        stretch=cyc(Z,.024,.133)*cyc(Z,.398,.321)
        scale=.0112 if a.n==28 else .0095 if a.n in (33,34) else .00678
        if ns==48:scale*=.672
        rate=29.6+4.83*np.sin(phi*2.)*.337
        T=Z+.0088*np.sin(2*phi+.188)+.00623*np.sin(phi*3.0-24.6*Z)+.0033*np.sin(phi+Z*77.)
        crease=pi2*rate*T+.71*np.sin(3*phi-11.*Z)+.637*s
        folding=.6*np.cos(crease)-.294*np.cos(2.*crease-.178)-.089*np.sin(3.*crease+.871)
        gathered=np.exp(-((Z-.285)/.127)**2)*(.717+.223*np.cos(phi+.15)+.219*np.cos(phi*3.0+Z*12))
        ripple=stretch*(gathered*scale*folding+.00238*np.sin(13.*phi+Z*84.)+.00124*np.sin(5*phi-112.*Z))
        ripple+=.00332*np.cos(11.*phi-12.9*Z+.9*np.sin(Z*47+phi*3.))*cyc(Z,-.036,.016)*cyc(Z,.224,.161)
        # A pair of raised seams at the underarm edge. Keep the seam attached
        # to the cloth in the fully posed mesh.
        ripple+=.00156*np.cos(A)**358*cyc(Z,-.028,.031)*cyc(Z,.399,.34)
        if ns==48:ripple*=.738
        points[:,:,0]+=ripple*np.cos(A)
        points[:,:,1]+=ripple*np.sin(A)
        points[:,:,2]+=.00212*stretch*np.cos(crease+1.536)*gathered
        # The white under-sleeve tapers as it enters the latex bell.
        lead=.328 if a.n==28 and s<0 else .247 if a.n==28 else .271
        taper=(1.-.311*cyc(Z,lead,lead+.068)-.352*cyc(Z,lead+.05,lead+.138))
        if a.n==28 and s<0:taper=1.-.349*cyc(Z,.382,.458)
        elif a.n!=28:taper*=1.-.091*cyc(Z,.244,.301)
        elif s>0:taper*=1.-.381*cyc(Z,.253,.307)
        if material:
            # Cotton fleece bunches against her elbow and the cuff, leaving
            # the hand and exposed fingertips free. Keep the silvery edge.
            tight=cyc(Z,.424,.471)
            taper=.906+.012*cyc(Z,.11,.391)-.101*tight
            # Fine folds cross the upper arm. Broad compression folds take up
            # the extra cloth on each side of the flexed elbow.
            R0=np.hypot(points[:,:,0],points[:,:,1])
            mean=np.mean(R0,axis=1,keepdims=True)
            shape=np.clip(R0-mean,-.018,.018)
            pull=.00485*np.sin(148.*T+.18*s)*np.exp(-((Z-.413)/.052)**2)
            pull+=.00279*np.sin(131.*T+1.8*s)*np.exp(-((Z-.218)/.041)**2)
            pull-=.0047*np.exp(-((Z-.080-.014*np.sin(2*phi))/.006)**2)
            pull+=.00137*np.sin(11*phi+.4*np.cos(104.*T)+T*33.)
            width=mean+shape*.339+pull+.00153*np.cos(A+.473)**98
            width+=.00363*cyc(Z,.405,.449)*cyc(Z,.478,.453)
            if a.n in (4,5,10,12,23,36):
                # Incline the shoulder seam. Subdue the old horizontal rolls.
                along=np.interp(fine,np.arange(len(zbar)),np.array([np.hypot(v[:,0],v[:,1]).mean() for v in data]))
                for _ in range(6):
                    along[1:-1]=.25*along[:-2]+.5*along[1:-1]+.25*along[2:]
                drape=along[:,None]+.236*shape+.00211*np.sin(8.*phi-2.*T)
                dip=Z-.082-.023*np.sin(phi+1.47)
                drape-=.0032*np.exp(-(dip/.004)**2)
                mix=.873*cyc(Z,-.056,.029)*cyc(Z,.271,.158)
                width+=mix*(drape-width)
            width=np.maximum(width,.001)
            x=points[:,:,0]/np.maximum(.001,R0)
            y=points[:,:,1]/np.maximum(.001,R0)
            points[:,:,0]=x*width
            points[:,:,1]=y*width
            # Sink the covered end of the sleeve into the shoulder.
            taper*=.704+.296*cyc(Z,-.041,.054)
            if a.n in (2,3):
                # The last 10 cm of material turns back under the tuck at
                # the rib. Use the same pattern in both subjective shots.
                pleat=Z+.0086*np.sin(2.*phi+.981)+.00622*np.cos(3.*phi-19.7*Z)
                drape=.00274*np.cos(94.*pleat+1.29*np.sin(phi*3.+13.*Z))
                drape-=.00351*np.exp(-np.square((pleat-.421)/.0103))
                drape+=.00286*np.exp(-np.square((pleat-.439)/.0119))
                drape+=.00177*np.cos(3*phi-36*Z)+.000831*np.cos(9*phi+44.*Z)
                drape-=.00381*np.exp(-np.square((Z-.444-.003*sin(1.7))/.0051))
                drape+=.0007*np.cos(phi-.497)**225
                flat=np.interp(Z,[.18,.274,.316,.341,.379,.393,.408,.421,.436,.443,.451,.467,.477,.482,.488,.496,.515,.529,.541],
                    [.055,.050,.047,.043,.042,.043,.044,.043,.042,.041,.043,.042,.041,.039,.034,.029,.027,.026,.024])
                w0=flat+drape*cyc(Z,.488,.453)
                weight=cyc(Z,.189,.327)
                base=np.hypot(points[:,:,0],points[:,:,1])
                taper+=weight*(w0/np.maximum(.003,base)-taper)
                points[:,:,2]+=.0051*np.cos(2.*phi+.828)*cyc(Z,.201,.39)*cyc(Z,.497,.427)
            if a.n in (5,36):
                # The forearm is backlit on the way out. Build a single
                # pinched wrist and keep the loose hanging cloth above it.
                Z0=Z+.0043*np.sin(2.*phi+1.25)+.00211*np.sin(5.*phi+1.74)
                r0=np.interp(Z0,[-.067,-.046,-.022,.003,.047,.111,.161,.205,.233,.263,.293,.338,.379,.399,.419,.43,.445,.451,.454,.463,.487,.512,.526,.532,.538],
                    [.009,.039,.056,.063,.069,.067,.063,.059,.058,.055,.054,.052,.052,.049,.045,.044,.042,.038,.034,.032,.031,.029,.028,.028,.024])
                rip=.00207*np.cos(7.*phi+3.25*np.sin(6.28*Z0)+11.*Z0)
                rip+=.00339*np.sin(129*Z0+3*phi+.855*np.sin(41*Z0))*cyc(Z0,.172,.251)
                rip+=.0029*np.cos(62.4*Z0+2.941*phi)*cyc(Z0,.142,.237)
                rip-=.0041*np.exp(-np.square((Z0-.393+.017*np.cos(2.2*phi))/.012))
                rip+=.0045*np.exp(-np.square((Z0-.431+.007*np.sin(3.2*phi))/.0107))
                rip+=.00219*np.exp(-np.square((Z0-.076+.017*np.cos(phi))/.0064))
                rr=r0+rip*cyc(Z0,-.029,.071)*cyc(Z0,.488,.44)
                rr+=.00041*np.sin(32*phi)*cyc(Z0,.431,.47)
                rr*=.933+.086*cyc(Z,.317,.41) if a.n==36 else 1.032-.019*cyc(Z,.312,.467)
                if a.n==36:
                    rr+=.0055*np.exp(-np.square((Z0-.459)/.0081))
                    rr+=.0032*cyc(Z0,.442,.49)
                    rr+=.0028*cyc(Z0,.088,.18)*cyc(Z0,.29,.252)
                    rr-=.00252*np.sin(129*Z0+3*phi+.855*np.sin(41*Z0))*cyc(Z0,.172,.251)*cyc(Z0,.498,.454)
                base=np.hypot(points[:,:,0],points[:,:,1])
                taper=rr/np.maximum(base,.001)
                if a.n==5:
                    taper*=.924+.068*cyc(Z,-.059,.128)
                points[:,:,2]+=.0041*cyc(Z,.373,.483)*np.sin(2.71*phi+1.6)
            if a.n==4:
                taper*=1.079+.094*cyc(Z,.318,.463)+.061*cyc(Z,.157,.052)
                points[:,:,2]-=.0089*cyc(Z,.371,.52)
            if a.n in (8,9,11,13):
                taper*=1.077+.052*cyc(Z,.194,.0)+.034*cyc(Z,.34,.421)
                if a.n==13:taper*=1.064
            if a.n==23:
                taper*=1.167+.182*cyc(Z,.207,.024)+.032*cyc(Z,.297,.433)
                # Tension in the shoulder fans out towards the underarm.
                band=np.exp(-np.square((Z-.203)/.169))
                folds=.039*np.sin(7*phi+6.44*Z)+.036*np.cos(10*phi+-12.*Z+.617*np.sin(18.*Z))
                kink=Z+.021*np.cos(2.*phi-.373)+.008*np.sin(3.*phi-.94*Z)
                folds+=.055*np.cos(107.*kink+phi)*cyc(Z,.176,.285)
                taper*=1.+.647*folds*band
                points[:,:,2]+=.0041*cyc(Z,.109,-.027)
                # Fill the sleeve head under the drop seam and keep its arc
                # continuous into the fleece yoke.
                taper*=1.+.101*cyc(Z,.121,.041)+.048*np.exp(-((Z-.143)/.069)**2)
            if a.n==24:
                taper*=1.086+.125*cyc(Z,.166,.0)+.027*cyc(Z,.395,.503)
                points[:,:,2]+=.0123*cyc(Z,.121,-.016)
                points[:,:,2]-=.0259*cyc(Z,.406,.591)
                points[:,:,:2]*=(1.+.048*np.cos(153.*T+.81)*cyc(Z,.356,.436)*cyc(Z,.509,.477))[:,:,None]
            if a.n==25:
                taper*=1.041+.031*cyc(Z,.18,.019)
            if a.n==26:
                taper*=1.081+.167*cyc(Z,.183,.0)+.018*cyc(Z,.365,.459)
                points[:,:,2]+=.009*cyc(Z,.077,-.021)
                points[:,:,:2]*=(1.+.064*np.cos(186.*T)*cyc(Z,.136,.267)*cyc(Z,.459,.41))[:,:,None]
            if a.n==18:
                taper*=1.061+.107*cyc(Z,.122,.0)+.064*cyc(Z,.402,.501)
                points[:,:,0]*=1.+.056*np.cos(A)**4*cyc(Z,.612,.255)
        points[:,:,:2]*=taper[:,:,None]
        hide(ob)
        vertices=points.reshape(-1,3)
        o=mesh(('Fleece • folds ' if material else 'White sleeve • elbow gathers ')+str(s),vertices,walls(len(points),len(Q),True),outer,body.parent,smooth=True)
        if material:
            stitch=bpy.data.materials.get('Raised seam • hem') or material
            if a.n in (5,10,12,36):
                stitch=mat('Soft face stitching','393c43',.831,grain=.518,scale=477,bump=.000341)
            if a.n in (8,9,13):
                stitch=mat('Pigment • woven thread','353a3e' if a.n==13 else '343941',.812,grain=.714,scale=681,bump=.000318)
            band=mat('Dark fleece • cuff','252e35',.887,grain=.691,scale=516,bump=.00084,luster=.091)
            o.data.materials.append(stitch);o.data.materials.append(band)
            for p0 in o.data.polygons:
                j=p0.index//len(Q);i=p0.index%len(Q)
                if j>=len(points):continue
                h=Z[j,i]
                if (.486 if a.n in (2,3) else .451)<h:p0.material_index=2
                if a.n in (8,9,13):
                    if abs(h-.449)<.00251 or abs(h-.465)<.00138:p0.material_index=1
                    if i in (12,36):p0.material_index=1
                elif a.n in (5,10,12,23,24,25,26,36):
                    if .081+.021*sin(phi[0,i]+1.47)<h<.0847+.021*sin(phi[0,i]+1.47):
                        p0.material_index=1
                    if abs(h-.447)<.00283 or abs(h-.463)<.00132:p0.material_index=1
                elif i in (20,44) or abs(h-.452)<.00251 or abs(h-.081-.014*sin(2*phi[0,i]))<.00254:
                    p0.material_index=1
        groups=[o.vertex_groups.new(name=v.name) for v in ob.vertex_groups]
        for j,pt in enumerate(vertices):
            w=ease(pt[2],.211,.359)
            if w<.999999:groups[0].add([j],1.-w,'REPLACE')
            if w>.000001:groups[1].add([j],w,'REPLACE')
        mod=o.modifiers.new('Sleeve • preserved elbow','ARMATURE')
        mod.object=rig;mod.use_deform_preserve_volume=True
        subdiv(o,1)
