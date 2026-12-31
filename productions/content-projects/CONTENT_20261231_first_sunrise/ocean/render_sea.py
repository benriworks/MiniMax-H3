"""Procedural sunrise pass. The camera is locked, the sun rises, ripples propagate."""
from pathlib import Path
import argparse
import hashlib
import time
import sys
import json
import math
import numpy as np
import cv2

base = Path(__file__).resolve().parents[4]
sys.path.insert(0,str(base/'outputs/content-projects/CONTENT_20261224_codex_sound/_private/stage/deps'))
import moderngl as gl

VERTEX = """#version 430
void main() {
  vec2 p = vec2(gl_VertexID==1 ? 3 : -1,gl_VertexID==2 ? 3 : -1);
  gl_Position=vec4(p,0,1);
}
"""

def sun_height(t):
    return -64+248*(1-math.exp(-.74*t))+155*(1-math.exp(-.14*t))

def ocean_waves():
    # One stratified spectrum of gravity waves with deterministic phase.
    rng = np.random.default_rng(51012027)
    waves = []
    for k in range(48):
        theta = rng.uniform(-1.28,1.28)
        theta += math.pi if rng.uniform()<.22 else 0
        wavelength = 4.1*math.exp(-.095*(k + rng.uniform(-.3,.3)))
        f = math.tau/wavelength
        waves.append([f*math.sin(theta),f*math.cos(theta),math.sqrt(9.81*f)*.66,rng.uniform(0,math.tau)])
    return np.asarray(waves,np.float32)

def render(dst,frames,ss):
    if dst.exists():
        raise FileExistsError(dst)
    ctx=gl.create_standalone_context(require=430)
    dims=(1080*ss,1920*ss)
    fb=ctx.simple_framebuffer(dims,components=3)
    fb.use()
    src=Path(__file__).with_name('dawn.glsl').read_text(encoding='utf-8')
    pg=ctx.program(vertex_shader=VERTEX,fragment_shader=src)
    pg['scale'].value=ss
    pg['wave'].write(ocean_waves().tobytes())
    mesh=ctx.vertex_array(pg,[])
    dst.mkdir(parents=True,exist_ok=False)
    ledger=[]
    t0=time.monotonic()
    for i in frames:
        stamp=i/30.
        h=sun_height(stamp)
        pg['clock_s'].value=stamp
        pg['height'].value=h
        mesh.render(vertices=3)
        data=np.frombuffer(fb.read(components=3,alignment=1),np.uint8).reshape(dims[1],dims[0],3)[::-1,:,::-1]
        if ss!=1:
            data=cv2.resize(data,(1080,1920),interpolation=cv2.INTER_AREA)
        ok,encoded=cv2.imencode('.png',data,[cv2.IMWRITE_PNG_COMPRESSION,1])
        assert ok
        target=dst/f'{i:04d}.png'
        with target.open('xb') as out:
            out.write(encoded)
        ledger.append(dict(frame=i,t=stamp,x=524,y=1000-h,bytes=encoded.size,sha256=hashlib.sha256(encoded).hexdigest()))
        if i%30==0 or i==frames[-1]:print(i,round(time.monotonic()-t0,2),flush=True)
    report=dict(fps=30,ss=ss,resolution=[1080,1920],horizon=1000,radius=178,
                gpu=ctx.info['GL_RENDERER'],moderngl=gl.__version__,numpy=np.__version__,
                python=sys.version.split(' ')[0],opencv=cv2.__version__,
                shader_sha256=hashlib.sha256(src.encode('utf-8')).hexdigest(),frames=ledger)
    with (dst/'sea.json').open('x',encoding='utf-8') as out:
        json.dump(report,out,indent=2)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('folder',type=Path)
    ap.add_argument('--sample',type=int,nargs='+')
    ap.add_argument('--ss',type=int,choices=(1,2,3),default=2)
    args=ap.parse_args()
    render(args.folder,args.sample or range(270),args.ss)
