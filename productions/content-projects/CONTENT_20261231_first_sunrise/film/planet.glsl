#version 430
// Pixel coordinates are measured downward from the top left. Light always
// propagates from the Sun towards the fixed site (782,1050).
in vec2 uv;
out vec4 color;
uniform float t;
uniform sampler2D terrain;
uniform sampler2D noiseTex;
const vec2 site=vec2(782.,1050.);
const vec3 day=vec3(1.,.90,.59);
const vec3 warm=vec3(1.,.197,.096);
const vec3 blue=vec3(.30,.84,1.);
const vec3 ivory=vec3(1.,.978,.86);
const float R=900.,h=176.;
float S(float a,float b,float x){return smoothstep(a,b,x);}
float e(float a,float b){return S(a,b,t);}
float sat(float x){return clamp(x,0.,1.);}
float hash(vec2 p){
    vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));
    p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
float n(vec2 p){return texture(noiseTex,p*(1./512.)).r;}
float cloud(vec2 p){
    mat2 m=mat2(1.67,-1.21,1.21,1.67);
    float y=.52*n(p);
    p=m*p; y+=.25*n(p);
    p=m*p; y+=.13*n(p);
    p=m*p; y+=.064*n(p);
    p=m*p; y+=.032*n(p);
    p=m*p; y+=.016*n(p);
    return y;
}
float pow2(float x){return x*x;}
float gl(float d, float radius){return exp(-abs(d)/radius);}
float seg(vec2 p, vec2 a, vec2 b){
    vec2 v=b-a;
    float s=sat(dot(p-a,v)/max(dot(v,v),.0001));
    return length(p-a-v*s);
}
float arrow(vec2 p,vec2 point,vec2 dir,float size,float width){
    vec2 across=vec2(dir.y,-dir.x);
    float d=min(seg(p,point,point-size*(dir+.62*across)),seg(p,point,point-size*(dir-.62*across)));
    return 1.-S(width-.8,width+.8,d);
}
vec3 sky(vec2 p){
    vec2 w=p/1080.;
    vec3 c=mix(vec3(.008,.026,.065),vec3(.038,.1,.196),sat(w.y*.85));
    float neb=cloud(w*vec2(3.,8.)+4.9);
    c+=vec3(.042,.07,.092)*neb*(1.-S(.10,.6,abs(w.y+.31*w.x-.92)));
    for(int j=0;j<3;j++){
        float k=float(j);
        vec2 grid=(p+vec2(21.,-62.)*k+vec2(.05*t,-.4*t))/(26.+k*36.);
        vec2 id=floor(grid);
        float b=hash(id);
        float d=length((fract(grid)-.2-.6*vec2(hash(id+18.),hash(id+6.)))*(26.+k*36.));
        c+=S(.50,.99,b)*(.22+.44*b)*vec3(.66,.8,1.)*(gl(d,.58+k*.3)+gl(d,3.)*.042);
    }
    return c;
}
vec3 planet(vec3 norm, float zoom){
    vec2 ll=vec2(atan(norm.x,norm.z),asin(clamp(-norm.y,-1.,1.)));
    vec2 coord=vec2(.845+ll.x/6.283185-.0017*(min(t,5.5)-3.),.535-ll.y/3.141593);
    vec2 w=coord*vec2(330.,165.);
    vec2 bend=vec2(cloud(w*.71+44.),cloud(w*.67-11.))-.5;
    float land=texture(terrain,coord+.026*bend).r;
    float coast=texture(terrain,coord+.022*bend,2.5).r;
    float vari=cloud(w*1.53);
    vec3 ocean=mix(vec3(.012,.086,.218),vec3(.035,.265,.40),sat(.22+coast*.95+.34*vari));
    float lat=abs(coord.y-.5);
    vec3 rock=mix(vec3(.074,.245,.20),vec3(.52,.455,.315),S(.28,.78,vari+.2*sat(1.-abs(lat-.16)/.042)));
    vec3 surface=mix(ocean,rock,S(.32,.62,land));
    surface=mix(surface,vec3(.73,.835,.898),S(.376,.445,lat+.047*(vari-.5)));
    vec2 st=w*.47+vec2(.058*t,0.);
    vec2 b2=vec2(cloud(st*.87),cloud(st*.92+80.))-.5;
    float c=cloud(st*vec2(.58,1.27)+b2*4.);
    float shade=S(.51,.78,c)*.79+S(.36,.64,c)*.13;
    vec3 main=normalize(vec3(-.92,-.6,.37));
    float hemi=dot(norm,main);
    float dark=1.-S(-.29,.28,hemi);
    float fres=pow(1.-norm.z,3.);
    float spec=pow(max(0.,dot(reflect(-main,norm),vec3(0,0,1))),34.);
    surface+=vec3(.34,.55,.58)*spec*(1.-land)*.7;
    surface=mix(surface,vec3(.894,.936,1.),shade);
    surface*=.12+1.01*S(-.36,1.,hemi);
    float city=pow(n(w*4.7),7.)*S(.56,.77,cloud(w*.94-.06));
    surface+=vec3(1.,.63,.26)*dark*city*land*(1.-shade);
    surface+=vec3(.044,.245,.48)*fres+vec3(.048,.136,.25)*(1.-norm.z);
    return mix(surface,surface*vec3(.43,.55,.68),zoom);
}
vec3 star(vec2 p,float rad,vec3 tone){
    float d=length(p);
    float z=sqrt(sat(1.-pow2(d/rad)));
    vec3 s=tone*(.85+.26*z)+vec3(.17,.16,.12)*z;
    return s*(1.-S(rad-1.,rad+1.,d)) + tone*(.45*gl(d-rad,rad*.25)+.26*gl(d,rad*2.2)+.25*gl(d-rad,2.));
}
vec3 beam(vec3 base,vec2 p,vec2 start,vec2 dir,float len,float f,vec3 c0,vec3 c1,float thick){
    vec2 q=p-start;
    float x=dot(q,dir),d=abs(dot(q,vec2(-dir.y,dir.x)));
    float top=f*len;
    float showRay=S(0.,3.,x)*(1.-S(top-2.,top+1.,x));
    vec3 c=mix(c0,c1,S(len-(dir.y>.5?h:sqrt(h*(2.*R+h))),len*.97,x));
    float a=0.;
    for(int j=0;j<5;j++){
        float xi=mod(t*164.+148.*float(j),740.);
        if(xi<top-12. && xi>30.)a+=arrow(p,start+dir*xi,dir,21.,3.9);
    }
    float core=1.-S(thick*.5-1.,thick*.5+1.,d);
    base+=c*.24*gl(d,thick*1.30)*showRay;
    base=mix(base,vec3(.03,.077,.135),.72*showRay*(1.-S(thick*.5+1.,thick*.5+4.,d)));
    base=mix(base,c,showRay*core);
    return mix(base,mix(vec3(.016,.067,.148),ivory,S(thick*.37,thick*.54,d)),sat(a));
}
vec3 scatter(vec2 p,float index,float deg,float frac,float dist, float epoch){
    vec2 orig=vec2(mix(206.,740.,frac),1050.);
    vec2 dir=vec2(cos(radians(deg)),sin(radians(deg)));
    vec2 q=p-orig;
    float x=dot(q,dir);
    float y=abs(dot(q,vec2(dir.y,-dir.x)));
    float life=e(epoch,epoch+.48);
    if(life==0.)return vec3(0);
    float lengthNow=dist*life;
    float moving=fract((t-epoch)*.62+index*.23);
    float travel=lengthNow*moving;
    float b=arrow(p,orig+dir*lengthNow,dir,18.,3.35);
    float streak=(1.-S(2.6,4.4,y))*(1.-S(lengthNow-1.,lengthNow+.8,x))*S(-1.,.5,x);
    float sparkle=length(q-dir*travel);
    float node=length(q);
    return blue*((.52+.41*gl(x-travel,30.))*streak+.21*gl(y,9.)*step(0.,x)*step(x,lengthNow)+b+.35*gl(node,15.)+1.55*gl(sparkle,5.));
}
void main(){
    vec2 p=uv*vec2(1080.,1920.);
    // Zoom from an arc at the horizon to the whole planet, then track a
    // single surface point as the camera settles on the cross-section.
    float pull=e(2.05,3.68), zoom=e(4.42,5.56);
    float r=358.+2850.*pow(1.-pull,3.)+zoom*(R-358.);
    vec2 origin=vec2(mix(518.,site.x,zoom),mix(1000.,580.,pull)+zoom*470.);
    vec2 center=origin+vec2(0,r);
    vec2 q=p-center;
    float altitude=length(q)-r;
    float depth=mix(55.,h,zoom);
    float outside=S(-1.,1.,altitude);
    vec3 col=sky(p);
    if(altitude<1.){
        vec2 xy=q/r;
        vec3 norm=normalize(vec3(xy,sqrt(sat(1.-dot(xy,xy)))));
        col=mix(planet(norm,zoom),col,outside);
    }
    float bright=1.-.37*S(.6,1.,p.x/1080.);
    float a=sat(altitude/depth);
    vec3 halo=mix(vec3(.105,.54,1.0),vec3(.024,.163,.412),sqrt(a));
    col+=halo*bright*((.73+.19*(1.-zoom))*outside*(1.-S(depth-1.,depth+1.,altitude))+.33*gl(altitude,.24*depth));
    col+=vec3(.34,.76,1.)*(.52*gl(altitude,3.)+.58*gl(altitude-depth,1.55)+.12*gl(altitude-depth,16.));
    // Fixed site. Atmospheric ray is clipped by a circle concentric with Earth.
    float dayTime=e(5.31,5.74)*(1.-e(9.10,9.35));
    float dawn=e(9.35,9.65)*(1.-e(22.99,23.31));
    float scat=e(12.83,13.7);
    float focus=e(18.25,19.20);
    vec2 high=vec2(782,567), low=vec2(119,1050);
    if(dayTime>.001){
        col+=dayTime*star(p-high,60.,vec3(1.,.70,.28));
        col=mix(col,beam(col,p,high+vec2(0,60),vec2(0.,1.),423.,e(5.62,6.62),ivory,day,14.),dayTime);
    }
    if(dawn>.001){
        col+=dawn*star(p-low,56.,vec3(1.,.69,.34));
        vec3 last=mix(vec3(.99,.715,.34),warm,.46+.50*focus);
        col=mix(col,beam(col,p,low+vec2(56,0),vec2(1.,0.),607.,e(9.62,10.82),ivory,last,15.+focus*8.),dawn);
        float f=e(10.58,10.99);
        // Comparison line for the earlier vertical ray, only inside the air.
        col+=day*(1.-scat)*.9*step(0.,1050.-p.y)*step(1050.-h,p.y)*step(6.,mod(p.y,21.))*(1.-S(2.,3.5,abs(p.x-782.)));
        if(scat>.001){
            vec3 spray=scatter(p,1.,-112.,.10,150.,13.03)+scatter(p,2.,-64.,.10,106.,13.17)
                +scatter(p,3., 121.,.10,97.,13.52)+scatter(p,4.,-78.,.32,222.,13.75)
                +scatter(p,6.,42.,.34,56.,14.23)
                +scatter(p,7.,-67.,.51,162.,14.70)+scatter(p,8.,-65.,.73,213.,15.31)
                +scatter(p,9.,-41.,.84,101.,15.76);
            col=mix(col,vec3(.20,.82,1.),sat(spray.b*1.65)*dawn*scat*(1.-.21*focus))+spray*.27*dawn;
            // Some blue always continues directly along the ray.
            float x=p.x-180.;
            float dd=abs(p.y-(1027.+15.*sat((x-511.)/82.)));
            if(x>0. && x<593.){
                float track=1.-S(2.6,4.8,dd);
                float b=gl(mod(x-t*224.+50.,74.)-37.,5.);
                col=mix(col,vec3(.08,.76,1.),scat*track*(.97-.35*sat(x/540.)))+blue*scat*b*gl(dd,3.)*1.8;
            }
        }
        col+=f*dawn*warm*(.54+.59*focus)*gl(length(p-site),44.);
    }
    float seen=e(3.17,3.56);
    float d=length(p-origin);
    col=mix(col,vec3(.028,.066,.123),seen*(1.-S(17.,19.,d)));
    col+=seen*(ivory*gl(d-17.,1.93)+mix(vec3(1.,.82,.44),vec3(1.,.31,.16),e(10.78,11.12))*(1.-S(7.,9.,d))+.20*gl(d-30.-7.*sin(t*3.4),1.9));
    // Darken only the caption zones, leaving the limb and the path clear.
    col*=1.-.65*S(1220.,1510.,p.y)-.23*(1.-S(200.,475.,p.y));
    col+=vec3((hash(p)-.5)/255.);
    color=vec4(col,1.);
}
