// Project evaluated actor triangles into a small material-ID and depth image.
// Used only for measurements, never as a source of colour or animation.
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstdint>
struct Vertex { float x,y,w; };
static float dot(const float *a,const float *b){
    return a[3]+a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
}
extern "C" __declspec(dllexport)
void paint(int W,int H,float* D,uint8_t* labels,const float* camera,
           int id,int count,const float* xyz,int ntri,const int32_t *indices) {
    if(W<=0||H<=0||id<1||id>254||count<=0||ntri<=0)return;
    std::vector<Vertex> pts(count);
    for(int i=0;i<count;i++){
        const float *p=xyz+3*i;
        const float z=dot(camera+12,p);
        if(z<.001f){pts[i]={0.f,0.f,-1.f};continue;}
        pts[i]={.5f*W*(1.f+dot(camera,p)/z),.5f*H*(1.f-dot(camera+4,p)/z),1.f/z};
    }
    for(int k=0;k<ntri;k++) {
        int a=indices[3*k],b=indices[3*k+1],c=indices[3*k+2];
        if(std::min({a,b,c})<0||std::max({a,b,c})>=count)continue;
        Vertex p=pts[a],q=pts[b],r=pts[c];
        if(std::min({p.w,q.w,r.w})<0)continue;
        float bx=q.x-p.x,by=q.y-p.y,cx=r.x-p.x,cy=r.y-p.y;
        float denom=bx*cy-by*cx;
        if(std::abs(denom)<1.e-7f)continue;
        int x0=std::max(0,(int)std::floor(std::min({p.x,q.x,r.x})));
        int x1=std::min(W-1,(int)std::floor(std::max({p.x,q.x,r.x})));
        int y0=std::max(0,(int)std::floor(std::min({p.y,q.y,r.y})));
        int y1=std::min(H-1,(int)std::floor(std::max({p.y,q.y,r.y})));
        for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++) {
            float dx=x+.5f-p.x,dy=y+.5f-p.y;
            float u=(dx*cy-dy*cx)/denom,v=(bx*dy-by*dx)/denom;
            if(u<-.0001f||v<-.0001f||u+v>1.0001f)continue;
            float inv=p.w+u*(q.w-p.w)+v*(r.w-p.w);
            int pos=x+y*W;
            if(inv>D[pos]){D[pos]=inv;labels[pos]=(uint8_t)id;}
        }
    }
}
