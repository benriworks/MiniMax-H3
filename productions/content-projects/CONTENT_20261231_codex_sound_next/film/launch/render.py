"""Orbital departure. Run from the repository root with moderngl, numpy and opencv."""
import argparse, math, sys, time
from pathlib import Path
import cv2, numpy as np
from vehicle import build
sys.path.insert(0,str(Path('outputs/content-projects/CONTENT_20261224_codex_sound/_private/stage/deps').resolve()))
import moderngl as gl

def smooth(a,b,t):
    x=min(1,max(0,(t-a)/(b-a)))
    return x*x*(3-2*x)

def norm(x):
    return x/np.linalg.norm(x)

def camera(f):
    t=f/30
    r=smooth(2,2.58,t)
    v=smooth(3.4,6.36,t)
    launch=max(t-4.75,0)
    dist=12.5+1.6*t-3.6*smooth(0,2,t)+5.5*r+launch**8*3
    angle=.41-.32*t+.14*t*r+.98*v
    h=.74-.23*smooth(0,1.96,t)-.25*r+.15*v
    shake=.012*math.exp(-max(0,t-2)*3.4) if t>=2 else 0
    aim=np.array([shake*math.sin(51*t)*12,1.45-2.9*r+shake*math.cos(67*t)*13,-1.4])
    eye=aim+np.array([math.sin(angle)*math.cos(h),math.sin(h),-math.cos(angle)*math.cos(h)])*dist
    fw=norm(aim-eye)
    right=norm(np.cross([0,1,0],fw))
    up=np.cross(fw,right)
    l=.22*math.cos(t*1.46)+shake*math.sin(89*t)
    return dict(eye=eye,fw=fw,rt=right*math.cos(l)+up*math.sin(l),top=up*math.cos(l)-right*math.sin(l),
                t=t,heat=.016+.984*smooth(.08,2.07,t),jet=r**.32,life=1-smooth(6.14,6.38,t))

def run():
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--preview',action='store_true')
    args=p.parse_args()
    args.folder.mkdir(parents=True,exist_ok=False)
    root=Path(__file__).parent
    g=gl.create_standalone_context(require=430)
    W,H=(540,960) if args.preview else (1440,2560)
    hdr=g.texture((W,H),4,dtype='f2')
    hdr.repeat_x=hdr.repeat_y=False
    frame=g.framebuffer([hdr],g.depth_renderbuffer((W,H)))
    result=g.simple_framebuffer((W,H),components=3)
    mesh=g.buffer(build().tobytes())
    def read(name):return (root/name).read_text(encoding='utf-8')
    common='#version 430\n'+read('common.glsl')
    def program(name):
        obj=(name=='vehicle')
        vs=read('body.vert') if obj else 'void main(){gl_Position=vec4((gl_VertexID==1)?3:-1,(gl_VertexID==2)?3:-1,0,1);}'
        prog=g.program(vertex_shader=common+vs,fragment_shader=common+read(name+'.frag'))
        vao=g.vertex_array(prog,[(mesh,'3f 3f 1f','pos','normal','matid')] if obj else [])
        def draw(values):
            for k,x in values.items():
                if k in prog:prog[k].value=tuple(x) if isinstance(x,np.ndarray) else x
            vao.render(vertices=-1 if obj else 3)
        return draw
    sky,body,finish=map(program,['sky','vehicle','grade'])
    st=time.monotonic()
    for i in ([0,37,59,60,67,90,127,160,177,186,190,203] if args.preview else range(210)):
        vals=camera(i)
        vals['res']=(W,H)
        frame.use()
        frame.clear()
        g.disable(gl.DEPTH_TEST)
        sky(vals)
        if vals['life']>.001:
            g.enable(gl.DEPTH_TEST)
            body(vals)
        g.disable(gl.DEPTH_TEST)
        result.use()
        hdr.build_mipmaps(max_level=7)
        hdr.use()
        finish(vals)
        img=np.frombuffer(result.read(components=3,alignment=1),dtype=np.uint8).reshape(H,W,3)[::-1,:,::-1]
        if not args.preview:img=cv2.resize(img,(1080,1920),interpolation=cv2.INTER_AREA)
        assert cv2.imwrite(str(args.folder/f'{i:04}.jpg'),img,[cv2.IMWRITE_JPEG_QUALITY,98])
        if i%30==0 or i==209:print(i,round(time.monotonic()-st,2),flush=True)
if __name__=='__main__':run()
