in vec3 pos,normal;
in float matid;
out vec3 P,N;
flat out int m;
void main(){
    P=pos;N=normal;m=int(matid);
    vec3 v=pos-eye;
    float d=dot(fw,v);
    gl_Position=vec4(dot(v,rt)*fl*2.,dot(v,top)*fl*1.125,d*.999-.08,d);
}
