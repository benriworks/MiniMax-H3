"""Finite, restartable renderer for selected shots. No service or scheduled task."""
from config import *
import subprocess as sp
import datetime, shutil, argparse, time
from PIL import Image
LOG=ROOT/'logs'
def png(p,w,full=False):
    if not p.is_file():return False
    try:
        with Image.open(p) as im:
            if im.size!=(w,round(w*16/9)) or im.mode!='RGB':return False
            if full:im.verify()
        return True
    except (OSError,ValueError,SyntaxError):return False
def logtime():return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
def run_shot(n,revision,samples,width=1080,engine='gpu',save=False,mb=0,output=None):
    full=width==1080
    a,b=limits(n)
    project=BUILD/revision/f'{n:02d}.blend'
    out=output or ((FRAMES if full else DAILY)/revision/f'{n:02d}')
    out.mkdir(parents=True,exist_ok=True)
    args=[str(n),revision,'-s',str(samples),'-w',str(width),'-e',engine,'-f','all','--output',str(out)]
    if project.is_file():args+=['--open']
    elif save:args+=['--save']
    else:raise FileNotFoundError(project)
    if mb:args+=['--mb',str(mb)]
    threads=int(os.environ.get('HAI_CPU_THREADS','7')) if engine=='cpu' else 7
    if not 1<=threads<=20:raise ValueError('HAI_CPU_THREADS must be between 1 and 20')
    cmd=[BLENDER,'-b','--factory-startup','--disable-autoexec','-t',str(threads),'--python-exit-code','1','-P',str(SRC/'film.py'),'--',*args]
    jobfile=out/'render.json'
    params=dict(revision=revision,shot=n,width=width,spp=samples,device=engine,shutter=mb)
    if jobfile.is_file():
        state=jget(jobfile)
        if params!=state['requested']:raise ValueError('Use a fresh directory for a change in settings.')
        if project.is_file() and state.get('project_sha') and state['project_sha']!=sha(project):raise ValueError('Scene has changed since last render.')
    else:state=dict(requested=params,started=logtime(),attempts=[])
    expected=[out/f'{i:04d}.png' for i in range(1,b-a+1)]
    for p in expected:
        if p.exists() and not png(p,width,True):p.rename(p.with_suffix('.damaged.'+str(time.time_ns())))
    if all(p.exists() for p in expected) and state.get('status')=='checked':
        print('Already complete',n,flush=True);return
    if shutil.disk_usage(out).free<7*1024**3:raise RuntimeError('Not enough render storage.')
    tag=f'{revision}-{n:02d}-{width}-'+str(len(state['attempts'])+1)
    LOG.mkdir(exist_ok=True)
    log=LOG/f'{tag}.log'
    attempt=dict(threads=threads,log=log.name,start=logtime(),prior=len([p for p in expected if p.exists()]))
    state['attempts'].append(attempt);state['status']='rendering'
    jput(jobfile,state)
    print('BEGIN',logtime(),tag,flush=True)
    with log.open('w',encoding='utf8') as dest:
        flags=sp.BELOW_NORMAL_PRIORITY_CLASS if os.name=='nt' and engine=='cpu' else 0
        proc=sp.run(cmd,stdout=dest,stderr=sp.STDOUT,cwd=SRC,creationflags=flags)
    attempt.update(exit_code=proc.returncode,stop=logtime())
    if project.is_file():state['project_sha']=sha(project)
    result=log.read_text(encoding='utf-8',errors='replace').splitlines()
    attempt['device']=next((s for s in result if 'Renderer ' in s),None)
    failures=[p.name for p in expected if not png(p,width,True)]
    state.update(status='incomplete' if failures or proc.returncode else 'checked',missing=failures,
                 frames=len(expected)-len(failures),last_check=logtime())
    jput(jobfile,state)
    if state['status']!='checked':
        print('\n'.join(result[-30:]),flush=True);raise RuntimeError('Render stopped. Failed or missing frames: '+str(len(failures)))
    print('END',logtime(),tag,state['frames'],flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('jobs',nargs='+',help='shot:revision:samples[:shutter]')
    a.add_argument('--width',default=1080,type=int);a.add_argument('--save',action='store_true')
    a.add_argument('--engine',default='gpu')
    args=a.parse_args()
    for job in args.jobs:
        n,rev,spp,*rest=job.split(':')
        run_shot(int(n),rev,int(spp),args.width,args.engine,args.save,float(rest[0]) if rest else 0)
