"""Measure the original soundtrack and a mono playback simulation, without altering it."""
import argparse
import math
import re
import subprocess
import numpy as np
from audit import PCM_N,PCM_RATE,digest,pcm
from reel import JOB,MASTER,SOURCE_SHA,TRACK,POST,QC,CG,AB,audio_sha,sha,jget,jput,run
from screening_room import words

SRT=POST/f'Hai-no-Machi_{JOB}.ja.srt'
REPORT=QC/'stereo-check.json'


def fold(power_pair):
    """dB of mean-square change when averaging left and right. Return None for silence."""
    stereo,mono=power_pair
    if stereo<=1.e-12:return None
    if mono<=0:return 'cancelled'
    return round(10*math.log10(mono/stereo),4) or 0.0


def mono_test(samples,cues):
    # Products, not the original audio, are summed in one-second or cue-length windows.
    v=samples.astype(np.float64)/(2**31)
    stereo=(v[:,0]*v[:,0]+v[:,1]*v[:,1])*.5
    mono=((v[:,0]+v[:,1])*.5)**2
    def span(a,b):
        i,j=round(a*PCM_RATE),round(b*PCM_RATE)
        assert 0<=i<j<=PCM_N
        return fold((stereo[i:j].sum(),mono[i:j].sum()))
    deltas=[span(s,s+1) for s in range(PCM_N//PCM_RATE)]
    assert not any(d=='cancelled' for d in deltas),'Complete cancellation for a second'
    lowest,t=min((d,t) for t,d in enumerate(deltas) if d is not None)
    speech={str(i):span(a,b) for i,(a,b,line) in enumerate(cues,1) if not line.startswith('（')}
    assert list(map(int,speech))==[*range(22,28),*range(41,45)]
    assert all(isinstance(x,float) and x<=.0001 for x in speech.values())
    return dict(mono_average_delta_db=span(0,PCM_N/PCM_RATE),lowest_second_db=lowest,
                lowest_second_start=t,dialogue_cues_delta_db=speech)


def meter(p):
    # Trim the decoded AAC padding to the actual end of the 24 fps picture.
    result=run('ffmpeg','-nostdin','-hide_banner','-nostats','-i',p,'-map','0:a:0',
               '-af',f'atrim=end_sample={PCM_N},ebur128=peak=true:framelog=verbose',
               '-f','null','-',stderr=subprocess.PIPE)
    body=result.stderr.decode('utf-8','replace').split('Summary:')[-1]
    def value(label):
        val=re.findall(r'\b'+label+r':\s*(-?\d+(?:\.\d+)?)\s',body)
        assert len(val)==1,(label,val)
        return float(val[0])
    return dict(integrated_lufs=value('I'),range_lu=value('LRA'),true_peak_dbtp=value('Peak'))


def proof(movie,cues):
    clip=pcm(movie)[:PCM_N]
    assert clip.shape==(PCM_N,2) and audio_sha(movie)==TRACK
    return dict(aac=TRACK,pcm=digest(clip),srt=sha(SRT),samples=PCM_N,
                **meter(movie),**mono_test(clip,cues))


def check(final=False):
    assert sha(MASTER)==SOURCE_SHA
    cues=words(SRT)
    result=proof(MASTER,cues)
    if final:
        for movie in (CG,AB):
            assert proof(movie,cues)==result
            audit=jget(QC/(movie.stem+'_audit.json'))
            assert audit['sha256']==sha(movie) and audit['audio']['presented_s32le_sha']==result['pcm']
        if REPORT.exists():assert jget(REPORT)==result
        else:jput(REPORT,result)
    return result


def summary():
    data=jget(REPORT)
    assert data['srt']==sha(SRT) and data['samples']==PCM_N and data['aac']==TRACK
    for movie in (CG,AB):
        audit=jget(QC/(movie.stem+'_audit.json'))
        assert data['pcm']==audit['audio']['presented_s32le_sha']
    return data


def report(d):
    worst=min(d['dialogue_cues_delta_db'].values())
    return (f"全編のラウドネスは{d['integrated_lufs']:.1f} LUFS、トゥルーピークは{d['true_peak_dbtp']:.1f} dBTP、"
            f"ラウドネスレンジは{d['range_lu']:.1f} LUです。\n"
            f"左右を平均して１チャンネルにしたときのレベル変化は、全編で{d['mono_average_delta_db']:.2f} dB。"
            f"ニュースと科学者の台詞10区間では、最も減った区間で{worst:.2f} dBです。\n"
            "音楽や効果音を含む音声全体で計算しました。実機のスピーカーでの聞き取りは未確認です。")


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('target',choices=['original','final'])
    args=cli.parse_args()
    if not __debug__:raise ValueError('Enable Python assertions')
    data=check(args.target=='final')
    print(data,flush=True)
    print(report(data),flush=True)
