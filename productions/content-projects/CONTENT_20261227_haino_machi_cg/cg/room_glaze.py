"""The tank room in the wide shot. Age the floor and scatter the fluorescent reflection."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cvplayer import *
from atmos import variation,ramp,blend

def touch(s):
    s.objects['Cold light • falls on floor'].data.energy*=.642
    bar=s.objects['Pale reflection']
    bar.location.x-=.357
    bar.location.y-=.211
    bar.data.energy*=1.86
    bar.data.size=.274
    s.objects['Cold light • falls on floor'].data.shape='RECTANGLE'
    s.objects['Cold light • falls on floor'].data.size=.133
    s.objects['Cold light • falls on floor'].data.size_y=.858
    s.objects['Meter work light'].data.energy*=.807
    s.camera.data.dof.aperture_fstop=3.14
    m=bpy.data.materials['Oily floor'];t=m.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    p=newnode(t,'ShaderNodeNewGeometry',(-1832,4771)).outputs['Position']
    dust=variation(t,p,14.519,5.847,.648,(-1581,4656),.426)
    grit=variation(t,p,156.138,4.62,.785,(-1296,4212),.638)
    palette=ramp(t,dust,[(.236,'1f3337'),(.358,'47646b'),(.493,'c1d4d3'),(.54,'edeae7'),(.609,'557d82'),(.793,'14191b')],(-979,4732))
    mixed=blend(t,bs.inputs['Base Color'].links[0].from_socket,palette,.673,(-696,4826),'MULTIPLY')
    t.links.new(mixed,bs.inputs['Base Color'])
    high=newnode(t,'ShaderNodeBump',(-588,4151));socket(high,'Strength',.749);socket(high,'Distance',.0032)
    t.links.new(grit,high.inputs['Height'])
    t.links.new(bs.inputs['Normal'].links[0].from_socket,high.inputs['Normal'])
    t.links.new(high.outputs[0],bs.inputs['Normal'])
    ripple=newnode(t,'ShaderNodeBump',(-547,5416));socket(ripple,'Strength',.682);socket(ripple,'Distance',.00344)
    t.links.new(dust,ripple.inputs['Height'])
    t.links.new(ripple.outputs[0],bs.inputs['Coat Normal'])
    wet=ramp(t,dust,[(.388,(.482,)*3),(.459,(.178,)*3),(.487,(.034,)*3),(.51,(.156,)*3),(.592,(.371,)*3)],(-874,5322))
    t.links.new(wet,bs.inputs['Coat Weight'])
    socket(bs,'Coat Roughness',.183)
    dirt=mat('Water mark • residue','3a3b25',.554,.174,grain=.743,scale=88,bump=.00047)
    plastic=mat('Flexible tubing • pale','72814d',.371,.015,.225,grain=.469,scale=114,bump=.000281)
    oil=mat('Oil seal • muted olive','505933',.483,.671,grain=.368,scale=73,bump=.000173)
    necks=[]
    for o in list(s.objects):
        if o.name.startswith(('Lidded drum','Open container')) and o.type=='EMPTY':
            necks.append((o,o.matrix_world@V((.084,0,.453))))
            for side in [.052,.243,.363]:
                hoop('Grease line',(0.,0.,side),.147,.00112,dirt,o,n=48)
            for c in o.children:
                if c.name.startswith(('Inventory label','Label stripe')):hide(c)
    # A wide loop on the floor beside the canisters. The ends are seated
    # on the two rear valves, away from the silhouette of the seated actor.
    if len(necks)>4:
        necks.sort(key=lambda q:q[1].y)
        i,j=[next(k for k,row in enumerate(necks) if row[0].name==nm) for nm in ['Lidded drum','Lidded drum.001']]
        a=necks[i][1];b=necks[j][1]
        path=[a,a+V((-.027,0,.066)),a+V((-.193,-.041,.071)),a+V((-.242,-.187,-.023)),
              (-1.672,1.316,.108),(-1.677,1.084,.032),(-1.54,.716,.031),(-1.247,.68,.031),
              (-.914,.784,.03),(-.635,1.291,.061),b+V((.233,.114,.012)),b+V((.131,.072,.124)),
              b+V((.019,.012,.088)),b]
        pts=curve(np.asarray(path)[None],191)[0]
        pts[:,2]=np.maximum(pts[:,2],.0229)
        for k in range(6):
            for drum,h in necks:
                d=pts[:,:2]-np.array(drum.matrix_world.translation)[:2]
                mask=pts[:,2]<h.z-.019
                pts[mask,:2]+=unitv(d[mask])*np.maximum(0.,.197-norm(d[mask]))[:,None]
        line('Used return hose',pts,.0175,plastic,roundness=3,bz=False)
        for h in [a,b]:
            cyl('Cap seal',h,.025,.053,oil,n=32,bev=.0027)
    p=bpy.data.materials['Through plastic'];bs=next(n for n in p.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    socket(bs,'Emission Strength',.438)
    s.objects['Between canisters'].data.energy*=.887
    s.objects['Lid glint'].data.energy*=.786
    # Slightly broader reflection helps describe the curve of the tank.
    s.objects['From the port'].data.energy*=.561
    s.objects['From the port'].data.size=.882
def main(source,tag):
    f=BUILD/source/'33.blend'
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
    s=Set.scene=bpy.context.scene;Set.shot=33;Set.N=s.frame_end;Set.group=s.collection
    s.frame_set(1)
    with group('Return hose and antiskid surface'):touch(s)
    s['lighting_take']=source;s['lighting_sha']=sha(f);s['version']=tag
    configure(s,1080,54,'cpu')
    save(s,BUILD/tag/'33.blend')
if __name__=='__main__':main(*sys.argv[sys.argv.index('--')+1:])
