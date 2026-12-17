"""Time the chapter cuts and protected captions to the complete dialogue takes."""
from base import HERE,OUT,read,data,write
from voice import lines,verified
from tools.studio.editorial_captions import PROTECTED,timed_captions
from tools.studio.longform_audio import read_voice,SR
import math
FPS=24
SIZE=54
GUARD=(*PROTECTED,"PHP-FPM","mod_php","Apache","PHP","Red Hat","12月17日","11月","8.4系","外部コマンド","エラーページ","プロセス","一時ファイル","レンタルサーバー","ウェブサーバー","文字コード","JIT","管理画面","実行方式")
V1=[
 ("12月のセキュリティ更新","opening reply number count"),
 ("Apacheでの動かし方","apache paths two"),
 ("エラーページで何が起こる？","flow memory impact fixed"),
 ("PHP-FPMにも別の影響","fpm disk full"),
 ("ほかの重大な条件","jit charset"),
 ("稼働環境と修正版","where sapi table backport"),
 ("運営会社に聞くこと","ask end")]
def chapters(ed):
    if ed=="v01":return V1
    return data(HERE/(ed+".json"))["chapters"]

# Phrase boundaries for long or very short pages. The transcript remains unchanged.
BREAKS={
    "module":[("2件は、","2件は、~")],
    "share":[("有効にして、","有効にして、~"),("共有していると、","共有していると、|"),("強制終了で、","強制終了で、~")],
    "encoding":[("命令や、","命令や、|"),("コマンドを、","コマンドを、~")],
    "remi":[("なら、","なら、~"),("始まっても、","始まっても、~")],
    "confirm":[("試して、","試して、|")],
    "flow":[("途中で、","途中で、|")],
    "memory":[("先に終わって、","先に終わって、|")],
    "impact":[("触れると、","触れると、|"),("止まったり、","止まったり、~")],
    "fixed":[("終わるまで、","終わるまで、~")],
    "fpm":[("動かす","動かす~")],
    "jit":[("共有していると、","共有していると、|"),("強制終了が、","強制終了が、~")],
    "charset":[("接続と、","接続と、~")],
    "sapi":[("運用記録で、","運用記録で、~")],
    "backport":[("ように、","ように、~")],
    "ask":[("には、","には、~")],
    "end":[("更新したら、","更新したら、~"),("試して、","試して、|")]
}
def pages(key,text,start,seconds):
    import re
    from tools.studio.editorial_captions import caption_pages
    val=text
    for src,dst in BREAKS.get(key,[]):val=val.replace(src,dst)
    groups=[]
    for chunk in val.split('|'):
        for part in caption_pages(chunk.replace("~","\n"),1630,SIZE,protected=GUARD):
            if groups and len(groups[-1])<=4:
                groups[-1]+=part
            else:groups.append(part)
    groups=[g.replace('~','\n') for g in groups]
    weights=[len(g.replace('\n','')) for g in groups]
    now=start
    pages=[]
    for g,w in zip(groups,weights):
        end=now+seconds*w/sum(weights)
        pages.append(dict(text=g,start=now,end=end))
        now=end
    return pages

def plan(ed):
    src=lines()
    at=0
    out=[]
    turns=[]
    for i,(title,seq) in enumerate(chapters(ed)):
        ch=dict(title=title,first=at,turns=[])
        out.append(ch)
        for j,k in enumerate(seq.split()):
            sound=verified(k)
            secs=len(read_voice(sound))/SR
            start=at/FPS+(.28 if not j else .12)
            end=start+secs
            pause=.31 if j==len(seq.split())-1 else .15
            if k=="end":pause=2.0
            at2=math.ceil((end+pause)*FPS)
            v=src[k]
            captions=pages(k,v["text"],start,secs)
            assert "".join(c["text"].replace("\n","") for c in captions)==v["text"]
            t=dict(**v,key=k,section=i,title=title,first=at,last=at2,start=start,end=end,caps=captions,
                   voice_path=str(sound))
            turns.append(t)
            ch["turns"].append(t)
            at=at2
    return dict(fps=FPS,seconds=at/FPS,frames=at,chapters=out),turns

def public(plan):
    return {**plan,"chapters":[{**c,"turns":[{k:v for k,v in t.items() if k!="voice_path"} for t in c["turns"]]} for c in plan["chapters"]]}
if __name__=="__main__":
    import sys
    ed=sys.argv[1]
    tl,ts=plan(ed)
    write(OUT/(ed+"-timing.json"),public(tl))
    for t in ts:
        print(t["key"],round(t["start"],2),"/".join(c["text"].replace("\n","|") for c in t["caps"]))
    print(tl["seconds"],tl["frames"])
