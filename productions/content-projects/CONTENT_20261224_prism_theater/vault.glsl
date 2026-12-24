#version 430
// Intersect nested cylindrical strips, helical light guides and iris diaphragms.
uniform vec2 dim;
uniform float t;
uniform int samples;
out vec4 frag;
const float PI=3.14159265;
const float TAU=6.28318531;
const vec3 BLUE=vec3(.028,.39,1.);
const vec3 ICE=vec3(.20,.85,1.);
const vec3 SUN=vec3(1.,.285,.037);

float h(float x){return fract(sin(x*13.77+1.18)*4261.27);}
float sq(float x){return x*x;}
float gaussian(float x){return exp2(-x*x);}
float fog(float z){return exp(-.052*max(0.,z-6.))*(1.-smoothstep(38.,76.,z));}
float band(float d,float w){return 1.-smoothstep(w*.7,w,abs(d));}
float wrap(float v){return fract(v+.5)-.5;}
vec2 spin(vec2 p,float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c)*p;}

vec3 wall(float a,float z,float delta,float T){
    float u=a/TAU;
    float helix=u*16.+z*.076+sin(z*.105)*.48;
    float x=wrap(helix);
    float plate=floor(helix+.5);
    float lz=z+.87*abs(x)+.33*x+mod(plate,4.);
    float y=wrap(lz*.167);
    float hash=h(floor(lz*.167+.5)+mod(plate,16.)*52.);
    float y2=wrap(z*.113+u*6.);
    float shine=gaussian(6.*sin(3.*a+.12*z-.17*T));
    float cut=abs(y)+.26*max(0.,abs(x)-.29);
    float bevel=1.-smoothstep(.42,.46,max(cut,abs(x)));
    float metal= (.017+.31*shine+.035*hash)*bevel;
    metal+=.05*band(cut-.46,.009)+.18*band(x-.437,.005);
    float windows=band(wrap(x*17.),.27)*band(wrap(y*15.),.32);
    float lit=step(.68,h(floor((x+.5)*17.)+floor(y*15.)*17.+hash*46.));
    metal*=.81+.19*band(wrap(32.*x),.31);
    metal+=windows*lit*band(x+.19,.12)*.36;
    float bulb=band(y+.35,.012)*band(x,.28);
    float seam=band(x+.40,.01);
    vec3 c=vec3(.08,.20,.46)*metal;
    c+=ICE*bulb*step(.51,hash)*1.4+BLUE*seam*(.07+shine*.9);
    c+=mix(SUN,BLUE,step(.12,hash))*band(x-.24,.032)*band(wrap(y*15.),.16)*step(.4,hash)*.44;
    c+=.082*BLUE*gaussian(y2*10.);
    float arc=wrap(z*.042+.022*cos(4.*a));
    c+=BLUE*(.32*gaussian(arc*67.)+.64*gaussian((arc-.025)*243.));
    float ticks=band(wrap(u*160.+z*.043),.064)*band(arc+.05,.032);
    c+=ICE*ticks*(.42+shine*2.1);
    float q=wrap(u*3.+z*.039+.13*sin(z*.166)-T*.128);
    float struts=.48+.52*band(wrap(x*12.),.41);
    float sheen=2.*gaussian(134.*q)+.32*gaussian(36.*q)+.021*gaussian(6.*q);
    c+=ICE*sheen*(.18+bevel)*struts;
    c+=SUN*.64*gaussian((q+.093)*153.)*shine;
    return c*fog(delta);
}

vec3 strip(vec3 c,float a,float z,float delta,float T,float layer) {
    float u=a/TAU;
    float n=layer<.5?3.:4.;
    float dir=layer<.5?1.:-1.;
    float lane=n*u+dir*(z*.035+.173*sin(z*.12)+.14*T)+.32*layer;
    float blade=wrap(lane);
    float grad=sin(z*.207+dir*a*3.+layer*7.-T*.43);
    float width=.115+.035*grad;
    float x=blade/width;
    float wallFade=fog(delta)*(1.-smoothstep(167.,187.,z));
    float shine=gaussian(5.*sin(a-.25*T+z*.047));
    float run=smoothstep(-.82,.45,grad);
    vec3 color=layer<.5?ICE:mix(BLUE,SUN,smoothstep(.63,.8,sin(a*2.+z*.015-.45*T)));
    float panel=.28+.72*band(wrap(z*1.62+.21*x),.46);
    float rib=band(x,1.);
    vec3 base=vec3(.026,.053,.106)*(.06+.62*shine+sq(x)*.8)*panel;
    base+=vec3(.16,.44,.86)*gaussian((x+.35)*10.)*(.25+shine);
    base+=color*(gaussian((x-.96)*26.)*1.9+gaussian((x+.75)*37.)*.67);
    c=mix(c,base*wallFade,rib*run);
    float microfiber=band(wrap(x*8.),.095);
    c+=color*microfiber*band(x-.1,.65)*.16*run*wallFade;
    float d=x-1.;
    float glow=5.3*gaussian(23.*d)+.8*gaussian(6.6*d)+.13*gaussian(1.65*d);
    glow+=gaussian((d-.54)*50.)*1.65+.33*gaussian((d+.52)*16.);
    c+=color*glow*wallFade*run*(.3+1.2*shine);
    c+=color*gaussian((x-1.)*22.)*shine*run*wallFade*9.;
    return c;
}

