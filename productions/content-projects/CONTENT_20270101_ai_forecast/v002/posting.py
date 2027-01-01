"""Prepare a vertical poster, paste-ready metadata and accessibility captions."""
from art import *
import shutil
def poster():
    im=Image.open(OSRC/'kimono.png').convert('RGB').resize((W,H),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(im)
    d.polygon([(0,0),(1080,0),(1080,205),(540,294),(0,205)],fill=NAVY,outline=GOLD,width=10)
    d.line([(0,186),(540,275),(1080,186)],fill=YELLOW,width=3)
    for x in [86,994]:
        plum(d,x,96,67);plum(d,x+(-60 if x==86 else 60),159,39,False)
    label(im,(540,126),'新春  2027',132,YELLOW,3,'#642216',True)
    # Bordered vermilion sash, hand-set title and the same milled gold number as the animation.
    for offset,fill in [(0,GOLD),(10,INK),(16,'#b51026')]:
        d.polygon([(0,1175+offset),(1080,1075+offset),(1080,1920),(0,1920)],fill=fill)
    d.polygon([(0,1450),(1080,1350),(1080,1920),(0,1920)],fill='#131f3b')
    d.line([(0,1450),(1080,1350)],fill=GOLD,width=9)
    for i in range(19):
        x=i*72-95
        d.line([(x,1919),(x+195,1509)],fill='#1d2c49',width=4)
    title=Image.new('RGBA',(1080,245))
    label(title,(540,127),'AIがAIを超える？',125,INK,9,INK)
    label(title,(540,119),'AIがAIを超える？',125,'#fff5d5',7,INK)
    title=title.rotate(5.25,expand=True,resample=Image.Resampling.BICUBIC)
    im.paste(title,((W-title.width)//2,1265-title.height//2),title)
    label(im,(333,1527),'AI進化予想',93,YELLOW,4,INK)
    label(im,(343,1693),'ベスト',153,INK,7,'#0a1122')
    label(im,(343,1683),'ベスト',153,IVORY,4,'#0a1122')
    rank_cg._project(im,'5',767,1619,.81,-.13,.02,.49)
    for x,y,r in [(74,1478,30),(362,1820,31),(927,1434,51),(612,1690,34),(166,598,25),(944,802,26)]:
        sparkle(im,x,y,r)
    for x in [30,1042]:
        plum(d,x,1890,97,True)
        plum(d,x+(90 if x<500 else -90),1902,60,False)
    return im
def copy_new(src,dst):
    assert not dst.exists()
    shutil.copyfile(src,dst);assert digest(src)==digest(dst)
if __name__=='__main__':
    if sys.argv[1]=='poster':
        out=FR/(sys.argv[2]+'.jpg')
        assert not out.exists()
        im=poster()
        im.save(out,quality=96,subsampling=0)
        im.resize((324,576),Image.Resampling.LANCZOS).save(FR/(sys.argv[2]+'-small.jpg'),quality=95)
    else:
        plan=load(HERE/'edit.json')
        copy_new(REN/sys.argv[1]/(NAME+'.mp4'),EXP/(NAME+'.mp4'))
        copy_new(AUD/plan['folder']/'ja.srt',EXP/(NAME+'-ja.srt'))
        copy_new(FR/(sys.argv[2]+'.jpg'),EXP/(NAME+'-thumbnail.jpg'))
        post=(HERE/'YOUTUBE_JA.md').read_text(encoding='utf8')
        for key,section in [('title','タイトル'),('description','概要欄')]:
            value=post.split('## '+section+'\n',1)[1].split('\n## ',1)[0].strip()
            assert len(value)<(100 if key=='title' else 5000)
            with (EXP/(NAME+'-'+key+'.txt')).open('x',encoding='utf8') as output:output.write(value+'\n')
