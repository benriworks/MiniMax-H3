"""Offline physically modeled travel and brushed metal switch assembly."""
import argparse
from pathlib import Path
import sys,time
import cv2
import numpy as np
HERE=Path(__file__).resolve().parent
BASE=HERE.parents[3]
sys.path.insert(0,str(BASE/'outputs/content-projects/CONTENT_20261224_codex_sound/_private/stage/deps'))
import moderngl

VERT="""#version 430
void main(){gl_Position=vec4((gl_VertexID==1?3.:-1.),(gl_VertexID==2?3.:-1.),0,1);}
"""
RESOLVE="""#version 430
uniform sampler2D src;
uniform vec2 outSize;
out vec4 frag;
void main(){
 vec2 uv=gl_FragCoord.xy/outSize;
 vec3 v=textureLod(src,uv,1.).rgb;
 vec3 g=vec3(0.);
 for(int l=2;l<9;++l) g+=min(textureLod(src,uv,float(l)).rgb,vec3(3.));
 vec3 c=v*.95+.021*g;
 c*=1.-.47*smoothstep(.24,.68,length((uv-.5)*vec2(.79,1.)));
 c=pow(clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.),vec3(.50));
 c+=.012*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5);
 frag=vec4(c,1.);
}"""
TAKES={'same':(0,72),'reveal':(1,99),'dive':(2,63),'paw':(3,72)}
SECOND_UNIT={'finale':(4,144),'plunge':(5,60)}
REPRISE={'reprise':(6,99)}
def render(output,preview,second,reprise):
    out=Path(output)
    out.mkdir(parents=True,exist_ok=False)
    gl=moderngl.create_standalone_context(require=430)
    print(gl.info['GL_RENDERER'],flush=True)
    w,h=(540,960) if preview else (1080,1920)
    hdr=gl.texture((2*w,2*h),4,dtype='f2')
    framebuffer=gl.framebuffer([hdr])
    fbo=gl.simple_framebuffer((w,h))
    scene=gl.program(vertex_shader=VERT,fragment_shader=(HERE/'switch.glsl').read_text('utf8'))
    raw=gl.vertex_array(scene,[])
    grade=gl.program(vertex_shader=VERT,fragment_shader=RESOLVE)
    base=gl.vertex_array(grade,[])
    scene['size'].value=2*w,2*h
    grade['outSize'].value=w,h
    for name,(mode,n) in (REPRISE if reprise else SECOND_UNIT if second else TAKES).items():
        folder=out/name
        folder.mkdir()
        scene['take'].value=mode
        st=time.perf_counter()
        for frame in ([0,18,32,58] if preview else range(22 if mode==3 else 0,n)):
            framebuffer.use()
            scene['t'].value=(frame-{4:30,5:27}.get(mode,0))/30
            raw.render(vertices=3)
            hdr.build_mipmaps()
            hdr.use(0)
            fbo.use()
            base.render(vertices=3)
            pix=np.frombuffer(fbo.read(),np.uint8).reshape(h,w,3)[::-1,:,::-1]
            if not cv2.imwrite(str(folder/f'{frame:04}.jpg'),pix,[cv2.IMWRITE_JPEG_QUALITY,98]):
                raise IOError(folder)
        print(name,round(time.perf_counter()-st,2),'s',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path)
    p.add_argument('--preview',action='store_true')
    p.add_argument('--second-unit',action='store_true')
    p.add_argument('--reprise',action='store_true')
    a=p.parse_args()
    render(a.output,a.preview,a.second_unit,a.reprise)
