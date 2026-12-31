"""Deliver 870 lossless frames and the 29-second mix without changes to cue times."""
import json, argparse, subprocess, shutil, hashlib
from pathlib import Path

def sha(file):
    with file.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def export(root,edition):
    r=root/'Renders'/edition
    v=r/'picture.avi'
    a=root/'Audio'/edition/'mix.wav'
    meta=json.loads((r/'layout.json').read_text(encoding='utf8'))
    assert meta['picture']==sha(v) and meta['frames']==870
    import wave
    with wave.open(str(a),'rb') as f:
        assert f.getnchannels()==2 and f.getframerate()==48000 and f.getnframes()==1392000
    dst=root/'Exports'/edition/f'sunrise-v{int(edition[1:]):02}.mp4'
    if dst.exists():raise FileExistsError(dst)
    cmd=['ffmpeg','-n','-nostdin','-hide_banner','-v','error','-i',str(v),'-i',str(a),
         '-map','0:v:0','-map','1:a:0','-map_metadata','-1',
         '-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
         '-c:v','libx264','-threads','8','-crf','16','-preset','fast','-g','60','-c:a','aac','-b:a','256k',
         '-movflags','+faststart',str(dst)]
    assert v.is_file() and a.is_file()
    assert not (r/'delivered.json').exists()
    worker=shutil.which('ffmpeg-skill') or str(Path.home()/'AppData/Local/ffmpeg-skill/bin/ffmpeg-skill.exe')
    audit=subprocess.run([worker,'prove',subprocess.list2cmdline(cmd)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (r/'proof.txt').write_bytes(audit.stdout)
    print(audit.stdout.decode('utf8',errors='replace')[:980],flush=True)
    if audit.returncode:
        raise RuntimeError('Read proof.txt before continuing')
    subprocess.run(cmd,check=True)
    info=dict(edition=edition,file=dst.name,sha256=sha(dst),bytes=dst.stat().st_size,
              picture_sha256=sha(v),mix_sha256=sha(a))
    (r/'delivered.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf8')
    print(info,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('root',type=Path)
    ap.add_argument('edition',choices=['v001','v002'])
    opts=ap.parse_args()
    export(opts.root,opts.edition)
