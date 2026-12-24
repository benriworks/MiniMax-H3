"""Vault shot. 300 frames at 30 fps. HDR light and lens resolves on the GPU."""

import argparse
from pathlib import Path
import sys
from time import perf_counter

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parents[2] / "outputs" / "content-projects"
STAGE = OUTPUT / HERE.name / "_private" / "vault"
sys.path.insert(0, str(OUTPUT / "CONTENT_20261224_codex_sound" / "_private" / "stage" / "deps"))
import moderngl

VERT = """#version 430
void main() {
    gl_Position = vec4(vec2((gl_VertexID << 1) & 2, gl_VertexID & 2)*2.-1.,0.,1.);
}
"""
GRAINS = """#version 430
uniform float t;
out vec2 dx;
out vec3 hue;
flat out float extent;

float h(int n){
    uint a=uint(n)*747796405u+2891336453u;
    a=((a>>((a>>28u)+4u))^a)*277803737u;
    return float((a>>22u)^a)/4294967296.;
}

void main(){
    const vec2 corners[6]=vec2[6](vec2(-1.,1.), vec2(-1.,-1.), vec2(1.,1.),
                              vec2(-1.,-1.),vec2(1.,-1.),vec2(1.,1.));
    vec2 v=corners[gl_VertexID%6];
    int id=(gl_VertexID/6)*7;
    bool stars=id>=1600*7;
    float d=9.*t+1.1*t*t;
    float roll=.23*sin(t*1.4)+.1*t+.38*sin(.22*t*t)+.9*smoothstep(6.,9.,t);
    float angle=6.28318531*h(id+2)-roll*(stars?.035:.48);
    float depth=stars?1.:mod(34.*h(id+1)-d,34.);
    float radius=stars?sqrt(h(id+3))*2.24:(.92+sqrt(h(id+3))*7.)/max(.42,depth);
    vec2 dir=vec2(cos(angle),sin(angle)),bitan=vec2(-dir.y,dir.x);
    float brightness=h(id+4);
    float fade=stars?smoothstep(8.,9.65,t):smoothstep(2.,5.,depth)*(1.-smoothstep(20.,34.,depth))*(1.-smoothstep(8.6,9.46,t));
    float speed=stars?.00016:radius*(9.+2.2*t)*.012/max(.42,depth);
    float width=(stars?.00061:.00042)+.00098*pow(h(id+6),4.);
    extent=.47*speed/width;
    dx=vec2(v.x*(extent+2.),v.y*2.);
    vec2 screen=dir*radius + width*(dx.x*dir+dx.y*bitan);
    screen.x*=.5625;
    gl_Position=vec4(screen,0.,1.);
    hue=mix(vec3(.23,.73,1.),vec3(1.,.54,.17),stars?0.:step(.72,h(id+5)));
    hue*=fade*(.085+pow(brightness,6.)*2.)*(stars?1.12:.68);
}"""
MOTES = """#version 430
in vec2 dx;
in vec3 hue;
flat in float extent;
out vec4 frag;
void main(){
    vec2 f=vec2(max(0.,abs(dx.x)-extent),dx.y);
    frag=vec4(hue*exp2(-1.34*dot(f,f)),1.);
}"""
LENS = """#version 430
out vec4 frag;
uniform sampler2D scene;
uniform vec2 dim;
uniform float t;
void main(){
    vec2 uv=gl_FragCoord.xy/dim;
    vec2 d=uv-.5;
    vec2 q=d*vec2(1.65,1.);
    vec2 diff=d*dot(q,q)*.0017;
    vec3 c=vec3(textureLod(scene,uv+diff,0.).r,textureLod(scene,uv,0.).g,textureLod(scene,uv-diff,0.).b);
    vec3 bloom=vec3(0.);
    for(int i=1;i<=8;i++){
        vec2 v=exp2(float(i))/dim*.64;
        vec3 g=textureLod(scene,uv+v,float(i)).rgb+textureLod(scene,uv-v,float(i)).rgb;
        v.y=-v.y;
        g+=textureLod(scene,uv+v,float(i)).rgb+textureLod(scene,uv-v,float(i)).rgb;
        bloom+=min(g,.8*vec3(8.))*.25;
    }
    c+=.048*bloom;
    c*=.81-.64*smoothstep(.33,1.08,length(q));
    c+=vec3(.8,.94,1.)*4.6*exp(-8.*t);
    c=pow(clamp(c*(2.51*c+.03)/(c*(2.43*c+.59)+.14),0.,1.),vec3(.48));
    c+=.019*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5);
    frag=vec4(c,1.);
}
"""


def render(dest, preview, frames, verify):
    ctx = moderngl.create_standalone_context(require=430)
    print(ctx.info["GL_RENDERER"], flush=True)
    w, h = (1088, 612) if preview else (3840, 2160)
    prog = ctx.program(vertex_shader=VERT, fragment_shader=(HERE / "vault.glsl").read_text())
    lens = ctx.program(vertex_shader=VERT, fragment_shader=LENS)
    dust = ctx.program(vertex_shader=GRAINS, fragment_shader=MOTES)
    particle = ctx.vertex_array(dust, [])
    ctx.blend_func = moderngl.ONE, moderngl.ONE
    hdr = ctx.texture((w, h), 4, dtype="f2")
    hdr.repeat_x = hdr.repeat_y = False
    first = ctx.framebuffer([hdr])
    target = ctx.simple_framebuffer((w, h), components=4)
    stage = ctx.vertex_array(prog, [])
    composite = ctx.vertex_array(lens, [])
    prog["dim"].value = lens["dim"].value = (w, h)
    prog["samples"].value = 5 if preview else 12
    if preview:
        dest = dest / "preview"
    if not verify:
        dest.mkdir(exist_ok=True, parents=True)
    start = perf_counter()
    for n in frames:
        assert 0 <= n < 300
        p = dest / f"{n:04d}.jpg"
        first.use()
        prog["t"].value = lens["t"].value = n / 30.0
        stage.render(vertices=3)
        dust["t"].value = n / 30.0
        ctx.enable(moderngl.BLEND)
        particle.render(vertices=6 * 3900)
        ctx.disable(moderngl.BLEND)
        hdr.build_mipmaps(0, 8)
        hdr.use(0)
        target.use()
        composite.render(vertices=3)
        rgb = np.frombuffer(target.read(components=3, alignment=1), np.uint8).reshape(h, w, 3)
        ok, buf = cv2.imencode(
            ".jpg",
            rgb[::-1, :, ::-1],
            [
                cv2.IMWRITE_JPEG_QUALITY,
                96,
                cv2.IMWRITE_JPEG_SAMPLING_FACTOR,
                cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444,
            ],
        )
        if not ok:
            raise ValueError(p)
        if verify:
            assert p.read_bytes() == buf.tobytes(), p
        else:
            with p.open("wb" if preview else "xb") as stream:
                stream.write(buf)
        if n % 20 == 0 or preview:
            print(n, round(perf_counter() - start, 2), flush=True)
    print("total", round(perf_counter() - start, 2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--frames", nargs="+", type=int)
    parser.add_argument("--output", type=Path, default=STAGE)
    args = parser.parse_args()
    ids = [6, 24, 45, 59, 90, 114, 133, 160, 197, 236, 253, 271, 294] if args.preview else range(300)
    render(args.output, args.preview, args.frames or ids, args.verify)