// The iris assembly travels out of frame as the camera passes its plane.
vec3 gate(vec3 c,float a,float rayR,float delta,float T,float id) {
    if(delta<=.3||delta>64.)return c;
    float rad=rayR*delta;
    if(rad>11.)return c;
    float signRot=id==1.?-1.:1.;
    float az=(a+.13*id)*signRot;
    float turn=az+T*.53-.32*sin(T*1.17);
    float open=1.-smoothstep(5.,21.,delta);
    float inner=4.4+1.7*open;
    float x=rad-inner;
    float light=.52+.48*cos(az*3.-T*1.4+id);
    float blade=wrap((turn+.24*x+.037*x*x)*16./TAU);
    float r=x-.42*blade;
    float slit=band(blade-.396,.034);
    float bevel=gaussian((blade+.41)*11.);
    float rib=abs(wrap(x*.75));
    float exterior=band(x-1.95,2.15);
    float brush=.81+.19*cos(x*130.);
    vec3 tint=mix(ICE,SUN,.66*smoothstep(.9,1.,sin(az*2.+id*2.)));
    vec3 metal=vec3(.09,.17,.31)*(.24+.28*blade+.54*bevel)*brush;
    metal*=.12+1.5*light;
    metal+=tint*slit*(.14+light)*smoothstep(.34,.96,r);
    metal+=vec3(.048,.17,.29)*gaussian((rib-.48)*33.);
    float edge=gaussian((r-.14)*14.)+gaussian((r-.33)*34.)*.38;
    float stripe=gaussian((x-2.86)*9.)+gaussian((x-3.3)*39.);
    vec3 plate=metal+tint*(edge+stripe*.54)*(.44+light)*2.;
    float ring=gaussian((x+.32)*11.);
    float aura=gaussian((x+.32)*2.5)+.28*gaussian(x*.59);
    float glint=gaussian(21.*sin(az+.5*T+id));
    float pulse=.71+1.46*gaussian((delta-7.)*.35);
    c=mix(c,plate*fog(delta),exterior);
    c+=tint*(ring*3.35+aura*.18)*fog(delta)*pulse*(.41+light+4.*glint);
    c+=BLUE*gaussian((x+.98)*49.)*1.9*fog(delta);
    float gauge=band(wrap(turn*120./TAU),.085)*band(x-1.77,.25);
    c+=tint*gauge*fog(delta)*light*1.6;
    return c;
}

vec3 travel(vec2 p,float T){
    float tm=max(0.,T);
    float distance=9.*tm+1.1*tm*tm;
    float roll=.23*sin(T*1.4)+.1*T+.38*sin(.22*T*T)+.9*smoothstep(6.,9.,tm);
    vec2 vec=spin(p,roll);
    float rayR=max(.0003,length(vec))*(.93+.097*sin(.62*T));
    float a=atan(vec.y,vec.x);
    float delta=10./rayR;
    float z=delta+distance;
    vec3 c=wall(a,z,delta,T)*(1.-smoothstep(165.,187.,z));
    for(int j=0;j<2;j++){
        float dz=(8.4-1.81*float(j))/rayR;
        c=strip(c,a,distance+dz,dz,T,float(j));
    }
    c=gate(c,a,rayR,123.9-distance,T,2.);
    c=gate(c,a,rayR,79.5-distance,T,1.);
    c=gate(c,a,rayR,29.4-distance,T,0.);
    c+=BLUE*.018*gaussian((rayR-.33)*3.2)*(1.-smoothstep(7.8,9.6,T));
    c*=.04+.96*smoothstep(.12,.52,rayR);
    float r=length(p);
    float edge=4.3/max(.27,1.2+(9.66-T)*15.);
    float e=r-edge;
    float halo=.76+.39*sin(4.*a+T*2.)+.15*cos(a*14.+T*3.);
    c+=ICE*halo*(gaussian(113.*e)*3.1+gaussian(30.*e)*.28+gaussian(7.*e)*.09)*smoothstep(8.1,8.75,T);
    return c;
}

void main(){
    vec2 p=(2.*gl_FragCoord.xy-dim)/dim.y;
    float noise=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
    vec3 c=vec3(.0);
    for(int s=0;s<samples;s++){
        float q=(float(s)+noise)/float(samples)-.5;
        c+=travel(p,t+q*.016);
    }
    c/=float(samples);
    c+=vec3(.00096,.0035,.009)*smoothstep(8.2,9.67,t)*(.33+.56*gaussian(length(p)*.75));
    float dd=min(abs(t-2.),min(abs(t-5.),abs(t-7.)));
    float twist=1.43*t;
    vec2 loc=p-.82*vec2(cos(twist),sin(twist));
    c+=ICE*gaussian(4.*dd)*(gaussian(11.*length(loc))*.98+gaussian(6.*length(loc))*.27+gaussian(198.*loc.y)*gaussian(loc.x*.78)*.75);
    frag=vec4(c,1.);
}
