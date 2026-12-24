#version 430
// A bevelled three-sided lens, traced once per dispersion band.
// Distances are in scene units. The camera looks along -Z through the optical axis.
uniform vec2 res;
uniform float time;
out vec4 frag;
const float PI=3.14159265;
const vec3 ICE=vec3(.41,.86,1.), BLUE=vec3(.011,.40,1.), AMBER=vec3(1.,.29,.054);
float t, contact, ignite, fan, surge, heart, dive, z, pulse, approach;
vec4 planes[20];
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
float gs(float x){return exp(-x*x);}
float hash(vec2 p){
    vec3 q=fract(p.xyx*vec3(.1031,.103,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float noise(vec2 p){
    vec2 i=floor(p),f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float fbm(vec2 p){
    float v=0.,k=.5;
    for(int i=0;i<5;i++){
        v+=k*noise(p);
        p=mat2(1.85,.87,-.87,1.85)*p+vec2(6.9,-9.1);
        k*=.51;
    }
    return v;
}
mat2 rot(float a){
    float s=sin(a), c=cos(a);
    return mat2(c,s,-s,c);
}
vec3 turn(vec3 n){
    n.yz=rot(.13+.255*cos(t*1.15)-dive*.28)*n.yz;
    n.xz=rot(-.83+.21*t+.14*sin(.71*t)-.18*dive)*n.xz;
    n.xy=rot(.19*sin(.76*t)-.085+dive*1.7)*n.xy;
    return n;
}
void crystal(){
    // The table and pavilion are slightly nonparallel. Each edge is chamfered.
    planes[0]=vec4(turn(vec3(0,0,1)),.545);
    planes[1]=vec4(turn(normalize(vec3(-.15,.17,-1.))),.58);
    for(int i=0;i<3;i++){
        vec2 n=rot(float(i)*PI*2./3.)*vec2(0,-1);
        int k=2+i*6;
        planes[k]=vec4(turn(vec3(n,0)),.776);
        planes[k+1]=vec4(turn(vec3(.8*n,.6)),.841);
        planes[k+2]=vec4(turn(vec3(.6*n,.8)),.854);
        planes[k+3]=vec4(turn(vec3(.8*n,-.6)),.815);
        planes[k+4]=vec4(turn(vec3(-n,0)),1.403);
        planes[k+5]=vec4(turn(vec3(-.8*n,.6)),1.206);
    }
    for(int i=0;i<20;i++) planes[i].w-=planes[i].y*.194*(1.-dive);
}
float entry(vec3 p,vec3 v,out vec3 normal,out float line) {
    float lo=-30.,hi=30.;
    normal=vec3(0,0,1);
    float second=-30.;
    for(int j=0;j<20;j++){
        vec4 f=planes[j];
        float den=dot(f.xyz,v);
        float q=(f.w-dot(f.xyz,p))/den;
        if(den<0.) {
            if(q>lo){
                normal=f.xyz;
                second=lo;
                lo=q;
            } else second=max(second,q);
        } else hi=min(hi,q);
    }
    line=min(.37*(lo-second),hi-lo);
    return (lo<hi && hi>0.)?lo:-1.;
}
float exitDistance(vec3 p,vec3 v,out vec3 normal,out float bevel){
    float a=20.,b=20.;
    normal=vec3(0.);
    for(int j=0;j<20;j++){
        vec4 f=planes[j];
        float den=dot(f.xyz,v);
        float q=(f.w-dot(f.xyz,p))/den;
        if(den>0.00001) {
            if(q<a){b=a;a=q;normal=f.xyz;}
            else b=min(b,q);
        }
    }
    bevel=max(0.,b-a);
    return a;
}
// Long rectangular light cards in an unlit studio. Their reflections trace the cut.
vec3 reflection(vec3 orig,vec3 v) {
    vec3 q=normalize(v+.077*orig);
    vec3 light=vec3(.0008,.0014,.0022);
    float y=q.y+.06*q.x;
    float a=atan(q.x,q.z)+.14*t;
    float cut=abs(fract(.92*a)-.5);
    float u=y-.51-.21*q.z;
    light+=ICE*(.09*gs(u*4.)+2.1*gs(u*54.)+.18*gs((u-.078)*174.));
    light+=vec3(.010,.11,.32)*gs((y+.52)*5.);
    light+=ICE*(.06*gs(cut*7.)+1.41*gs(cut*99.))*gs((y-.13)*1.6);
    light+=ICE*.14*gs((cut-.03)*265.)*gs(y*1.8);
    light+=AMBER*.25*gs((q.z-.33*q.x+.62)*31.)*gs((q.y+.36)*4.)*fan;
    light+=BLUE*1.8*gs((q.y+.67)*106.);
    light+=vec3(.007,.026,.058)*gs((q.y-.77)*5.);
    light+=vec3(.011,.029,.066)*gs((q.z+.91)*10.)*gs(y*2.);
    light+=vec3(.96,.91,.69)*gs((u+.20)*221.)*.32*gs(q.x*1.6);
    light+=vec3(.52,.89,1.)*gs((y-.11-q.x*.4)*122.)*gs((q.x+.28)*2.4)*.39;
    light+=vec3(.12,.58,.99)*gs((cut-.082)*262.)*.29;
    return light;
}
float fres(float c,float ior){
    float r=sq((ior-1.)/(ior+1.));
    return r+(1.-r)*pow(1.-sat(c),5.);
}
vec3 trace(vec3 pos,vec3 rd,vec3 n,float edge) {
    float f=fres(dot(-rd,n),1.56);
    vec3 c=(.036+f)*reflection(pos,reflect(rd,n));
    vec3 result=vec3(0.);
    for(int band=0;band<3;band++){
        float index=1.527+.013*float(band);
        vec3 v=refract(rd,n,1./index);
        vec3 p=pos;
        float throughput=(1.-f);
        float col=0.;
        for(int bounce=0;bounce<6;bounce++){
            vec3 face;
            float gap;
            float dd=exitDistance(p,v,face,gap);
            vec3 end=p+dd*v;
            float r=length(p+v*clamp(-dot(p,v),0.,dd));
            vec2 a=p.yz,b=v.yz;
            float radius=length(a+b*clamp(-dot(a,b)/max(.001,dot(b,b)),0.,dd));
            float beam=1.52*gs(radius*167.)+.19*gs(radius*28.)+.014*gs(radius*5.);
            float spark=gs(r*13.)*.56+gs(r*4.)*.027;
            float haze=.0023+.028*gs(gap*60.)+.091*gs(gap*420.);
            col+=throughput*(haze*BLUE[band]+beam*contact*ICE[band]+spark*heart*ICE[band]);
            throughput*=exp(-max(.0,dd)*vec3(.41,.184,.095)[band]);
            vec3 w=refract(v,-face,index);

            if(dot(w,w)>.01){
                float k=fres(dot(w,face),index);
                col+=throughput*(1.-k)*reflection(end,w)[band];
                throughput*=k;
            }
            v=reflect(v,face);
            p=end;
            if(throughput<.02) break;
        }
        result[band]=col;
    }
    c+=result;
    float ripple=.24+1.3*gs((dot(pos,vec3(.76,-.39,.55))-.91*sin(t*1.61))*5.);
    c+=ICE*(.93*gs(edge*374.)+.22*gs(edge*89.))*ripple*(1.+.81*pulse);
    c+=BLUE*.027*sq(1.-abs(dot(n,rd)));
    return c;
}
// Thin illuminated aerosol sheets, dispersion fan and dust in the optical path.
vec3 prismatic(float a){
    vec3 col=mix(vec3(.092,.066,.72),vec3(.008,.53,1.),smoothstep(-.53,-.06,a));
    col=mix(col,vec3(.015,.95,.94),smoothstep(-.04,.34,a));
    col=mix(col,vec3(1.,.68,.2),smoothstep(.29,.48,a));
    col=mix(col,vec3(1.,.105,.062),smoothstep(.48,.57,a));
    return col;
}
vec3 fanColor(vec2 p, float clouds){
    float angle=atan(p.y,p.x);
    float extent=.033+.73*fan+.49*surge;
    float delta=(angle-.183*fan+.06*sin(.59*t))/extent;
    float mask=1.-smoothstep(.46,.63,abs(delta));
    float k=.23+.49*noise(vec2(delta*39.,t*.58))+.23*noise(vec2(delta*205.,t*.66));
    k+=.7*gs((delta-.266)*122.)+.58*gs((delta+.148)*88.);
    k+=gs((delta-.488)*132.)*.94;
    k+=gs((delta-.426)*427.)*.89+gs((delta+.28)*633.)*.62;
    float r=length(p);
    return prismatic(delta)*mask*k*(.17+1.1*clouds)*exp(-r*.65);
}
vec3 flare(vec2 v,float power,vec3 color) {
    float r=length(v);
    float f=2.3*gs(r*129.)+.61*gs(r*46.)+.142*gs(r*11.);
    f+=.93*gs(v.y*920.)*gs(v.x*2.7);
    f+=.22*gs(v.y*192.)*gs(v.x*1.56);
    f+=.36*gs(v.x*640.)*gs(v.y*8.);
    vec2 q=rot(.63)*v;
    f+=.24*gs(q.x*490.)*gs(q.y*21.)+.13*gs(q.y*790.)*gs(q.x*12.);
    return f*power*color;
}
float dust(vec2 uv) {
    float fog=0.;
    for(int i=0;i<3;i++) {
        float j=float(i);
        vec2 v=uv*(10.+16.*j)/(1.+.48*dive)+t*vec2(-.21,.08);
        vec2 id=floor(v);
        vec2 b=fract(v)-.18-.64*vec2(hash(id+32.),hash(id+99.));
        float speck=hash(id*.21);
        float pulse=sin(5.*speck+t*.5+b.y*.1);
        fog+=gs(length(b)*61.)*pow(speck,8.)*sq(pulse);
    }
    return fog;
}
vec3 diveRays(vec2 uv) {
    float r=length(uv);
    vec2 a=uv/max(.0002,r);
    float v=.032+noise(a*133.)*.061;
    float fil=pow(noise(a*52.),8.)+pow(noise(a*147.),14.);
    float taper=.47+.53*noise(vec2(log(.03+r)*5.1-29.*dive,a.y*12.));
    vec3 col=mix(BLUE,ICE,sat(.34+.54*a.x*a.y+noise(a*11.)*.26));
    return col*(v+.62*fil)*taper*(1.-smoothstep(.0,.93,r))*(1.-exp(-r*13.));
}
void main(){
    t=time;
    vec2 uv=(gl_FragCoord.xy-.5*res)/res.y;
    float rad=length(uv);
    approach=smoothstep(.05,1.1,t);
    contact=smoothstep(1.015,1.10,t);
    ignite=gs((t-1.14)*9.);
    fan=smoothstep(2.38,4.22,t);
    surge=t<6.5?smoothstep(6.19,6.5,t):exp(-2.*(t-6.5));
    pulse=gs((t-4.21)*5.)+1.7*gs((t-6.5)*6.);
    dive=pow(sat((t-6.5)/2.5),2.15);
    heart=.83*contact+.71*fan+3.3*surge+3.5*ignite+4.*dive;
    z=7.65-.136*t-.13*fan-5.70*dive;
    vec3 eye=vec3(0.,0.,z);
    vec3 rd=normalize(vec3(uv,-2.18));
    vec2 p=uv*(z/2.18);
    float haze=fbm((uv*vec2(1.5,3.9)+vec2(-.043,.053)*t)*2.7);
    float shafts=fbm(vec2(p.x*.75-t*.13,p.y*8.));
    float film=.12+.27*haze+.44*shafts;
    float light=.002+.022*approach+.86*smoothstep(.87,1.63,t)+.22*fan+.31*surge;
    crystal();
    vec3 normal;
    float line;
    float dst=entry(eye,rd,normal,line);
    vec3 c=vec3(.00011,.00024,.00076);
    c+=BLUE*light*(.042*sq(haze)*gs(p.y*1.74)+.015*film*gs(length(p)*.72));
    c+=BLUE*.018*light*gs((p.x+.17)*1.04)*gs((p.y+.44)*1.2);
    c+=BLUE*.024*fan*gs(p.y*.82)*film;
    float beamEnd=mix(-.819,-.266,1.-sq(1.-sat(t/1.10)));
    float X=mix(beamEnd,.0,contact);
    float beamGate=1.-smoothstep(X-.007,X+.007,uv.x);
    vec3 front=vec3(0.);
    float axis=uv.y;
    float laser=4.*gs(axis*1140.)+.96*gs(axis*274.)+.24*gs(axis*74.)+.16*gs(axis*23.)*film;
    vec3 beam=beamGate*laser*BLUE*(.61+.24*contact+.3*film);
    vec3 spread=fanColor(p,film)*contact*(.76+fan*.82+surge);
    if(dst>=.0) {
        vec3 pos=eye+rd*dst;
        vec3 material=trace(pos,rd,normal,max(line,.0));
        c=material*light+.18*c+.046*beam+.26*spread;
        c+=BLUE*contact*gs(line*38.)*gs(p.y*6.)*.42;
    } else {
        c+=beam+spread;
    }
    float impactX=-.26-.047*sin(t*.68);
    front+=flare(uv-vec2(beamEnd,0),(.31+.60*smoothstep(.0,.51,t))*(1.-smoothstep(1.22,1.76,t))+2.*ignite,ICE);
    front+=flare(uv-vec2(impactX,0),.31*contact*(1.-smoothstep(1.25,2.33,t)),BLUE);
    front+=flare(uv,.22*heart+.54*ignite+1.01*pulse,ICE);
    front+=flare(uv-vec2(.24,.039)*2.18*2.85/z,.49*fan*(1.-dive),BLUE);
    front+=ICE*dust(uv)*(.13*light+.85*gs(axis*16.)*beamGate+.36*fan*gs(p.y*2.));
    // Grazing light pulses on the three table corners.
    for(int i=0;i<3;i++){
        float a=float(i)*PI*2./3.;
        vec3 edge=turn(vec3(rot(a)*vec2(.0,1.213),.407))-vec3(0,.194*(1.-dive),0);
        vec2 corner=2.18*edge.xy/(z-edge.z);
        float k=gs((t-2.01-1.07*float(i))*5.1)+.036*sq(cos(2.*t+4.*float(i)));
        front+=flare(uv-corner,k*1.24*light,ICE);
    }
    if(t>6.13){
        float s=max(0.,t-6.46);
        float ring=length(uv*vec2(.97,1.07))-pow(s,.69)*.82;
        front+=ICE*surge*(gs(ring*125.)*.48+gs(ring*18.)*.13);
        front+=vec3(.2,.66,1.)*surge*(1.7*gs(rad*6.)+.15*gs(rad*1.73));
        front+=diveRays(uv)*(3.4*surge+12.*sqrt(dive));
        float core=smoothstep(6.68,9.,t);
        front+=vec3(.23,.74,1.)*dive*4.*gs(rad/(.029+.25*dive));
        front+=vec3(.58,.93,1.)*6.*core*gs(rad/(.011+.20*dive*dive));
    }
    c+=front;
    frag=vec4(max(c,vec3(0.)),1.);
}
