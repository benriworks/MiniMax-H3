"""Compare the retained 29-second masters, their stems and the seven source lines."""
from pathlib import Path
from argparse import ArgumentParser
import json
import numpy as np
from scipy.io import wavfile
from mix import SR,LENGTH,sha,rdf,gain,sample


def verify(base):
    report={}
    previous=[]
    for edition in ['v001','v002']:
        root=base/edition
        data=json.loads((root/'timeline.json').read_text(encoding='utf8'))
        stems={}
        for key,record in data['artifacts'].items():
            file=root/(key+'.wav')
            assert sha(file)==record['sha256']
            rate,x=wavfile.read(file)
            assert (rate,len(x),x.shape[1])==(SR,LENGTH,2)
            assert x.dtype==np.int16
            stems[key]=x.astype(float)/32768.
        voice=stems['voice']
        effects=stems['effects']
        mix=stems['mix']
        err=float(np.max(np.abs((voice+effects-mix)*32768.)))
        assert err<=1
        bounds=[]
        assert len(data['lines'])==7
        for line in data['lines']:
            raw=base/'v001'/data['source']/(line['id']+'.wav')
            assert sha(raw)==line['source_sha256']
            lo=sample(line['start']-.05)
            hi=sample(line['end']+.05)
            section=voice[lo:hi,0]
            active=np.flatnonzero(abs(section)>.005*max(abs(section)))
            i=lo+active[0]
            j=lo+active[-1]+1
            assert line['start']-.012<i/SR<line['start']+.035 and j/SR<line['end']
            bounds.append([round(i/SR,6),round(j/SR,6)])
            line['actual_pcm_s']=bounds[-1]
            line['speech_minus_fx_rms_db']=round(gain(rdf(voice[i:j]))-gain(rdf(effects[i:j])),2)
        if previous:
            assert np.max(np.abs(np.array(bounds)-previous))<=.003
        previous=bounds
        assert np.max(abs(mix[[0,-1]]))==0
        assert np.max(abs(voice[:,0]-voice[:,1]))==0
        assert data['measurements']['mix']['dbtp']<=-1.
        assert -18.<=data['measurements']['mix']['lufs']<=-14.
        data.update(max_stem_sum_error_lsb=err,
                    stereo_correlation=round(float(np.corrcoef(mix.T)[0,1]),6),
                    timeline_sha256=sha(root/'timeline.json'))
        report[edition]=data
    return report


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('audio',type=Path)
    print(json.dumps(verify(parser.parse_args().audio),indent=2,ensure_ascii=False))
