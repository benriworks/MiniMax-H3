"""Render the identical chrome test shot and two VFX takes.

Use Python 3.12 with numpy, opencv-python, moderngl 5.13.0 and glcontext 3.3.0.
From the repository root: python -B productions/content-projects/CONTENT_20261224_codex_sound/scene.py
Use --preview to render test frames, --verify for a byte-precise replay on the
same machine, or --output <fresh_stage> to save revisions separately.
Frame zero is t=0, the contact frames are 30 and 60 at 30 fps. The bubble pops at frame 15. Requires OpenGL 4.3.
"""

import argparse
from pathlib import Path
import sys
import time

import cv2
import numpy as np


HERE = Path(__file__).resolve().parent
STAGE = HERE.parents[2] / "outputs" / "content-projects" / HERE.name / "_private" / "stage"
sys.path.insert(0, str(STAGE / "deps"))
import moderngl

VERTEX = """#version 430
void main(){
    gl_Position=vec4((gl_VertexID==1?3.:-1.),(gl_VertexID==2?3.:-1.),0,1);
}
"""
DROPS_VERTEX = """#version 430
// A thin shell of ballistic glassy drops. Impacting drops generate local rings
// on the same ground plane, with perspective-correct footprints.
uniform float age;
uniform float width;
out float reflection, ring, front, fade, aspect, sparkle;
float rnd(float id){
    return fract(sin(id*19.73+3.)*7334.54);
}
void main() {
    float id=float(gl_VertexID/2);
    bool mirrored=gl_VertexID%2>0;
    float az=rnd(id)*6.283185;
    float v=2.*rnd(id+3432.)-1.;
    float lateral=sqrt(max(.0,1.-v*v));
    vec3 origin=vec3(0.,1.,0.);
    vec3 direction=vec3(sin(az)*lateral,v,cos(az)*lateral);
    float mass=rnd(id+9421.);
    float jitter=rnd(id+4421.);
    float size=.0024+.024*pow(mass,8.);
    float h=1.+direction.y;
    float speed=.25+(.9+2.7*jitter)*(1.-mass*.50);
    vec3 velocity=speed*direction+vec3(0.,rnd(id+11342.)*.52,0.);
    float gravity=5.2;
    float start=(velocity.y+sqrt(velocity.y*velocity.y+2.*gravity*h))/gravity;
    float delta=age-start;
    float f=min(start,age);
    vec3 p=origin+direction+velocity*f-vec3(0.,.5*gravity*f*f,0.);
    ring=step(0.,delta);
    if(mirrored) p.y*=-1.;
    reflection=mirrored ? .17 : 1.;
    fade=1.-smoothstep(.0,.4+.18*mass,delta);
    if(delta>0.){
        if(mirrored || mass<.63) fade=0.;
        size=(.02+.16*sqrt(delta))*(.45+mass*.55);
    }
    vec3 dir=normalize(vec3(0.,-.092,-1.));
    vec3 up=vec3(0.,-dir.z,dir.y);
    vec3 rel=p-vec3(0.,1.93,10.);
    float depth=dot(rel,dir);
    vec2 xy=vec2(rel.x,dot(rel,up))*2.55/depth;
    aspect=clamp(1.93/depth,.06,.5);
    front=direction.z;
    sparkle=.35+.65*pow(.5+.5*sin(age*12.+id*5.),3.);
    gl_PointSize=max(2.,2.*1.1*size*width*2.55/depth);
    gl_Position=vec4(2.*xy*vec2(1.,.5625),.0,1.);
    if(fade<.001)gl_Position.xy=vec2(-5.);
}
"""
DROPS_FRAGMENT = """#version 430
in float reflection, ring, front, fade, aspect, sparkle;
out vec4 frag;
float gauss(float x){return exp(-x*x);}
void main() {
    vec2 uv=(gl_PointCoord-.5)*2.2;
    vec3 blue=vec3(.19,.81,1.), gold=vec3(1.,.49,.12);
    if(ring>.5){
        uv.y/=aspect;
        float x=length(uv)-.83;
        float line=gauss(x*12.);
        frag=vec4(mix(blue,gold,.5+.5*uv.x)*.43,fade*line*.41);
        return;
    }
    float r=length(uv);
    if(r>1.)discard;
    vec3 tint=mix(blue,gold,smoothstep(-.65,.65,uv.x));
    vec3 c=vec3(.008,.034,.063);
    c+=tint*(1.12*gauss(6.*(r-.79))+.43*gauss(3.*(r-.63)));
    c+=vec3(4.)*gauss(4.*length(uv+vec2(.31,.45)));
    c+=vec3(.72,.94,1.)*.68*gauss(5.*(uv.y-.52));
    frag=vec4(c*(.72+sparkle),fade*reflection*(1.-smoothstep(.79,1.,r))*(.82+.16*front));
}
"""
LENS = """#version 430
uniform sampler2D source;
uniform vec2 outputSize;
out vec4 frag;
void main(){
    vec2 uv=gl_FragCoord.xy/outputSize;
    vec3 c=textureLod(source,uv,1).rgb;
    vec3 bloom=vec3(0.);
    for(int i=2;i<=8;i++) bloom+=min(vec3(4.),textureLod(source,uv,float(i)).rgb);
    c=c*.85+.026*bloom;
    c*=1.0-smoothstep(.25,.58,length((uv-.5)*vec2(.73,1.)))*.83;
    c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);
    c=pow(clamp(c,0.,1.),vec3(.49));
    c+=.018*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5);
    frag=vec4(c,1.);
}
"""


