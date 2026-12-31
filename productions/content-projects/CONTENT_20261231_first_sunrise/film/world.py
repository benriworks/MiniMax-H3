"""Schematic land mask and fixed-site atmosphere. No downloaded map texture."""
from pathlib import Path
import sys,cv2,numpy as np
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'outputs/content-projects/CONTENT_20261224_codex_sound/_private/stage/deps'))
import moderngl as gl
HERE=Path(__file__).resolve().parent
# Broad shapes are intentionally simplified for an optical cross section.
POLYGONS=[
 [(2,72),(43,79),(80,73),(99,78),(139,72),(151,70),(175,69),(179,65),(170,61),(165,63),(163,56),(158,50),(155,53),(159,62),(149,59),(139,55),(143,49),(141,46),(134,42),(130,42),(129,35),(126,34),(125,39),(122,38),(118,39),(122,36),(120,35),(123,30),(119,25),(113,22),(107,21),(110,13),(109,9),(105,10),(102,13),(101,6),(104,1),(102,1),(98,7),(96,15),(91,22),(87,21),(80,15),(78,7),(74,11),(72,20),(62,24),(58,26),(56,19),(50,14),(43,12),(39,24),(34,31),(31,39),(1,39)],
 [(113,-22),(115,-35),(123,-34),(132,-32),(137,-35),(139,-36),(147,-39),(153,-33),(154,-27),(152,-23),(148,-19),(144,-15),(143,-10),(141,-17),(136,-14),(135,-12),(131,-11),(129,-15),(124,-14),(121,-18)],
 [(129,-1),(136,-1),(138,-2),(144,-4),(147,-5),(151,-10),(145,-8),(141,-9),(138,-6),(132,-4)],
 [(129,31),(131,34),(134,35),(137,37),(140,41),(142,41),(141,36),(139,34),(135,34),(134,33),(132,33),(131,31)],
 [(140,42),(141,45.5),(144,44),(146,43.5),(144,43),(143,41.5)],
 [(143,53),(145,54),(143,46),(142,48)],[(121,25),(122,25),(121,22),(120,22)],
 [(119,19),(122,18),(123,14),(121,13)],[(123,12),(126,10),(126,6),(123,7),(124,9)],[(126,14),(125,11),(124,12)],
 [(108,1),(113,3),(117,7),(119,4),(117,-4),(114,-4),(110,-3)],
 [(95,6),(104,1),(106,-5),(103,-5),(98,1)],[(105,-6),(112,-6),(115,-8),(110,-8)],
 [(119,-5),(120,1),(124,2),(122,0),(122,-5)],[(130,-4),(133,-3),(132,-6)],
 [(145,-41),(149,-41),(147,-44),(145,-43)],[(173,-34),(178,-37),(174,-41),(170,-45),(167,-46),(173,-40)],
 [(81,9),(80,6),(82,6)],[(8,36),(31,32),(39,15),(51,11),(40,-10),(31,-33),(18,-35),(10,-18),(0,6)],
 [(-180,67),(-151,71),(-130,68),(-120,37),(-131,52),(-141,58),(-151,60),(-164,55),(-156,59),(-168,62)],
 [(-180,-71),(-90,-70),(23,-74),(55,-67),(94,-67),(133,-68),(180,-73),(180,-90),(-180,-90)]]

def make_geo():
    a=np.zeros((1024,2048),np.uint8)
    for shape in POLYGONS:
        path=(np.array(shape,dtype=np.float64)*[1,-1]+[180,90])*2048/360
        cv2.fillPoly(a,[np.rint(path).astype('int32')],255,lineType=cv2.LINE_AA)
    return a

VS="""#version 430
out vec2 uv;
void main(){
vec2 p=vec2(gl_VertexID==1?2:0,gl_VertexID==2?2:0);
uv=p;gl_Position=vec4(p*2.-1.,0.,1.);}
"""
class World:
    def __init__(self):
        self.ctx=c=gl.create_standalone_context(require=430)
        self.fb=c.simple_framebuffer((1080,1920),components=3)
        self.fb.use()
        self.p=c.program(vertex_shader=VS,fragment_shader=(HERE/'planet.glsl').read_text('utf8'))
        self.tri=c.vertex_array(self.p,[])
        self.tex=[]
        for i,(name,ary) in enumerate([('terrain',make_geo()),('noiseTex',np.random.default_rng(27).integers(0,256,(512,512),np.uint8))]):
            tex=c.texture(ary.shape[::-1],1,ary.tobytes())
            tex.build_mipmaps()
            tex.filter=gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR
            tex.use(i)
            self.tex.append(tex)
            self.p[name].value=i
    def render(self,frame):
        self.p['t'].value=frame/30
        self.tri.render(vertices=3)
        return np.frombuffer(self.fb.read(components=3,alignment=1),np.uint8).reshape(1920,1080,3).copy()
