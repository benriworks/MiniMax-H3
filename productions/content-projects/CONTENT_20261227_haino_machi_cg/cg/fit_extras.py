"""Separate identities for the four in-focus pursuers after the rack focus."""
from reconstruction import *
import subprocess

def fit(j,p,src):
    n=181+j
    T=p['H'][:,j]
    lens=p['lens'];c=np.tile([540.,960.],(120,1))
    raw=p['mesh'][:,j].astype(float)
    base=p['basis'][j].astype(float)
    prior=project(T,raw[:,:468],lens,c)
    obs=src['xyz'][j].copy()
    sel=src['used'][j].copy()&(np.arange(120)>58)
    width=norm(prior[:,33]-prior[:,263])
    gap=norm(obs[:,33,:2]-obs[:,263,:2])
    err=norm(obs[:,[33,263],:2].mean(1)-prior[:,[33,263]].mean(1))
    sel&=(gap/width>.691)&(gap/width<1.21)&(err<.331*width)
    good=np.where(sel)[0]
    assert len(good)>=18
    # Keep the local face motion measured on the rig when a member of the
    # crowd is covered by the runner. Derive a stable face from the exposed frames.
    d=obs[:,:468,:2]-prior
    g=np.arange(120)
    for h in range(468):
        for k in range(3):
            if k<2:obs[:,h,k]=prior[:,h,k]+np.interp(g,good,d[good,h,k])
            else:obs[:,h,k]=np.interp(g,good,obs[good,h,k])
    uv=obs[:,:468,:2]
    info=dict(mesh=raw,basis=base,code=p['code'],uid=p['uid'])
    track=dict(used=sel,iris=np.zeros((120,2,5)))
    payload=sculpt(n,(info,T,lens,c),track,uv,obs[:,:468,2])
    # Temple and muscle volume are fixed per person. Apply just the low
    # frequency expression and the jaw displacement as the figure gets closer.
    D=payload['xyz']-raw[:,:468]
    centre=np.median(D[sel],axis=0)
    agg=raw[:,:468]+centre
    anim=sm(payload['xyz']-agg,3.6)
    weight=np.full((468,1),.109)
    weight[TOP+BOTTOM]=.541;weight[LOOPS]=.044
    weight[[17,152,175,175,199]]= .338
    face=agg+anim*weight
    local=payload['trans']
    angles=R.from_matrix(local[:,:3,:3]).as_rotvec()
    baseline=np.median(angles[sel],axis=0)
    a=sm(angles,4.23)*.483+.441*baseline
    xyz=local[:,:3,3]
    trans=np.broadcast_to(np.eye(4),(120,4,4)).copy()
    trans[:,:3,:3]=R.from_rotvec(a).as_matrix()
    trans[:,:3,3]=sm(xyz,4.611)*.474+.429*np.median(xyz[sel],axis=0)
    H=T@trans
    # Raise both lids to the edge of the dark socket, so that the pale
    # centre, not a thin white chord across the whole eye, catches the light.
    for eye,(top,bot) in enumerate(EYES):
        up=face[:,top];dn=face[:,bot]
        centre=(up+dn)*.5;edge=up[:,[0,-1]]
        angle=np.linspace(0,1,len(top))[None,:,None]
        arch=np.sin(np.pi*angle)**.791
        o=edge[:,[0]]*(1.-angle)+edge[:,[1]]*angle
        ctr=o*.437+centre*.563
        scl=norm(edge[:,1]-edge[:,0])[:,None]
        z=(.58,.516,.51,.554)[j]*scl
        ctr[:,:,2]-=.00123*arch[:,:,0]
        ctr[:,:,1]+=.00158*arch[:,:,0]
        up=ctr.copy();dn=ctr.copy()
        up[:,:,2]+=z*arch[:,:,0]*.481;dn[:,:,2]-=z*arch[:,:,0]*.519
        face[:,top]=up;face[:,bot]=dn
        pupil=project(H,ctr[:,[4]],lens,c)[:,0]
        ip=payload['iris'][:,eye]
        ip[:,:2]=pupil
        ip[:,2]=(.00541,.00598,.00512,.00584)[j]*lens*norm(H[:,2,:3])/apply(H,ctr[:,[4]])[:,0,2]
        ip[:,3:]=1.
    payload.update(trans=trans,view=H,xyz=face,newproj=project(H,face,lens,c),name=p['order'][j])
    frame=(109,106,97,116)[j]
    f=good[np.argmin(abs(good-frame+1))]
    x,y=np.maximum(np.int32(uv[f].min(0)-7)//2*2,[0,0])
    w,h=np.minimum(np.int32(uv[f].max(0)+10)//2*2,[1080,1920])-[x,y]
    x,y,w,h,f=map(int,(x,y,w,h,f))
    root=ACTOR/'pigment'/str(n)
    root.mkdir(parents=True,exist_ok=True)
    image=root/f'pigment-{f+1:04d}-{x}-{y}-{w}-{h}.png'
    if not image.exists():
        subprocess.run(['ffmpeg','-v','error','-nostdin','-threads','2','-ss',f'{(limits(18)[0]+f)/24:.9f}',
            '-i',str(MASTER),'-frames:v','1','-filter_threads','2','-vf',
            f'crop={w}:{h}:{x}:{y},scale=in_color_matrix=bt709:out_range=full','-update','1','-n',str(image)],check=True)
    selection=[dict(shot=18,person=j,frame=f+1,x=x,y=y,width=w,height=h,path=image.relative_to(ACTOR).as_posix(),
                 sha256=sha(image),bytes=image.stat().st_size)]
    record=root/'selected.json'
    if record.exists():assert jget(record)==selection
    else:jput(record,selection)
    output=OUT/f'wrap_{n}.npz'
    if output.exists():raise FileExistsError(output)
    np.savez_compressed(output,**payload)
    print('Identity',n,len(good),image.name,'max displacement',float(norm(face-raw[:,:468]).max()),flush=True)
if __name__=='__main__':
    src=np.load(OUT/'extras_18.npz')
    p=np.load(OUT/'extras_view18.npz')
    for j in range(4):fit(j,p,src)
