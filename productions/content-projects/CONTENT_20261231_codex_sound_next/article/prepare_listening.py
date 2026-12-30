"""Local-only editorial figures and a self-contained listening sheet for the Codex short."""
import argparse
import base64
import hashlib
import html
import io
import json
from pathlib import Path
import re
import subprocess
import wave
import zipfile

from markdown_it import MarkdownIt
import numpy as np

HERE = Path(__file__).resolve().parent
SLUG = "codex-sound-button"
RATE = 48000
ORDER = ("camera", "game", "launch", "lock", "charge", "cat")
LAYERS = ("lock", "charge", "launch")
NAMES = {"camera":"シャッター", "game":"決定音", "launch":"噴射", "lock":"スイッチ", "charge":"充電", "cat":"猫の声"}
W = 1200
X1, X2 = 212, 1120
INK, DIM, ACC = "#1f2937", "#5b6b7b", "#b3543a"


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def read_wav(path):
    with wave.open(str(path), "rb") as audio:
        assert (audio.getnchannels(), audio.getframerate(), audio.getsampwidth()) == (2, RATE, 2), path
        pcm = np.frombuffer(audio.readframes(audio.getnframes()), dtype="<i2").reshape(-1, 2)
    return pcm.astype(float) / 32768


def wav_data(samples):
    assert abs(samples).max() < 1
    buf = io.BytesIO()
    with wave.open(buf, "wb") as out:
        out.setnchannels(2)
        out.setframerate(RATE)
        out.setsampwidth(2)
        out.writeframes(np.clip(np.rint(samples * 32768), -32768, 32767).astype("<i2").tobytes())
    return buf.getvalue()


def levels(y):
    magnitude = abs(y).max(axis=1)
    peak = magnitude.max()
    assert peak > 0
    first = int(np.argmax(magnitude >= peak * .05))
    return dict(seconds=len(y)/RATE, onset_sample=first, onset=first/RATE, peak_time=np.argmax(magnitude)/RATE)


def solo(data, key):
    # Review copies, never overwrite supplied originals. A/B/C share t=0.60s.
    cue = .6 if key in ORDER[:3] else (.18 if key == "lock" else None)
    length = 2.4 if key in ORDER[:3] else len(data)/RATE
    offset = levels(data)["onset_sample"] - int(cue*RATE) if cue else 0
    out = np.zeros((round(length*RATE), 2))
    src, dst = max(0, offset), max(0, -offset)
    n = min(len(data)-src, len(out)-dst)
    out[dst:dst+n] = data[src:src+n]
    if key == "launch":
        n = int(.18*RATE)
        out[-n:] *= np.linspace(1.,0.,n)[:,None]
    out *= 10**(-8/20)/abs(out).max()
    return out


def envelope(data, cols):
    peak = abs(data).max(axis=1)
    cuts = np.floor(np.arange(cols)*len(peak)/cols).astype(int)
    vec = np.maximum.reduceat(peak,cuts)
    return vec / max(vec.max(), 1e-6)


def poly(data, x, y, width, half):
    vals = envelope(data, width+1)
    upper = [f"{x+i},{y-round(v*half)}" for i,v in enumerate(vals)]
    lower = [f"{x+i},{y+round(v*half)}" for i,v in enumerate(vals)]
    return " ".join(upper + lower[::-1])


