"""Inspect dialogue timing on the actual Blender takes after reviewing the original audio.

Aperture is the distance between lip controls along the image normal to the mouth.
It is not the area of a rendered mouth, a phoneme recogniser or a listener score.
"""
from reel import *
import numpy as np

def gap(p):
    delta=p[:,1]-p[:,0]
    X=p[:,3]-p[:,2]
    return (delta[:,1]*X[:,0]-delta[:,0]*X[:,1])/np.linalg.norm(X,axis=1)

def compare(n):
    shot=CUTS[n]
    obs=jget(SOURCE/'dialogue.json')[str(n)]
    assert obs['sha']==sha(MEDIA/'audio'/obs['recording'])
    pre=np.load(CACHE/'cast'/f'wrap_{n:02d}_r70c.npz')
    path=QC/'face'/f'{shot.ident}_1'
    final=np.load(path.with_suffix('.npz'))
    assert str(final['sha'])==sha(shot.scene)
    assert np.array_equal(final['ids'][:4],[13,14,61,291])
    assert np.array_equal(final['frames'],np.arange(1,shot.length+1))
    stage=jget(path.with_suffix('.json'))
    assert stage['source']==str(final['sha']) and not stage['contacts']
    pressure=np.array(obs['jaw'],float)
    raw=gap(pre['uv'][:,[13,14,61,291],:2])
    track=gap(pre['newproj'][:,[13,14,61,291],:2])
    result=gap(final['coords'][:,:4,:2])
    def measure(y):
        return dict(pressure_correlation=round(float(np.corrcoef(pressure,y)[0,1]),4),
                 lower_median_p95_peak=np.percentile(y,[0,50,95,100]).round(3).tolist())
    controls=[(19,'za'),(25,'ne'),(30,'da'),(35,'na'),(60,'wa'),(66,'ta'),(69,'shi'),(72,'o'),
              (78,'to'),(80,'m'),(82,'e'),(85,'te'),(86,'m'),(88,'o')] if n==33 else [
              (15,'ko'),(19,'no'),(27,'p'),(29,'u'),(32,'ro'),(36,'je'),(39,'ku'),
              (41,'to'),(46,'wa'),(63,'o'),(70,'wa'),(72,'ra'),(76,'na'),(79,'i')]
    events=[dict(local_frame=f,picture_time_sec=round((shot.start+f-1)/FPS,5),
                 event=t,aperture_px=round(float(result[f-1]),3)) for f,t in controls]
    for i,d in enumerate(events):
        if d['event'] in ['m','p']:
            assert d['aperture_px']<1.25 and events[i+1]['aperture_px']>d['aperture_px']*4
    assert np.isfinite(result).all() and min(result)>-.096
    # Detect gross displacement of the held look by an unintended face refit.
    check=[33,133,263,362,168,10]
    rms=np.linalg.norm(final['coords'][:,[final['ids'].tolist().index(k) for k in check]]-pre['newproj'][:,check,:2],axis=-1)
    info=dict(take=shot.ident,scene_hash=str(final['sha']),samples=shot.length,
            recorded_onset=obs['start'],recorded_end=obs['end'],wave_correlation=obs['waveform_similarity'],
            source=measure(raw),before=measure(track),after=measure(result),phonetic_marks=events,
            brow_and_eye_camera_delta_median_max=np.percentile(rms,[50,100]).round(4).tolist(),
            mouth_gap='Signed normal distance in px at 1080 x 1920 between the central lip controls',
            caution='The waveform modulates the directed animation. Correlation is descriptive, not a sync score.')
    print(shot.ident,info['before'],info['after'],info['brow_and_eye_camera_delta_median_max'])
    return info

def measured(save=False):
    takes=[compare(n) for n in (33,34)]
    key='-'.join(item['take'] for item in takes)
    path=QC/'face'/f'words-{key}.json'
    if save and not path.exists():
        jput(path,takes)
    assert jget(path)==takes
    data={}
    for item in takes:
        events=item['phonetic_marks']
        widths={event['local_frame']:event['aperture_px'] for event in events}
        checks=[80,82,86,88] if item['take'].startswith('33_') else [27,29,32]
        data['C'+item['take'][:2]]=dict(take=item['take'],frames=item['samples'],
            lip_gap_px=[widths[i] for i in checks],local_frames=checks)
    return data

if __name__=='__main__':
    print(measured(save=True))
