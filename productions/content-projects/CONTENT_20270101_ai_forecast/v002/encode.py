"""Draw and verify independent cuts, then join the selected renders losslessly."""
from concurrent.futures import ProcessPoolExecutor
import time
from art import *
def encoding(task):
    i,folder,plan=task
    r=plan['turns'][i];p=folder/f'shot-{i:02}.mp4'
    target=folder/f'partial-{i:02}.mp4'
    if p.exists():raise FileExistsError(p)
    args=['ffmpeg','-nostdin','-v','error','-n','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','24','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','h264_nvenc','-preset','p5','-tune','hq','-rc','vbr','-cq','17','-b:v','0','-maxrate','12M','-bufsize','22M','-g','48','-bf','2','-video_track_timescale','24000',str(target)]
    with subprocess.Popen(args,stdin=subprocess.PIPE) as enc:
        try:
            for k in range(r['first'],r['stop']):
                im=display(plan['turns'],i,k)
                assert im.size==(1080,1920) and im.mode=='RGB'
                enc.stdin.write(im.tobytes())
        finally:enc.stdin.close()
        assert enc.wait()==0
    cap=cv.VideoCapture(str(target));n=int(cap.get(cv.CAP_PROP_FRAME_COUNT));cap.release()
    assert n==r['stop']-r['first']
    target.rename(p)
    return i,n
def combine(folder,plan):
    names=[f"file 'shot-{r['i']:02}.mp4'" for r in plan['turns']]
    (folder/'order.txt').write_text('\n'.join(names)+'\n',encoding='ascii')
    result=folder/(NAME+'.mp4')
    subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-f','concat','-safe','1','-i',str(folder/'order.txt'),'-i',str(AUD/plan['folder']/'master.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-metadata','title=2027年のAI進化予想 ベスト5',str(result)],check=True)
    print('mux',result,result.stat().st_size,flush=True)
def sheet(plan,ids,target):
    cols=4;w=257;h=457
    out=Image.new('RGB',(cols*w,math.ceil(len(ids)/cols)*h),NAVY)
    for j,(i,t) in enumerate(ids):
        r=plan['turns'][i]
        k=min(r['stop']-1,r['first']+round(t*24))
        img=display(plan['turns'],i,k)
        out.paste(img.resize((w,h),Image.Resampling.LANCZOS),(j%cols*w,j//cols*h))
    assert not target.exists()
    out.save(target,quality=95)
if __name__=='__main__':
    plan=load(AUD/sys.argv[1]/'edit.json')
    folder=REN/sys.argv[2];folder.mkdir(exist_ok=True)
    tasks=sys.argv[3:]
    if tasks[0]=='reuse':
        import shutil
        old=load(HERE.parent/'edit.json')
        for row,prev in zip(plan['turns'],old['turns']):
            if row['edition']!='v001':continue
            assert row['take']==prev['take'] and row['stop']-row['first']==prev['stop']-prev['first']
            name=f"shot-{row['i']:02}.mp4"
            source=HOME/'Renders/v001/cut01'/name
            assert not (folder/name).exists()
            shutil.copyfile(source,folder/name)
            assert digest(source)==digest(folder/name)
            print('reused',name)
    elif tasks[0]=='join':
        combine(folder,plan)
    elif tasks[0]=='preview':
        sheet(plan,[(int(s),float(t)) for s,t in (x.split(',') for x in tasks[1:])],FR/(folder.name+'.jpg'))
    else:
        start=time.monotonic()
        with ProcessPoolExecutor(max_workers=3) as workers:
            for i,n in workers.map(encoding,[(int(x),folder,plan) for x in tasks]):
                print('shot',i,n,round(time.monotonic()-start),flush=True)
