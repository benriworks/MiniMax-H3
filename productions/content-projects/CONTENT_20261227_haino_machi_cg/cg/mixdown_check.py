"""Read the saved VSE project and compare its *rendered* sound with the edit stem."""
from pathlib import Path
import sys
import hashlib
import uuid
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from reel import PROJ,EDIT,QC,TOTAL,FPS,JOB,TRACK,MASTER,inspect,sha,jget,jput,ff,sp

LENGTH=TOTAL*48000//FPS


def readback(file,render=False):
    a,=inspect(file)['streams']
    assert (a['sample_rate'],a['channels'],a['time_base'],a['codec_name'])==('48000',2,'1/48000','pcm_f32le')
    print('Rendered WAV',a['duration_ts'],file.name,flush=True)
    n=a['duration_ts']
    assert n==LENGTH or (render and LENGTH<n<=LENGTH+128)
    x=extract(file,False)
    assert len(x)==n
    # This Blender build may append a second copy of the final mixer block.
    # Verify the entire overhang before comparing the actual 179 s programme.
    if n>LENGTH:
        assert np.array_equal(x[LENGTH:],x[2*LENGTH-n:LENGTH]),'unexpected audio past end'
    return x[:LENGTH],n-LENGTH


def extract(file,trim=True):
    filt=['-af',f'atrim=end_sample={LENGTH}'] if trim else []
    args=['-i',file,'-map','0:a:0',*filt,'-f','f32le','-']
    x=np.frombuffer(ff(*args,stdout=sp.PIPE).stdout,dtype='<f4').reshape(-1,2)
    assert (not trim or len(x)==LENGTH) and np.isfinite(x).all()
    return x


def fingerprint(values):
    return hashlib.sha256(memoryview(values)).hexdigest()


def build(label):
    import bpy
    from timeline import inspect_edit
    assert label.isascii() and label.isalnum() and __debug__
    base=PROJ/'Edit' if label=='all' else EDIT/('cut-test-'+label)
    data=jget(base/'Edit.json')
    assert data['complete']==(label=='all')
    qc=QC/('edit-'+label)
    info=jget(qc/'structure.json')
    blend=base/('Hai-no-Machi_Timeline_'+JOB+'.blend')
    assert sha(blend)==info['edit'] and sha(base/'Edit.json')==info['metadata']
    assert info['shots']==len(data['clips'])
    stem=base/'Media'/data['mix']['file']
    assert data['mix']['sha256']==sha(stem) and data['mix']['aac_payload']==TRACK
    s=inspect_edit(base,data,blend)
    assert s.frame_start==1 and s.frame_end==TOTAL and not s.use_preview_range
    assert not any(ch.mute for ch in s.sequence_editor.channels)
    folder=EDIT/'blender-mixdown'/label
    folder.mkdir(exist_ok=True,parents=True)
    p=folder/(uuid.uuid4().hex+'.wav')
    assert not p.exists()
    response=bpy.ops.sound.mixdown(filepath=str(p),check_existing=False,accuracy=128,
        codec='PCM',container='WAV',format='F32',mixrate=48000,channels='STEREO')
    assert 'FINISHED' in response and p.is_file()
    original,no_tail=readback(stem)
    assert no_tail==0
    assert np.array_equal(original,extract(MASTER))
    now,repeat=readback(p,True)
    error=np.abs(original-now)
    peak=error.max(axis=0).tolist()
    print('Peak linear difference',peak,'non-equal samples',np.count_nonzero(error),flush=True)
    assert max(peak)==0.
    key=fingerprint(original)
    assert key==data['mix']['pcm_digest']
    bits=original.view('<u4')!=now.view('<u4')
    assert not np.any(original[bits]!=0) and not np.any(now[bits]!=0)
    zeros=int(np.count_nonzero(bits))
    result=dict(edit=info['edit'],stem=sha(stem),blender=bpy.app.version_string,samples_per_channel=LENGTH,
                reference_f32=key,rendered_f32=fingerprint(now),max_channel_error=peak,
                changed_samples=int(np.count_nonzero(error)),signed_zero_changes=zeros,
                mixer_block=128,repeated_tail_samples=repeat)
    dest=qc/'blender-audio.json'
    if dest.exists():assert jget(dest)==result
    else:jput(dest,result)
    print(result,flush=True)


def summary():
    base=PROJ/'Edit'
    data=jget(base/'Edit.json')
    report=jget(QC/'edit-all/blender-audio.json')
    assert report['edit']==sha(base/('Hai-no-Machi_Timeline_'+JOB+'.blend'))
    assert data['complete'] and report['stem']==data['mix']['sha256']
    assert report['reference_f32']==data['mix']['pcm_digest']
    assert report['samples_per_channel']==LENGTH and max(report['max_channel_error'])==0
    assert report['changed_samples']==0
    assert (report['rendered_f32']==report['reference_f32'])==(report['signed_zero_changes']==0)
    assert 0<=report['repeated_tail_samples']<=report['mixer_block']==128
    return report


if __name__=='__main__':build(sys.argv[sys.argv.index('--')+1])
