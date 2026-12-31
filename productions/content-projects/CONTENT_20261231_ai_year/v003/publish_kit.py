"""Offline review package only. No publishing API calls."""
from visual import *
import shutil
def thumbnail():
    im=back(0).copy()
    for k,sex in enumerate(['male','female']):
        portrait(im,sex,54 if not k else 63,0,(0 if not k else 1222,-40,698,1050),False,.16)
    # Same red button, actual film still and horizontal stage.
    art=button(0)
    alpha=np.minimum(np.arange(700),np.arange(699,-1,-1))[None,:]/66
    alpha=np.clip(alpha,0,1)*np.clip(np.arange(720)[:,None]/112,0,1)
    im.paste(art,(610,153),Image.fromarray((alpha*255).astype('uint8')))
    box(im,(590,28,1330,195),INK,86,MINT,4)
    label(im,960,108,'2026 総集編',92,WHITE,920)
    box(im,(0,743,1920,1080),'#080e19',0)
    label(im,960,837,'ChatGPT × Claude Code',121,WHITE,950,width=1850)
    label(im,960,996,'AIが先に動き出した年',130,AMBER,930,width=1820)
    im.resize((1280,720),Image.Resampling.LANCZOS).save(EX/(NAME+'-thumbnail.jpg'),quality=96,subsampling=0)
    im.resize((384,216),Image.Resampling.LANCZOS).save(FR/'thumbnail-preview.jpg',quality=93)
def kit():
    article=(HERE/'YOUTUBE_JA.md').read_text(encoding='utf8')
    title,body=article.split('## タイトル')[1].split('## 概要欄')
    body=body.split('## 管理メモ')[0].strip()
    assert len(title.strip())<100 and len(body)<5000
    for k,value in [('title',title),('description',body)]:
        path=EX/f'{NAME}-{k}.txt'
        with path.open('x',encoding='utf8') as out:out.write(value.strip()+'\n')
    to=EX/(NAME+'.mp4')
    assert not to.exists()
    shutil.copyfile(REN/'b'/to.name,to)
    assert sha(to)==load(HERE/'qc.json')['media']['sha256']
    print(to.name,to.stat().st_size,sha(to))
if __name__=='__main__':
    if 'thumbnail' in sys.argv:thumbnail()
    else:kit()
