out vec4 color;
vec3 stars(vec2 xy,float freq,float h){
    vec2 uv=xy*freq;
    vec2 p=floor(uv),q=fract(uv)-.5;
    float id=hash(p);
    q+=(vec2(hash(p+9.72),hash(p-6.25))-.5)*.73;
    float d=length(q);
    vec3 tint=mix(vec3(.42,.72,1.),vec3(1.,.75,.54),hash(p+1.1));
    return tint*(exp(-d*d*h)+.08*exp(-d*13.))*pow(id,9.)*3.;
}
vec3 stream(vec2 q,float count,float seed){
    float angle=atan(q.y,q.x)*.15915494+.5;
    float p=angle*count;
    float h=hash(vec2(floor(p),seed));
    float r=length(q);
    float line=abs(fract(p)-.5)*r;
    float tick=fract(3.*h+(t-2.)*(.74+1.4*h));
    float z=pow(tick,2.)*1.16+.042;
    return mix(vec3(.08,.29,.7),vec3(.5,.89,1.),h*h)*exp(-line*53.)*
       smoothstep(z*.52,z,r)*(1.-smoothstep(z,z+.018,r))*h*h*h*2.;
}
void main(){
    vec2 uv=(gl_FragCoord.xy-res*.5)/res.x;
    float fly=smoothstep(2.,6.2,t);
    vec2 p=uv+vec2(.12*sin(t*.91),.023*t);
    vec2 cloud=vec2(p.x+.92*p.y,p.y);
    float n=fbm(cloud*3.8+fbm(cloud*5.));
    float band=exp(-abs(cloud.x-.19+.34*(n-.5))*2.9);
    vec3 c=vec3(.0015,.004,.014);
    c+=mix(vec3(.041,.008,.065),vec3(.013,.094,.163),smoothstep(-.32,.3,p.x))*
        pow(max(n-.20,.0)*2.,2.6)*band;
    c+=stars(p,25.,620.)+stars(p,62.,132.)*.44+stars(p,139.,70.)*.15;
    // The limb of a planet with an oblique sun, cloud banks and night-side cities.
    vec2 d=uv-vec2(-.94-.40*fly,-1.73+.12*sin(t*1.96)-1.1*smoothstep(1.90,3.34,t));
    float R=1.72;
    float alt=length(d)-R;
    float glow=exp(-abs(alt)*24.);
    vec2 sunp=normalize(vec2(.33,.92))*R;
    float ds=length(d-sunp);
    vec3 warm=vec3(1.,.395,.12);
    vec3 atm=mix(vec3(.073,.42,1.),warm,exp(-ds*5.3));
    if(alt<0.){
        vec3 N=vec3(d,sqrt(max(.0,R*R-dot(d,d))))/R;
        vec2 lon=vec2(atan(N.x,N.y),asin(N.z))*7.+vec2(t*.016,0.);
        float land=fbm(lon*3.);
        float mist=fbm(lon*5.+fbm(lon*1.85));
        float light=1.-smoothstep(-.10,.30,N.z+.6*N.x-.29);
        c=mix(vec3(.002,.018,.065),vec3(.034,.06,.106),smoothstep(.38,.51,land));
        c+=smoothstep(.35,.76,mist)*vec3(.42,.57,.75);
        c*=.04+.96*light;
        c+=warm*pow(hash(floor(lon*58.)),6.)*smoothstep(.56,.71,land)*(1.-light)*.52;
        c+=vec3(.01,.09,.30)*exp(alt*9.);
    }
    c+=atm*(glow*.40+exp(-abs(alt)*176.)*1.15);
    c+=warm*(exp(-ds*8.)*.84+exp(-ds*42.)*5.+exp(-abs(d.y-sunp.y)*196.-ds*5.)*.82);
    vec2 q=uv-vec2(-.082*sin((t-4.68)*1.94),.16)*(1.-smoothstep(4.26,6.1,t));
    float a=jet*life*smoothstep(2.,3.8,t);
    c+=(stream(q,463.,.7)+stream(q,275.,62.)+stream(q,739.,4.1))*
       a*smoothstep(.042,.44,length(q))*(.63+1.3*smoothstep(4.,6.,t));
    color=vec4(c,1.);
}
