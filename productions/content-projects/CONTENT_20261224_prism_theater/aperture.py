"""Render the original 9-second optical opening, 30 fps, 3840 x 2160.

Requires Python 3.12, numpy, opencv-python, moderngl, glcontext and OpenGL 4.3.
Use --preview to make quick checks in preview/ and --output for a new edition.
The reference frames are immutable. --verify compares a replay byte for byte.
"""

import argparse
import sys
from pathlib import Path
from time import monotonic

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
OUTPUTS = HERE.parents[2] / "outputs" / "content-projects"
STAGE = OUTPUTS / HERE.name / "_private" / "aperture"
sys.path.insert(0, str(OUTPUTS / "CONTENT_20261224_codex_sound" / "_private" / "stage" / "deps"))
import moderngl

VERTEX = """#version 430
void main(){
    gl_Position=vec4((gl_VertexID==1?3.:-1.),(gl_VertexID==2?3.:-1.),0,1);
}
"""
LENS = """#version 430
uniform sampler2D source;
uniform vec2 res;
uniform float time;
out vec4 frag;
float noise(vec2 p){
    vec3 q=fract(p.xyx*vec3(.1031,.103,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
void main(){
    vec2 st=gl_FragCoord.xy/res;
    vec2 d=st-.5;
    vec3 c=textureLod(source,st,1).rgb;
    vec3 bloom=vec3(0.);
    for(int i=2;i<10;i++){
        vec3 b=vec3(0.);
        for(int j=0;j<4;j++){
            vec2 o=vec2((j%2)-.5,(j/2)-.5);
            b+=textureLod(source,st+o*exp2(float(i))*.365/res,float(i)).rgb;
        }
        bloom+=min(vec3(5.),b*.25)*(.64+.084*float(i));
    }
    c=c*.87+.045*bloom;
    c*=1.-.54*smoothstep(.19,.69,length(d*vec2(1.,.85)));
    c+=vec3(15.,24.,32.)*smoothstep(8.71,9.,time)*smoothstep(-.27,.1,.56-length(d));
    c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);
    c=pow(clamp(c,0.,1.),vec3(.455));
    c+=.014*(noise(gl_FragCoord.xy+vec2(27.,97.)*time)-.5);
    frag=vec4(c,1.);
}
"""


def render(preview, frames, output, verify):
    g = moderngl.create_standalone_context(require=430)
    print(g.info["GL_RENDERER"], flush=True)
    prog = g.program(vertex_shader=VERTEX, fragment_shader=(HERE / "aperture.glsl").read_text())
    lens = g.program(vertex_shader=VERTEX, fragment_shader=LENS)
    w, h = (960, 540) if preview else (3840, 2160)
    hdr = g.texture((2 * w, 2 * h), 4, dtype="f2")
    hdr.repeat_x = hdr.repeat_y = False
    first = g.framebuffer([hdr])
    final = g.simple_framebuffer((w, h), components=4)
    prog["res"].value = 2 * w, 2 * h
    lens["res"].value = w, h
    stage = g.vertex_array(prog, [])
    composite = g.vertex_array(lens, [])
    dest = output / ("preview" if preview else "")
    if not verify:
        dest.mkdir(parents=True, exist_ok=True)
    t0 = monotonic()
    frames = frames or (
        [0, 17, 33, 50, 85, 126, 160, 190, 195, 210, 230, 243, 256, 269] if preview else range(270)
    )
    for i in frames:
        path = dest / f"{i:04d}.jpg"
        first.use()
        prog["time"].value = lens["time"].value = i / 30
        stage.render(vertices=3)
        hdr.build_mipmaps(0, 9)
        hdr.use(0)
        final.use()
        composite.render(vertices=3)
        img = np.frombuffer(final.read(components=3, alignment=1), np.uint8).reshape(h, w, 3)
        ok, encoded = cv2.imencode(
            ".jpg",
            img[::-1, :, ::-1],
            [
                cv2.IMWRITE_JPEG_QUALITY,
                97,
                cv2.IMWRITE_JPEG_SAMPLING_FACTOR,
                cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444,
            ],
        )
        if not ok:
            raise IOError(path)
        if verify:
            if path.read_bytes() != encoded.tobytes():
                raise ValueError(f"Changed during replay: {path}")
        else:
            with path.open("wb" if preview else "xb") as stream:
                stream.write(encoded)
        if i % 10 == 0 or preview:
            print(i, round(monotonic() - t0, 2), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--frames", nargs="+", type=int)
    p.add_argument("--output", type=Path, default=STAGE)
    p.add_argument("--preview", action="store_true")
    p.add_argument("--verify", action="store_true")
    a = p.parse_args()
    render(a.preview, a.frames, a.output, a.verify)
