"""The last fine strands of a cropped bob, displaced by damped gusts."""
from cvplayer import *

def loose(a,palette):
    # The lift on the right is delayed until the binding is below her ears.
    rng=np.random.default_rng(27077)
    strands=[]
    def lock(seed,number,soft=1.,untuck=0.):
        guides=curve(np.array(seed)[None]*.001,27)
        t=np.linspace(0.,1.,27)[None,:]
        u=t[None]
        n=number
        amp=rng.uniform(0,1,(n,1))**1.4
        wave=rng.uniform(-pi,pi,(n,1))
        def err(lo):return rng.normal(0.,lo,(n,1))
        shift=np.stack([err(.0032),err(.0051),err(.0048)],2)
        pos=guides+shift
        pos+=soft*(.000271+.0027*amp[...,None])*np.stack(
            [np.cos(t*6.71+wave),np.sin(t*5.49+wave),np.cos(t*5.291-wave)],2)
        pos+=np.stack([err(.0031)*t,err(.0064)*t,err(.0057)*t],2)
        time=a.age[:,None,None]/24.
        field=.0057*np.sin(3.7*time-2.47*u+untuck)
        field+=.0061*np.sin(6.1*time-u*3.74-untuck)
        field+=.0038*np.cos(8.8*time-3.21*u-untuck)
        open0=1. if a.n==7 else cyc(time,3.271,3.871)
        wind=(field+.00373*np.sin(5.11*time+wave+u*4.137))*u**1.117
        lift=.0191*np.sin(3.01*time-5.33*u)*u**2
        sweep=.235*wind+.00461*np.sin(5.456*time-4.67*u)*u**2
        p=pos[None]+np.stack([wind,.445*wind+sweep,lift+.715*wind],3)*soft*1.12
        if a.n==4:
            p=pos[None,:,:1,:]+(p-pos[None,:,:1,:])*(.123+.877*open0[:,:,:,None])
        ax=unitv(np.gradient(p,axis=2))
        left=unitv(np.cross(ax,[.156,-.917,.327]))
        right=unitv(np.cross(left,ax))
        radius=rng.uniform(.000058,.000157,(1,n,1))*(1.-.972*u**2.5)*(1.-.422*amp)
        verts=p[:,:,:,None]+radius[:,:,:,None,None]*np.stack([right,left,-right,-left],3)
        fs=np.concatenate([np.array(grid(4,len(t[0]),True))+i*4*len(t[0]) for i in range(n)])
        sh=rng.choice([0,1,2,3,4,5],n,p=[.229,.231,.209,.159,.107,.065])
        v=surface('Free hair • nape',verts,fs.tolist(),palette,a.skull,mid=np.repeat(sh,26*4),step=4)
        v.visible_shadow=False
        strands.append(v)
    if a.n==4:
        lock([[25,-9,150],[56,-23,149],[80,-16,132],[95,-15,109],[121,-17,99],[133,-11,120]],21,.82,1.2)
        lock([[33,8,143],[69,-12,131],[94,0,84],[98,-5,39],[125,-4,12],[134,6,26]],19,1.,2.7)
        lock([[55,41,113],[82,31,83],[93,41,41],[88,29,13],[108,18,-12],[121,24,-11]],27,.78,1.45)
    elif a.n==13:
        for side in (-1,1):
            for i in range(9):
                g=i/8.
                v=np.array([[40,37,145],[77,31,105],[92,21,68],[93,17,11],
                    [98,11,-29],[108,13,-55],[117,11,-67],[124,4,-62]],float)
                v[:,0]*=side*(1.+.053*sin(14.*g))
                v[:,1]+=(g-.5)*79.
                v[:,2]+=11.*np.sin(2.3*i+np.arange(8)*.58)
                v[-2:,0]+=side*(7.2*sin(4.9*i)+2.)
                lock(v,19,1.578+.31*cos(i),.727*i+.87*side)
        lock([[-6,16,163],[44,-10,163],[83,-13,126],[97,13,82],[111,22,42],[104,27,27]],18,.959,.42)
    elif a.n==7:
        for side in (-1,1):
            for j in range(8):
                q=j/7.
                sx=side*(.072+.017*np.sin(2.83*q))
                y=22.+47.*q
                g=np.asarray([[sx*856,y*.491,107],[sx*1135,y*.536,76],[sx*1141,y*.74,39],
                   [sx*1157,y*.711,8],[sx*1198,y*.439,-24],
                   [sx*1243,y*.617-16,-54+7*np.sin(j*11.3)],
                   [sx*(1329+73*np.sin(19.2*j)),y*.647-18+6*np.sin(11.41*j),-62+11*np.sin(7.1*j)]])
                lock(g,29 if j%2 else 18,.676+.208*np.sin(j),j*.882)
        lock([[-18,55,128],[-87,55,94],[-91,59,27],[-96,55,-14],[-103,34,-48],[-114,38,-71]],43,.75,1.32)
        lock([[-5,75,103],[-52,97,71],[-63,94,22],[-75,87,-15],[-79,86,-37],[-81,62,-55]],49,.83,.44)
        lock([[-38,20,132],[-68,40,127],[-106,34,84],[-117,12,66],[-126,-3,59],[-106,-29,76]],18,.91)
        lock([[40,-16,149],[59,-21,144],[86,-23,111],[101,-16,82],[101,-23,54],[109,-11,39]],16,.65)
        lock([[21,-12,155],[6,-35,168],[-14,-64,156],[-31,-99,129],[-35,-121,96],[-48,-116,89]],13,.49)
    print('Wind groups',len(strands),flush=True)
