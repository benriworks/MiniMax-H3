"""Pick up the overhead lamps in the puddle and bring out a grazing edge on the pants."""
from hall_wash import bounce,adjust,channel,set_value,regrade
from cvplayer import *

def reflected(s,n,pool,bs,wet):
    if n==31:
        regrade(bs.id_data,bs.inputs['Coat Weight'],(1.362,)*3,(-137,6814))
        if wet>=2:
            regrade(bs.id_data,bs.inputs['Coat Weight'],(.376,)*3,(56,6897))
        socket(bs,'Coat Roughness',.09 if wet>=2 else .086)
        socket(bs,'Specular IOR Level',.123)
        sources=[
           ('Overhead strip in the water',(.379,.806,.845),(.473,-.728,.0),.126,.977,19.638,'d4edff'),
           ('Broken light in front of the pipes',(-1.286,.971,.741),(-.233,-.43,.0),.086,1.35,4.1,'a3d0db'),
           ('Colour spill on wet concrete',(.141,1.314,.586),(.479,-.146,.0),.731,1.246,10.931,'ecf3ae')]
    else:
        regrade(bs.id_data,bs.inputs['Coat Weight'],(1.23,)*3,(-137,6814))
        socket(bs,'Coat Roughness',.113)
        socket(bs,'Specular IOR Level',.079)
        sources=[('Vent reflection',(-1.613,.981,.714),(-.583,-.088,.0),.937,.64,8.91,'b0e2de')]
    for name,where,at,width,height,energy,tint in sources:
        ob=bounce(s,name,where,at,tint,energy,width,[pool],height,1.)
        ob.data.diffuse_factor=.024
        if wet>=2 and n==31:
            if name.startswith('Colour'):ob.data.energy*=.118
            if name.startswith('Overhead'):ob.data.energy*=.565
            if name.startswith('Broken'):ob.data.energy*=.463
    if wet>=2 and n==31:
        socket(bs,'Specular IOR Level',.053)
        for x in bs.id_data.nodes:
            if x.type=='BUMP' and x.location.y>5400:
                x.inputs['Strength'].default_value*=1.272
        for o in s.objects:
            if o.type=='LIGHT' and o.name.startswith('Tube in the water'):
                o.data.energy*=.272

def lift(s,n,wet):
    pool=s.objects['Ripples in the shallow pool']
    assert pool.visible_camera and not pool.hide_render
    adjust('Charcoal • brushed cotton',(.813,.896,.921) if n==31 else (1.231,1.36,1.461),.703,.19,.005,.014,.005)
    adjust('Black cotton',(.786,.769,.751),.9,.108,.001,.011,.0)
    adjust('Moulded silicone',(.792,.826,.83),.718,.118)
    for name in ('Quarter • stitched','Nubuck • charcoal','Toe • woven panel','Laces • woven'):
        if name in bpy.data.materials:adjust(name,(.583,.574,.63),.445,.196,coat=.081)
    adjust('Indigo • woven jersey',(.829,.81,.794) if n==31 else (.801,.792,.815),.719,.18,coat=.003)
    if n==31:
        for name,factor in [('Reflection along the shoe',.464),('Splash glint • trailing knee',.682),
                            ('Lift • moving hand',.572),('Pipe glint • left knee',.751)]:
            s.objects[name].data.energy*=factor
        bounce(s,'The edge • cut of the kneeling leg',(-.888,.027,.517),(-.03,-.27,.25),'97cdda',11.214,.081,(7,),.788,.674)
        bounce(s,'Shoulder in the dim hall',(.495,.087,1.699),(.046,-.226,.831),'9ac7d9',17.39,.173,(3,4,10),1.632,.834)
        bounce(s,'Blue shadow on the sock',(-.085,-1.177,.386),(.157,-.219,.179),'9ac7dc',2.536,.48,(6,7),.248,.677)
    if n==32:
        s.objects['Cotton • shadowed knee'].data.energy*=2.742
        s.objects['Thumb and binding'].data.energy*=.613
        s.objects['Vent spill • back of hall'].data.energy*=1.638
        bounce(s,'Lateral light along the hem',(-.838,.038,.611),(-.031,-.28,.296),'88b5d4',17.631,.168,(7,),.799,.712)
        bounce(s,'Indigo cuffs',(.477,-.432,.669),(.053,-.08,.256),'7398b6',3.454,.178,(7,),.442,.721)
        bounce(s,'Diffuse under the vent',(-.39,-.801,1.363),(-.021,-.121,.926),'dabfb7',3.16,.389,(1,2),.768,.716)
        s.camera.data.dof.aperture_fstop=8.212
    if wet>=2:
        if n==31:
            for v in ['Reflection along the shoe','Splash glint • trailing knee','A strip reflected in water','Blue shadow on the sock']:
                s.objects[v].data.energy*=.819
            # A few bright edges pick out the wet fabric under the practical light.
            adjust('Charcoal • brushed cotton',(.573,.61,.671),.777,.13,.002,.009,.003)
            adjust('Spray • pinpricks',(1.23,1.17,1.09),.09,.291,1.931)
            adjust('Drops • reflection',(1.26,1.21,1.118),.075,.42,1.491)
        else:
            adjust('Charcoal • brushed cotton',(.743,.764,.812),.753,.17,.001,.009,.001)
            adjust('Temperature • fingertips',(.694,.652,.634),.686,.173)
            adjust('Moulded silicone',(.932,.918,.921),.526,.183)
            s.objects['Thumb and binding'].data.energy*=.767
            s.objects['Cold slit across wet hair'].data.energy*=.478
            s.objects['Diffuse under the vent'].data.energy*=.743
            s.objects['Diffuse bounce under the brow'].data.energy*=.624
            bounce(s,'Sky over the room',(.781,-.222,1.341),(.113,-.177,.896),'cbe2ea',4.927,.336,(2,3,4,9),1.465,.969)
            bounce(s,'Hairline from the overhead strip',(-.187,-.369,1.823),(.024,-.22,.978),'c8ecf1',6.831,.241,(10,),.724,.633)
            # The hand-held camera moves in a little closer just before the cut.
            cam=s.camera.data
            old=[]
            for f in range(1,121):
                s.frame_set(f)
                old.append([cam.lens,cam.shift_x,cam.shift_y])
            for f,(lens,x,y) in enumerate(old,1):
                mult=1.046-.005*cyc(f,46.,95.)
                cam.lens=lens*mult
                cam.shift_y=y*mult+.0076*cyc(f,23.,83.)
                cam.shift_x=x*mult+.0008*cyc(f,1.,60.)
                for prop in ['lens','shift_x','shift_y']:key(cam,f,prop)
    if wet>=3:
        from service_light import underpass
        underpass(s,n,wet)
    s.frame_set(1)
