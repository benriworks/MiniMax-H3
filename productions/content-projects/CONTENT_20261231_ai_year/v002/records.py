"""Rebuild checksums for the exact inputs. Keep original media, requests and account details local."""
from verify import *
import PIL, platform, os
def inputs():
    quote=load(SRC/'quotes/manifest.json')
    for key in ['scripts']:quote.pop(key,None)
    items=[]
    def item(path,rel):
        items.append(dict(path=str(rel).replace(chr(92),'/'),**digest(path)))
    for e in quote['items']:
        if e['id'][:2] in ('02','05','09','11'):
            for v in ('original','public'):
                f=SRC/'quotes'/e[v]
                assert digest(f)['sha256']==e[v+'_sha256'].lower()
                item(f,f.relative_to(HOME))
    item(SRC/'menu.png','Source/v001/menu.png')
    old={x['path']:x['sha256'] for x in load(HERE.parent/'inputs.json')['records']}
    assert all(old[x['path']]==x['sha256'] for x in items)
    audio=Path(os.environ['AI_YEAR_BGM'])
    assert digest(audio)['sha256']==load(HERE/'timeline.json')['music']['sha256']
    item(audio,'MUSIC_LIBRARY/'+audio.name)
    for k in actors.LIB:
        f=actors.MOTIONS/k['path']
        assert digest(f)['sha256']==k['sha256']
        item(f,'WINTER_LIBRARY/'+k['path'])
    item(actors.prepare()/'positions.json','duo-motion-r1/positions.json')
    for name in ['tools/studio/music_mix.py','tools/studio/editorial_captions.py','tools/studio/explainer_canvas.py','tools/studio/dialogue_narration.py','tools/studio/longform_audio.py','productions/SHORT_20261021_dots_cloud_benefits/gemini_voice_trial.py','studio/public/template-assets/NotoSansJP-Variable.ttf']:
        item(HERE.parents[3]/name,'repo/'+name)
    for p in sorted(HERE.glob('*.py')):item(p,'project/'+p.name)
    for name in ('sources.json','captures.json','actors.py','mix.py','characters.json'):
        item(HERE.parent/name,'year/'+name)
    for name in ('retakes.json','lines.json','timeline.json'):item(HERE/name,'project/'+name)
    usage=[]
    for folder in sorted(OUT.iterdir()):
        if not folder.is_dir():continue
        i=int(folder.name[:2])
        proof=load(folder/'verified.json')
        for f in ('request.json','voice.wav'):
            path=folder/f
            item(path,path.relative_to(HOME))
        usage.append(dict(id=folder.name,selected=folder==take_folder(i),model=proof['model'],voice=proof['voice'],seconds=proof['seconds'],usage=proof['usage']))
    assert sum(x['selected'] for x in usage)==len(rows)
    for p in (VOICE/'master').glob('*.wav'):item(p,p.relative_to(HOME))
    for p in sorted(EXP.glob('AI-2026*')):item(p,p.relative_to(HOME))
    save(HERE/'inputs.json',dict(python=platform.python_version(),Pillow=PIL.__version__,OpenCV=cv2.__version__,numpy=np.__version__,ffmpeg=subprocess.check_output(['ffmpeg','-version']).decode().splitlines()[0],base='037c141b6c3ebb7527f811a72b8043ca0a055aad',records=items,requests=usage))
if __name__=='__main__':inputs()