def wave_chart(data, stems=False):
    title = "同じ赤いボタンに付けた三つの音" if not stems else "発進までの三つの音の置き方"
    seconds = 1.2 if not stems else len(data["launch"])/RATE
    series = LAYERS if stems else ORDER[:3]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{title}" width="1200" height="660" viewBox="0 0 1200 660">',
           '<rect x="1" y="1" width="1198" height="658" fill="#f4f6f8" stroke="#d8dee4" stroke-width="2"/>',
           """<g font-family="'Hiragino Sans','Noto Sans JP','Yu Gothic',sans-serif">"""]
    def label(x,y,word,color=INK,scale=26,anchor="start",weight=600):
        out.append(f'<text x="{x}" y="{y}" font-size="{scale}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{html.escape(word)}</text>')
    def line(x,y,u,v,color="#d8dee4",thickness=2):
        out.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{color}" stroke-width="{thickness}"/>')
    label(46,65,title,scale=36)
    label(1146,64,"発進場面の冒頭から" if stems else "各ファイルの先頭から",DIM,24,"end")
    ticks = np.arange(0,seconds+.001,1. if stems else .2)
    for t in ticks:
        x = X1+round(t/seconds*(X2-X1))
        line(x,143,x,553)
        label(x,122,("%.1f"%t if not stems else str(int(t)))+"秒",DIM,24,"middle")
    for row,key in enumerate(series):
        vec = data[key][:round(seconds*RATE)]
        y = 207 + row*139
        label(40,y+9,NAMES[key],scale=26)
        line(X1,y,X2,y,DIM)
        pts = poly(vec,X1,y,X2-X1,56)
        out.append(f'<polygon points="{pts}" fill="{INK}"/>')
        t = levels(vec)["onset"] if stems else levels(data[key])["onset"]
        x = X1+round(t/seconds*(X2-X1))
        line(x,y-58,x,y+58,ACC,4)
        word = '約0秒' if t<.0005 else f"{t:.3f}秒"
        out.append(f'<rect x="{x+7}" y="{y-61}" width="125" height="33" fill="#f4f6f8" opacity=".96"/>')
        label(x+12,y-35,word,ACC,24)
    label(40,618,"赤線は各音の最大振幅の5％に最初に達した位置。高さは段ごとに調整。",DIM,26)
    return ''.join(out) + '</g></svg>'


def data_uri(blob, kind="audio/wav"):
    return "data:"+kind+";base64,"+base64.b64encode(blob).decode("ascii")


def scenes(root, info):
    paths=[root/"Frames"/"v001"/rel for rel in ["button/same/0018.jpg", "launch/0000.jpg", "launch/0075.jpg"]]
    info["frames"]={str(p.relative_to(root).as_posix()):{"bytes":p.stat().st_size,"sha256":digest(p.read_bytes())} for p in paths}
    flags=["ffmpeg","-v","error","-nostdin"]
    for p in paths:flags.extend(["-i",str(p)])
    scale=";".join(f"[{i}:v]scale=480:854:flags=lanczos,setsar=1[x{i}]" for i in range(3))
    args=flags+["-filter_complex",scale+";[x0][x1][x2]hstack=inputs=3","-frames:v","1","-vcodec","mjpeg","-q:v","2","-f","image2pipe","pipe:1"]
    return subprocess.check_output(args),paths[0].read_bytes()


