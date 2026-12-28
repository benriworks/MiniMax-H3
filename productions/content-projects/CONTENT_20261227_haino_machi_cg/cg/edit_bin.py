"""Prepare a portable Blender timeline, using verified per-shot grades plus the original mix."""
import sys,shutil,os,uuid
from finish import *

def carried(src,dst):
    checksum=sha(src)
    if not dst.exists():
        w=dst.with_suffix('.'+uuid.uuid4().hex[:10]+'.partial')
        shutil.copyfile(src,w)
        assert sha(w)==checksum
        os.replace(w,dst)
    assert sha(dst)==checksum
    return dict(bytes=dst.stat().st_size,sha256=checksum)

def exact_pcm(path,samples):
    args=['-i',path,'-map','0:a:0','-af','atrim=end_sample='+str(samples),'-c:a','pcm_f32le']
    return ff(*args,'-f','hash','-hash','sha256','-',stdout=sp.PIPE).stdout.decode().strip().split('=')[-1]

def stem(where):
    mix=SOURCE/'master.m4a'
    assert audio_sha(mix)==TRACK and audio_sha(MASTER)==TRACK
    path=where/'Master_48k_Stereo.wav'
    # Trim only the trailing AAC decoder padding. Keeping a PCM edit stem
    # avoids variable interpretations of negative AAC pre-roll in NLEs.
    end=TOTAL*48000//FPS
    if not path.is_file():
        tmp=path.with_suffix('.'+uuid.uuid4().hex[:12]+'.tmp.wav')
        ff('-i',mix,'-map','0:a:0','-map_metadata','-1','-af','atrim=end_sample='+str(end),
           '-c:a','pcm_f32le','-ar','48000','-ac','2',tmp)
        os.replace(tmp,path)
    a,=inspect(path)['streams']
    assert int(a['sample_rate'])==48000 and a['channels']==2 and a['duration_ts']==end
    assert a['codec_name']=='pcm_f32le' and a['time_base']=='1/48000'
    key=exact_pcm(path,end)
    assert key==exact_pcm(mix,end)==exact_pcm(MASTER,end)
    return dict(file=path.name,bytes=path.stat().st_size,sha256=sha(path),samples=end,rate=48000,
            channels=2,aac_payload=TRACK,pcm_digest=key)

def bin_path(label):
    if label=='all':return PROJ/'Edit'
    assert label.isascii() and label.isalnum()
    return EDIT/('cut-test-'+label)
def build(label,select):
    ids=choose(select)
    full=label=='all'
    if full:
        assert ids==list(range(1,37))
        assert CG.exists() and sha(CG)==jget(EDIT/'conform.json')['sha256']
    base=bin_path(label)
    bins=base/'Media'
    bins.mkdir(parents=True,exist_ok=True)
    mix=stem(bins)
    rows=[]
    for n in ids:
        c=CUTS[n];part=render_cut(c)
        name='C'+c.code+'_'+c.tag+'.mp4'
        if full:assert jget(EDIT/'conform.json')['parts'][n-1]['sha256']==sha(part)
        rows.append(dict(id=c.n,tag=c.tag,title=c.name,start=c.start+1,stop=c.stop+1,
                    frames=c.length,file=name,**carried(part,bins/name)))
    meta=dict(complete=full,fps=FPS,frames=TOTAL,clips=rows,mix=mix)
    path=base/'Edit.json'
    if path.exists():assert jget(path)==meta
    else:jput(path,meta)
    print('Verified media',len(ids),'clips',mix['samples'],'stereo samples',flush=True)
if __name__=='__main__':
    build(*(sys.argv[1:] or ['all','all']))
