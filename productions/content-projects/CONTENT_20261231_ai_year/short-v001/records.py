"""Inventory exact dependencies; no raw recordings, personal screens or Drive URLs."""
from sequence import *
import PIL,cv2,platform,actors
def inventory():
    records=[]
    def add(f,label=None):
        name=label or f.relative_to(HOME).as_posix()
        records.append(dict(path=name,**digest(f)))
    for e in load(HERE.parent/'captures.json')['items']:
        if e['id'][:2] not in ('02','09'):continue
        for kind in ('original','public'):
            f=HOME/'Source/v001/quotes'/e[kind]
            assert digest(f)['sha256']==e[kind+'_sha256'].lower()
            add(f)
    for r in actors.LIB:
        f=actors.MOTIONS/r['path']
        assert digest(f)['sha256']==r['sha256']
        add(f,'WINTER_LIBRARY/'+r['path'])
    add(actors.prepare()/'positions.json','duo-motion-r1/positions.json')
    bgm=Path(os.environ['AI_YEAR_BGM'])
    assert digest(bgm)['sha256']==load(HERE/'edit.json')['music']['sha256']
    add(bgm,'MUSIC_LIBRARY/'+bgm.name)
    for f in ['tools/studio/music_mix.py','tools/studio/editorial_captions.py','tools/studio/explainer_canvas.py','tools/studio/dialogue_narration.py','tools/studio/longform_audio.py','productions/SHORT_20261021_dots_cloud_benefits/gemini_voice_trial.py','studio/public/template-assets/NotoSansJP-Variable.ttf']:
        add(HERE.parents[3]/f,'repo/'+f)
    for f in ['actors.py','characters.json','mix.py','sources.json','captures.json','v002/diagrams.py','v002/render.py','v002/timeline.py','v002/narrate.py','v002/lines.json','v002/retakes.json']:
        add(HERE.parent/f,'year/'+f)
    for f in sorted(HERE.iterdir()):
        if f.suffix in ('.py','.json') and f.name not in ('inputs.json','qc.json'):add(f,'short/'+f.name)
    use=[]
    for f in sorted((AUD/'outputs').iterdir()):
        item=f.name;accepted=folder(int(item[:2]))==f
        add(f/'request.json')
        if (f/'verified.json').exists():
            proof=load(f/'verified.json')
            add(f/'voice.wav')
            use.append(dict(id=item,selected=accepted,voice=proof['voice'],model=proof['model'],seconds=proof['seconds'],usage=proof['usage']))
        else:
            proof=load(f/'submission.json')
            assert item=='00-r5' and proof['status']=='rejected' and not accepted
            use.append(dict(id=item,selected=False,status='rejected',http_status=proof['http_status']))
    assert sum(t['selected'] for t in use)==14
    for stage in ['clean','tempo','master']:
        for f in sorted((AUD/stage).glob('*.wav')):add(f)
    for f in sorted(EXP.glob(NAME+'*')):add(f)
    vv=HOME/'Source/v003-plan/check.json'
    pdf=HOME/'Exports/v003-plan/AI-2026-v003-plan.pdf'
    assert load(vv)['sha256']==digest(pdf)['sha256']
    save(HERE.parent/'v003-plan/inputs.json',load(vv))
    save(HERE/'inputs.json',dict(python=platform.python_version(),Pillow=PIL.__version__,OpenCV=cv2.__version__,numpy=np.__version__,ffmpeg=subprocess.check_output(['ffmpeg','-version']).decode().splitlines()[0],base='b1775bf133b239d321ae8bf52668f4c89f8b90ba',records=records,requests=use))
    print('records',len(records),'submitted',len(use),'verified',sum('seconds' in u for u in use))
if __name__=='__main__':inventory()
