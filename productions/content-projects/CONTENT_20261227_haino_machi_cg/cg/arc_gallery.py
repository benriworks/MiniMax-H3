"""Check and package the still views for the interactive actor study.

Pack from actual Cycles outputs only. Only WebP display files are part of
the portable gallery. The full precision PNG originals stay in the cache.
"""
from reel import *
from arc_study import home,VIEWS,DEFAULTS,WIDTH
import argparse,shutil,uuid

TEST_VIEWS=(-84,-42,0,42,84)
ACTORS={7:('Nagi',116),34:('Scientist',45)}
BASE=RECORDS/'Views'
LOG=QC/'model'/'arc.json'
def layout(test):
    if test:
        test=Path(test).resolve()
        assert test.drive==DST.drive and 'Scratch' in test.parts and not test.is_relative_to(DST)
        return test/'Views',test/'arc.json',TEST_VIEWS,400
    return BASE,LOG,VIEWS,WIDTH

def sources(n,mode,label,angles,width):
    role,f=ACTORS[n]
    m=jget(QC/'model'/'portraitrelease'/f'C{n:02d}'/'checked.json')
    assert m['hash']==sha(PROJ/'Portraits'/f'Hai-no-Machi_{role}_{JOB}.blend')
    assert m['referenceFrame']==f and m['source']==sha(CUTS[n].scene)
    assert [c[0] for c in m['cameras']]==list(TEST_VIEWS)
    out=[]
    for a in angles:
        p=home(label,n,mode)/f'{a+84:03d}.png'
        row=jget(p.with_suffix('.json'))
        assert row['shot']==CUTS[n].ident and row['frame']==f
        assert row['portrait']==m['hash'] and row['angle']==a and row['look']==mode
        assert row['spp']==(DEFAULTS[mode] if width==WIDTH else 5)
        assert row['dimensions']==[width,round(width*1.22)] and row['sha256']==sha(p)
        out.append(p)
    return out

def decode(img,size):
    import cv2
    a=cv2.imread(str(img))
    assert a is not None and a.shape==(round(size*1.22),size,3),img
    assert a.std()>12
    return a

def encode(paths,outputs,quality):
    assert len(paths)==len(outputs)
    buf=b''.join(p.read_bytes() for p in paths)
    folder=outputs[0].parent
    folder.mkdir(exist_ok=True,parents=True)
    assert not list(folder.glob('*.webp')),folder
    ff('-f','image2pipe','-vcodec','png','-framerate','1','-i','pipe:0',
       '-map','0:v:0','-fps_mode','passthrough','-frames:v',len(paths),'-threads','3',
       '-c:v','libwebp','-compression_level','4','-quality',quality,'-start_number','0',
       '-f','image2',folder/'%02d.webp',input=buf)
    assert sorted(folder.glob('*.webp'))==outputs

def measurements(inputs,display,width,angles):
    import numpy as np,cv2
    cv2.setNumThreads(2)
    items=[]
    prev=None
    for original,img,a in zip(inputs,display,angles,strict=True):
        source=decode(original,width)
        frame=decode(img,width)
        diff=cv2.absdiff(source,frame)
        mae=round(float(diff.mean()),4)
        assert mae<5,(img,mae)
        grey=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
        small=cv2.resize(grey,(180,220),interpolation=cv2.INTER_AREA)
        step=None if prev is None else round(float(cv2.absdiff(prev,small).mean()),4)
        if step is not None and width==WIDTH:assert .25<step<24,(img,step)
        items.append(dict(view=a,source=sha(original),name=img.name,sha256=sha(img),
            size=img.stat().st_size,rgb_mae=mae,adjacent=step))
        prev=small
    return items

def pack(label,test=None):
    base,path,angles,width=layout(test)
    if path.exists():
        old=verify(test,True)
        assert old['label']==label
        return old
    # Render validation and compression complete outside of the handover.
    folder=CACHE/'cast'/'encoded'/(label+'-'+uuid.uuid4().hex[:8])
    report=dict(label=label,width=width,height=round(width*1.22),angles=list(angles),items=[],schema=1)
    for n,(role,f) in ACTORS.items():
        for look in DEFAULTS:
            raw=sources(n,look,label,angles,width)
            key=role+'/'+look
            out=[folder/key/f'{i:02d}.webp' for i in range(len(angles))]
            quality=96 if look=='wire' else 93
            encode(raw,out,quality)
            rows=measurements(raw,out,width,angles)
            print(key,len(rows),'max error',max(r['rgb_mae'] for r in rows),
                  'largest step',max(r['adjacent'] or 0 for r in rows),flush=True)
            report['items'].append(dict(actor=role,frame=f,cut=n,style=look,quality=quality,images=rows))
    for group in report['items']:
        for row in group['images']:
            local=Path(group['actor'])/group['style']/row['name']
            target=base/local
            target.parent.mkdir(exist_ok=True,parents=True)
            if not target.exists():
                with (folder/local).open('rb') as src,target.open('xb') as dst:
                    shutil.copyfileobj(src,dst)
            assert sha(target)==row['sha256']
    jput(path,report)
    return verify(test,True)

def files(report,base):
    for group in report['items']:
        for row in group['images']:
            yield base/group['actor']/group['style']/row['name'],row

def verify(test=None,raw=False):
    base,path,angles,width=layout(test)
    report=jget(path)
    assert report['angles']==list(angles) and (report['width'],report['height'])==(width,round(width*1.22))
    assert [(g['cut'],g['style']) for g in report['items']]==[(n,k) for n in ACTORS for k in DEFAULTS]
    for g in report['items']:
        assert (g['actor'],g['frame'])==ACTORS[g['cut']]
        rows=g['images']
        assert [r['view'] for r in rows]==list(angles)
        assert [r['name'] for r in rows]==[f'{i:02d}.webp' for i in range(len(angles))]
        if raw:
            src=sources(g['cut'],g['style'],report['label'],angles,width)
            assert [r['source'] for r in rows]==[sha(i) for i in src]
            display=[base/g['actor']/g['style']/r['name'] for r in rows]
            assert measurements(src,display,width,angles)==rows
    manifest=list(files(report,base))
    assert len(manifest)==len(set(r['sha256'] for p,r in manifest))==len(angles)*6
    assert set(base.rglob('*.webp'))=={p for p,_ in manifest}
    for p,row in manifest:
        assert p.stat().st_size==row['size'] and sha(p)==row['sha256']
    return report

def gallery(test,url):
    base,_,angles,_=layout(test)
    report=verify(test)
    return dict(width=report['width'],height=report['height'],angles=list(angles),groups=[
       dict(shot=g['cut'],frame=CUTS[g['cut']].start+g['frame']-1,kind=g['style'],
            urls=[url(base/g['actor']/g['style']/r['name']) for r in g['images']])
       for g in report['items']])

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('action',choices=['pack','check'])
    cli.add_argument('--test',type=Path)
    cli.add_argument('--source',default='studio01')
    args=cli.parse_args()
    r=pack(args.source,args.test) if args.action=='pack' else verify(args.test,True)
    listing=list(files(r,layout(args.test)[0]))
    print(len(r['angles']),'angles',len(listing),'stills',sum(row['size'] for p,row in listing),'bytes')
