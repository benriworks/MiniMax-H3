"""Package a portable review page from the final movies and a checked 36-cut table.

Use --rehearsal DIR only with local test encodes. That mode cannot write inside deliveries.
The client reads its two local files and embedded captions, with no server or external requests.
"""
from parallel_edit import *
from arc_gallery import gallery
import re,html,csv,io
from urllib.parse import quote
from html.parser import HTMLParser
INDEX='START_HERE.html'
THUMB='03_GUIDE/Scenes_v01.jpg'
SAMPLES=[55,54,94,103,89,60,116,57,77,51,55,74,66,55,65,52,71,58,10,59,64,73,40,72,58,49,71,52,55,119,84,29,63,45,74,47]
SECTIONS=['屋上の追跡','３日前','浄水場']
FROM=[0,12,24]
assert len(SAMPLES)==len(CUTS)==len(CAPTIONS)==36
def scene_sheet(path,out):
    flags='+'.join(f'eq(n,{c.start+f-1})' for c,f in zip(CUTS.values(),SAMPLES,strict=True))
    assert all(1<=f<=c.length for c,f in zip(CUTS.values(),SAMPLES))
    key=dict(source=path.name,digest=sha(path),frames=SAMPLES)
    log=out.with_suffix('.json') if path.name!=CG.name else QC/'scenes_index.json'
    if out.exists():
        read=jget(log)
        assert read['meta']==key and read['sha256']==sha(out)
        return
    out.parent.mkdir(exist_ok=True,parents=True)
    tmp=out.with_suffix('.'+uuid.uuid4().hex[:7]+'.pending.jpg')
    ff('-i',path,'-an','-vf',f"select='{flags}',scale=144:256:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt601:out_range=pc,format=yuvj444p,tile=6x6",
       '-q:v',2,'-frames:v','1','-update','1',tmp)
    v=inspect(tmp)['streams'][0]
    assert (v['width'],v['height'])==(864,1536)
    os.replace(tmp,out)
    jput(log,dict(path=out.name,meta=key,sha256=sha(out)))
def cue_time(t):
    h,m,ss,ms=map(int,re.split('[:,]',t))
    return 3600*h+60*m+ss+ms*.001
def words(path):
    text=path.read_text(encoding='utf-8-sig').strip()
    result=[]
    for i,entry in enumerate(re.split(r'\n\s*\n',text),1):
        n,span,*message=entry.splitlines()
        t0,t1=map(cue_time,span.split(' --> '))
        assert int(n)==i and 0<=t0<t1<=TOTAL/FPS and (not result or t0>=result[-1][1])
        assert message and not any('<' in m or '>' in m for m in message)
        result.append([round(t0,3),round(t1,3),'\n'.join(message)])
    assert len(result)==48
    return result
