"""Compare short low-sample intervals in the master and the decoded AAC."""
import argparse
from pathlib import Path
import numpy as np
from check_sunrise import ROOT, SR, pcm, digest

def quiet_runs(x):
    levels=np.max(np.abs(x),axis=1)
    near_zero=np.r_[False,levels<=2/32768,False]
    switches=np.flatnonzero(np.diff(near_zero))
    return np.asarray([(int(start),int(end)) for start,end in switches.reshape(-1,2)
                       if start>0 and end<len(x) and .03*SR<end-start<SR],dtype=int).reshape(-1,2)

def check(root,version,number):
    folder=root/'Renders'/version/'qc'/f'run-{number:02}'
    source=root/'Audio'/version/'mix.wav'
    file=folder/'decoded.wav'
    refs=quiet_runs(pcm(source))
    observed=quiet_runs(pcm(file,True))
    delta=None if refs.shape!=observed.shape else int(np.max(np.abs(refs-observed),initial=0))
    return dict(count=len(observed),master_count=len(refs),max_edge_error_samples=delta,
                runs_seconds=np.round(observed/SR,5).tolist(),decoded_sha256=digest(file))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('version',choices=['v001','v002'])
    parser.add_argument('--run',type=int,default=1)
    parser.add_argument('--root',type=Path,default=ROOT)
    args=parser.parse_args()
    print(check(args.root,args.version,args.run))