def svg_to_html(text, figures):
    def figure(m):
        name,alt,caption=m.groups()
        kind="image/svg+xml" if name.endswith(".svg") else "image/jpeg"
        return '\n<figure><img src="'+data_uri(figures[name],kind)+'" alt="'+html.escape(alt)+'"><figcaption>'+html.escape(caption)+'</figcaption></figure>\n'
    body = text.split("---\n",2)[-1].strip()
    body = re.sub(r'<Figure src="/images/articles/codex-sound-button/([^"]+)" width=\{\d+\} height=\{\d+\} zoom alt="([^"]+)" caption="([^"]+)" />',figure,body)
    assert body.count("<figure>") == 3
    return MarkdownIt("commonmark", {"html":True}).enable("table").render(body)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--edition",choices=["v001","v002"],default="v002")
    p.add_argument("--proof",type=str)
    p.add_argument("--package",action="store_true")
    args=p.parse_args()
    root=args.root.resolve()
    render=root/"Renders"/args.edition
    timeline=json.loads((render/"events.json").read_text("utf-8"))
    assert timeline["stem_start_s"]==19.6 and timeline["stem_end_s"]==28.6
    events={e["id"]: e for e in timeline["events"]}
    assert [events[k]["at_s"] for k in ("A","B","C")]==[.6,3.,5.4]
    assert events["A"]["start_s"]==.5 and events["lock_mix"]["at_s"]==21.1
    assert events["charge_mix"]["start_s"]==21.8 and events["launch_mix"]["at_s"]==23.6
    cue=json.loads((HERE.parent/"sound/cues-v001.json").read_text("utf-8"))["files"]
    info={"source":{}, "review":{}, "layers":{}, "events_sha256":digest((render/"events.json").read_bytes())}
    sounds={}
    clips={}
    for k in ORDER:
        source=root/"Audio"/"v001"/(k+".wav")
        s=read_wav(source)
        assert digest(source.read_bytes()) == cue[source.name]["sha256"]
        assert levels(s)["onset_sample"] == cue[source.name]["onset_sample"]
        sounds[k]=s
        info["source"][k]=levels(s)
        sample=solo(s,k)
        clips[k]=wav_data(sample)
        info["review"][k]=levels(sample)
    if args.proof and not re.fullmatch("proof-[0-9]{2}",args.proof):
        raise ValueError("Bad proof name")
    stems={}
    for k in LAYERS:
        source=render/(k+"-stem.wav")
        stems[k]=read_wav(source)
        info["layers"][k]={**levels(stems[k]),"sha256":digest(source.read_bytes())}
        assert info["layers"][k]["sha256"]==events[k+"_mix"]["stem_sha256"]
    assert len({len(v) for v in stems.values()})==1
    mix=read_wav(render/"mix.wav")[round(19.6*RATE):round(28.6*RATE)]
    assert digest((render/"mix.wav").read_bytes())==timeline["mix_sha256"]
    info["max_stem_error_lsb"]=float(abs(mix-sum(stems.values())).max()*32768)
    assert info["max_stem_error_lsb"]<=1
    # Constant gain for all combinations so removal never boosts the remaining tracks.
    bound=sum(abs(v) for v in stems.values()).max()
    scale=min(1.,10**(-2/20)/bound)
    info["stem_gain"]=scale
    tracks={k+"Stem":wav_data(v*scale) for k,v in stems.items()}
    clips["departure"]=wav_data(sum(stems.values())*scale)
    figures={"three-starts.svg":wave_chart(sounds).encode(),"departure.svg":wave_chart(stems,True).encode()}
    figures["keyframes.jpg"],button=scenes(root,info)
    doc=(HERE/(SLUG+".mdx")).read_text("utf-8")
    review=(HERE/"listen.html").read_text("utf-8")
    embedded={k:data_uri(blob) for k,blob in {**clips,**tracks}.items() if k!="departure"}
    review=review.replace("{{AUDIO}}",json.dumps(embedded,separators=(",",":"))).replace("{{BODY}}",svg_to_html(doc,figures))
    review=review.replace("{{SECONDS}}",str(len(stems["lock"])/RATE))
    review=review.replace("{{PHOTO}}",data_uri(button,"image/jpeg"))
    if "TODO" in doc or "draft: true" not in doc or "{{" in review or "_private" in review:
        raise ValueError("Draft or preview incomplete")
    dest=root/"Frames"/args.edition/"article"/(args.proof or "final")
    package={"article/review.html":review.encode(),f"content/articles/{SLUG}.mdx":doc.encode()}
    package.update({f"public/images/articles/{SLUG}/{k}":v for k,v in figures.items()})
    package.update({f"article/listen/{k}.wav":v for k,v in clips.items()})
    dest.mkdir(parents=True,exist_ok=False)
    for name,blob in package.items():
        fn=dest/name
        fn.parent.mkdir(parents=True,exist_ok=True)
        fn.write_bytes(blob)
    summary={k:{"bytes":len(v),"sha256":digest(v)} for k,v in package.items()}
    if args.package:
        if args.proof or args.edition!="v002":raise ValueError("Need v002 final")
        export=root/"Exports"/args.edition
        export.mkdir(parents=True,exist_ok=True)
        archive=export/"article.zip"
        with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as output:
            for name,blob in package.items():output.writestr(name,blob)
        with zipfile.ZipFile(archive) as output:
            assert set(output.namelist())==set(package)
            for name,blob in package.items():assert output.read(name)==blob
        summary[archive.name]={"bytes":archive.stat().st_size,"sha256":digest(archive.read_bytes())}
        print("article.zip",summary[archive.name])
    info["files"]=summary
    (dest/"verified.json").write_text(json.dumps(info,indent=2,ensure_ascii=False)+"\n","utf-8")
    print("Layers",info["layers"],"gain",scale,flush=True)

if __name__=="__main__":main()
