"""Offline secondary listening check of voice takes or the decoded final AAC."""
from base import OUT,HERE,write,sys,data
import subprocess,os,numpy as np
from pathlib import Path
if os.environ.get("PHP_ASR_LIB"):
    sys.path.insert(0,os.environ["PHP_ASR_LIB"])
from faster_whisper import WhisperModel
from tools.studio.longform_audio import read_voice,SR,write_pcm
model=WhisperModel(os.environ["PHP_ASR_MODEL"],device="cpu",compute_type="int8",cpu_threads=6,local_files_only=True)
for ed in sys.argv[1:]:
    if ed=='takes':
        path=OUT/"takes.wav"
        samples=[]
        for k in data(HERE/"lines.json"):
            x=read_voice(OUT/"voice"/k/"voice.wav")
            samples.extend([x,np.zeros(round(.4*SR))])
        write_pcm(path,np.concatenate(samples))
    else:
        path=OUT/ed/("php-december-"+ed+".mp4")
    raw=subprocess.run(["ffmpeg","-v","error","-i",str(path),"-vn","-ac","1","-ar","16000","-f","f32le","pipe:1"],capture_output=True,check=True)
    segments,_=model.transcribe(np.frombuffer(raw.stdout,dtype="<f4"),language="ja",beam_size=4,condition_on_previous_text=False,vad_filter=False,word_timestamps=True)
    rows=[]
    for s in segments:
        rows.append(dict(start=round(s.start,2),end=round(s.end,2),text=s.text,words=[[w.start,w.end,w.word] for w in s.words]))
        print(round(s.start,1),s.text,flush=True)
    write(OUT/("asr-"+ed+".json"),rows)
