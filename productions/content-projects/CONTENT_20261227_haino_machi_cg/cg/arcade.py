"""Three states of the arcade, clothes, handles and food stalls. No backdrop plates."""
from crowd import *
from roof import *
from effects import *
import os

@lru_cache(None)
def sign_font():
    return bpy.data.fonts.load(str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/NotoSansJP-VF.ttf'))
def sign(txt,p,size,m,rot=(90,0,0),parent=None,extr=.001):
    d=bpy.data.curves.new('Type',type='FONT')
    d.font=sign_font();d.body=txt;d.align_x='CENTER';d.align_y='CENTER';d.size=size
    d.space_character=1.08;d.extrude=extr;d.offset=size*.012
    o=skin(obj('Sign | '+txt.replace('\n',''),d,p,parent),m)
    o.rotation_euler=deg(rot)
    return o
def outline_type():
    # Keep the lettering as outlines in the edit file.
    obs=[o for o in Set.scene.objects if o.type=='FONT']
    if obs:
        dg=bpy.context.evaluated_depsgraph_get()
        store=[(o,bpy.data.meshes.new_from_object(o.evaluated_get(dg))) for o in obs]
        for o,d in store:
            b=obj(o.name+' • mesh',d,o.location,o.parent);b.rotation_euler=o.rotation_euler
            c=o.data;bpy.data.objects.remove(o,do_unlink=True)
            if not c.users:bpy.data.curves.remove(c)
        if not sign_font().users:bpy.data.fonts.remove(sign_font())
def tilefloor(label,y0,y1,w=3.8,pitch=.433,wet=False,gray=False):
    r=random.Random(18)
    box(label+' • grout',(0,(y0+y1)*.5,-.076),(2*w+1,y1-y0+.6,.128),'383838')
    b=Batch(label)
    pal=['615f5c','6f7070','636360','737374','6a6a6a','6b6c68'] if not gray else ['514f4c','595a57','54544e','60605a']
    if Set.shot==13:pal=['525354','525659','474d50','515456','4e5256','525457']
    tiles=[masonry('Pavers '+c,c,.69 if Set.shot==15 else .435 if Set.shot==13 else .215 if wet else .49,.06 if wet else 0,.894 if Set.shot==15 else .91 if Set.shot==13 else .64,79 if Set.shot==13 else 54,.0036 if Set.shot==13 else .0021) for c in pal]
    dark=masonry('Border','4d4e4c',.27 if wet else .57,.022,.64,54,.0022)
    for i in range(floor(y0/pitch),ceil(y1/pitch)+1):
        for j in range(-ceil(w/pitch),ceil(w/pitch)):
            x,y=(j+.5)*pitch,i*pitch
            ma=dark if ((abs(x)>1.39 or i%14==6) if Set.shot==13 else (abs(x)>1.92 or i%12==6)) else r.choice(tiles)
            b.b((x,y,-.017+r.uniform(-.0007,.0007)),(pitch-.0045,pitch-.0045,.034),ma)
    b.done(.0014 if wet or Set.shot==13 else 0)
def lantern(b,x,y,z,c,light=True):
    p=(x,y,z)
    o=empty('紙提灯',p)
    wire=mat('Blackened steel','211e1b',.38,.45)
    m=mat('Lamp shade '+c,c,.77,glow=(3.84 if Set.shot==13 else 4.26) if light else .35,grain=.15,scale=80)
    lathe('Paper shade',[(-.25,.080),(-.235,.121),(-.161,.149),(0,.16),(.161,.149),(.235,.121),(.25,.08)],m,o,n=18,soft=1)
    for k in (-1,1):
        b.pipe((x,y,z+k*.238),(x,y,z+k*.27),.083,wire,12)
    for k in range(-5,6):
        hoop('Bamboo ribs',(0,0,k*.041),.157-.025*(k/5)**4,.0021,'8b562a',o,n=18)
    b.pipe((x,y,z+.268),(x,y,z+.407),.006,wire)
def market(b,side,y,i,r,depth=3.5):
    s=side; x=s*depth
    wood=masonry('Oiled cherry','66452c',rough=.51,grain=.55,scale=22)
    dark='352922'
    blue='414952'
    bulb=mat('Warm counter lights','ffd68a',.32,glow=6.57)
    lamp=mat('Fluorescent box','fff5dd',.39,glow=2.81)
    g=r.choice(glass());curtain=r.choice(['74353b','714445','212639','29313f','70412b'])
    b.b((x+.49*s,y,1.48),(1,4.12,2.96),wood)
    for h in range(-2,3):
        b.b((x-s*.185,y+h*.83,1.625),(.38,.056,3.21),dark)
        if h==2:break
        b.b((x-s*.061,y+(h+.5)*.83,1.56),(.14,.77,1.91),g)
        for z in [1.04,1.54,2.16]:
            b.b((x-.154*s,y+(h+.5)*.83,z),(.386,.79,.06),wood)
            for j in range(5):
                p=(x-s*.291,y+(h+.136+j*.17)*.83,z)
                b.b((p[0],p[1],z+.106),(.074,.098,.152),r.choice(['b79660','693426','dbcd9f','4c512e','997056']))
    b.b((x-.69*s,y,2.916),(1.49,4.12,.144),wood)
    b.b((x-1.31*s,y,2.773),(.123,4.1,.174),dark)
    for h in [-1,0,1]:
        yy=y+h*1.12
        b.pipe((x-.842*s,yy,2.34),(x-.842*s,yy,2.87),.012,blue)
        b.pipe((x-.842*s,yy,2.31),(x-.842*s,yy,2.431),.117,wood,12)
        ball('Edison light',(x-.842*s,yy,2.296),.073,bulb,n=16,k=10)
    if i%3:
        for k in range(4):
            yy=y+(k-1.5)*.503
            b.b((x-1.359*s,yy,2.426),(.021,.485,.595),curtain,(r.uniform(-2.4,2.4),0,0))
            b.b((x-1.373*s,yy,2.167),(.021,.476,.011),'d2c895')
        if y<15:sign('お そ う ざ い' if i%2 else '御　菓　子', (x-1.377*s,y,2.415),.362,'fbe2ae',(90,0,-90*s))
    b.b((x-1.04*s,y,.409),(.78,3.3,.782),dark)
    b.b((x-1.04*s,y,.811),(.92,3.42,.12),wood)
    for k in range(17):
        b.b((x-1.438*s,y+(k-8)*.188,.398),(.026,.174,.687),r.choice([wood,'5c3b25','624430']))
    for k in [-1,0,1]:
        yy=y+k*.959
        b.b((x-1.063*s,yy,.916),(.677,.883,.096),'e4d9b6',(0,s*10,0))
        if y<19:
            for j in range(3):
                for w in range(5):
                    p=(x-(.816+j*.191)*s,yy+(w-2)*.159,.985-.028*j)
                    b.pipe(p,(p[0],p[1],p[2]+r.uniform(.059,.102)),.071,r.choice(['efae41','c5e888','e8d4a5','8b3122','a7935a','ce8641']),9)
    if i%2:
        b.b((x-1.472*s,y,.786),(.052,2.91,.417),'c0bfb7')
        if y<15:sign('い ら っ し ゃ い ま せ',(x-1.507*s,y,.80),.241,'322b24',(90,0,-90*s))
    if y<23:
        area('Stall',(x-.7*s,y,2.608),(x-2.53*s,y,1.1),'ffb562',63,2)
    b.b((x-1.402*s,y,3.230),(.149,2.92,.563),r.choice([lamp,'cab599','b9a577']))
    if y<15:sign(r.choice(['あ か ね 堂','玉 川 商 店','竹 の 家','田 中 青 果','た こ や き']), (x-1.494*s,y,3.224),.389,dark,(90,0,-90*s))
def arcade(state=0):
    # 0 busy, 1 drain, 2 shuttered aisle.
    r=random.Random(46)
    b=Batch('Arcade • architecture')
    cold=state==2;closed=state!=0;day=state==0
    d=3.047 if day else 3.02
    beam=aged('Arcade beam','a59e94' if day else '757167','4c342a',(1,1,.29),.63,3)
    wall=aged('Arcade panels','aca9a1' if day else '908979','625748')
    steel=masonry('Girders','4b5353',.42,.47,.38,23)
    flame=mat('Shop sign','ebfbff',.4,glow=2.52)
    lamp=mat('Mercury','ecffff',.4,glow=9.84 if day else 5.3)
    border=mat('Enamel','633937',.35,.23)
    shutter=aged('Roll-up shutter','868581','67645a',(.6,1,.11),.53,5)
    roof=mat('Vault','657382' if day else '5f6c76',.75,glow=.173 if day else .208)
    g=glass()
    h=6.152 if day else 5.78
    # Long curved roof and its cross members
    span=d-(.26 if day else .819)
    for i in range(26):
        def rib(j,y):
            phi=(j/26-.5)*2.12
            return (span*sin(phi)/sin(1.06),y,h+(1.733 if day else .98)*(cos(phi)-cos(1.06)))
        p0=V(rib(i,-12));p1=V(rib(i+1,-12));p2=V(rib(i+1,58));p3=V(rib(i,58))
        b.geo([p0,p1,p2,p3],[(3,2,1,0)],roof)
        if i%5==0:b.pipe(p0,p3,.025,steel)
        for j in range(-12,57) if day else range(-5,29):
            z=j*(1.025 if day else 2.125)
            b.pipe(rib(i,z),rib(i+1,z),.059 if day and j%3 else .108 if day else .042,steel)
    for s in (-1,1):
        x=d*s
        b.b(((d-.367)*s,21,h-.022),(1,67,.277),beam)
        b.b(((d-.947)*s,21,h-.246),(.3,67,.219),steel)
        if day:
            for delta in (1.37,1.526):
                b.b(((d-delta)*s,21,h-.397),(.139,67,.136),lamp)
        b.b((x+s*.57,21,h*.5),(1,67,h),wall)
        for j in range(-3,13):
            y=j*4.25
            for z in (3.186,3.572,h-.802):
                b.b((x-s*.104,y,z),(.282,4.30,.10),beam)
            for z in [4.17,5.68]:
                if z>h-.7:continue
                for k in range(5):
                    b.b((x-.086*s,y+(k-2)*.698,z),(.16,.649,1.032),r.choice(g))
                    b.b((x-.172*s,y+(k-2)*.698,z),(.024,.648,.057),steel)
            yy=y-2.125
            b.b((x-.242*s,yy,h*.5),(.454,.276,h),beam)
            if j%2==0:
                b.b((x-.563*s,yy,h*.5),(.182,.195,h),beam)
                b.b((x-.563*s,yy,.297),(.255,.343,.606),steel)
            for off,rad in [(.23,.064),(.39,.033)]:
                b.pipe((x-.217*s,yy+off,.04),(x-.217*s,yy+off,h),rad,steel)
                for h1 in (1,2.6,3.7,5.306):b.pipe((x-.217*s,yy+off,h1),(x-.217*s,yy+off,h1+.081),rad+.015,'7a766d')
            if not closed or (state==1 and (s<0 or j>=3)):
                if j%4!=2 and j>=-1:market(b,s,y,j+(1 if s==-1 else 0),r,d)
                u=x-(.882 if day else 1.552)*s
                b.pipe((u,yy,4.99),(u,yy,h),.015,'262529')
                b.b((u,yy,4.681),(.45,.181,.492) if day else (.718,.269,.763),border)
                b.b((u,yy-(.097 if day else .144),4.698),(.387,.022,.413) if day else (.658,.04,.573),flame)
                if day:
                    b.b((u+s*.253,yy,4.354),(.128,.541,.571),steel)
                    b.pipe((u+s*.411,yy,3.997),(x,yy,4.422),.039,steel)
                    b.b((u+s*.491,yy+1.164,3.67),(.171,.071,.461),'793e37')
                    b.b((u+s*.491,yy+1.12,3.67),(.151,.054,.37),flame)
                if -2<yy<38:sign(r.choice(['薬','本','靴','菓','茶','鮮']),(u,yy-.171,4.69),.312 if day else .397,'843a35')
            else:
                b.b((x-.014*s,y,1.55),(.254,3.82,3.096),shutter)
                for k in range(48):
                    b.b((x-.146*s,y,k*.062+.04),(.036,3.71,.016),'42403f')
                b.b((x-.155*s,y,3.1),(.266,3.882,.357),beam)
                b.b((x-.265*s,y-1.635,1.483),(.243,.324,.412),steel)
                b.b((x-.405*s,y-1.635,1.481),(.073,.176,.214),'21252a')
                if j%2:
                    b.b((x-.204*s,y,3.75),(.142,3.51,.876),r.choice(['776955','585957','53493c','2c3637']))
        if day:
            for j in range(1,12):
                y=4.25*j-1.855
                x=(d-1.581)*s
                b.pipe((x,y,.021),(x,y,4.112),.047,steel)
                b.b((x,y,.388),(.166,.172,.776),beam)
                for i in range(3):
                    b.b((x-.017*s,y,1.513+i*.626),(.087,.194,.426),r.choice(['6d342e',steel,'31312d','ad977e']))
                b.b((x-.106*s,y,2.293),(.059,.223,.431),r.choice([steel,'3e3026','79413d']))
                bulb=mat('Golden shade','ffb76e',.331,glow=5.4)
                b.b((x-.106*s,y-.111,2.324),(.046,.021,.214),bulb)
                if j%3==0 and y<26:
                    lantern(b,x-.117*s,y+.336,2.611,'ffbf79')
            b.b((1.284*s,20,.001),(.039,64,.003),'9b4739')
    if day or state==1:
        for j in ((14.4,32.78,46.6) if day else (8.72,20.29,35.21)):
            z=3.747 if day else 4.346
            if day and j>30:z=3.114
            b.pipe((-d,j,z+.397),(d,j,z+.397),.012,'3d3531')
            for k in range(6):
                x=(k-2.5)*(.519 if day else .557)-(.329 if day else 0)
                lantern(b,x,j,z+.063*(x*x),r.choice(['ffba57','ffd079','ff883b']))
                if j<(18 if day else 14) and k%2:sign(['市','場','祭'][k//2],(x,j-.165,z+.064*x*x),.182,'542c24')
    b.done()
    tilefloor('Street',-11,53,d,pitch=.314 if day else .433,wet=closed,gray=cold)
    if not cold and state==0:
        for y in [-6,1,7,13,19,28,39]:
            area('Skylights',(0,y,h-.56),(0,y+.581,0),'e0f0ff',648,5.6)
    else:
        for i in range(0,5):
            y=i*11.17-3
            area('Pool of cold light',(1.1,y,h-.571),(0,y+2,1),'b2cce5',156 if cold else 495,5)
    box('Daylight at end',(0,47,3),(10,.065,8),mat('Exit','c1d0d4',glow=.739 if day else 1.95))
    outline_type()


class Satchel:
    def __init__(self,a):
        self.body=a.body
        self.root=o=empty('Navy bag | swing',parent=a.body)
        m=texcloth('Heavy canvas','142439',.63,89);trim=texcloth('Binding','23354c',.44,123)
        web=texcloth('Shoulder webbing','18283c',.38,114)
        chrome=mat('Buckle','797f87',.39,.79)
        def crease(i,t,v):
            d=.005*sin(6*t+i*.723)+.011*cos(5*t-4*v.z)
            v.x+=cos(t)*d;v.y+=sin(t)*d;v.z+=.006*sin(6*t+i*.34)
            return v
        rings=[(-.149,.044,.134),(-.14,.105,.202),(-.089,.111,.222),(-.014,.109,.213),
               (.012,.122,.224),(.037,.107,.216),(.088,.092,.193),(.105,.083,.189),(.126,.059,.175),
               (.148,.031,.13),(.148,.017,.091)]
        lathe('Duffle',rings,m,o,n=32,soft=2,fn=crease)
        line('Zip binding',[(0,-.213,.061),(.014,-.135,.145),(.011,.11,.151),(-.007,.201,.073)],.009,trim,o)
        for s in [-1,1]:
            box('Canvas pocket',(s*.096,0,-.021),(.087,.26,.165),m,o,.04)
            box('ID patch',(s*.14,.021,.021),(.006,.063,.033),trim,o,.003)
            for v in (-1,1):
                line('Se or strap',[(s*.087,v*.143,-.11),(s*.108,v*.136,-.014),(s*.087,v*.123,.076),
                                    (s*.034,v*.158,.129)],.012,trim,o)
            hoop('Steel loop',(0,s*.171,.151),.024,.004,chrome,o,(0,90,0),n=16)
        self.straps=[]
        for s in (-1,1):
            d=bpy.data.curves.new('Webbing','CURVE');d.dimensions='3D';d.resolution_u=10
            d.bevel_depth=.015;d.bevel_resolution=2;d.use_fill_caps=True
            sp=d.splines.new('BEZIER');ps=sp.bezier_points;ps.add(5)
            for p in ps:p.handle_left_type=p.handle_right_type='AUTO'
            self.straps.append((s,ps))
            skin(obj('Long handles',d,parent=a.body),web)
        line('Shoulder pad',[(-.148,-.112,.461),(-.139,-.06,.513),(-.136,.011,.523),(-.151,.091,.485)],.022,web,a.body)
        for s in [-1,1]:
            line('Drawstring',[(.024*s,-.128,.482),(.035*s,-.157,.381),(.027*s,-.159,.286)],
                .0023,'191b22',a.body)
            cyl('Aglet',(.027*s,-.159,.281),.003,.023,'666866',a.body,n=9)
    def swing(self,f,a,ph,lift=0,run=False):
        q=sin(ph*pi2);v=cos(ph*pi2)
        p=V((-.274-.012*v-.017*lift,.182+.026*q if run else -.03+.032*q,.071+.031*lift+.022*cos(ph*2*pi2) if run else .095+.031*lift+.013*cos(ph*2*pi2)))
        rot=Q(((-28 if run else 5)+q*(17 if run else 6),-5+5*v,-6+v*6))
        put(self.root,f,p,rot)
        hand=V((-.121-.033*lift,-.180+.022*lift,.368+.069*lift))
        for s,ps in self.straps:
            grip=hand if s==-1 and not run else V((-.179,.143*s,.362))
            c=p+rot@V((0,s*.171,.16))
            for point,co in zip(ps,[(-.134,.003,.522),(-.146,.094*s,.486),grip,
                       mix(grip,c,.51),c,c+rot@V((0,.012*s,-.034))]):
                point.co=co;key(point,f,'co')
        return hand
