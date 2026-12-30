"""Render one vertical film from local original frame sequences and Sound stems."""
import argparse
import json
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile

from mix import FPS, TOTAL, SR, ENTRY, EXIT, PER_FRAME, sha

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from tools.studio.editorial_captions import phrase_lines, PROTECTED
from tools.studio.explainer_canvas import FONT

W, H = 1080, 1920
WHITE = '#F7F9FA'
CYAN = '#65EFFB'
AMBER = '#FFB563'
PINK = '#FF889B'
DARK = '#060B15'
SOFT = '#ADBFCC'
MASKS = {}
INSPECT = {}
SHOTS = [
    (0,'button/same'),(72,'button/same'),(144,'button/same'),(216,'button/reveal'),
    (315,'waveform'),(390,'waveform'),(480,'waveform'),(ENTRY,'extended/plunge'),
    (648,'launch'),(EXIT,'extended/finale')
]
LAYERS = [
    ('lock_solo', 315,390,CYAN,'金属のロック','重い金属スイッチをガチャン。'),
    ('charge_solo',390,480,AMBER,'動力のチャージ','動力をためる。2秒で音を頂点へ。'),
    ('launch_solo',480,ENTRY,PINK,'エンジンの噴射','点火。噴射の轟音が遠ざかる。')
]


def smooth(t):
    t = min(max(t,0.),1.)
    return t*t*(3.-2.*t)


@lru_cache(maxsize=80)
def face(size,weight):
    font = ImageFont.truetype(str(FONT),size)
    font.set_variation_by_axes([weight])
    return font


@lru_cache(maxsize=256)
def ink(s, size, color, weight):
    f = face(size,weight)
    l,u,r,b = f.getbbox(s)
    tile = Image.new('RGBA',(r-l+12,b-u+12))
    ImageDraw.Draw(tile).text((6-l,6-u),s,font=f,fill=color)
    return tile.crop(tile.getbbox())


def label(im,s,y,size,color=WHITE,x=540,align='center',weight=850,limit=924):
    tile = ink(s,size,color,weight)
    w,h = tile.size
    left = round(x-w/2 if align=='center' else x)
    top = round(y-h/2)
    if not (left>=52 and left+w<=1028 and top>=54 and top+h<=1648 and w<=limit):
        raise ValueError((s,left,top,w,h,limit))
    key = (s,size,weight,limit)
    if key not in INSPECT:
        lines = phrase_lines(s,limit+10,size,
                protected=PROTECTED+('Sound','2秒','3つ','6種類','シャッター','チャージ','エンジン','ボタン'))
        if lines != [s]:
            raise ValueError((s,lines,limit))
        INSPECT[key] = dict(display=s,reading=None,size_px=size,weight=weight,width_px=w,
                            limit_px=limit,box=[left,top,left+w,top+h])
    box = INSPECT[key]['box']
    box[:] = min(left,box[0]), min(top,box[1]), max(left+w,box[2]), max(top+h,box[3])
    im.paste(tile,(left,top),tile)


