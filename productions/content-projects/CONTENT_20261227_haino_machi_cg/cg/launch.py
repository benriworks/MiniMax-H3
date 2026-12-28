"""Time-stretched launch across the yellow stripe. Positions in roof coordinates.
The road and the departing shoe are fixed in world space; the hip travels over them.
"""
from movement import *

def spline(f,points):
    """Shape preserving cubic between observations. Shared tangents across both sides."""
    if f<=points[0][0]:return np.array(points[0][1:],dtype=float)
    if f>=points[-1][0]:return np.array(points[-1][1:],dtype=float)
    data=np.array(points,dtype=float)
    t=data[:,0];v=data[:,1:]
    i=int(np.searchsorted(t,f)-1)
    h=np.diff(t);d=np.diff(v,axis=0)/h[:,None]
    def slope(k):
        if k<=0:return d[0]
        if k>=len(d):return d[-1]
        u=d[k-1];w=d[k]
        a=2*h[k]+h[k-1];b=h[k]+2*h[k-1]
        den=a*w+b*u
        return np.where(u*w>0,(a+b)*u*w/np.where(abs(den)<1e-9,1.,den),0.)
    s=(f-t[i])/h[i]
    return (1-s*s*(3-2*s))*v[i]+s*s*(3-2*s)*v[i+1]+h[i]*s*(1-s)*((1-s)*slope(i)-s*slope(i+1))

