"""Make a reproducibility manifest for offline rendering and compare both original exports."""
from cut import *
import platform,PIL,cv2,actors
from collections import Counter
def digest(f,alias):
    return dict(path=alias,bytes=f.stat().st_size,sha256=sha(f))
def record():
    data=load(HERE/'timeline.json')
    rows=data['turns']
    files=[HOME/r[p] for r in rows for p in ('original','voice_path')]
    for sub,glob in [('Source/v003/quotes','*.png'),('Audio/v003/opening','*.wav'),('Audio/v003/outputs','*/voice.wav'),
                     ('Renders/v003/opening','intro.mp4'),('Exports/v003','*'),('Audio/v003/master','mix.wav')]:
        files.extend((HOME/sub).glob(glob))
    files+=[HOME/'Source/v001/menu.png']
    files.extend(HOME/'Source/v001/quotes/public'/(k+'.png') for k in ['02-teams','05-excel','09-dots','11-space'])
    records=[digest(f,relative(f)) for f in sorted(set(files))]
    for f in sorted(HERE.rglob('*.py'))+[ROOT/'studio/public/template-assets/NotoSansJP-Variable.ttf']:
        records.append(digest(f,'repo/'+f.relative_to(ROOT).as_posix()))
    records.append(digest(Path(os.environ['AI_YEAR_BGM']),'AI_YEAR_BGM'))
    actors_root=actors.prepare()
    records.append(digest(actors_root/'positions.json','duo-motion-r1/positions.json'))
    groups=[]
    for group,folder in [('duo-motion-r1',actors_root),('Frames/v003/opening/button',FR/'opening/button')]:
        inventory=[digest(f,f.relative_to(folder).as_posix()) for f in sorted(folder.rglob('*.png')) if f.stem.isdecimal()]
        groups.append(dict(group=group,count=len(inventory),bytes=sum(x['bytes'] for x in inventory),
           sha256_of_ordered_file_hashes=hashlib.sha256(''.join(r['sha256'] for r in inventory).encode()).hexdigest()))
    assert [g['count'] for g in groups]==[496,26],groups
    prior=[]
    for v in ('v002','short-v001'):
        for r in load(HERE.parent/v/'inputs.json')['records']:
            if not r['path'].startswith('Exports/'):continue
            f=HOME/r['path']
            assert r['sha256'].lower()==sha(f) and r['bytes']==f.stat().st_size
            prior.append(r['path'])
    assert len(prior)==10,prior
    requests=sorted((AUD/'outputs').glob('*/verified.json'))
    total=Counter()
    for f in requests:
        proof=load(f)
        assert sha(f.parent/'voice.wav')==proof['files'][0]['sha256'].lower()
        total.update({k:v for k,v in proof['usage'].items() if isinstance(v,int)})
    env=dict(python=platform.python_version(),Pillow=PIL.__version__,OpenCV=cv2.__version__,numpy=np.__version__,
      ffmpeg=subprocess.check_output(['ffmpeg','-version']).decode().splitlines()[0],base='16b610936fcfb2731d4fc08cc0b6231b87bc4d52')
    save(HERE/'inputs.json',dict(**env,records=records,groups=groups,previous_exports_verified=prior,
      new_speech_requests=len(requests),reported_usage=dict(total),voice_source_counts=dict(Counter(r['key'][0] for r in rows))))
    print(len(records),len(requests),groups,len(prior))
if __name__=='__main__':record()