def mark(im,tag='効果音を作る',color=CYAN):
    d = ImageDraw.Draw(im)
    for i,ht in enumerate([15,32,52,27,41,15]):
        d.line((86+i*10,126-ht//2,86+i*10,126+ht//2),fill=color,width=6)
    label(im,'Codex',124,51,WHITE,161,'left',820)
    d.line((338,104,338,147),fill='#63717B',width=2)
    label(im,tag,126,38,color,372,'left',735)


def dim(im,strong=0):
    if strong not in MASKS:
        v = np.interp(np.arange(H),[0,210,380,600,840,1110,1270,1350,1410,1540,1740,1920],
            ([.85,.50,.23,0,0,0,.17,.55,.83,.9,.76,.94] if not strong else
             [.88,.71,.64,.13,0,0,.33,.74,.88,.93,.87,.94]))
        MASKS[strong] = Image.fromarray(np.repeat(np.uint8(v*255)[:,None],W,axis=1))
    im.paste(DARK,(0,0,W,H),MASKS[strong])
    return im


@lru_cache(maxsize=36)
def peaks(first,last,count):
    intervals = np.linspace(first*PER_FRAME,last*PER_FRAME,count+1).round().astype(int)
    data = np.abs(MIX[intervals[0]:intervals[-1]].astype(np.float32)).max(axis=1)
    bars = np.maximum.reduceat(data,intervals[:-1]-intervals[0])
    return (bars/max(1,bars.max()))**.53


def wave(im,first,last,n,x,y,width,height,tint,show=True,fade=False,count=108):
    bars = peaks(first,last,count)
    cursor = max(0,min(1, (n-first+.5)/(last-first)))
    step = width/count
    d = ImageDraw.Draw(im)
    for j,val in enumerate(bars):
        px = x+round((.5+j)*step)
        old = (j+.5)/count<cursor
        dy = max(2,round(height*val)) if old or show else 2
        c = '#405260' if fade else (tint if old else '#506276')
        d.line((px,y-dy,px,y+dy),fill=c,width=max(2,round(step*.59)))
    if not fade:
        px = round(x+width*cursor)
        d.line((px,y-height-10,px,y+height+10),fill=WHITE,width=3)
        d.ellipse((px-5,y-height-16,px+5,y-height-6),fill=tint)


def read(shot,n):
    file = FRAMES / shot / f'{n:04d}.jpg'
    arr = cv2.imread(str(file))
    if arr is None or arr.shape != (H,W,3):
        raise ValueError(f'Invalid frame {file}')
    return Image.fromarray(cv2.cvtColor(arr,cv2.COLOR_BGR2RGB))


def first_listen(n):
    index,k = divmod(n,72)
    im = dim(read('button/same',k))
    mark(im)
    label(im,'このボタン、',296,106)
    label(im,'何が起きる？',440,126,AMBER)
    tint = (CYAN,AMBER,PINK)[index]
    answer = ('カメラのシャッター','ゲームの決定音','宇宙船の発進')[index]
    label(im,'ABC'[index],1430,99,tint,156)
    ImageDraw.Draw(im).line((230,1382,230,1478),fill='#67727F',width=3)
    if k<31:
        label(im,'音をオンにしてね',1430,58,WHITE,279,'left',770)
    else:
        label(im,answer,1430+22*(1-smooth((k-31)/6)),74,WHITE,279,'left',855,724)
    wave(im,index*72,(index+1)*72,n,107,1554,820,52,tint,False)
    return im


def reveal(n):
    k = n-216
    im = dim(read(REPRISE,k),int(REVISED))
    mark(im,'Sound')
    label(im,'映像は同じ。',296,108)
    if k>=17:
        label(im,'変えたのは音だけ。',455+20*(1-smooth((k-17)/7)),94,AMBER)
    label(im,'CodexのSoundで',1398,71,WHITE)
    label(im,'効果音を生成。',1510,86,CYAN)
    return im


@lru_cache(maxsize=1)
def bed():
    im = cv2.imread(str(FRAMES / 'button/reveal/0098.jpg'))
    im = cv2.resize(cv2.blur(im,(29,29)),(W,H))
    im = cv2.addWeighted(im,.125,np.full_like(im,[20,12,7]),.875,0)
    return Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB))


def breakdown(n):
    im = bed().copy()
    d = ImageDraw.Draw(im)
    mark(im,'Soundへの指示例')
    label(im,'発進音を',297,113)
    label(im,'3つに分けて作る。',443,95,AMBER)
    for lane,(_,start,end,tint,name,prompt) in enumerate(LAYERS):
        active = start<=n<end
        y = 623+239*lane
        accent = tint if active else '#758FA2'
        if active:
            d.line((83,y-29,83,y+169),fill=tint,width=6)
            label(im,'指示の要約',1387,43,tint)
            label(im,prompt,1498,53,WHITE)
        label(im,f'0{lane+1}',y,56,accent,124,'left')
        label(im,name,y,66,WHITE if active else SOFT,232,'left')
        wave(im,start,end,n,118,y+119,812,48,accent,True,not active)
    return im


