// Unit sphere, twin-lobed seam, Lambertian fibre with grazing light on the rim.
#include <cmath>
#include <cstdint>
#include <algorithm>
static float hash(int x, int y, int z){
 uint32_t h=uint32_t(x)*0x9e3779b9u ^ uint32_t(y)*0x85ebca6bu ^ uint32_t(z)*0xc2b2ae35u;
 h=(h^(h>>16))*0x7feb352du; h=(h^(h>>15))*0x846ca68bu;
 return (float)((h^(h>>16))&65535)/65535.f-.5f;
}
extern "C" void felt(unsigned char *p,int n,float phase){
 const float c=cosf(phase),s=sinf(phase);
 for(int j=0;j<n;j++)for(int i=0;i<n;i++,p+=4){
  float x=(2.f*i+1-n)/(n*.974f),y=(n-2.f*j-1)/(n*.974f),d=x*x+y*y;
  if(d>1.042f){p[3]=0;continue;}
  float z=sqrtf(std::max(0.f,1.f-d));
  float u=.839f*x-.544f*y,v=.544f*x+.839f*y;
  float a=u*c+z*s,b=v,g=-u*s+z*c;
  float grain=hash(a*630,b*630,g*630)*.48f+hash(a*153,b*153,g*153)*.29f+hash(a*68,b*68,g*68)*.14f;
  float seam=fabsf(b-.94f*(a*a-g*g)+grain*.023f);
  float stitch=std::clamp((.065f-seam)*125.f,0.f,1.f);
  float edge=std::clamp((.086f-seam)*180.f,0.f,1.f)-stitch;
  float lum=std::clamp(-.50f*x+.73f*y+.47f*z+grain*.26f,0.f,1.f);
  float rim=powf(1.f-z,3.f),blue=std::max(0.f,.61f*x-.78f*y-z*.55f);
  float fl=(grain*(.55f+.34f*lum)+1.f)*(1-edge*.34f);
  float r=(54+165*lum+22*lum*lum+100*rim+blue*18)*fl;
  float gr=(72+156*lum+30*lum*lum+85*rim+blue*61)*fl;
  float bl=(6+42*lum*lum+103*rim+blue*124)*fl;
  float ivory=(95+154*lum+38*rim+blue*58)*(1+grain*.17f);
  p[0]=std::clamp(r+(ivory-r)*stitch,0.f,255.f);
  p[1]=std::clamp(gr+(ivory-gr)*stitch,0.f,255.f);
  p[2]=std::clamp(bl+(ivory-bl)*stitch+6,0.f,255.f);
  p[3]=255*std::clamp((1.f-d+hash(i,j,6)*.027f)*95.f,0.f,1.f);
 }
}
