"""Build upload-ready UTF-8 text files from the public drafts. Offline only."""
import re
from reel import *
from posters import FILM,PAIR
from captions_ja import SRT,produce

DOC=SRC.parent/'YOUTUBE_DRAFTS_JA.md'
def publish_text(p,value,check):
    data=(value.strip()+'\n').encode('utf-8')
    if not check and not p.exists():
        with p.open('xb') as f:f.write(data)
    if p.read_bytes()!=data:raise ValueError('Use a fresh edition for '+p.name)
    return {'name':p.name,'size':len(data),'sha256':sha(p)}

def package(check=False,complete=False):
    POST.mkdir(parents=True,exist_ok=True)
    assert sha(MASTER)==SOURCE_SHA
    produce(check)
    doc=DOC.read_text(encoding='utf-8-sig')
    fields=re.findall(r'\x60{3}text\n([^\x60]+)\n\x60{3}',doc)
    assert len(fields)==4
    d={'source':sha(DOC),'guide':publish_text(POST/DOC.name,doc,check),
       'captions':{'name':SRT,'sha256':sha(POST/SRT)},'variants':[]}
    for j,(stem,movie,dim) in enumerate([(FILM,CG,(1080,1920)),(PAIR,AB,(1920,1080))]):
        assert movie.stem==stem
        title,description=fields[2*j:2*j+2]
        assert '灰の街' in title and '\n' not in title and 1<len(title)<100
        assert len(description)<5000 and 'https://youtu.be/AYTjoQCdwsw' in description
        assert not re.search('[<>]|\uFFFD|\x00',title+description)
        assert description.endswith('#Shorts')==(not j)
        if j:
            chapters=[60*int(m)+int(s) for m,s in re.findall('^([0-9]{2}):([0-5][0-9]) ',description,flags=re.M)]
            assert chapters==[CUTS[i].start//FPS for i in (1,4,7,11,13,19,22,25,28,33)]
            assert all(b-a>=10 for a,b in zip(chapters,chapters[1:]+[TOTAL//FPS]))
        item={'stem':stem,'title':publish_text(POST/(stem+'_title.txt'),title,check),
            'description':publish_text(POST/(stem+'_description.txt'),description,check)}
        for name,factor,base,path in [('small',1,'final',POST/(stem+'_cover.jpg')),('large',2,'uhd',POST/'UHD'/(stem+'_cover_4K.jpg'))]:
            if not complete and name=='large' and not path.exists():continue
            src=jget(QC/('posters-'+base)/'check.json')
            f=next(x for x in src['files'] if x['name']==path.name)
            assert f['sha256']==sha(path) and f['dimensions']==[factor*w for w in dim]
            assert src['master_seconds']==(CUTS[7].start+115)/FPS
            item[name]=f
        if complete:
            probe=inspect(movie)
            video=next(s for s in probe['streams'] if s['codec_type']=='video')
            assert int(video['nb_frames'])==TOTAL and (video['width'],video['height'])==dim
            assert audio_sha(movie)==TRACK
            item['movie']={'name':movie.name,'sha256':sha(movie),'audio_sha256':TRACK}
        d['variants'].append(item)
        print(stem,len(title),len(description),list(item))
    jput(QC/('publishing'+('-final' if complete else '-preview')+'.json'),d)
if __name__=='__main__':package('--check' in sys.argv,'--final' in sys.argv)
