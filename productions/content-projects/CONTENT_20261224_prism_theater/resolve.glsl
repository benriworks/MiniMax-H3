#version 430
uniform vec2 size;
uniform float t;
uniform sampler2D letters;
uniform sampler2D captions;
uniform sampler2D sparks;
out vec4 frag;
float sat(float x){return clamp(x,0.,1.);}
float g(float v){return exp(-v*v);}
float rand(vec2 v){return fract(52.982*fract(dot(v,vec2(.06711056,.00583715))));}
float hash(vec2 p) {
    vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));
    p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
float nm(vec2 p) {
    vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float cloud(vec2 p){
    float f=0.;
    for(int i=0;i<5;i++){
        f+=exp2(float(-i-1))*nm(p);
        p=mat2(1.65,-1.31,1.31,1.65)*p+.13;
    }
    return f;
}
float distanceAt(vec2 xy){
    return textureLod(letters,clamp(xy,vec2(0.),vec2(1.)),0.).r;
}
vec3 title(vec2 uv,float s){
    float k=1.+.17*exp(-1.7*s)+.33*exp(-9.*s)-.006*s;
    vec2 p=(uv-vec2(.5,.531))/k+.5;
    vec2 L=(p-.5)*vec2(1.,3.4)+.5;
    float d=distanceAt(L);
    vec2 shades=.5+(p-.5)*vec2(1.,1.1);
    vec2 pitch=vec2(.00026,.00158);
    vec2 grad=vec2(distanceAt(L+vec2(pitch.x,0))-distanceAt(L-vec2(pitch.x,0)),distanceAt(L+vec2(0,pitch.y))-distanceAt(L-vec2(0,pitch.y)));
    float lev=smoothstep(.0,2.,d);
    float bevel=(1.-smoothstep(4.,12.,d));
    float ridge=g((d-1.9)*.7)+g((d-9.)*.68);
    vec3 normal=normalize(vec3(-grad*bevel,1.2));
    float spec=pow(max(dot(normal,normalize(vec3(-.51,.57,.76))),0.),7.);
    float pos=.23+.225*s;
    float line=g((p.x-.29*(p.y-.5)-pos)*19.);
    float sheen=g((p.x+.58*(p.y-.5)-pos)*7.);
    float y=(L.y-.5)*1.45+.5;
    float textureNoise=hash(vec2(floor(p.x*1270.),floor(p.y*4900.)));
    vec3 deep=vec3(.007,.059,.24);
    vec3 sky=vec3(.05,.46,1.12);
    vec3 ice=vec3(.58,1.02,1.4);
    vec3 base=mix(deep,sky,.39+.5*smoothstep(-.2,.40,y));
    base=mix(base,ice,.95*smoothstep(.44,1.04,y));
    base+=ice*(.3*g((y-.11)*8.)+.23*g((p.x-.46)*7.));
    base+=sky*(.10*textureNoise+.048*nm(p*vec2(6,2000)));
    base=mix(base,base*.07+vec3(.013,.04,.073),bevel*.90);
    base+=vec3(.7,.91,1.)*(spec*(bevel*2.6+.07)+ridge*(.1+.7*sheen));
    base+=vec3(.97,1.23,1.41)*(.17*line+.44*sheen+.14*exp(-s*.8))*(.6+bevel*1.6);
    base+=vec3(.2,.69,1.14)*exp(-s*3.8)*5.;
    float emerge=smoothstep(.04,.35,s-.26*abs(p.x-.5));
    float outside=-50.; for(int i=0;i<10;i++){outside=max(outside,distanceAt(L+vec2((p.x-.5)*-.017,.024)*float(i)*.1111));}
    vec3 face=base*lev+vec3(.002,.026,.118)*smoothstep(-2.,.5,outside)*(1.-lev);
    face+=vec3(.015,.25,.55)*exp(-.057*abs(d))*(1.-lev)*.32;
    return face*emerge;
}
void main(){
    vec2 uv=gl_FragCoord.xy/size;
    vec2 p=(uv-.5)*vec2(1.7777778,1.);
    float r=length(p);
    float s=max(0.,t-4.);
    float life=1.-smoothstep(3.3,3.48,t)+smoothstep(3.995,4.04,t);
    vec3 a=vec3(.075,.55,1.3);
    vec3 b=vec3(1.5,.54,.14);
    vec3 col=vec3(.0012,.0027,.0064)*life;
    float fog=cloud(p*vec2(4,6)+vec2(.03*t,0));
    col+=a*pow(fog,3.)*g(2.25*r)*(.11+.074*sin(t*1.8))*life;
    if(t<4.){
        float e=smoothstep(0.,1.8,t)*(1.-smoothstep(3.19,3.45,t));
        float tight=smoothstep(1.56,3.43,t);
        float z=1./max(.01,(1.-tight)*.8+.24);
        float ang=atan(p.y,p.x);
        float var=cloud(vec2(r*z*9.,(sin(ang*3.+r*z*10.-3.*t)+1.)*2.7));
        vec2 q=mat2(cos(.13+t*.18),-sin(.13+t*.18),sin(.13+t*.18),cos(.13+t*.18))*p;
        q.y*=1.55+.85*sin(t*.65);
        float d=length(q);
        col+=mix(a,b,smoothstep(.4,.85,var))*pow(var,2.)*g(d*z*2.)*.9*e;
        col+=mix(a,vec3(3,1.2,.42),tight)*e*(g(r*z*9.)*.4+g(r*z*34.)*2.9+g(p.y*360.)*.51*g(p.x*2.));
        col+=b*.9*g(p.y*960.)*g(p.x*2.5)*g((t-3.22)*6.);
    }
    vec3 particles=textureLod(sparks,uv,0.).rgb;
    for(int k=2;k<=8;k++) particles+=textureLod(sparks,uv,float(k)).rgb*.22;
    col+=particles*life*mix(1.,2.05,smoothstep(1000.,3800.,size.x));
    if(t>=4.){
        float fade=exp(-s*1.3);
        float wave=pow(s+.0001,.70)*.99;
        float arc=g((r-wave)*48.);
        float flare=(5.2*g(p.y*290.)+1.98*g(p.y*63.)+.83*g(p.y*12.))*g(p.x*1.5);
        float core=g(r*6.8)+.2*g(r*3.);
        col+=vec3(.44,.81,1.)*(arc*(.5+1.1*fog)+.15*g((r-wave)*11.)+flare*.67+core*2.6)*fade;
        col+=vec3(.59,.87,1.)*g(r*2.25)*g(s*12.)*1.85;
        col+=a*(.16+.32*fade)*g((p.y-.03)*6.)*g(p.x*1.82)*( .21+fog*.85);
        vec3 type=title(uv,s);
        col=col*(1.-.90*sat(type.g*2.))+type;
        vec2 cap=textureLod(captions,uv,0.).rg;
        col+=vec3(.76,.9,1.)*(cap.r*smoothstep(1.37,2.25,s)+cap.g*.41*smoothstep(.65,1.4,s));
    }
    col*=1.-.51*smoothstep(.47,1.1,r);
    col=col*(2.51*col+.03)/(col*(2.43*col+.59)+.14);
    col=pow(clamp(col,0.,1.),vec3(.49));
    col+=.006*(rand(gl_FragCoord.xy)-.5);
    col*=1.-smoothstep(9.82,10.92,t);
    frag=vec4(col,1.);
}
