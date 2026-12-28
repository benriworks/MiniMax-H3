"""Transport the simulated flue gas in the time-varying shear measured above the works.
Both density and directional optical depth remain 3D fields throughout.
"""
import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flow import *
def reflow(source,tag):
    src=CACHE/'plumes'/source
    info=jget(src/'flow.json');assert info['model']==5
    if not tag.isalnum():raise ValueError(tag)
    dst=CACHE/'plumes'/tag
    dst.mkdir(parents=True,exist_ok=False)
    key=jget(SOURCE/'pillar.json')
    x,y,z=info['dims']
    h=info['h'];zr=np.arange(z)*h
    width=224
    midx=width//2
    x0=np.arange(x)*h-3.4
    idx=np.arange(width)
    height=(zr*1.124-.035)
    fall=1-np.clip((height-9.08)/3.41,0,1)**2
    data=[];t0=time.monotonic()
    R=np.zeros((z,y,width),np.float32)
    for i,rec in enumerate(info['files']):
        f=i+1
        name=f'fog_{f:04d}.vdb'
        assert sha(src/name)==rec['sha256']
        grid=vdb.read(str(src/name),'density')
        raw=np.zeros((x,y,z),np.float32)
        grid.copyToArray(raw)
        rho=raw.transpose(2,1,0).copy()
        origin=np.array([-2.461,71.861,1.851])
        q=key['keys'][i];eye=np.array(q[:3]);at=np.array(q[3:6])
        fore=at-eye;fore/=np.linalg.norm(fore)
        right=np.cross(fore,[0,0,1]);right/=np.linalg.norm(right)
        down=np.cross(fore,right)
        focal=480/np.tan(np.radians(key['fov']*.5))
        b=origin-eye
        depth=b@fore+height*fore[2]
        u=270+focal*(right@b)/depth
        v=480+focal*(down@b+down[2]*height)/depth
        observed=np.interp(v,key['levels'],key['smoke'][i])
        target=(observed-u)*depth/focal
        mass=rho.sum(axis=1)
        # Remove only the low spatial frequencies of the simulated mean flow.
        kernel=np.exp(-.5*(np.arange(-24,25)/9.641)**2)
        center=np.convolve(mass@x0,kernel,'same')/np.maximum(1.e-6,np.convolve(mass.sum(axis=-1),kernel,'same'))
        goal=np.convolve(target,kernel/kernel.sum(),'same')
        mu=np.clip(height/1.16,0,1)
        shift=(goal-center*.843)*mu
        # The mapping x' = x + d(z,t) is volume preserving. Use a linear sampler
        # in x, conserving each slice's column mass independently of the wind.
        at=idx[None]-midx+(3.4-shift[:,None])/h
        left=np.floor(at).astype(np.int32)
        w=(at-left).astype(np.float32)
        left=left.clip(0,x-2)
        for k in range(z):
            a=rho[k]
            low=left[k]
            p=a[:,low];q=a[:,low+1]
            R[k]=p+w[k]*(q-p)
            R[k,:,(at[k]<0)|(at[k]>x-1)]=0
        R*=fall[:,None,None]
        R[R<.0038]=0
        R[:,0,:]=0;R[:,-1,:]=0
        lit=directional(R,h,1.76)
        grids=[]
        for label,value in [('density',R),('skylight',lit)]:
            a=vdb.FloatGrid()
            a.name=label;a.gridClass=vdb.GridClass.FOG_VOLUME
            a.saveFloatAsHalf=True;a.transform=vdb.createLinearTransform(voxelSize=h)
            a.copyFromArray(value.transpose(2,1,0).copy(),tolerance=.00187)
            grids.append(a)
        path=dst/name
        vdb.write(str(path),grids)
        z95=float(zr[np.searchsorted(np.cumsum(R.sum(axis=(1,2))),.95*R.sum())])
        data.append(dict(frame=f,active=grids[0].activeVoxelCount(),volume_litres=round(float(R.sum())*h**3*1000,5),
                         z95_mm=round(1000*z95,3),sha256=sha(path),bytes=path.stat().st_size,
                         shear_m=shift[::10].round(4).tolist()))
        if f%10==0:print(f,round(time.monotonic()-t0,2),round(z95,3),flush=True)
    info.update(revision=tag,source=source,source_hash=sha(src/'flow.json'),track=sha(SOURCE/'pillar.json'),
        dims=[width,y,z],origin=[-midx*h,-2.3,-.035],extinction=1.76,files=data,shear=sha(Path(__file__)),
        elapsed=time.monotonic()-t0)
    jput(dst/'flow.json',info)
    print(tag,sum(v['bytes'] for v in data))
if __name__=='__main__':reflow(*sys.argv[-2:])
