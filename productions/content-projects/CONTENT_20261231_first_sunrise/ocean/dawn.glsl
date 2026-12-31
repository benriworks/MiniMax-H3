#version 430
uniform float scale;
uniform float height;
uniform float clock_s;
uniform vec4 wave[48];
out vec4 frag;

const float R=178.;
const float lens=4100.;
const float eye=7.5;
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
float noise2(vec2 p){
    uvec2 i=uvec2(ivec2(p));
    uint h=i.x*832456271u+i.y*3007128711u+825738426u;
    h=(h^(h>>16u))*0x7feb352du;
    h=(h^(h>>15u))*0x846ca68bu;
    h^=h>>16u;
    return float(h)*(1./4294967295.);
}
float vn(vec2 p){
    vec2 i=floor(p);
    vec2 u=fract(p);
    u=u*u*(3.-2.*u);
    float a=mix(noise2(i),noise2(i+vec2(1.,0.)),u.x);
    float b=mix(noise2(i+vec2(0.,1.)),noise2(i+1.),u.x);
    return mix(a,b,u.y);
}
float fbm(vec2 p){
    float v=0.,amp=.485;
    for(int n=0;n<7;n++){
        v+=amp*vn(p);
        p=mat2(1.68,1.18,-1.18,1.68)*p+vec2(3.6,6.2);
        amp*=.52;
    }
    return v;
}
float diskDist(vec2 p){
    return length((p-vec2(0.,height))*vec2(1.,1.028)) / R;
}
float landHeight(float x,int j){
    float u=(x-14.)/540.;
    float side=abs(u);
    float seed=float(j)*17.;
    float shore=smoothstep(.29+float(j)*.18+(x<0.?.09:.0),1.,side);
    float top=91.-20.*float(j);
    float shape=top*shore*(.10+1.18*fbm(vec2(8.*u+seed,seed+.4)));
    shape+=5.5*vn(vec2(83.*u+seed,.9))+3.8*vn(vec2(357.*u+seed,.2));
    shape*=x<0.?.75:1.05;
    return shape-2.*float(j)-11.;
}
vec3 islands(vec3 col,vec2 p){
    for(int j=0;j<3;j++){
        float h=landHeight(p.x,j);
        vec3 shade=mix(vec3(.66,.292,.232),vec3(.285,.152,.189),float(j)*.5);
        shade+=vec3(.127,.043,.03)*exp(-abs(p.y)*.036);
        col=mix(col,shade,smoothstep(-.65,.65,h-p.y));
    }
    return col;
}
vec3 sky(vec2 p){
    float y=p.y;
    float radial=diskDist(p);
    float aw=exp(-abs(p.x)*.0014);
    vec3 c=mix(vec3(.915,.284,.152),vec3(1.,.565,.31),smoothstep(0.,222.,y));
    c=mix(c,vec3(.875,.455,.435),smoothstep(150.,550.,y));
    c=mix(c,vec3(.235,.249,.423),smoothstep(317.,1090.,y));
    c=mix(c,vec3(.089,.155,.287),smoothstep(753.,1210.,y));
    c+=vec3(.103,.121,.015)*exp(-sq((y-157.)/220.))*aw;
    c+=vec3(.063,.027,.014)*aw;
    // Time-varying cirrus and thin horizontal layers of haze.
    vec2 q=p+vec2(2.9*clock_s,0.);
    float turb=fbm(q*vec2(.0021,.0049)+3.24);
    q.y+=39.*(turb-.5)+.000046*q.x*q.x;
    float thin=fbm(q*vec2(.0037,.035)+2.15);
    float body=fbm(q*vec2(.0022,.014)+vec2(-1.3,1.9));
    float strands=fbm(q*vec2(.005,.108)+.9);
    float cloud=body*.63+thin*.29+strands*.08;
    float dense=smoothstep(.46,.74,cloud);
    float rim=smoothstep(.415,.57,cloud)-smoothstep(.50,.67,cloud);
    c+=vec3(.21,.111,.049)*rim;
    vec3 cover=mix(vec3(.69,.209,.163),vec3(.28,.193,.323),smoothstep(30.,640.,y));
    c=mix(c,cover,dense*.75);
    float veil=smoothstep(.52,.75,strands*.63+thin*.37);
    c=mix(c,vec3(.778,.205,.155),veil*.29*exp(-y*.0018));
    // Colored aerosol glow extends slightly above the limb.
    c+=vec3(.17,.047,.0)*exp(-.42*radial*radial);
    c+=vec3(.16,.047,.002)*exp(-10.*abs(radial-1.));
    c+=vec3(.1,.013,.002)*exp(-42.*abs(radial-1.));
    float shape=1.-smoothstep(.989,1.010,radial);
    float across=sat(.5+.5*(y-height)/R);
    vec3 sun=mix(vec3(1.,.042,.018),vec3(1.,.25,.09),smoothstep(22.,316.,y));
    sun+=vec3(.08,.1,.016)*sq(across)*smoothstep(5.,340.,height);
    sun+=vec3(.014,.019,.008)*smoothstep(.45,1.,radial);
    sun-=vec3(.0,.117,.009)*veil;
    c=mix(c,sun,shape);
    c=mix(c,vec3(.675,.091,.084),shape*.18*dense);
    c=mix(c,vec3(.71,.143,.119),.34*exp(-y*.109));
    c+=vec3(.014,.013,.008)*(strands-.5);
    c+=vec3(.079,.035,.016)*exp(-sq((radial-1.)/.097));
    c+=vec3(.027,.021,.007)*shape*sq(across);
    c=islands(c,p);
    return c;
}