def launch(a,c,start):
    mark('Weight forward',2.064);mark('Drive right',3.047);mark('Left lands',3.795);mark('Release toe',4.4167)
    # Evaluate the actual shoe vertices, including the soles and treads.
    dg=bpy.context.evaluated_depsgraph_get();dg.update()
    soles={}
    for s in (-1,1):
        vs=[]
        for ob in a.shoes[s].root.children:
            if ob.type!='MESH':continue
            o=ob.evaluated_get(dg)
            vs.extend([o.matrix_world@v.co for v in o.data.vertices])
        soles[s]=np.asarray(vs)
    # Horizontal travel of the ankle is integrated from the real rolling radius.
    scale=1.183
    a.scale=scale
    a.root.scale=(scale,)*3
    wheel={}
    for s in (-1,1):
        angles1=np.linspace(-10.,72.,165)
        radius=np.array([-min(soles[s]@np.asarray(Q((deg,0,0)).to_matrix())[2]) for deg in angles1])
        travel=np.cumsum(.5*(radius[1:]+radius[:-1])*np.diff(np.deg2rad(angles1)))
        travel=np.r_[0.,travel]
        wheel[s]=travel-travel[20]
    # x across screen, y down the street, height of hip, pitch and counterrotation.
    centre=[
       (1,8.562,-1.702,.827,24, 9),(28,8.55,-1.708,.792,25.3,11),
       (45,8.522,-1.711,.748,31.8,16.6),(56,8.428,-1.728,.728,36.1,20),
       (65,8.313,-1.745,.691,37.4,14.4),(73,8.133,-1.774,.694,33.8,-7.3),
       (78,7.959,-1.814,.723,31.3,-16),(84,7.733,-1.842,.745,30.1,-17.8),
       (88,7.548,-1.864,.758,29.6,-11.1),(93,7.298,-1.879,.742,31.,-6.2),
       (97,7.137,-1.895,.676,32.9,6.4),(101,6.984,-1.89,.707,28.2,14),
       (105,6.84,-1.866,.842,28.9,15.5),(108,6.729,-1.842,.965,30.1,14.5),
       (113,6.529,-1.829,1.159,27.8,11.6),(120,6.201,-1.798,1.302,27.7,9.3)]
    # World space for the supporting soles. A single unbroken stance through each contact.
    rear=[
       (1,9.156,-1.843,.089,59),(26,9.184,-1.86,.048,48),
       (45,9.115,-1.879,.016,51),(55,9.025,-1.885,.027,57),
       (63,8.922,-1.889,.113,66),(69,8.669,-1.884,.134,71),
       (74,8.171,-1.906,.102,61),(78,7.939,-1.961,.069,28.3),
       (84,7.31,-1.972,.083,6),(89,7.088,-1.996,.065,-7),
       (92,7.025,-1.997,0,-4.2),(95,7.018,-1.997,0,.2),
       (99,7.018,-1.997,0,.2),(103,6.959,-1.997,0,21.9),
       (107,6.895,-1.997,0,49.57),(110,6.831,-1.991,.085,56.8),
       (115,6.727,-1.977,.268,63),(120,6.534,-1.948,.528,68)]
    front=[
       (1,8.393,-1.657,0,-6.21),(37,8.393,-1.657,0,-6.01),
       (54,8.391,-1.657,0,0),(76,8.391,-1.657,0,.18),
       (81,8.33,-1.657,0,19),(85,8.269,-1.657,0,39.5),
       (88,8.105,-1.849,.059,57.31),(92,7.928,-1.847,.184,69.62),
       (97,7.588,-1.736,.265,78),(101,7.234,-1.752,.322,68),
       (106,6.835,-1.759,.394,49),(112,6.568,-1.738,.564,37.1),
       (120,6.162,-1.821,.744,37.7)]
    # Shoulder to wrist, mirrored handedness. Pin the elbow before bringing it forward.
    left=[(1,.078,-.328,-.068,.44),(32,.087,-.337,-.083,.52),
        (51,.085,-.371,-.035,.641),(59,.073,-.391,-.081,.616),
        (67,.087,-.216,-.301,.436),(73,.087,.078,-.413,.236),
        (81,.153,.314,-.336,.397),(87,.179,.287,-.316,.478),
        (93,.067,.041,-.481,.632),(97,.043,-.204,-.384,.582),
        (101,.056,-.384,-.214,.515),(106,.061,-.469,-.034,.438),
        (111,.062,-.493,.058,.32),(120,.081,-.492,.133,.203)]
    right=[(1,.104,.474,-.172,.549),(37,.111,.501,-.154,.643),
        (51,.135,.524,-.094,.692),(58,.147,.456,-.133,.708),
        (66,.085,.142,-.311,.579),(74,.07,-.309,-.233,.311),
        (80,.052,-.466,-.078,.287),(84,.048,-.473,-.018,.366),
        (89,.062,-.383,-.069,.436),(96,.095,-.208,-.242,.572),
        (100,.104,-.201,-.269,.567),(106,.138,-.287,-.125,.368),
        (113,.131,-.386,.023,.272),(120,.109,-.441,.104,.216)]
    for f in Set.frames(1):
        x,y,h,r,tw=spline(f,centre)
        x+=spline(f,[(1,-.049),(43,-.054),(63,-.082),(74,-.142),(81,-.151),(89,-.143),(101,-.194),(110,-.097),(120,.043)])[0]
        y+=spline(f,[(1,.002),(36,-.015),(69,.019),(78,.023),(93,.115),(104,.221),(111,.193),(120,.135)])[0]
        h+=spline(f,[(1,-.003),(39,-.031),(57,-.016),(67,.033),(77,.017),(84,-.026),(93,.064),(97,.125),(102,.127),(107,.029),(111,.037),(120,.063)])[0]
        r+=spline(f,[(1,1.38),(51,1.04),(71,.1),(91,3.85),(99,1.8),(108,-2.33),(120,-3.67)])[0]
        h-=.022*exp(-((f-105.64)/3.87)**2)
        x+=.027*exp(-((f-105.29)/3.54)**2)
        hip=V((0,0,h))
        feet={};arms={}
        torso=Q((r,1.8*sin(f*.068)-9.48*ease(f,83,103)+4.69*ease(f,110,120),tw))
        for s in [-1,1]:
            px,py,off,pitch=spline(f,rear if s>0 else front)
            if s>0 and f<70:
                px+=.148*exp(-((f-46)/19.18)**2)
                py-=.071*(1.-ease(f,60,70))
            q=Q((pitch,0,s*4.8))
            base=.00189/scale-min(soles[s]@np.asarray(q.to_matrix())[2])
            if (s>0 and 92<=f<=107) or (s<0 and f<=85):
                rot=np.interp(pitch,angles1,wheel[s])*scale
                px=(7.018 if s>0 else 8.264)-rot*cos(R(s*4.8))
                py=(-1.997 if s>0 else -1.814)-rot*sin(R(s*4.8))
            foot=V((-(py-y)/scale,(px-x)/scale,base+off/scale))
            thigh=hip+V((s*.079,0,0))
            d=foot-thigh
            if d.length>.803 and off>0:
                # Flex up into recovery when the trailing ankle would overextend.
                air=ease(off,0,.006)
                foot=foot.lerp(thigh+d.normalized()*.803,air)
                foot.z=max(foot.z,base+off*.57)
            feet[s]=(foot,q,(s*.129,-1,.061))
            a0,b,z,curl=spline(f,left if s>0 else right)
            shoulder=hip+torso@V((.175*s,0,.431))
            arm=V((s*a0,b,z))
            if arm.length>.528:arm.length=.528
            wrist=shoulder+arm
            pole=(s*.736,.974,-.939)
            elbow,_=reach(shoulder,wrist,pole,*a.rig.dims['arm'])
            direction=unit(wrist-elbow)
            q=fingers_along(direction+V((-.055*s,-.097,-.053)),(s,-.001,.066))
            arms[s]=(wrist,q,curl,.102,pole)
        a.pose(f,(x,y,start),rot=(0,0,-90),hip=hip,torso=torso,head=(-15.6-4.8*ease(f,55,82),-1.26,-.633*tw),
            arms=arms,feet=feet,hood=0,jaw=.21+.27*ease(f,67,99))
        shoot(c,f,(8.735,-6.94,5.893),(5.37,0,.319),98.1)
    a.report()
    return Set.scene
