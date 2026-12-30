in vec3 P,N;
flat in int m;
out vec4 color;
void main(){
    vec3 V=normalize(eye-P);
    vec3 n=dot(N,V)>0.?N:-N;
    vec3 r=reflect(-V,n);
    vec3 sun=normalize(vec3(-.72,.46,.89));
    vec3 ice=normalize(vec3(.82,.62,-.52));
    vec3 mat=vec3(.82,.89,1.);
    if(m==1)mat=vec3(.045,.059,.1);
    if(m==2)mat=vec3(1.,.22,.017);
    if(m==3)mat=vec3(.006,.023,.055);
    if(m==6)mat=vec3(.3,.36,.45);
    float ao=.42+.58*smoothstep(-.4,1.,P.y+abs(P.x)*.13);
    vec2 panel=vec2(abs(P.x)*1.6+.07,P.z*1.4+abs(P.x)*.63);
    vec2 seam=abs(fract(panel)-.5);
    float k=min(seam.x,seam.y);
    if(m!=3){
        mat*=.88+.16*hash(floor(panel));
        mat*=.47+.53*smoothstep(.003,.026,k);
    }
    float rim=pow(1.-max(dot(n,V),0.),3.);
    vec3 warm=vec3(1.0,.57,.22),blue=vec3(.19,.52,1.);
    vec3 a=mat*(vec3(.12,.2,.31)+max(0.,dot(n,sun))*warm*1.76+max(0.,dot(n,ice))*blue*.54)*ao;
    float spec=m==3?1.:.60;
    a+=spec*(warm*pow(max(0.,dot(r,sun)),19.)*3.5+blue*pow(max(0.,dot(r,ice)),14.)*2.3);
    a+=rim*(mix(warm,blue,smoothstep(-.3,.35,n.x))+.25)*1.32;
    a+=pow(max(0.,r.y),8.)*vec3(.24,.41,.65)*spec;
    if(m==4||m==7)a=vec3(.14,1.6,3.1)*((m==7?.27:.56)+heat*heat*(m==7?13.:3.));
    if(m==5)a=warm*vec3(5.,2.8,.8);
    color=vec4(a*.67,1.);
}