vec3 swell(vec2 x,float footprint,int count){
    float h=0.;
    vec2 slope=vec2(0.);
    for(int i=0;i<count;i++){
        vec4 w=wave[i];
        float f=length(w.xy);
        float phi=dot(w.xy,x)+clock_s*w.z+w.w;
        float weight=1.-smoothstep(.35,2.22,f*footprint);
        float amp=(.011+.013*smoothstep(0.,22.,float(i)))*weight/f;
        h+=amp*(sin(phi)-.075*cos(2.*phi));
        slope+=w.xy*(amp*(cos(phi)+.15*sin(2.*phi)));
    }
    return vec3(slope,h);
}
vec3 sea(vec2 p){
    float d=max(1.,-p.y);
    float z0=lens*eye/d;
    vec3 view=normalize(vec3(p.x,-d,lens));
    vec2 delta=vec2(p.x/lens,1.);
    float pixel=z0/d;
    float z=z0;
    // A few damped fixed-point steps give parallax on larger waves.
    for(int j=0;j<3;j++){
        vec3 sw=swell(z*delta,pixel,30);
        z=mix(z,z0-sw.z*(z0/eye),.63*smoothstep(16.,250.,d));
    }
    vec3 sw=swell(z*delta,pixel,48);
    // Below a pixel, smooth wave slopes have vanished through filtering.
    // Integrate their remaining directional roughness on a perspective grid.
    float farSea=1.-smoothstep(60.,455.,d);
    float band=pow(1.+d/130.,.58);
    vec2 c0=vec2(p.x/(band*13.),d/(band*.96));
    c0.y-=clock_s*(1.65+d*.012);
    c0.x+=vn(c0*vec2(.08,.013)-2.)*4.;
    float a=vn(c0*vec2(.56,.56))-.5;
    float b=vn(c0*vec2(1.,1.4)+vec2(2.,2.4*clock_s))-.5;
    float c2=vn(c0*vec2(.24,.21)+vec2(.15*clock_s,-27.))-.5;
    float distanceFade=smoothstep(-26.,167.,d);
    sw.x+=farSea*(a+.57*c2+b*.46)*.128*distanceFade;
    sw.y+=farSea*(a+.56*c2+.57*b)*.106*(.51+.6*distanceFade);
    vec3 normal=normalize(vec3(-sw.x,1.,-sw.y));
    vec3 r=reflect(view,normal);
    float ry=r.y*lens;
    float depth=sat(ry*.00144);
    float incident=max(.0,dot(normal,-view));
    float fresnel=.022+.978*pow(1.-incident,5.);

    vec3 c=mix(vec3(.515,.214,.193),vec3(.066,.129,.221),smoothstep(10.,705.,ry));
    c=mix(c,vec3(.048,.098,.159),smoothstep(550.,1360.,ry));
    c=mix(vec3(.033,.069,.101),c,.35+.75*fresnel);
    c*=.78+.22*smoothstep(-.026,.03,sw.z);
    float facing=smoothstep(-.115,.013,dot(normal,-view));
    c*=.49+.51*facing;
    float x=r.x*lens;
    float y=ry-height;
    float rough=1.-smoothstep(4.,215.,d);
    float sunWidth=R*(.78+.10*rough);
    float rad=length(vec2(x/sunWidth,y/(R+rough*85.)));
    float glitter=1.-smoothstep(.62,1.14,rad);
    float warm=exp(-.51*rad*rad);
    float center=exp(-sq(p.x/365.));
    float edge=exp(-d*.00265);
    c+=vec3(.072,.018,.012)*edge;
    c+=vec3(.08,.032,.021)*center*exp(-.25*rad*rad);
    c=mix(c,vec3(.631,.238,.18),exp(-d*.021)*.52);
    float strength=(.63+.37*smoothstep(-85.,130.,height));
    float shimmer=(.45+.55*fresnel)*mix(.23,.98,smoothstep(0.,22.,ry+16.));
    c=mix(c,vec3(.81,.207,.136),.24*rough);
    shimmer*=1.-.32*rough;
    c+=vec3(1.,.09,.006)*strength*shimmer*(glitter*1.12+warm*.43);
    c+=vec3(.33,.126,.009)*strength*sq(glitter)*shimmer;
    // Subtle points of almost specular reflection on the warm streak.
    c+=vec3(.73,.39,.10)*strength*shimmer*exp(-4.2*rad*rad);
    c+=vec3(.193,.043,.006)*center*exp(-1.7*rad*rad);
    c+=vec3(.178,.043,.008)*center*(.4+.39*edge);
    c+=vec3(.08,.03,.01)*farSea*(a+b);
    c=mix(c,vec3(.584,.143,.123),.35*exp(-d*.18));
    return c;
}
void main(){
    vec2 px=gl_FragCoord.xy/scale;
    vec2 p=px-vec2(524.,920.);
    vec3 color=p.y>0.?sky(p):sea(p);
    float corner=dot((px-vec2(540,960))/vec2(794.,1310.),(px-vec2(540,960))/vec2(794.,1310.));
    color*=1.-.195*sq(corner);
    float grain=(noise2(floor(px*scale))-.5)*.008;
    frag=vec4(color+grain,1.);
}
