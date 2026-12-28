"""One printable five-camera contact sheet from the two saved portrait studies."""
from model_book import text,rule
from reel import *

ROLES={7:('Nagi','灰原 凪','屋上で振り向く',116),34:('Scientist','科学者','最期の言葉',45)}
def source(n,f,angle,edition,series):
    folder=QC/'model'/('portrait'+edition)/('C%02d'%n)
    portrait=jget(folder/'checked.json')
    item=folder/series/f'f{f:03d}-{angle:+04d}.png'
    take=jget(item.with_suffix('.json'))
    assert take['portrait']==portrait['hash'] and take['frame']==f and take['angle']==angle
    assert take['sha256']==sha(item) and take['shot']==CUTS[n].ident
    assert portrait['checkedFrames']==CUTS[n].length
    if edition=='release':
        assert sha(PROJ/'Portraits'/('Hai-no-Machi_'+ROLES[n][0]+'_'+JOB+'.blend'))==take['portrait']
    return item

def compose(edition='release',series='keylight',small=False):
    stamps={}
    W=4160;H=2816;g=16;w=784;h=956
    left=(W-(5*w+4*g))//2
    xx=[left+i*(w+g) for i in range(5)]
    oldgold='dcbd84';ivory='f2f2ec';mint='9bbdb6';grey='8aa5a7'
    ink='0f1a1c'
    titles=[
      text('灰の街',left-3,55,112,ivory,'yumin.ttf'),
      rule(left+371,72,3,87,'69827c'),
      text('人物の造形',left+435,79,70,ivory),
      text('同じ瞬間を 5 台のカメラで撮影','w-tw-88',100,50,mint),
      rule(left,210,W-2*left,3,'385356')]
    for j,title in enumerate(['右 84°','右 42°','正面','左 42°','左 84°']):
        titles.append(text(title,f'{xx[j]+w//2}-tw/2',256,48,oldgold if j==2 else ivory))
    inputs=[]
    chain=[f'color=c=0x{ink}:s={W}x{H}:d=1:r=1,format=gbrp[a0]']
    ix=0
    for r,(n,(who,name,event,f)) in enumerate(ROLES.items()):
        y=360+r*1152
        idx=CUTS[n].start+f-1
        sec=idx//24
        titles+=[text('0'+str(r+1),left,y+20,55,oldgold,'arialbd.ttf'),text(name,left+121,y+8,61,ivory),
                 text(event,left+463,y+22,45,mint),text(f'{sec//60} 分 {sec%60:02d} 秒 {idx%24:02d} コマ','w-tw-88',y+28,42,grey)]
        for j,angle in enumerate((-84,-42,0,42,84)):
            p=source(n,f,angle,edition,series)
            inputs+=['-threads',2,'-i',p]
            stamps[who+' '+str(angle)]=sha(p)
            chain.append(f'[{ix}:v]scale={w}:{h}:flags=lanczos,setsar=1,format=gbrp[p{ix}]')
            chain.append(f'[a{ix}][p{ix}]overlay={xx[j]}:{y+104}:shortest=1:format=gbrp[a{ix+1}]')
            ix+=1
        titles.append(rule(left,y+1105,W-left*2,2,'385356'))
    titles+=[text('本編の演技を使い、人物設定画をもとに肌を整え、照明を統一しました。',left,2684,48,ivory),
             text('Blender  5.1.2     /     Cycles','w-tw-88',2697,42,oldgold,'arial.ttf')]
    post=',scale=1560:-2:flags=lanczos' if small else ''
    chain.append(f'[a{ix}]'+','.join(titles)+post+',format=yuvj444p[out]')
    path=RECORDS/'Hai-no-Machi_Portraits_v01.jpg' if not small else QC/'model'/('test-'+edition+'-'+series+'.jpg')
    if path.exists():raise FileExistsError(path)
    ff(*inputs,'-filter_complex',';'.join(chain),'-map','[out]','-frames:v',1,'-threads',3,'-q:v',2,'-update',1,path)
    meta=inspect(path)['streams'][0]
    assert meta['width']==(1560 if small else W)
    jput(QC/'model'/('sheet-'+edition+'-'+series+'.json'),dict(width=meta['width'],height=meta['height'],image=path.name,
                    sha256=sha(path),originals=stamps))
    print(path.name,meta['width'],meta['height'],path.stat().st_size)
if __name__=='__main__':
    args=sys.argv[1:]
    if not args:compose()
    elif len(args)==2:compose(*args,small=True)
    else:raise ValueError(args)
