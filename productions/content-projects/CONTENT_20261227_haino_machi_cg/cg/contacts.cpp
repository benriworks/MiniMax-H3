// Supporting planes for small convex patches of garments and stage props.
// The best sampled clearance is a lower bound on the separating distance.
// The final check on the actual scene uses Blender triangles.
#include <algorithm>
#include <cmath>
#include <vector>
#include <cstdint>
#include <omp.h>
struct V {
    float x, y, z;
    V operator+(const V& a)const {return V{x+a.x,y+a.y,z+a.z};}
    V operator-(const V& a)const {return V{x-a.x,y-a.y,z-a.z};}
    V operator*(float a)const {return V{x*a,y*a,z*a};}
    float dot(const V& a)const {return x*a.x+y*a.y+z*a.z;}
    V cross(const V& a)const {return V{y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}
    V unit()const {float m=dot(*this);return m>1.e-16f ? (*this)*(1.f/sqrtf(m)):V{1,0,0};}
};
struct Bounds {
    V lo,hi;
    void evaluate(const V* a,int n){
        lo=hi=a[0];
        for(int j=1;j<n;j++) {
            lo.x=std::min(lo.x,a[j].x);hi.x=std::max(hi.x,a[j].x);
            lo.y=std::min(lo.y,a[j].y);hi.y=std::max(hi.y,a[j].y);
            lo.z=std::min(lo.z,a[j].z);hi.z=std::max(hi.z,a[j].z);
        }
    }
};
extern "C" __declspec(dllexport)
void measure(int m,int n,int npair,const V* shapes,const int32_t* indices,
             const V* previous,int samples,float boundary,float* answer) {
    if(n<=0||m<=0||npair<=0||samples<6||samples>4096)return;
    std::vector<Bounds> bbox(m);
    for(int i=0;i<m;i++)bbox[i].evaluate(shapes+i*n,n);
    std::vector<V> search(samples);
    for(int i=0;i<samples;i++){
        float a=i*2.3999632f,z=(i+.5f)*2.f/samples-1.f;
        float u=sqrtf(1.f-z*z);
        search[i]=V{u*cosf(a),u*sinf(a),z};
    }
    const V X{1,0,0},Y{0,1,0},Z{0,0,1};
    #pragma omp parallel for schedule(dynamic,12) num_threads(3)
    for(int i=0;i<npair;i++){
        int ka=indices[i*2],kb=indices[i*2+1];
        if(ka<0||kb<0||ka>=m||kb>=m)continue;
        float *out=answer+i*4;
        const Bounds &a=bbox[ka],&b=bbox[kb];
        const V *u=shapes+n*ka,*v=shapes+n*kb;
        float best=-1.e30f;V plane{1,0,0};
        auto save=[&](V q,float g){if(g>best){best=g;plane=q;}};
        save(X,b.lo.x-a.hi.x);save(X*(-1),a.lo.x-b.hi.x);
        save(Y,b.lo.y-a.hi.y);save(Y*(-1),a.lo.y-b.hi.y);
        save(Z,b.lo.z-a.hi.z);save(Z*(-1),a.lo.z-b.hi.z);
        auto inspect=[&](V q){
            float h=-1.e31f,k=1.e31f;
            for(int j=0;j<n;j++) {
                h=std::max(h,q.dot(u[j]));k=std::min(k,q.dot(v[j]));
            }
            save(q,k-h);
        };
        if(best<boundary){
            inspect((b.lo+b.hi-a.lo-a.hi).unit());
            if(previous)inspect(previous[i].unit());
            if(best<boundary){
                for(const auto& q:search)inspect(q);
                float radius=std::min(.48f,3.67f/sqrtf(float(samples)));
                for(int pass=0;pass<12;pass++){
                    V q=plane;
                    V u1=q.cross(fabsf(q.z)<.786f?Z:Y).unit();
                    V u2=q.cross(u1);
                    for(int k=0;k<8;k++){
                        float j=.78539816f*k;
                        inspect((q+(u1*cosf(j)+u2*sinf(j))*radius).unit());
                    }
                    radius*=.601f;
                }
            }
        }
        out[0]=plane.x;out[1]=plane.y;out[2]=plane.z;out[3]=best;
    }
}
