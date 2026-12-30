uniform vec2 res;
uniform vec3 eye,rt,fw,top;
uniform float t,heat,jet,life;
const float fl=.82;
vec2 proj(vec3 p){
    vec3 q=p-eye;
    return fl*vec2(dot(q,rt),dot(q,top))/dot(q,fw);
}
float hash(vec2 p){
    vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float noise(vec2 p){
    vec2 a=floor(p),b=fract(p);
    b=b*b*(3.-2.*b);
    return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+1.),b.x),b.y);
}
float fbm(vec2 a){
    float h=0.,s=.5;
    for(int j=0;j<7;j++){
        h+=s*noise(a);
        a=mat2(1.83,1.06,-1.06,1.83)*a+3.;
        s*=.50;
    }
    return h;
}
