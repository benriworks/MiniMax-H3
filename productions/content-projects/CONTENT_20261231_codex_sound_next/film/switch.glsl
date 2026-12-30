#version 430
// Lathed switch assembly. All distances are in multiples of the cap radius.
layout(location=0) out vec4 frag;
uniform vec2 size;
uniform float t;
uniform int take;
const float PI=3.141592654;
float down, lit, heat, angle;
vec3 cold=vec3(.021,.71,1.), amber=vec3(1.,.255,.042);
float sat(float a){return clamp(a,0.,1.);}
float pulse(float x,float w){return 1.-smoothstep(.0,w,abs(x));}
float box(vec2 p,vec2 r,float b){
    vec2 q=abs(p)-r+b;
    return min(max(q.x,q.y),.0)+length(max(q,0.))-b;
}
float hash(vec2 p){
    vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
float noise(vec2 p){
    vec2 f=fract(p),a=f*f*(3.-2.*f),i=floor(p);
    return mix(mix(hash(i),hash(i+vec2(1,0)),a.x),mix(hash(i+vec2(0,1)),hash(i+1.),a.x),a.y);
}
vec2 near(vec2 a,vec2 b){return (a.x<b.x)?a:b;}
vec2 map(vec3 p){
    float r=length(p.xz);
    vec2 q=vec2(r,p.y);
    vec2 d=vec2(p.y,1.);
    d=near(d, vec2(box(q-vec2(.82,.068),vec2(.82,.14),.066),2.));
    d=near(d, vec2(box(q-vec2(.765,.198),vec2(.765,.046),.025),3.));
    d=near(d, vec2(box(q-vec2(.731,.29),vec2(.731,.043),.014),4.));
    d=near(d, vec2(box(q-vec2(1.257,.365),vec2(.178,.085),.044),5.));
    d=near(d, vec2(box(q-vec2(1.257,.449),vec2(.111,.025),.014),6.));
    d=near(d, vec2(box(q-vec2(1.08,.36),vec2(.026,.04),.014),7.));
    d=near(d, vec2(box(q-vec2(.51,.38),vec2(.51,.096),.016),8.));
    float y=p.y+.348*down;
    d=near(d, vec2(box(vec2(r,y)-vec2(.465,.491),vec2(.465,.19),.02),9.));
    d=near(d, vec2(box(vec2(r,y+.052*r*r)-vec2(.36,.727),vec2(.64,.192),.136),10.));
    return d;
}
vec3 normal(vec3 p){
    const vec2 e=vec2(.0005,-.0005);
    return normalize(e.xyy*map(p+e.xyy).x+e.yyx*map(p+e.yyx).x+
                     e.yxy*map(p+e.yxy).x+e.xxx*map(p+e.xxx).x);
}
float occ(vec3 p,vec3 n){
    vec4 h=vec4(.016,.048,.12,.35);
    vec4 d=vec4(map(p+n*h.x).x,map(p+n*h.y).x,map(p+n*h.z).x,map(p+n*h.w).x);
    return clamp(1.-dot(max(1.-d/h,0.),vec4(.34,.32,.31,.29)),.08,1.);
}
float strip(vec3 r,vec3 L,vec3 axis,float width,float height,float rough){
    L=normalize(L);
    vec3 x=normalize(cross(axis,L)),y=cross(L,x);
    vec2 uv=vec2(dot(x,r),dot(y,r));
    vec2 u=abs(uv)-vec2(width,height);
    return smoothstep(.08,.28,dot(r,L))*(1.-smoothstep(-rough,rough,length(max(u,0.))+min(max(u.x,u.y),0.)));
}
vec3 studio(vec3 r,float rough){
    vec3 v=vec3(.045,.067,.12)*sat(.85+.8*r.y);
    v+=vec3(.39,.65,1.)*max(0.,r.y)*.27;
    v+=vec3(.55,.79,1.)*4.1*strip(r,vec3(-.63,.73,-.9),vec3(1,.2,0),.075,.56,rough);
    v+=vec3(.65,.92,1.)*2.4*strip(r,vec3(-1.,.32,.25),vec3(0,1,0),.095,.64,rough);
    v+=vec3(1.,.46,.19)*3.3*strip(r,vec3(.95,.42,-.37),vec3(0,1,0),.072,.47,rough);
    v+=vec3(.86,.93,1.)*.9*strip(r,vec3(.57,.87,.38),vec3(.2,.1,1),.20,.64,rough*2.);
    v+=vec3(1.,.66,.4)*.65*strip(r,vec3(.15,.25,1.),vec3(1,0,0),.22,.30,rough*2.);
    return v;
}
float slice(float a,float count){return abs(fract(a*count/(2.*PI)+.5)-.5);}
float line(float a,float e,float w){return 1.-smoothstep(w-e,w+e,abs(a));}
float paw(vec2 p){
    float d=length(vec2(p.x,(p.y-.10)*1.25))-.157;
    vec2 k=vec2(abs(p.x),p.y);
    d=min(d,length(vec2(k.x-.119,(p.y-.134)*1.03))-.071);
    d=min(d,length(vec2((k.x-.084)*1.32,p.y+.14))-.086);
    d=min(d,length(vec2((k.x-.213)*1.35,p.y+.04))-.077);
    return 1.-smoothstep(-.004,.004,d);
}
vec3 mat(vec3 p,vec3 n,vec3 rd,int m){
    float ao=occ(p,n),r=length(p.xz),a=atan(p.x,p.z);
    vec3 v=-rd, light=normalize(vec3(-.67,.9,-.36));
    float nv=sat(dot(n,v)),f=pow(1.-nv,4.);
    vec3 R=reflect(rd,n);
    float grain=hash(floor(p.xz*600.));
    float brush=noise(vec2(r*540.,a*9.));
    float diff=.30+.42*sat(dot(n,light))+.28*sat(dot(n,normalize(vec3(.77,.52,.38))));
    vec3 base=vec3(.077,.115,.16), E=vec3(0.);
    float rough=.18,mirror=.29;
    vec3 signal=mix(cold,amber,heat);
    if(m==1){
        base=vec3(.019,.03,.052);
        float u=slice(a,8.);
        float seam=line(u,.003,.009)*step(1.76,r);
        seam=max(seam,line(r-1.765,.003,.012));
        seam=max(seam,line(r-2.04,.004,.006));
        seam=max(seam,line(r-2.32,.004,.012));
        base*=1.-seam*.92;
        mirror=.045*(1.-seam);rough=.33;
        E+=cold*.31*line(r-1.79,.003,.005)*smoothstep(.045,.052,u);
        E+=signal*.37*line(r-2.02,.004,.015)*line(slice(a,12.),.02,.21);
        E+=cold*.22*line(r-2.29,.003,.009);
        E+=vec3(.15,.24,.32)*line(u-.018,.002,.002)*step(1.77,r);
        E+=vec3(.10,.18,.22)*line(r-1.93,.002,.039)*line(slice(a,168.),.045,.085);
        vec2 h=vec2(r-1.891,(u-.32)*1.47);
        float b=length(h);
        if(b<.085){base*=.06;mirror*=.3;E+=vec3(.12,.17,.22)*pulse(b-.069,.009)*(.5+4.*h.y);}
        E+=signal*exp(-max(0.,r-1.56)*5.)*(.027+.06*lit);
        return (base*diff+mirror*studio(R,rough))*(.32+.68*ao)*(.8+.4*grain)+E;
    } else if(m==2){
        float slots=line(slice(a,48.),.025,.20)*step(.08,p.y);
        base*=.39+slots*.35;rough=.21;mirror=.16;
        if(p.y<.07)mirror*=.25;
        E+=cold*.55*line(p.y-.062,.003,.005);
    } else if(m==3 || m==7){
        base=vec3(.04,.10,.14);
        E=signal*(1.55+4.4*lit)*(.7+.6*n.y);
    } else if(m==4 || m==6){
        base*=.33;mirror=.13;
        float k=1.-smoothstep(.32,.38,slice(a,72.));
        float ticks=k*line(r-1.26,.002,.053);
        float arc=smoothstep(-.18,-.09,cos(a*3.));
        E+=signal*(.39+2.2*lit)*ticks*(.21+.79*arc);
        E+=vec3(.42,.68,.82)*line(r-1.217,.003,.006)*k*line(slice(a,12.),.03,.16);
        E+=signal*1.1*line(r-1.33,.003,.004);
        if(m==4){
            base*=1.+.33*line(slice(a,180.),.05,.25);
            E=vec3(0.);
        }
    } else if(m==5){
        base=vec3(.17,.225,.29)*(.65+.5*brush);
        mirror=.49;rough=.086+.11*brush;
        base*=1.-.56*line(r-1.126,.002,.006);
        E+=signal*exp(-abs(r-1.08)*18.)*.29;
    } else if(m==8 || m==9){
        base*=.23; mirror=.073;
        E+=vec3(1.,.03,.01)*.15*smoothstep(.5,.62,p.y);
    } else if(m==10){
        vec3 key=vec3(1.,.017,.008);
        vec2 uv=p.xz;
        float emboss=max(line(r-.29,.003,.034)*smoothstep(-.015,.01,abs(uv.x)+max(.0,uv.y+.17)-.112),
             1.-smoothstep(.033,.038,length(vec2(uv.x,uv.y-clamp(uv.y,-.353,-.067)))));
        if((take==3 || take==4) && t>.70)emboss=paw(uv*1.05);
        vec3 red=key*(.15+.78*diff)+vec3(.039,.0,.002);
        red*=.44+.65*sat(.5+n.y)+.22*noise(vec2(r*62.,a*4.))*.08;
        rough=.04;
        vec3 gloss=studio(R,rough)*(.044+.93*f);
        gloss+=vec3(1.,.37,.31)*.34*pow(sat(dot(R,normalize(vec3(-.24,.62,-.93)))),58.);
        float edge=smoothstep(.91,.99,r);
        E=vec3(1.,.055,.01)*(.21+.35*lit)*edge;
        E+=key*lit*(.32+.83*pow(r,3.));
        vec3 result=(red*(.54+.40*ao)+gloss)*(.97+.06*grain)+E;
        return mix(result,vec3(.98,.95,.84)*(1.5+3.8*lit),emboss);
    }
    return (base*diff+studio(R,rough)*(mirror+f*.41))*ao*(.94+.13*grain)+E;
}
void main(){
    float start=.60;
    float push=smoothstep(.365,start,t)-smoothstep(.89,1.29,t);
    down=clamp(push+.035*exp(-4.*max(0.,t-1.25))*sin(29.*max(0.,t-1.25)),0.,1.);
    float dt=max(0.,t-start);
    lit=(1.-smoothstep(.0,.96,dt))*step(start,t);
    heat=lit;
    float altitude=.684+.026*sin(t*2.12);
    float turn=.0;
    float viewWidth=3.94-.15*smoothstep(0.,2.4,t)-.04*lit;
    if(take==1){altitude=1.48-.76*smoothstep(0.,3.4,t);viewWidth=5.27+1.*t;turn=.14*t;down=0.;lit=.04;heat=0.;}
    if(take==2){altitude=.49+.51*smoothstep(0.,2.1,t);viewWidth=4.48-1.93*smoothstep(0.,2.1,t);turn=-.12*t;}
    if(take==4){
        float reveal=smoothstep(1.15,3.99,t);
        turn=.13*reveal;
        altitude+=.4*reveal;
        viewWidth-=.92*reveal;
        viewWidth+=.35*(1.-smoothstep(-1.,.0,t));
    }
    if(take==5){
        float approach=smoothstep(-1.18,1.3,t);
        altitude=.49+.49*approach;
        viewWidth=4.98-2.73*approach;
        turn=.18-.42*approach;
    }
    if(take==6){
        float elapsed=t-(t>=1.7333?2.30:.70);
        down=smoothstep(-.235,0.,elapsed)-smoothstep(.29,.69,elapsed);
        lit=(1.-smoothstep(0.,.76,elapsed))*step(0.,elapsed);
        heat=lit;
        altitude=1.48-.76*smoothstep(0.,3.4,t);
        viewWidth=4.97+.51*t;
        turn=.18*t;
    }
    float rad=6.;
    vec3 target=vec3(.0,.37,.0);
    vec3 cam=target+rad*vec3(sin(turn)*cos(altitude),sin(altitude),cos(turn)*cos(altitude));
    vec3 f=normalize(target-cam);
    vec3 x=normalize(cross(f,vec3(0,1,0))),y=cross(x,f);
    vec2 uv=(gl_FragCoord.xy-size*.5)/size.x;
    vec3 rd=normalize(f*rad+viewWidth*(x*uv.x+y*uv.y));
    float t0=(1.02-cam.y)/rd.y;
    vec3 c=vec3(.005,.009,.017);
    if(rd.y<-.005){
        float depth=max(.0,t0);
        for(int i=0;i<75;i++){
            vec3 p=cam+rd*depth;
            vec2 h=map(p);
            if(h.x<.0002){c=mat(p,normal(p),rd,int(h.y));break;}
            depth+=h.x*.9;
            if(depth>18.)break;
        }
    }
    float haze=pow(clamp(abs(uv.y)*1.32,0.,1.),2.);
    c=mix(c,vec3(.0028,.006,.016),smoothstep(.08,1.,haze)*.94);
    frag=vec4(c,1.);
}