def press(n):
    k = n-ENTRY
    im = dim(read('extended/plunge',k))
    if REVISED and n>=633:
        return im
    mark(im,'効果音を重ねる',AMBER)
    label(im,'この3つを',305,112)
    label(im,'重ねると…',448,122,AMBER)
    return im


def end(n):
    k = n-EXIT
    im = dim(read('extended/finale',k))
    mark(im)
    if k < 61:
        label(im,'最後に、',300,101)
        label(im,'もう一度。',447,119,AMBER)
    else:
        label(im,'猫、起動。',361+24*(1-smooth((k-61)/8)),138,AMBER)
    if k>=83:
        label(im,'この声も、',1398,73)
        label(im,'Codexで生成。',1510,81,CYAN)
    return im


def compose(n):
    if n<216:
        return first_listen(n)
    if n<315:
        return reveal(n)
    if n<ENTRY:
        return breakdown(n)
    if n<648:
        return press(n)
    if n<EXIT:
        return read('launch',n-648)
    return end(n)


def deliver(media, edition, preview):
    global FRAMES,MIX,REVISED,REPRISE
    FRAMES = media / 'Frames/v001'
    REVISED = edition != 'v001'
    REPRISE = FRAMES.parent / 'v002/button/reprise' if REVISED else FRAMES / 'button/reveal'
    if REVISED:
        SHOTS[3] = (216,'v002/button/reprise')
    renders = media / 'Renders' / edition
    mix = renders/'mix.wav'
    sr,MIX = wavfile.read(mix)
    assert sr == SR and MIX.shape == (TOTAL*PER_FRAME,2)
    assert sha(mix) == json.loads((renders/'events.json').read_text())['mix_sha256']
    if preview:
        folder = renders/preview
        folder.mkdir(exist_ok=False)
        for n in [0,18,38,112,179,217,237,266,285,301,336,432,517,615,632,633,640,690,714,767,862,913,934,996]:
            img = compose(n)
            img.resize((450,800),Image.Resampling.LANCZOS).save(folder/f'{n:04d}.jpg',quality=96)
        print(folder)
        return
    folder = media / 'Exports' / edition
    folder.mkdir(exist_ok=True,parents=True)
    movie = folder/f'codex-button-v{int(edition[1:]):02d}.mp4'
    assert not movie.exists() and not (renders/'captions.json').exists()
    cmd = ['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n','-f','rawvideo',
           '-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(mix),
           '-map','0:v','-map','1:a',
           '-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p',
           '-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
           '-c:v','h264_nvenc','-preset','p5','-tune','hq','-rc','vbr','-b:v','14M',
           '-maxrate','18M','-bufsize','18M','-g','60','-c:a','aac','-b:a','256k',
           '-movflags','+faststart',str(movie)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for n in range(TOTAL):
            frame = compose(n)
            proc.stdin.write(frame.tobytes())
            if n%100 == 0:
                print(edition,n,flush=True)
        proc.stdin.close()
        if proc.wait()!=0:
            raise RuntimeError(movie)
    record = dict(edition=edition,frames=TOTAL,sha256=sha(movie),font=Path(FONT).name,
                  font_sha256=sha(Path(FONT)),narration=False,music=False,shots=SHOTS,
                  captions=list(INSPECT.values()))
    (renders/'captions.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(movie,movie.stat().st_size,record['sha256'])


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('media',type=Path)
    p.add_argument('edition')
    p.add_argument('--preview')
    args = p.parse_args()
    deliver(args.media,args.edition,args.preview)
