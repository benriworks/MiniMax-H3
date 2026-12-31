"""Reframe the original button, hull and exhaust shaders for a 16:9 camera."""
import hashlib,json,math,sys
import numpy as np, cv2
from demo import BASE,FR,ROOT,SOURCE
from importlib.util import spec_from_file_location,module_from_spec
FILM=BASE/'film'
LAUNCH=FILM/'launch'
DEPS=ROOT/'outputs/content-projects/CONTENT_20261224_codex_sound/_private/stage/deps'
sys.path.insert(0,str(DEPS))
import moderngl as gl
def local(name,path):
    spec=spec_from_file_location(name,str(path))
    mod=module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
scene=local('orbital_button',FILM/'buttons.py')
vehicle=local('orbital_mesh',LAUNCH/'vehicle.py')
# The original camera module has a sibling relative to the film rather than this package.
sys.path.insert(0,str(LAUNCH))
depart=local('orbital_camera',LAUNCH/'render.py')
sys.path.pop(0)
def write(path,array):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():raise FileExistsError(path)
    assert cv2.imwrite(str(path),array,[cv2.IMWRITE_PNG_COMPRESSION,2])
def buttons(g,folder,rehearse):
    w,h=(560,576) if rehearse else (1120,1152)
    hdr=g.texture((w*2,h*2),4,dtype='f2')
    off=g.framebuffer([hdr])
    fbo=g.simple_framebuffer((w,h))
    glsl=(FILM/'switch.glsl').read_text(encoding='utf8')
    # Keep the camera fixed through the comparison. Return to the original position.
    glsl=glsl.replace('float rad=6.;','if(take==0){viewWidth=4.60;altitude=.730;} float rad=6.;')
    raw=g.program(vertex_shader=scene.VERT,fragment_shader=glsl)
    mesh=g.vertex_array(raw,[])
    comp=g.program(vertex_shader=scene.VERT,fragment_shader=scene.RESOLVE)
    grade=g.vertex_array(comp,[])
    raw['size'].value=(w*2,h*2)
    raw['take'].value=0
    comp['outSize'].value=(w,h)
    for i in ([0,9,10,13,22,25] if rehearse else range(26)):
        off.use()
        raw['t'].value=.6*i/10 if i<=10 else .6+(i-10)*.068
        mesh.render(vertices=3)
        hdr.build_mipmaps()
        hdr.use(0)
        fbo.use()
        grade.render(vertices=3)
        arr=np.frombuffer(fbo.read(),np.uint8).reshape(h,w,3)[::-1,:,::-1]
        write(folder/'button'/f'{i:03}.png',arr)
def clock(i):
    if i<=134:return 2*(i-90)/44
    return 2+(i-134)*(4.30/70)
def framing(i):
    t=clock(i)
    v=depart.camera(t*30)
    retreat=1-depart.smooth(2,2.63,t)
    v['eye']=v['eye']-v['fw']*retreat*(.96+.68*math.cos(t*math.pi))
    v['eye']-=v['top']*retreat*(1.06+.44*math.cos(t*math.pi))
    v['eye']-=v['rt']*retreat*(.79-.85*depart.smooth(.1,1.25,t))
    return v
def launch(g,folder,rehearse):
    W,H=(960,540) if rehearse else (2880,1620)
    hdr=g.texture((W,H),4,dtype='f2')
    hdr.repeat_x=hdr.repeat_y=False
    frame=g.framebuffer([hdr],g.depth_renderbuffer((W,H)))
    result=g.simple_framebuffer((W,H),components=3)
    mesh=g.buffer(vehicle.build().tobytes())
    def read(file):return (LAUNCH/file).read_text('utf8')
    common='#version 430\n'+read('common.glsl')
    def program(name):
        obj=(name=='vehicle')
        vs=read('body.vert').replace('fl*1.125','fl*2.*res.x/res.y') if obj else 'void main(){gl_Position=vec4((gl_VertexID==1)?3:-1,(gl_VertexID==2)?3:-1,0,1);}'
        prog=g.program(vertex_shader=common+vs,fragment_shader=common+read(name+'.frag'))
        vao=g.vertex_array(prog,[(mesh,'3f 3f 1f','pos','normal','matid')] if obj else [])
        def draw(values):
            for k,x in values.items():
                if k in prog:prog[k].value=tuple(x) if isinstance(x,np.ndarray) else x
            vao.render(vertices=-1 if obj else 3)
        return draw
    sky,body,finish=map(program,['sky','vehicle','grade'])
    for i in ([90,100,115,125,133,134,137,146,164,179,192,200,204,207,215] if rehearse else range(90,216)):
        v=framing(i)
        v['res']=(W,H)
        frame.use()
        frame.clear()
        g.disable(gl.DEPTH_TEST)
        sky(v)
        if v['life']>.001:
            g.enable(gl.DEPTH_TEST)
            body(v)
        g.disable(gl.DEPTH_TEST)
        result.use()
        hdr.build_mipmaps(max_level=7)
        hdr.use()
        finish(v)
        a=np.frombuffer(result.read(components=3,alignment=1),dtype=np.uint8).reshape(H,W,3)[::-1,:,::-1]
        if not rehearse:a=cv2.resize(a,(1920,1080),interpolation=cv2.INTER_AREA)
        write(folder/'launch'/f'{i:03}.png',a)
        if i%24==0:print('launch',i,flush=True)
def run():
    rehearse=len(sys.argv)>1
    target=FR/sys.argv[1] if rehearse else FR
    if rehearse:assert target.parent==FR and not target.exists()
    g=gl.create_standalone_context(require=430)
    print(g.info['GL_RENDERER'])
    buttons(g,target,rehearse)
    launch(g,target,rehearse)
    paths=[FILM/'switch.glsl',FILM/'buttons.py']+sorted(x for x in LAUNCH.iterdir() if x.suffix in ('.py','.vert','.frag','.glsl'))
    info=dict(moderngl=gl.__version__,gpu=g.info['GL_RENDERER'],source=[dict(path=x.relative_to(ROOT).as_posix(),bytes=x.stat().st_size,sha256=hashlib.sha256(x.read_bytes()).hexdigest()) for x in paths])
    if not rehearse:
        (SOURCE/'scene.json').write_text(json.dumps(info,indent=2),encoding='utf8')
    else:
        montage=np.zeros((6*230,1230,3),np.uint8)
        for k,p in enumerate(sorted((target/'button').glob('*.png'))):
            montage[:210,k*205:k*205+204]=cv2.resize(cv2.imread(str(p)),(204,210))
        for k,p in enumerate(sorted((target/'launch').glob('*.png'))):
            x=k%3*410;y=230+k//3*230
            montage[y:y+229,x:x+409]=cv2.resize(cv2.imread(str(p)),(409,229))
        cv2.imwrite(str(target/'preview.jpg'),montage)
if __name__=='__main__':run()
