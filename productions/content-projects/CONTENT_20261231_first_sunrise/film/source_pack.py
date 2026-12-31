"""Bundle the editable source, two audio stems and the reusable local takes."""
from pathlib import Path
import argparse, hashlib, json, zipfile
HERE=Path(__file__).resolve().parent
REPO=HERE.parents[3]
PROJECT=HERE.parent.relative_to(REPO)

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def subtime(t):
    return '00:00:%02d,%03d'%divmod(round(t*1000),1000)
def keep(path):
    return path.suffix in ('.md','.mdx','.py','.ps1','.txt','.json','.glsl') and path.is_file()

def make(media):
    rendered=media/'Renders/v002'
    output=media/'Exports/v002'
    audio=media/'Audio/v002'
    labels=json.loads((rendered/'layout.json').read_text('utf8'))
    takes=json.loads((audio/'timeline.json').read_text('utf8'))
    assert labels['frames']==870 and len(takes['lines'])==7
    assert sha(HERE/'assemble.py')==labels['timing']
    assert sha(HERE/'planet.glsl')==labels['world']
    assert sha(HERE/'world.py')==labels['shader']
    inputs={}
    for path in (REPO/PROJECT).rglob('*'):
        if keep(path):
            inputs[path.relative_to(REPO).as_posix()]=path
    for rel in ('tools/studio/editorial_captions.py','tools/studio/text_layout.py','tools/studio/explainer_canvas.py',
                'studio/public/template-assets/NotoSansJP-Variable.ttf','studio/public/template-assets/OFL-NotoSansJP.txt'):
        inputs[rel]=REPO/rel
    for path in [*(media/'Audio/v001/take-03').glob('line-*.wav'),audio/'mix.wav',audio/'voice.wav',audio/'effects.wav',
                 audio/'timeline.json',rendered/'layout.json',rendered/'delivered.json',media/'Frames/v001/sea/sea.json']:
        inputs['media/'+path.relative_to(media).as_posix()]=path
    with (output/'narration.srt').open('x',encoding='utf8') as f:
        for i,line in enumerate(takes['lines'],1):
            s=line['display']
            if len(s)>16:
                mid=min([j+1 for j,ch in enumerate(s) if ch in '。、' and j<len(s)-1],key=lambda j:abs(j-len(s)/2))
                s=s[:mid]+'\n'+s[mid:]
            f.write(f"{i}\n{subtime(line['onset_s'])} --> {subtime(line['offset_s'])}\n{s}\n\n")
    inputs['media/narration.srt']=output/'narration.srt'
    inputs['START_HERE_JA.md']=HERE/'README.md'
    for name in ('youtube-title.txt','youtube-description.txt'):
        p=output/name
        with p.open('xb') as f:f.write((REPO/PROJECT/'posting'/name).read_bytes())
        assert sha(p)==sha(REPO/PROJECT/'posting'/name)
    manifest={k:dict(sha256=sha(path),bytes=path.stat().st_size) for k,path in inputs.items()}
    archive=output/'sunrise-editable-source.zip'
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for k,path in inputs.items():z.write(path,k)
        z.writestr('SHA256.json',json.dumps(manifest,indent=2,ensure_ascii=False))
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and len(set(z.namelist()))==len(manifest)+1
        for k,info in manifest.items():assert hashlib.sha256(z.read(k)).hexdigest()==info['sha256']
    delivered={p.name:dict(sha256=sha(p),bytes=p.stat().st_size) for p in output.iterdir() if p.is_file()}
    with (rendered/'delivery-manifest.json').open('x',encoding='utf8') as f:
        json.dump(delivered,f,indent=2)
    print('verified',len(manifest),'members',delivered)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('media',type=Path)
    make(parser.parse_args().media)
