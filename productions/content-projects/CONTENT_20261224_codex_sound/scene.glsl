#version 430
// Analytic 3D intersections, emissive light cards, wet steel microfacets.
out vec4 frag;
uniform vec2 resolution;
uniform bool fx;
#ifdef SPLASH
uniform bool vanished;
uniform float age;
#else
const bool vanished=false;
const float age=0.;
#endif
uniform float t;
const vec3 A=vec3(1.,.242,.038), B=vec3(.025,.64,1.);
const float PI=3.14159265;
float d, charge, burst;
vec3 center;
float hash(vec2 p) {
    vec3 q=fract(p.xyx*vec3(.1031,.103,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float n2(vec2 p) {
    vec2 i=floor(p), f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
        mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float fb(vec2 p) {
    return .52*n2(p)+.26*n2(p*2.32)+.15*n2(p*4.72)+.07*n2(p*9.23);
}
float g(float x) {return exp(-x*x);}
float sat(float x) {return clamp(x,0.,1.);}
float sq(float x) {return x*x;}
float lamp(vec2 uv, vec2 size,float blur){
    vec2 margin=abs(uv)-size;
    return 1.-smoothstep(-blur,blur,max(margin.x,margin.y));
}
vec3 backdrop(vec3 ro,vec3 rd,float blur){
    vec3 x=rd*(vec3(-20.)-ro).z/min(-.001,rd.z)+ro;
    vec2 uv=x.xy*.1;
    vec3 color=mix(B,A,smoothstep(-.30,.30,uv.x));
    float fog=fb(uv*vec2(2.5,4.)-t*.04);
    vec3 l=mix(vec3(.06,.18,.3),color,.85);
    float dy=abs(uv.y-.31);
    float s=abs(uv.x);
    vec3 c=.014*vec3(.26,.64,1.)+.05*l*g(dy*2.)*(.25+1.8*fog);
    c+=l*.34*g((s-.63)*3.3)*g(dy*2.7)*fog;
    // Vertical louvers of a distant hangar.
    float bar=fract(s*6.);
    c*=.80+.20*smoothstep(.04,.15,bar);
    float panel=1.-smoothstep(.02,.026,abs(uv.y-.07));
    c*=1.-.60*panel;
    c+=l*.16*g((uv.y-.026)*40.)*(.4+.6*n2(vec2(s*36.,1.)));
    // Defocused practicals on the distant wall.
    for(int i=0;i<3;i++) {
        float dx=s-.48-float(i)*.09;
        float q=length(vec2(dx,uv.y-.22-float(i)*.012));
        c+=color*(.12*g(q*18.)+1.3*g(q*67.));
    }
    c+=color*(1.4*lamp(vec2(s-.76,uv.y-.35),vec2(.016,.21),.024+blur)
      +.38*g((s-.76)*12.)*g(dy*3.));
    return c;
}
vec3 studio(vec3 ro,vec3 v,float blur) {
    vec2 uv=v.xy;
    vec3 side=v.x<0.?B:A;
    vec3 c=vec3(.002,.006,.009);
    if(v.z<-.24) c+=backdrop(ro,v,blur);
    c+=vec3(.074,.13,.19)*sat(v.y)*sat(1.-v.z);
    c+=side*.25*g(v.y*3.)*g((v.z+.5)*2.);
    vec2 a=vec2(v.z+.46,v.y-.07);
    c+=side*(5.*lamp(a,vec2(.052,.59),blur+.018)+1.3*lamp(a-vec2(.17,0.),vec2(.015,.41),blur+.01));
    if(v.y>0.) {
        vec2 uv=v.xz/max(.001,v.y);
        c+=vec3(.76,.93,1.)*(3.6*lamp(uv-vec2(-.55,.38),vec2(.76,.11),.03+blur)
          +1.4*lamp(uv-vec2(-.60,.16),vec2(.65,.016),.013+blur));
        c+=vec3(.28,.46,.58)*lamp(uv-vec2(.4,-.74),vec2(1.4,.06),.018+blur);
    }
    if(v.z>0.) {
        vec2 b=vec2(abs(v.x)-.74,v.y-.28);
        c+=side*(1.2*lamp(b,vec2(.03,.31),blur+.02)+.14*g(b.x*7.));
        c+=vec3(.009,.015,.022)*g((v.y-.52)*5.);
    }
    return c;
}
float sphere(vec3 ro,vec3 rd){
    if(vanished) return -1.;
    vec3 v=ro-center;
    float b=dot(v,rd);
    float h=b*b-dot(v,v)+1.;
    return h>0.? -b-sqrt(h):-1.;
}
vec3 orb(vec3 ro,vec3 rd,float hit,float rough) {
    vec3 p=ro+rd*hit,n=normalize(p-center);
    float ct=sat(dot(-rd,n));
    vec3 vr=reflect(rd,n);
    float fres=pow(1.-ct,3.);
    vec3 m=studio(p,vr,rough);
    if(vr.y<0.) {
        vec3 h=p-vr*(p.y/vr.y);
        float r=length(h.xz);
        vec3 b=vec3(.002,.004,.009)+(.108+.7*burst)*mix(B,A,smoothstep(-1.,1.,h.x))*g(h.z*.15)
                    *g((abs(h.x)-2.)*1.1);
        b+=.17*vec3(.25,.5,.68)*g((r-1.5)*17.)*smoothstep(.02,.6,p.y);
        m=mix(m,b*smoothstep(.16,.73,r),smoothstep(0.,.09,-vr.y));
    }
    // Amber substrate behind a partially mirrored shell.
    vec3 vt=refract(rd,n,.68);
    vec3 back=normalize(n-vt*2.*dot(n,vt));
    vec3 outv=refract(vt,-back,1.47);
    vec3 refl=studio(p,outv,.04+rough);
    float r=length(cross(n,vt));
    float flow=fb(back.xy*4.5+t*vec2(.09,.28));
    float a=atan(n.y,n.x);

    float phase=a+1.7*t;
    vec3 inside=(.064+.16*refl)*A*g((r-.5)*9.)*(flow+.15);
    inside+=vec3(.015,.006,.002)*(.25+flow)+refl*vec3(.041,.026,.014);
    inside+=mix(B,A,smoothstep(-.36,.4,n.x))*g((ct-.25)*10.)*.52;
    if(fx){
        vec3 heat=mix(A,B,.5+.5*sin(phase*3.+flow*6.+6.*r));
        float coreRadius=.11+.25*charge+.18*burst;
        float belt=r-coreRadius+.039*sin(a*4.+4.*t)+.085*(flow-.5);
        inside+=charge*(heat*(.22+flow)*g(10.*belt)+heat*4.9*g(82.*belt)
         +vec3(3.6,1.86,.67)*g(r/(.056+.084*charge))*(.5+charge));
        float clouds=fb(back.xy*vec2(7.,9.)+t*vec2(1.,1.8));
        inside+=charge*heat*(.22*g(23.*(belt-.068))+.21*g(33.*(belt+.09)));
        inside+=charge*heat*.42*pow(sat(clouds*1.54),4.)*g(3.5*belt);
        inside+=burst*heat*1.1*flow;
    }
    // Thin seams and metal rim.
    vec3 c=m*(.76+.24*fres)+inside*(1.-fres);
    c+=mix(A,B,smoothstep(-.9,.9,n.x))*(.32*g((ct-.45)*95.)+.16*g((ct-.48)*180.))*sq(n.y);
    c+=mix(A,B,smoothstep(-.7,.7,n.x))*g((ct-.62)*26.)*(.07+.48*sat(-n.y))*sq(flow+.4);
    c+=vec3(.39,.49,.72)*g((ct-.59)*470.)*.36;
    c+=.22*mix(B,A,.5+.5*sin(a+1.2))*g((ct-.13)*34.);
    c*=.75+.25*smoothstep(0.,.29,p.y);
    return c;
}
vec3 floorColor(vec3 ro,vec3 rd){
    vec3 p=ro+rd*(-ro.y/rd.y);
    float r=length(p.xz);
    float puddles=fb(p.xz*3.4);
    float fine=n2(p.xz*vec2(78.,247.));
    float micro=n2(p.xz*vec2(208.,170.));
    float detail=(puddles-.5)*.46+(fine-.5)*.65+(micro-.5)*.57;
    float ridge=0.;
    if(t>=0.) {
        float path=r-3.71*sqrt(d*.94+.004);
        ridge=sin(22.*path)*g(path*2.)*exp(-1.20*d);
    }
    vec2 ripple=p.xz/max(.01,r)*ridge;
    float rough=(.027+.057*smoothstep(.28,.83,puddles))*smoothstep(.1,.82,r);
    vec3 normal=normalize(vec3(rough*(micro-.5)+ripple.x*.047,1.,rough*detail+ripple.y*.047));
    vec3 v=reflect(rd,normal);
    vec3 l=studio(p,v,.03+rough);
    float dist=sphere(p,v);
    if(dist>0.) l=orb(p,v,dist,.09);
    float facing=sat(1.-v.y);
    vec3 c=l*(.10+.43*pow(facing,4.))*(.52+.81*puddles+.46*detail);
    vec3 side=mix(B,A,smoothstep(-.5,.5,p.x));
    c+=side*sq(.42+.28*detail)*g((abs(p.x)-1.68)*1.5)*g(p.z*.18);
    c+=vec3(.006,.011,.022)*(.56+1.05*puddles+.64*detail);
    vec2 seams=abs(fract(p.xz/vec2(2.5,2.9)+.5)-.5)*vec2(2.5,2.9);
    float line=min(abs(seams.x-1.25),abs(seams.y-1.45));
    c*=.43+.57*smoothstep(.003,.014,line);
    c+=side*.023*g((line-.016)*260.);
    float sh=smoothstep(.19,.88,r+.54*(center.y-1.));
    if(!vanished) c*=sh*(.38+.62*smoothstep(.22,1.46,r));
    c+=side*abs(ridge)*(.22+burst)*(.3+fine);
    c+=mix(A,B,.45)*charge*.15*g((r-.71)*1.43)*(.4+puddles+detail*.5);
    if(fx && t>=0.) {
        float wave=r-8.*pow(d+.001,.74);
        c+=side*(2.*g(6.*wave)+.7*g(1.3*wave))*exp(-d*.9)*(.3+fine);
        c+=side*burst*1.2*sq(fine)*g(r*.32);
    }
    return c;
}
// Plasma filaments and ballistic sparks around the point of contact.
vec3 filaments(vec2 v,float radius,float rate){
    vec3 c=vec3(0.);
    float r=length(v), a=atan(v.y,v.x);
    vec2 b=normalize(v+.00001);
    vec3 heat=mix(B,A,smoothstep(-.51,.53,b.x+.22*sin(a*6.+t*3.)));
    for(int k=0;k<4;k++){
        float i=float(k);
        float n=fb(b*vec2(5.,4.)+t*vec2(1.8,-2.6)+i*91.4);
        float w=.5+.5*sin(5.*a+t*2.5+i);
        float dist=r-radius+(.052+i*.074)*(n-.5)+.07*w*sin(a*3.+rate)+i*.025;
        c+=heat*(2.1*g(dist*105.)+.39*g(dist*28.)+.16*g(dist*4.))*(.12+.86*w);
    }
    return c;
}
vec3 debris(vec2 q,float age,float strength){
    vec3 c=vec3(0.);
    float a=atan(q.x,q.y);
    float r=length(q);
    for(int i=0;i<8;i++){
        float k=float(i);
        float angle=a/(PI*2.)+.5;
        float id=floor(angle*151.+k*61.);
        float h=hash(vec2(id,k));
        float m=hash(vec2(id,k+10.));
        float s=hash(vec2(id,k+24.));
        float b=age*(1.+4.5*h);
        float L=r-.18-b;
        float D=(fract(angle*151.+k*61.)-.12-.76*m)*r*.04161;
        float w=.00125+.006*s*s*s;
        float particle=g(D/w)*g(L/(.009+.036*h));
        float glow=g(D/(w*4.))*g(L/.05);
        vec3 color=mix(B,A,smoothstep(.25,.75,s));
        c+=(4.*particle+.36*glow)*color*smoothstep(-.4,.26,cos(a))*sq(m)*(.3+.7*h);
    }
    return c*strength*exp(-age*1.6)*smoothstep(.24,.55,r);
}
void main(){
    vec2 uv=(gl_FragCoord.xy-.5*resolution.xy)/resolution.x;
    d=max(t,0.);
    burst=fx && t>=0. ? exp(-d*3.1) : 0.;
    charge=fx ? smoothstep(-2.12,-.06,t)*exp(-d*.72):0.;
    float fall=sat((t+.82)/.82);
    center=vec3(0.,1.+1.195*(1.-fall*fall),0.);
    vec3 eye=vec3(0,1.93,10.);
    vec3 dir=normalize(vec3(0.,-.092,-1.));
    vec3 up=vec3(0.,-dir.z,dir.y);
    vec3 v=normalize(2.55*dir+uv.x*vec3(1,0,0)+uv.y*up);
    float hit=sphere(eye,v);

    vec3 c;
    if(v.y<0. && -eye.y/v.y<30.)
        c=floorColor(eye,v);
    else c=backdrop(eye,v,.0);
    vec3 p=eye+v*((-1.2-eye.z)/v.z);
    if(fx){
        float rr=.82+1.13*pow(1.-exp(-d*4.5),.7);
        vec2 anchor=p.xy-vec2(0.,center.y);
        vec3 plasma=filaments(anchor,rr,t*6.);
        float light=charge*(.23+.7*smoothstep(-.6,.0,t));
        float haze=fb(anchor*1.2+vec2(.33,-.81)*t);
        c+=light*plasma*smoothstep(-.02,.6,p.y)*(.15+.85*sat(d*14.));
        c+=light*mix(B,A,smoothstep(-.5,.5,p.x))*haze*.34*g((length(anchor)-rr)*1.7);
    }
    if(hit>0.) c=orb(eye,v,hit,.0);
    vec2 m=(eye+v*(-eye.z/v.z)).xy;
    if(vanished) {
        vec2 q=m-vec2(0.,1.);
        float f=fb(q*12.+age*3.);
        float shell=length(q)-.99-age*1.9+.07*(f-.5);
        vec3 rim=mix(B,A,smoothstep(-.25,.25,q.x));
        c+=rim*exp(-age*11.)*smoothstep(.24,.54,f)*(.74*g(shell*44.)+.34*g(shell*19.));
    }
    if(t>=0. && !vanished) {
        vec2 chips=m-vec2(0.,.028);
        if(fx) {
            c+=debris(chips+vec2(0.,2.6*d*d),d+.01,2.4)*smoothstep(-.45,.15,m.y);
            c+=debris(m-vec2(0.,.75)+vec2(0.,1.24*d*d),d+.025,1.6);
        } else {
            c+=debris(chips*vec2(.82,2.4)+vec2(0.,8.9*d*d),d+.01,.43)*smoothstep(-.1,.0,m.y);
        }
        c+=mix(B,A,smoothstep(-.7,.7,m.x))*burst*(.48*g(length(m)*.60)+2.4*g(m.y*19.)+.3*g(m.y*4.));
    }
    c+=mix(B,A,smoothstep(-.18,.18,uv.x))*charge*.28*g((m.y-center.y)*62.)*g(m.x*.49);
    frag=vec4(max(c,vec3(.0)),1.);
}
