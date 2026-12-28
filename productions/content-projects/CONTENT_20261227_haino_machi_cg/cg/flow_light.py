"""Evaluate the lighting pass on an existing simulation for a separate lookdev cue."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flow import *
def main(src,dst):
    source=CACHE/'plumes'/src
    out=CACHE/'plumes'/dst
    data=jget(source/'flow.json')
    out.mkdir(exist_ok=False)
    h=data['h']
    rho=np.zeros(data['dims'],np.float32)
    for row in data['files']:
        path=source/f"fog_{row['frame']:04d}.vdb"
        g=vdb.read(str(path),'density')
        g.copyToArray(rho)
        key=vdb.FloatGrid()
        key.name='skylight';key.gridClass=vdb.GridClass.FOG_VOLUME
        key.saveFloatAsHalf=True;key.transform=g.transform
        key.copyFromArray(directional(rho.transpose(2,1,0).copy(),h).transpose(2,1,0).copy(),tolerance=.001)
        p=out/path.name
        vdb.write(str(p),[g,key])
        row.update(bytes=p.stat().st_size,sha256=sha(p))
    data.update(revision=dst,source=src)
    jput(out/'flow.json',data)
if __name__=='__main__':main(*sys.argv[-2:])