def render(preview, only, check, output, verify):
    g = moderngl.create_standalone_context(require=430)
    print(g.info["GL_RENDERER"], flush=True)
    source = (HERE / "scene.glsl").read_text()
    drops = g.program(vertex_shader=DROPS_VERTEX, fragment_shader=DROPS_FRAGMENT)
    splash = g.vertex_array(drops, [])
    g.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
    lens = g.program(vertex_shader=VERTEX, fragment_shader=LENS)
    w, h = (540, 960) if preview else (1080, 1920)
    hdr = g.texture((w * 2, h * 2), 4, dtype="f2")
    first = g.framebuffer([hdr])
    final = g.simple_framebuffer((w, h), components=4)
    lens["outputSize"].value = w, h
    composite = g.vertex_array(lens, [])
    t0 = time.monotonic()
    for name, impact, n in [("ab", 30, 120), ("fx", 60, 180), ("pop", 15, 90)]:
        if only and only != name:
            continue
        dest = output / ("preview" if preview else "") / name
        if not verify:
            dest.mkdir(parents=True, exist_ok=True)
        # Keep the A/B and FX shaders independent from the extra fluid pass.
        shader = (
            source.replace("#version 430", "#version 430\n#define SPLASH") if name == "pop" else source
        )
        prog = g.program(vertex_shader=VERTEX, fragment_shader=shader)
        prog["resolution"].value = (w * 2, h * 2)
        stage = g.vertex_array(prog, [])
        prog["fx"].value = int(name == "fx")
        frames = check or (
            [0, impact - 5, impact, impact + 6, impact + 18, impact + 45, n - 1]
            if preview
            else range(n)
        )
        for i in frames:
            first.use()
            age = max(0.0, (i - impact) / 30)
            vanished = name == "pop" and i >= impact
            if name == "pop":
                prog["age"].value = age
                prog["vanished"].value = int(vanished)
            prog["t"].value = (89 + i if name == "pop" else i - impact) / 30
            stage.render(vertices=3)
            if vanished:
                drops["age"].value = age + 0.004
                drops["width"].value = w * 2
                g.enable(moderngl.PROGRAM_POINT_SIZE | moderngl.BLEND)
                splash.render(mode=moderngl.POINTS, vertices=3700)
                g.disable(moderngl.PROGRAM_POINT_SIZE | moderngl.BLEND)
            hdr.build_mipmaps(0, 8)
            hdr.use(0)
            final.use()
            composite.render(vertices=3)
            img = np.frombuffer(final.read(components=3, alignment=1), np.uint8).reshape((h, w, 3))
            path = dest / f"{i:04d}.jpg"
            ok, encoded = cv2.imencode(
                ".jpg",
                img[::-1, :, ::-1],
                [
                    cv2.IMWRITE_JPEG_QUALITY,
                    98,
                    cv2.IMWRITE_JPEG_SAMPLING_FACTOR,
                    cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444,
                ],
            )
            if not ok:
                raise IOError("JPEG encoding failed")
            if verify:
                if path.read_bytes() != encoded.tobytes():
                    raise ValueError(f"Frame differs on replay: {path}")
            else:
                with path.open("wb" if preview else "xb") as stream:
                    stream.write(encoded)
            if i % 20 == 0 or preview:
                print(name, i, round(time.monotonic() - t0, 2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--only", choices=["ab", "fx", "pop"])
    parser.add_argument("--frames", nargs="+", type=int)
    parser.add_argument(
        "--verify", action="store_true", help="Compare to existing frames without writing"
    )
    parser.add_argument(
        "--output", type=Path, default=STAGE, help="Use a fresh directory for each revision"
    )
    args = parser.parse_args()
    render(args.preview, args.only, args.frames, args.output, args.verify)
