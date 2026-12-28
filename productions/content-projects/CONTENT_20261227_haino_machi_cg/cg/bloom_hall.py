"""Backlight and cloth detail in the two opposing views of the control room."""
from cvplayer import *
from effects import plume,vapor_material

def dress(a,body):
    if a.n==30:
        wisp=vapor_material('Haze over the dial','a1cdc9',1.135,1.172,4.111,.427,(-.049,.083,.334))
        steam=vapor_material('From the tanks','b4c777',2.337,.696,3.476,.395,(-.129,-.111,.181))
        plume('Condensation',(-.325,-1.761,1.134),(1.702,1.069,.963),wisp)
        plume('Cloud in the recess',(-.224,-1.578,.688),(1.77,1.184,.881),steam)
        plume('Cloud by the base',(-1.163,-1.928,.53),(1.041,.913,1.002),steam)
        a.s.objects['Catch'].data.energy*=.909
        a.s.objects['Back light'].data.energy*=1.374
        metal=mat('Upholstery bars','546268',.277,.733)
        chair=a.s.objects['Operator chair']
        line('Return of the arm rest',[(-.257,-.18,.606),(-.261,-.199,.591),
              (-.261,-.204,.544),(-.253,-.174,.516),(-.223,-.113,.506),
              (-.192,-.076,.398)],.01063,metal,chair,roundness=2)
    if a.n==28:
        # Fog behind the coat catches the oblique fluorescent lighting.
        mist=vapor_material('Blue steam above the channel','9cc4bb',1.271,.721,3.949,.389,(.143,-.137,.217))
        plume('Along the desk',(-1.356,-3.111,1.292),(2.742,1.031,1.377),mist)
    mat0=bpy.data.materials['Stained lab coat']
    t=mat0.node_tree
    bs=next(v for v in t.nodes if v.type=='BSDF_PRINCIPLED')
    socket(bs,'Sheen Weight',.142)
    source=bs.inputs['Base Color'].links[0].from_socket
    # Watermarks and patches of oxide on the pockets and front panels.
    # Use a per-vertex distance field, bound in pattern space, so marks
    # don't swim as the body follows his hands.
    for o in body.children:
        if o.type!='MESH' or not o.name.startswith(('Coat • forepart','Patch pocket','Notched cotton lapel')):continue
        points=np.asarray([o.matrix_basis@v.co for v in o.data.vertices])
        x,y,z=points.T
        q=np.zeros(len(z))
        for u,h,w,d,g in [(-.102,.171,.036,.061,1.389),(-.11,.124,.029,.04,.631),(.085,.401,.024,.066,.769),
                          (.128,.348,.031,.048,1.377),(.124,.239,.025,.028,.754),(-.154,.468,.029,.037,.813),
                          (-.107,.413,.012,.022,.747),(.081,.131,.027,.043,.891),(.141,.146,.039,.035,.723)]:
            q+=g*np.exp(-((x-u)/w)**2-((z-h)/d)**2)
        attr=o.data.attributes.new(name='Oxide on the hem',type='FLOAT',domain='POINT')
        attr.data.foreach_set('value',np.float32(np.clip(q,0.,1.)))
    marks=newnode(t,'ShaderNodeAttribute',(-1231,-973));marks.attribute_name='Oxide on the hem'
    tex=newnode(t,'ShaderNodeTexCoord',(-1664,-1394))
    grime=newnode(t,'ShaderNodeTexNoise',(-1339,-1251))
    socket(grime,'Scale',88.7);socket(grime,'Roughness',.622);socket(grime,'Detail',5.77)
    t.links.new(tex.outputs['Object'],grime.inputs['Vector'])
    q=newnode(t,'ShaderNodeValToRGB',(-1013,-1232));e=q.color_ramp.elements
    e[0].position=.337;e[0].color=color('180e05')
    e[1].position=.679;e[1].color=color('ffffff')
    for value,c in [(.463,'482a19'),(.582,'c5af89')]:e.new(value).color=color(c)
    t.links.new(grime.outputs[0],q.inputs[0])
    paint=newnode(t,'ShaderNodeMixRGB',(-405,-626));paint.blend_type='MULTIPLY'
    t.links.new(marks.outputs['Fac'],paint.inputs[0])
    t.links.new(source,paint.inputs[1]);t.links.new(q.outputs[0],paint.inputs[2])
    t.links.new(paint.outputs[0],bs.inputs['Base Color'])