def encode(x):
    return json.dumps(x,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c')
def local(p):
    return p.relative_to(DST).as_posix()
def readtxt(p):
    return p.read_text(encoding='utf-8-sig').strip()
def metadata(test=None):
    rehearsal=test is not None
    def r(p):return local(p) if not rehearsal else p.resolve().as_uri()
    movies=[]
    for i,film in enumerate([CG,AB]):
        path=film if not rehearsal else test/('in-progress-36.mp4' if not i else 'in-progress-parallel.mp4')
        v=inspect(path)['streams'][0]
        assert int(v['nb_frames'])==TOTAL and v['r_frame_rate']=='24/1'
        if not rehearsal:
            assert audio_sha(path)==TRACK
            assert (v['width'],v['height'])==((1080,1920) if not i else (1920,1080))
        title=POST/(film.stem+'_title.txt');desc=POST/(film.stem+'_description.txt')
        cover=POST/(film.stem+'_cover.jpg')
        uhd=POST/'UHD'/(film.stem+'_cover_4K.jpg')
        movies.append(dict(movie=r(path) if not rehearsal else path.name,art=r(cover),cover=r(uhd),
                           titleFile=r(title),descriptionFile=r(desc),title=readtxt(title),description=readtxt(desc)))
    sheet=RECORDS/Path(THUMB).name if not rehearsal else test/'in-progress.jpg'
    scene_sheet(CG if not rehearsal else test/movies[0]['movie'],sheet)
    shots=[]
    for n,c in CUTS.items():
        if not rehearsal:
            assert c.checked(True)
            plate=PROJ/'Shots'/('C'+c.ident+'.blend')
            assert plate.exists()
        else:
            prior=list((PROJ/'Shots').glob('C'+c.code+'_*.blend'))
            plate=prior[0] if prior else c.scene
        shots.append(dict(number=n,code=c.code,title=CAPTIONS[n-1],name=c.name,
                          start=c.start,end=c.stop,base=tc(c.start),shot=r(plate)))
    srt=POST/f'Hai-no-Machi_{JOB}.ja.srt'
    extra={
        'nagi':PROJ/'Portraits'/f'Hai-no-Machi_Nagi_{JOB}.blend',
        'scientist':PROJ/'Portraits'/f'Hai-no-Machi_Scientist_{JOB}.blend',
        'timeline':PROJ/'Edit'/f'Hai-no-Machi_Timeline_{JOB}.blend',
        'table':RECORDS/'Hai-no-Machi_Cuts_v01.csv',
        'guide':RECORDS/'BLENDER_JA.txt',
        'post':POST/'YOUTUBE_DRAFTS_JA.md','srt':srt,'article':BLOG/'article-draft-v01.md',
        'articlePics':BLOG/'assets','master':PROJ/'Shots'}
    studies=[
      ('顔を立体で作る','メッシュから本編の表情まで','HainoMachi_Modeling.jpg'),
      ('凪と科学者','５方向から見た造形','Hai-no-Machi_Portraits_v01.jpg'),
      ('灰原 凪','視線と表情の変化','Nagi_Expression_Comparison.jpg'),
      ('指の動き','スマートフォンを持つ手','Nagi_Hands_Comparison.jpg'),
      ('科学者','操作盤から最期の言葉まで','Scientist_Expression_Comparison.jpg')]
    if not rehearsal or (RECORDS/'Scientist_Current_Comparison.jpg').is_file():
        studies[-1]=(*studies[-1][:2],'Scientist_Current_Comparison.jpg')
    if rehearsal and not (RECORDS/studies[-1][2]).exists():
        studies[-1]=(*studies[-1][:2],'Scientist_Model_Comparison.jpg')
    if not rehearsal or (RECORDS/'Action_Comparison.jpg').exists():
        studies.append(('手と衣服','原作と手直し前後の５つの動作','Action_Comparison.jpg'))
    for label,desc,path in [('屋上の風','袖口から走る凪の毛先まで','Rooftop_Comparison.jpg'),
                            ('レンズと表情','光を遮る手と科学者の笑み','Visor_Comparison.jpg'),
                            ('追手と凪','追手の目元、凪の服と横顔、倒れた警備兵','Glance_Comparison.jpg')]:
        if not rehearsal or (RECORDS/path).is_file():studies.append((label,desc,path))
    refs={k:r(p) for k,p in extra.items() if p.exists()}
    if not rehearsal:assert refs.keys()==extra.keys(),set(extra)-set(refs)
    art=[dict(title=a,description=b,path=r(RECORDS/c)) for a,b,c in studies]
    # Use the same panel coordinates as parallel_edit.py. Rehearsals have
    # smaller panels centred on a plain background. The second video keeps
    # the native timing of both views through a frame-by-frame split.
    if rehearsal:
        assert (v['width'],v['height'])==(688,384)
        split=dict(left=128,right=344,width=216,height=384)
    else:
        split=dict(left=W,right=W+ACTIVE+GUTTER,width=ACTIVE,height=1080)
    arcs=gallery(test,r) if not rehearsal or (test/'arc.json').exists() else None
    return dict(rehearsal=rehearsal,split=split,arc=arcs,films=movies,cuts=shots,chapter=FROM,titles=SECTIONS,runtime=TOTAL,
                rate=FPS,poster=sheet.name if rehearsal else r(sheet),cues=words(srt),files=refs,studies=art)
def strings(payload):
    for k in payload['files'].values():yield k
    for film in payload['films']:
        for k in ('movie','art','cover','titleFile','descriptionFile'):yield film[k]
    yield payload['poster']
    for row in payload['cuts']:yield row['shot']
    for q in payload['studies']:yield q['path']
    if payload['arc']:
        for g in payload['arc']['groups']:yield from g['urls']
def create(test=None,name=INDEX):
    page=SRC/'screening_room.html'
    base=test or DST
    if test:
        assert test.is_absolute() and test.is_dir() and not test.is_relative_to(DST)
        assert test.drive.lower()==DST.drive.lower() and 'Scratch' in test.parts
    elif name!=INDEX:raise ValueError('Use the fixed delivery name')
    assert Path(name).name==name and name.endswith('.html')
    data=metadata(test)
    script=readtxt(page)
    assert script.count('__HAI_JSON__')==1
    compiled=script.replace('__HAI_JSON__',encode(data))
    if not test:
        for path in strings(data):
            target=(DST/path).resolve()
            assert target.is_relative_to(DST.resolve()) and target.exists(),path
            assert not Path(path).is_absolute() and '..' not in Path(path).parts
        assert 'file:///' not in compiled and ':\\\\' not in compiled
    output=base/name
    if not output.exists():output.write_text(compiled+'\n',encoding='utf-8')
    assert readtxt(output)==compiled,'Use a new delivery folder'
    print('Rehearsal' if test else 'Index',output.name,len(data['cuts']),'cuts',len(data['cues']),'subtitles',sha(output)[:12])
    if not test:
        jput(QC/'screening_room.json',dict(file=output.name,sha256=sha(output),template=sha(page),
            frames=TOTAL,items=len(list(strings(data))),captions=len(data['cues']),sheet=sha(DST/THUMB)))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--rehearsal',type=Path)
    p.add_argument('--name',default=INDEX)
    args=p.parse_args()
    create(args.rehearsal.resolve() if args.rehearsal else None,args.name)
