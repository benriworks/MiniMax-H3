"""Position overhead reflections in world space on the curved lens surface."""
from cvplayer import *

def reflect(s,shield):
    for ob in shield.children_recursive:
        if ob.name.startswith(('White strip','Lens glint')):hide(ob)
    o=s.objects['Wraparound lens']
    m=o.active_material
    tree=m.node_tree
    bs=next(x for x in tree.nodes if x.type=='BSDF_PRINCIPLED')
    for m0 in o.modifiers:
        if m0.type=='SUBSURF':break
    else:subdiv(o,2)
    def link(source,port):
        if hasattr(source,'is_output'):tree.links.new(source,port)
        else:port.default_value=source
    def scalar(op,a,b,x,y):
        q=newnode(tree,'ShaderNodeMath',(x,y))
        q.operation=op
        link(a,q.inputs[0]);link(b,q.inputs[1])
        return q.outputs[0]
    def vec(op,a,b,x,y):
        q=newnode(tree,'ShaderNodeVectorMath',(x,y))
        q.operation=op
        link(a,q.inputs[0]);link(b,q.inputs[1])
        return q.outputs['Value' if op in ('DOT_PRODUCT','DISTANCE','LENGTH') else 'Vector']
    geo=newnode(tree,'ShaderNodeNewGeometry',(-2624,-863))
    view=vec('MULTIPLY',geo.outputs['Incoming'],(-1.,-1.,-1.),-2432,-876)
    reflected=vec('REFLECT',view,geo.outputs['Normal'],-2230,-875)
    # Each ceiling source subtends an oriented ellipse. All glints are
    # evaluated on the lens itself and vanish when he lowers his face.
    def beam(axis,U,V,long,short,start):
        dot=vec('SUBTRACT',reflected,axis,-1976,start)
        x=vec('DOT_PRODUCT',dot,[a/long for a in U],-1766,start)
        y=vec('DOT_PRODUCT',dot,[a/short for a in V],-1766,start-225)
        a=scalar('MULTIPLY',x,x,-1551,start)
        b=scalar('MULTIPLY',y,y,-1551,start-225)
        slope=scalar('ADD',a,b,-1354,start)
        back=vec('DOT_PRODUCT',reflected,axis,-1565,start-401)
        front=scalar('GREATER_THAN',back,.754,-1354,start-401)
        core=newnode(tree,'ShaderNodeValToRGB',(-1142,start))
        rr=core.color_ramp
        multiply=scalar('MULTIPLY',slope,.111,-1331,start-219)
        tree.links.new(multiply,core.inputs[0])
        for i,(f,h) in enumerate(((0.,1.),(.044,.922),(.091,.582),(.149,.168),(.431,.059),(.823,.0))):
            p=rr.elements[i] if i<2 else rr.elements.new(f)
            p.position=f;p.color=(h,h,h,1.)
        return scalar('MULTIPLY',core.outputs[0],front,-834,start)
    a=beam((-.112,-.031,.993),(-.581,.811,-.036),(.807,.58,.108),.219,.056,-597)
    b=beam((-.021,.592,.805),(-.589,.638,-.491),(.804,.486,-.344),.186,.051,-1351)
    intensity=scalar('ADD',a,b,-634,-918)
    alpha=scalar('ADD',scalar('MULTIPLY',intensity,.637,-419,-913),.163,-225,-918)
    power=scalar('MULTIPLY',intensity,7.272*2.**-s.view_settings.exposure,-341,-1193)
    tree.links.new(alpha,bs.inputs['Alpha'])
    socket(bs,'Emission Color',color('e9fff9'))
    tree.links.new(power,bs.inputs['Emission Strength'])
    socket(bs,'Specular IOR Level',.193)
    # The transparent sides of the safety eyewear wrap towards the temples.
    wall=mat('Shield • thin acetate','a5b3ba',.181,.137,alpha=.286)
    brim=mat('Shield • bevel reflection','bcc8c9',.256,.361)
    for sign in [-1,1]:
        verts=[]
        for t in np.linspace(0,1,12):
            for u in np.linspace(0,1,41):
                a=-.478+1.411*u
                x=sign*(.0713-.0171*u*u+.00254*sin(pi*t))
                y=-.0056-.00928*u+(.0382-.022*u)*t
                z=-.0113+.0359*sin(a+.362)+t*(.011-.0032*u)
                verts.append((x,y,z))
        side=mesh('Celluloid temple',verts,grid(41,12),wall,shield,smooth=True)
        thick(side,.00083);subdiv(side,1)
        line('Side reflection',verts[-41:],.000872,brim,shield,bz=False)
