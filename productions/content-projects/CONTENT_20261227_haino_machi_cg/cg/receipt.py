"""Fingerprint the exact review folder. No network activity or personal paths.

--inspect tests whichever verified takes are already present without writing
to the export. --seal only works after the final cut, media and browser tests.
--check rereads all the published bytes and checks the recorded names too.
"""
from reel import *
from portable_cache import SEQ
from collections import Counter
import argparse,stat,re
SUMS=DST/'SHA256SUMS.txt'
def safe(p):
    if not p.is_relative_to(DST) or '..' in p.parts:raise ValueError(p)
    if p.is_symlink() or getattr(p.stat(),'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT:raise ValueError(p)
    if p.resolve()!=p.absolute():raise ValueError(p)
def rel(p):
    s=p.relative_to(DST).as_posix()
    if not re.fullmatch(r'[a-zA-Z0-9._/-]+',s):raise ValueError(s)
    return s
def catalog():
    found={}
    def read(dir):
        safe(dir)
        for path in sorted(dir.iterdir()):
            safe(path)
            if path.is_dir():read(path)
            elif path.is_file() and path!=SUMS:
                size=path.stat().st_size
                assert size>0
                sig=sha(path)
                assert path.stat().st_size==size
                found[rel(path)]=dict(bytes=size,sha256=sig)
            elif path!=SUMS:raise ValueError(path)
    read(DST)
    return dict(sorted(found.items()))
def validate(found,partial):
    seen=set()
    def check(p,digest=None,size=None):
        k=rel(p);v=found[k]
        if digest is not None:assert v['sha256']==digest,k
        if size is not None:assert v['bytes']==size,k
        seen.add(k)
    def match(folder,it):
        check(folder/it['name'],it['sha256'],it.get('bytes',it.get('size')))
    cache=jget(QC/'volumes.json')
    assert set(cache)==set(SEQ.values())
    for key,stats in cache.items():
        folder=PROJ/'FX'/key
        record=folder/'flow.json'
        check(record,stats['manifest_sha256'])
        rows=jget(record)['files']
        assert len(rows)==stats['frames']==120 and sum(z['bytes'] for z in rows)==stats['bytes']
        for i,r in enumerate(rows,1):
            assert r['frame']==i
            check(folder/f'fog_{i:04d}.vdb',r['sha256'],r['bytes'])
    check(PROJ/'Credits/gait-motion.LICENSE.txt',sha(SRC/'gait-motion.LICENSE.txt'))
    for n in [7,34]:
        p=jget(QC/f'model/portraitrelease/C{n:02d}/checked.json')
        assert p['shot']==CUTS[n].ident and p['source']==sha(CUTS[n].scene)
        assert (p['checkedFrames'],len(p['cameras']),p['external'])==(120,5,[])
        check(PROJ/'Portraits'/f"Hai-no-Machi_{p['character']}_{JOB}.blend",p['hash'],p['bytes'])
    for c in CUTS.values():
        name='C'+c.ident
        fn=PROJ/'Shots'/(name+'.blend')
        if partial and not fn.exists():continue
        old=jget(QC/'portable'/(name+'.json'))
        assert old['source_sha256']==sha(c.scene)
        check(fn,old['destination_sha256'],old['filesize'])
    portraits=jget(QC/'model/sheet-release-keylight.json')
    check(RECORDS/portraits['image'],portraits['sha256'])
    for name in ('Nagi_Expression_Comparison','Nagi_Hands_Comparison','Nagi_Model_Comparison','Nagi_Model_Study_07',
                 'Nagi_Hands_Study_06','HainoMachi_Modeling','HainoMachi_Modeling_Study','Scientist_Model_Comparison',
                 'Scientist_Model_Study_10','Scientist_Expression_Comparison'):
        path=RECORDS/(name+'.jpg')
        if partial and not path.exists():continue
        check(path)
    from portrait_board import BOARDS
    if not partial or (RECORDS/'Scientist_Current_Comparison.jpg').is_file():
        check(RECORDS/'Scientist_Current_Comparison.jpg')
    for entries,image,info,_,_ in BOARDS.values():
        if partial and not (RECORDS/image).is_file():continue
        action=jget(QC/info)
        assert action['image']==image and action['source']==SOURCE_SHA
        check(RECORDS/action['image'],action['sha256'])
        for (n,f,old,rect,heading),row in zip(entries,action['rows'],strict=True):
            assert (n,f,old,list(rect),heading)==(row['cut'],row['frame'],row['old'],row['crop'],row['description'])
            assert row['now']==CUTS[n].tag
            assert row['hashes']==[sha(FRAMES/t/f'{n:02d}'/f'{f:04d}.png') for t in (old,CUTS[n].tag)]
    from arc_gallery import LOG,BASE,verify,files
    if not partial or LOG.is_file():
        arc=verify()
        for src,row in files(arc,BASE):check(src,row['sha256'],row['size'])
    a=jget(BLOG/'asset-manifest.json')
    check(BLOG/'asset-manifest.json')
    # The portable image register is generated. The repository edition has other links.
    from article_assets import draft
    check(BLOG/'SOURCES_JA.md')
    check(BLOG/a['draft']['name'])
    draft(BLOG)
    match(BLOG,a['draft'])
    assert len(a['assets'])==4
    for row in a['assets']:match(BLOG/'assets',row)
    match(BLOG/'stills',a['still'])
    pub=jget(QC/('publishing-preview.json' if partial else 'publishing-final.json'))
    match(POST,pub['guide'])
    match(POST,pub['captions'])
    for row in pub['variants']:
        for k in ('title','description','small'):match(POST,row[k])
        match(POST/'UHD',row['large'])
        if not partial:match(MOVIES,row['movie'])
    if not partial:
        guide=jget(QC/'guides.json')
        assert len(guide)==4
        for k,d in guide.items():check(DST/k,d)
        m=jget(QC/'screening_room.json')
        check(DST/m['file'],m['sha256'])
        check(RECORDS/'Scenes_v01.jpg',m['sheet'])
        ui=jget(QC/'output/playwright'/('START_HERE-'+m['sha256'][:12])/'status.json')
        assert ui['page']==m['sha256'] and ui['passed'] and ui['extended'] and ui['offline']
        assert ui['script_errors']==ui['external_requests']==0
        assert ui['checks']['arc_views']==len(arc['angles'])*len(arc['items'])
        assert ui['checks']['arc_links']==2 and ui['checks']['divider_drag']
        assert ui['checks']['player_layouts']==21 and ui['checks']['cut_boundaries']==36
        edit=PROJ/'Edit'
        b=jget(QC/'edit-all/structure.json')
        check(edit/'Edit.json',b['metadata'])
        check(edit/f'Hai-no-Machi_Timeline_{JOB}.blend',b['edit'])
        index=jget(edit/'Edit.json')
        for it in index['clips']+[index['mix']]:
            check(edit/'Media'/it['file'],it['sha256'],it['bytes'])
        assert set(found)==seen,sorted(set(found)-seen)
    return len(seen)


def report(mode):
    if not __debug__:raise RuntimeError('Run with assertions enabled')
    found=catalog()
    partial=mode=='inspect'
    count=validate(found,partial)
    data={p:found[p] for p in found}
    totals=Counter()
    by=Counter()
    for name,v in data.items():
        folder=name.split('/')[0] if '/' in name else 'top'
        totals[folder]+=v['bytes'];by[folder]+=1
    print(mode,'validated',count,'of',len(found),'files, bytes',sum(totals.values()),flush=True)
    print(dict(by),flush=True)
    if partial:return
    raw=''.join(o['sha256']+'  '+k+'\n' for k,o in data.items()).encode('ascii')
    if mode=='seal' and not SUMS.exists():
        with SUMS.open('xb') as dest:dest.write(raw)
    if SUMS.read_bytes()!=raw:raise RuntimeError('Checksum list or folder changed')
    digest=sha(SUMS)
    doc=QC/'receipt.json'
    out={'schema':1,'digest':digest,'checkedFiles':len(found),'manifestBytes':len(raw),
         'totalBytes':sum(totals.values())+len(raw),'folders':dict(totals),'files':data}
    if mode=='seal' and not doc.exists():jput(doc,out)
    assert jget(doc)==out
    print(digest,out['totalBytes'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    pick=p.add_mutually_exclusive_group(required=True)
    for mode in ('inspect','seal','check'):
        pick.add_argument('--'+mode,action='store_const',const=mode,dest='mode')
    report(p.parse_args().mode)
