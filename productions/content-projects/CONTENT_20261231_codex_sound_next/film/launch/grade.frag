uniform sampler2D scene;
out vec4 color;
vec3 flare(vec2 q,float w){
    return vec3(.06,.43,1.)*(exp(-length(q)/w*1.22)*1.4+
        .46*exp(-abs(q.y)*25./w-abs(q.x)*.45/w));
}
vec3 thrust(vec2 uv,vec3 o,float size){
    vec2 start=proj(o);
    float rad=fl*size/dot(o-eye,fw);
    vec2 dir=normalize(proj(o-vec3(0,0,1))-start);
    vec2 q=uv-start;
    float h=dot(q,dir)/rad;
    float x=dot(q,vec2(-dir.y,dir.x))/rad;
    vec3 c=flare(q,.95*rad)*(.05+heat*heat*.76);
    if(h<-.03)return c;
    float u=abs(x);
    float jitter=noise(vec2(x*3.,h*1.85-57.*t));
    float shock=sin(3.3*h+1.12*sin(t*13.))*.69;
    float edge=.46+.08*shock+.13*jitter-.012*h;
    float visible=1.-smoothstep(6.*jet,29.*jet+.001,h);
    float L=jet*visible*smoothstep(-.03,.42,h);
    vec3 exhaust=vec3(.015,.41,1.52)*exp(-u*1.9)*2.2;
    exhaust+=vec3(.023,.23,.92)*exp(-u*.86)*.73;
    exhaust+=vec3(1.2,1.9,2.2)*smoothstep(-.26,.29,edge-u)*(1.76+shock)*(1.-smoothstep(.3,13.,h));
    exhaust*=.74+.35*jitter;
    return c+exhaust*L;
}
void main(){
    vec2 uv=(gl_FragCoord.xy-res*.5)/res.x;
    vec2 p=gl_FragCoord.xy/res;
    vec3 c=textureLod(scene,p,0.).rgb;
    c+=.041*textureLod(scene,p,3.).rgb+.052*textureLod(scene,p,5.).rgb+.072*textureLod(scene,p,7.).rgb;
    if(life>0.){
        c+=(thrust(uv,vec3(0,-.04,-3.92),1.)+
            thrust(uv,vec3(1.86,-.10,-3.18),.83)+
            thrust(uv,vec3(-1.86,-.10,-3.18),.83))*life;
    }
    float flash=step(2.,t)*exp(-abs(t-2.)*16.);
    c+=vec3(.52,.82,1.)*flash*(.41+2.7*exp(-length(uv+vec2(0,.3))*4.));
    float warp=exp(-abs(t-6.3)*12.);
    float afterglow=step(6.3,t)*exp(-abs(t-6.3)*4.7);
    c+=(flare(uv,.13)+vec3(.44,.81,1.)*exp(-abs(uv.x)*240.-abs(uv.y)*12.))*(warp*8.+afterglow*.5);
    c+=vec3(.16,.50,1.)*warp*.32;
    c*=max(.40,1.-dot(uv,uv)*.48);
    c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);
    color=vec4(pow(clamp(c,0.,1.),vec3(.4545))+(hash(gl_FragCoord.xy+t)-.5)/255.,1.);
}
