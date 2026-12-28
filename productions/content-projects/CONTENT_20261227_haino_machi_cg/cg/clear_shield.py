"""Part silver locks around the eye shield in its local tangent frame."""
from cotton_light import *
from neckline import readco,writeco

def comb(s,n,phase):
    lens=s.objects['Wraparound lens']
    goggles=s.objects['Goggles']
    skull=goggles.parent
    assert lens.parent==goggles
    if n==30:
        goggles.delta_location.z+=.0087
        goggles.delta_location.y+=.0019
        for o in goggles.children:
            if o.name.startswith('Shield rim'):o.data.bevel_depth*=.844
            if o.name.startswith('Rear seal'):o.data.bevel_depth*=.618
        bpy.context.view_layer.update()
    for o in skull.children_recursive:
        if o.type!='MESH' or not o.parent.name.startswith('Salt & silver') or o.hide_render:continue
        M=np.asarray(lens.matrix_world.inverted()@o.matrix_world)
        T=np.linalg.inv(M)
        for block in [o.data.vertices]+([k.data for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else []):
            v=readco(block)
            p=v@M[:3,:3].T+M[:3,3]
            x,y,z=p.T
            # The band bears gently on the hair above the lens. Let the
            # swept ends escape either side instead of obscuring the brow.
            r=cyc(-y,-.061,.011)*cyc(abs(x),.083,.032)
            # Curve the hairline around a high central forehead.
            crest=.0293-.0057*np.sin(x*79.)-.0085*np.sin(x*31.)-.012*cyc(abs(x),.041,.072)
            keep=cyc(z,-.097,-.032)
            z+=r*keep*np.maximum(crest-z,0.)*.839
            accent=cyc(z,.015,.081)*cyc(y,.149,.013)
            x+=accent*(.0139 if n!=30 else .0217)*np.sign(x)*cyc(abs(x),.014,.063)
            x-=accent*(.0126 if n==30 else .0093)
            # Inner lens surface is no closer than y=-.007 m. Rather than
            # clipping the mesh, ease both animated and neutral roots back.
            mask=cyc(np.abs(x),.084,.069)*cyc(np.abs(z),.052,.028)
            back=.00314-.0084*cyc(z,.023,.044)
            y+=mask*np.maximum(.0,back-y)
            z-=cyc(z,.043,.099)*(.0092 if n==30 else .00246)
            writeco(block,p@T[:3,:3].T+T[:3,3])
        o.data.update()
    b=channel('Goggle shield')
    tree=b.id_data
    if n==30:
        alpha=b.inputs['Alpha']
        if alpha.is_linked:
            tree.links.new(mathop(tree,'MULTIPLY',alpha.links[0].from_socket,.656,(-49,900)),alpha)
        else:socket(b,'Alpha',.139)
        socket(b,'Roughness',.184)
        socket(b,'Metallic',.086)
        socket(b,'Specular IOR Level',.218)
    else:
        power=b.inputs['Emission Strength']
        tree.links.new(mathop(tree,'MULTIPLY',power.links[0].from_socket,.743,(-29,1072)),power)
    # The base of the ear and the neck are in the amber spill off the shirt.
    doc=s.objects['Motion • doctor']
    cover=[o for o in doc.children_recursive if o.type in ('MESH','CURVE') and not o.hide_render and section(o) in (1,2)]
    if n!=30:
        bounce(s,'Warm lower lid',(-1.769,-.714,.944),(-2.144,-.01,.791),
               'f6b882',1.464,.561,cover,.367,.218)
    else:
        bounce(s,'Low fill below the visor',(-.127,-3.435,1.524),(-.566,-2.773,1.163),
            'ffdfce',2.137,.637,cover,.826,.248)
