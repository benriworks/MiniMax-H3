"""Copy the five animated volumes as complete sequences into the Blender edit.
The VDBs remain external. An unchanged sequence can be checked without a recopy.
"""
from reel import *
import shutil,uuid

SEQ={14:'sm04',15:'sm02',16:'sm02',17:'sm02',23:'sm05',24:'sm08',26:'sm09'}

def checked_copy(src,dst,signature=None,size=None):
    if size is None:size=src.stat().st_size
    if signature is None:signature=sha(src)
    else:assert signature==sha(src),src
    assert src.stat().st_size==size and size>0,src
    if not dst.exists():
        dst.parent.mkdir(parents=True,exist_ok=True)
        temp=dst.with_name(dst.name+'.'+str(uuid.uuid4())+'.partial')
        shutil.copyfile(src,temp)
        assert temp.stat().st_size==size and sha(temp)==signature,temp
        temp.rename(dst)
    assert dst.stat().st_size==size and sha(dst)==signature,dst
    return size

def mirror():
    tally={}
    for tag in sorted(set(SEQ.values())):
        src=CACHE/'plumes'/tag
        dst=PROJ/'FX'/tag
        log=src/'flow.json'
        q=jget(log);records=q['files']
        assert len(records)==120 and q['revision']==tag
        assert len(set(o['sha256'] for o in records))==120
        total=0
        for f,r in enumerate(records,1):
            assert r['frame']==f
            name=f'fog_{f:04d}.vdb'
            total+=checked_copy(src/name,dst/name,r['sha256'],r['bytes'])
        assert len(list(dst.glob('*.vdb')))==120
        checked_copy(log,dst/log.name)
        tally[tag]=dict(frames=120,bytes=total,manifest_sha256=sha(log))
        print(tag,total,'bytes verified',flush=True)
    QC.mkdir(parents=True,exist_ok=True)
    jput(QC/'volumes.json',tally)
    checked_copy(SRC/'gait-motion.LICENSE.txt',PROJ/'Credits'/'gait-motion.LICENSE.txt')
if __name__=='__main__':mirror()
