// Sample the facing surfaces of two sets of actual garment triangles.
// The coordinates are millimetres in the basis of a possible motion.
// Only used for posing. A second Blender BVH test verifies the stored meshes.
#include <vector>
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <omp.h>
struct Pt { float x,y,z; };
struct Tri { int32_t a,b,c; };
struct Result { float shift,x,y,z;int32_t item; };
constexpr float none=-1.0e9f;
extern "C" __declspec(dllexport)
void layers(int frames,int width,float pitch,int n,int m,const Pt *array,const Tri *faces,
            int hands,const int32_t *labels,Result *output,int threads){
    if (frames<=0||width<=32||width>2048||pitch<=0||n<=0||m<=0||hands<=0||hands>=m||threads<1||threads>12)return;
    const float inv=1.f/pitch,ctr=(width-1)*.5f;
    #pragma omp parallel for schedule(dynamic,2) num_threads(threads)
    for(int f=0;f<frames;++f){
        std::vector<float> base(width*width,-none);
        std::vector<Pt> p(n);
        for(int i=0;i<n;i++){
            const Pt &a=array[f*n+i];
            p[i]={ctr+a.x*inv,ctr+a.y*inv,a.z};
        }
        Result best={none,0,0,0,-1};
        for(int k=0;k<m;k++){
            const Tri face=faces[k];
            const Pt &a=p[face.a],&b=p[face.b],&c=p[face.c];
            float u=b.x-a.x,v=b.y-a.y,s=c.x-a.x,t=c.y-a.y;
            const float den=u*t-v*s;
            if (fabsf(den)<1.e-9f) continue;
            int l=std::max(0,(int)ceilf(std::min({a.x,b.x,c.x})));
            int r=std::min(width-1,(int)floorf(std::max({a.x,b.x,c.x})));
            int top=std::max(0,(int)ceilf(std::min({a.y,b.y,c.y})));
            int end=std::min(width-1,(int)floorf(std::max({a.y,b.y,c.y})));
            if (l>r||top>end)continue;
            const float id=1.f/den;
            for(int j=top;j<=end;j++){
                float dy=j-a.y;
                for(int i=l;i<=r;i++){
                    float dx=i-a.x,alpha=(dx*t-dy*s)*id,beta=(dy*u-dx*v)*id;
                    if (alpha<-.00001f||beta<-.00001f||alpha+beta>1.00001f)continue;
                    float h=a.z+alpha*(b.z-a.z)+beta*(c.z-a.z);
                    float &other=base[j*width+i];
                    if(k<hands)other=std::min(h,other);
                    else if (other<-none&&h-other>best.shift){
                        best={h-other,(i-ctr)*pitch,(j-ctr)*pitch,other,labels[k]};
                    }
                }
            }
        }
        output[f]=best;
    }
}
