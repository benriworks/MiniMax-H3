#version 430
uniform float t;
uniform float scale;
out vec3 rgb;
float h(uint q){
    uint v=q*2654435761u;
    v^=v>>16;v*=0x7feb352du;v^=v>>15;v*=0x846ca68bu;v^=v>>16;
    return float(v)*(1.0/4294967296.0);
}
mat2 rot(float x) {return mat2(cos(x),sin(x),-sin(x),cos(x));}
void main(){
    uint i=uint(gl_VertexID/6);
    float shutter=float(gl_VertexID%6)/5.-.5;
    float u=t+shutter*.019;
    float a=h(7u*i+3u),b=h(7u*i+4u),c=h(i*7u+5u),d=h(7u*i+6u),e=h(i*7u+7u),z=h(7u*i+8u);
    float s=max(u-4.,0.);
    float bright=pow(e,12.);
    float mag=.26+.67*d+bright*3.0;
    vec3 color=mix(vec3(.047,.45,1.14),vec3(.64,.89,1.1),c);
    if(c<.13)color=vec3(1.27,.63,.2);
    vec2 pos;float intensity=1.;
    if(i<6000u) {
        vec3 p=vec3((a-.5)*2.5,b-.5,.25+1.9*z);
        p.z-=min(u,3.1)*.08;
        p.xy=rot(.03*u)*p.xy;
        pos=p.xy/max(.05,p.z);
        intensity=(.04+.9*bright)*(.77+.23*sin(d*3.14+u));
        intensity*=u<4.?1.-smoothstep(1.4,3.35,u):.28;
        mag*=.55;
    } else if(u<4.){
        float close=smoothstep(1.96,3.43,u);
        float start=smoothstep(0.,1.9,u);
        float r=(.08+.97*pow(a,1.19))*(1.-close)*(2.1-.96*start);
        float arm=floor(b*4.)*1.570796+pow(c,1.5)*.73+4.8*log(.95+a*1.8);
        float theta=arm+u*(.52+.75*(1.-a))+close*(4.8-2.*c);
        vec3 p=vec3(r*cos(theta),r*sin(theta),r*(b*4.-floor(b*4.)-.5)*(.041+.27*d*d));
        p.yz=rot(.31+.72*start+.22*close)*p.yz;
        p.xy=rot(.12+u*.18)*p.xy;
        pos=p.xy/(1.42-p.z);
        intensity=(.028+.16*bright)*smoothstep(-.09,.95,u)*(1.-smoothstep(3.17,3.42,u));
        intensity*=.7+start*.48;
        if(c<.23||a<.18)color=vec3(1.6,.62,.19);
        if(c>.85)color*=.32;
        mag*=.77;
    } else {
        float ang=a*6.283185;
        float speed=.035+1.84*pow(c,2.);
        float r=(pow(s+.0001,.61)*speed+.012)*(.7+.48*b);
        vec3 p=vec3(cos(ang)*r,sin(ang)*r,(d-.5)*r);
        pos=p.xy/max(.1,1.-p.z);
        intensity=(.075+.72*bright)*exp(-(.9+c)*s)*smoothstep(.018,.17,r);
        mag*=.8+1.1*bright;
    }
    rgb=color*intensity*(.08+.56*bright)*.42;
    gl_Position=vec4(2.*pos/vec2(1.7777778,1.),0.,1.);
    gl_PointSize=clamp(scale*(1.18+mag),1.2,14.);
}
