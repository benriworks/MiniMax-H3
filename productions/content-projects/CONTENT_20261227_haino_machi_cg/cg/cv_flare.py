"""C32. Follow the eyelid boundaries and the brief bright fleck crossing the glove.
All analysis and motion data stay local. World-space shape tests are independent.
"""
from cv_tearful import *
ROI='0.27,0.147,0.642,0.316'
OUT=QC/'flash'
def flare(im,f):
    if not 8<=f<=23:return
    # Variable search windows avoid confusing the floor markings and the ankle
    # with the warm reflection. Keep only the dominant coloured component.
    x0=337 if f<13 else 402
    x1=633
    y0=int(569+20*(f-8)+4.21*(f-8)**2)
    y1=min(1844,y0+110)
    y0=max(501,y0-102)
    B,G,R=im[y0:y1,x0:x1].astype('f').transpose(2,0,1)
    hot=((G>78)&(R>108)&(R>B*1.17+6)&(G>B*1.05)&(R>=G*.896)&(G>=R*.74))|((G>188)&(R>208)&(R>=G*.958))
    num,lab,bb,c=cv.connectedComponentsWithStats(hot.astype(np.uint8))
    if num<2:return
    i=np.argmax(bb[1:,-1])+1
    if bb[i,-1]<137:return
    edge=np.column_stack(np.where(lab==i))[:,::-1]
    centre,axis,variance=cv.PCACompute2(np.float32(edge),np.empty(0))
    theta=np.degrees(np.arctan2(*axis[0,::-1]))
    theta=(theta+90.)%180.-90.
    if theta<-45.:theta+=180.
    return f,c[i,0]+x0,c[i,1]+y0,theta,bb[i,-1],np.median(G[lab==i]),np.sqrt(variance[0,0]*12.)
def bands(frame,uv,f,x0,y0):
    height,width=frame.shape[:2]
    gray=cv.cvtColor(frame,cv.COLOR_BGR2GRAY)
    for j,(top,bottom) in enumerate(EYES):
        a,b=uv[f-1,top],uv[f-1,bottom]
        if j:a=a[::-1];b=b[::-1]
        w=a[-1,0]-a[0,0]
        x=np.arange(round(a[0,0]+.21*w),round(a[0,0]+.79*w))
        y=np.arange(round(a[:,1].min()-.715*w),round(b[:,1].max()+.722*w))
        x,y=np.meshgrid(x,y)
        h=np.interp(x,*a.T)
        k=np.interp(x,*b.T)
        for z,(edge,lo,hi) in enumerate([(h,-.237,-.068),(h,-.513,-.286),(k,.063,.278),(k,.309,.556)]):
            inside=(y>=edge+w*lo)&(y<=edge+w*hi)
            ix=x[inside]-x0;iy=y[inside]-y0
            if not len(ix) or ix.min()<0 or iy.min()<0 or iy.max()>=height or ix.max()>=width:continue
            yield [f,j,z,len(ix),*np.median(frame[iy,ix],0),*np.percentile(gray[iy,ix],[25,50,85,99])]
def read(tag):
    src=CAST/'eyelid_32_stand10.npz'
    uv=np.load(src)['uv']
    # The camera and the mask changed independently of the measured eyelid.
    # Use the source lid loops for the source and the re-opened mesh for CG.
    test=tag.endswith('-test')
    model=tag[:-5] if test else CUTS[32].tag if tag=='final' else tag
    if model=='source':uv=np.load(CAST/'lucas_32.npz')['uv']
    elif model not in ('stand13','stand10'):uv=np.load(CAST/f'eyelid_32_{model}.npz')['uv']
    if test:
        a,b,c,d=map(float,ROI.split(','))
        x0=int(a*1080);y0=1920-int((1-b)*1920)
        p=DAILY/(tag[:-5]+'_detail_'+ROI)/'32'
        frames=sorted(int(q.stem) for q in p.glob('????.png'))
        assert frames
        tone,sat=grade(32)
        filters=';'.join(tone)+f',format=yuv444p,eq=saturation={sat},format=bgr24'
    else:
        x0=y0=0
        source=MASTER if tag=='source' else CG if tag=='final' else clip(Cut(32,tag,54))[0]
        cap=cv.VideoCapture(str(source))
        if tag in ('source','final'):assert cap.set(cv.CAP_PROP_POS_FRAMES,CUTS[32].start)
        frames=range(1,121)
    eye=[];flecks=[]
    for f in frames:
        if test:
            file=p/f'{f:04}.png'
            h,w=cv.imread(str(file)).shape[:2]
            data=sp.check_output(['ffmpeg','-filter_complex_threads','2','-v','error','-threads','1','-i',str(file),'-filter_complex',filters,
                '-pix_fmt','bgr24','-frames:v','1','-c:v','rawvideo','-threads','1','-f','rawvideo','pipe:1'])
            frame=np.frombuffer(data,np.uint8).reshape(h,w,3)
        else:
            ok,frame=cap.read()
            assert ok and frame.shape[:2]==(1920,1080)
            row=flare(frame,f)
            if row:flecks.append(row)
        eye.extend(bands(frame,uv,f,x0,y0))
    if not test:cap.release()
    OUT.mkdir(exist_ok=True)
    eye=np.asarray(eye)
    np.savetxt(OUT/(tag+'-bands.csv'),eye,delimiter=',',fmt='%.3f',header=','.join(FIELDS))
    if not test:
        flecks=np.array(flecks)
        np.savetxt(OUT/(tag+'-flecks.csv'),flecks,delimiter=',',fmt='%.3f',header='frame,x,y,angle,area,green,width')
        print(tag,'flecks',len(flecks),flush=True)
        if tag=='source':
            assert len(flecks)>=13
            cache=CAST/'spark_32.npz'
            if not cache.exists():np.savez_compressed(cache,uv=uv,track=flecks,scene=sha(src),film=sha(MASTER))
            else:assert np.array_equal(np.load(cache)['track'],flecks)
    ref=np.loadtxt(OUT/'source-bands.csv',delimiter=',')
    h={tuple(v[:3]):v for v in ref}
    base=np.asarray([h[tuple(v[:3])] for v in eye])
    for lo,hi in [(1,1),(2,7),(8,13),(14,32),(33,120)]:
        pick=(eye[:,0]>=lo)&(eye[:,0]<=hi)
        if not pick.any():continue
        print(tag,lo,hi,len(eye[pick]),end='  ')
        for i in range(4):
            keep=pick&(eye[:,2]==i)
            if not keep.any():continue
            y=eye[keep,8];diff=y-base[keep,8]
            print(('lid','brow','lower','cheek')[i],f'{np.median(y):.1f} err {np.median(abs(diff)):.1f}',end=' ')
        print()
if __name__=='__main__':
    for tag in sys.argv[1:]:read(tag)
