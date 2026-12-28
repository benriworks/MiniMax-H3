// Quasi-static fit for a padded glove. Lengths in millimetres, object space.
// Preserve local lengths and the thickness across every knuckle. Use the
// preceding configuration for sidedness when two opposing folds come close.
#include <algorithm>
#include <vector>
#include <cstdint>
#include <cmath>
#include <limits>
#include <omp.h>
struct V{
    float x,y,z;
    V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
    V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
    V operator*(float a)const{return {x*a,y*a,z*a};}
    float dot(V a)const{return x*a.x+y*a.y+z*a.z;}
    V cross(V a)const{return {y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}
    V clamp(float t)const{float r=dot(*this);return (r>t*t)?(*this)*(t/sqrtf(r)):(*this);}
    float len()const{return sqrtf(dot(*this));}
};
struct Poly{int32_t i[4];};
struct Range{
    V a,b;
    void visit(V v){
        a={std::min(a.x,v.x),std::min(a.y,v.y),std::min(a.z,v.z)};
        b={std::max(b.x,v.x),std::max(b.y,v.y),std::max(b.z,v.z)};
    }
    bool near(const Range &q,float d)const{
        return !(b.x+d<q.a.x||b.y+d<q.a.y||b.z+d<q.a.z||
                 q.b.x+d<a.x||q.b.y+d<a.y||q.b.z+d<a.z);
    }
};
struct Constraint{int32_t a,b;float ratio,stiffness;};
struct Link{int32_t a,b;float rest,w;};
struct Wall{int a,b;V n;float offset;};

void clearBlock(V &p,V c,V half,float gap){
    V u=p-c;
    V r={fabsf(u.x)-half.x,fabsf(u.y)-half.y,fabsf(u.z)-half.z};
    if(r.x>=gap||r.y>=gap||r.z>=gap)return;
    V q={copysignf(std::max(0.f,r.x),u.x),copysignf(std::max(0.f,r.y),u.y),copysignf(std::max(0.f,r.z),u.z)};
    float t=q.dot(q);
    if(t>1.e-12f) {
        if(t<gap*gap)p=p+q*(gap/sqrtf(t)-1.f);
    }else if(r.x>=r.y&&r.x>=r.z)p.x+=copysignf(gap-r.x,u.x);
    else if(r.y>=r.z)p.y+=copysignf(gap-r.y,u.y);
    else p.z+=copysignf(gap-r.z,u.z);
}
void obstacles(V &v,V n,float h,float pad){
    clearBlock(v,{-.17f,0,1},{38.705f,67.5f,15.5f},pad);
    clearBlock(v,{0,0,-14},{36,63,3},pad);
    clearBlock(v,{0,-22,17},{33.5f,36,2},pad);
    clearBlock(v,{0,-27,21},{21,21,2},pad);
    V p=v-V{0,-27,24};
    float q=(p.x*p.x+p.y*p.y)/324.f+p.z*p.z/100.f;
    if(q<1.1f&&q>1.e-9f)v=v+p*(sqrtf(1.1f/q)-1.f);
    v=v+n*std::max(0.f,h-n.dot(v));
}
struct Body{
    int m,n,base;
    const Poly* face;
    const V *wanted,*start;
    V *x,plane;
    float height;
    std::vector<Range> boxes;
    std::vector<Wall> walls;
    std::vector<Link> links;
    std::vector<V> scratch;
    void separate(int u,int v){
        const Poly &A=face[u],&B=face[v];
        for(auto a:A.i)for(auto b:B.i)if(a==b)return;
        V a[4],b[4],q={0,0,0};
        for(int i=0;i<4;++i){
            a[i]=x[A.i[i]];b[i]=x[B.i[i]];q=q+(b[i]-a[i]);
        }
        float best=-1.e20f;V split={0,0,0};
        auto consider=[&](V d)->bool{
            float len=d.dot(d);if(len<1.e-12f)return false;
            d=d*((d.dot(q)>0.f?1.f:-1.f)/sqrtf(len));
            float amax=std::max(std::max(d.dot(a[0]),d.dot(a[1])),std::max(d.dot(a[2]),d.dot(a[3])));
            float bmin=std::min(std::min(d.dot(b[0]),d.dot(b[1])),std::min(d.dot(b[2]),d.dot(b[3])));
            float sep=bmin-amax;
            if(sep>best){best=sep;split=d;}
            return best>.93f;
        };
        if(consider(q))return;
        V na=(a[2]-a[0]).cross(a[3]-a[1]),nb=(b[2]-b[0]).cross(b[3]-b[1]);
        if(consider(na)||consider(nb))return;
        // The separating axis of two convex patches may be normal to an
        // edge on each. Coplanar patches need the edge-in-plane tests too.
        for(int i=0;i<4;++i){
            V da=a[(i+1)&3]-a[i],db=b[(i+1)&3]-b[i];
            if(consider(da.cross(na))||consider(db.cross(nb)))return;
            for(int j=0;j<4;++j)if(consider(da.cross(b[(j+1)&3]-b[j])))return;
        }
        if(best<-.24f||best>.934f)return;
        float target=std::min(.411f,std::max(.061f,best+.09f));
        for(int i=0;i<4;++i)for(int j=0;j<4;++j){
            if(split.dot(b[j]-a[i])<1.01f)walls.push_back({A.i[i],B.i[j],split,target});
        }
    }
    void visit(int i,int j){
        if(boxes[i].a.x>5999.f||boxes[j].a.x>5999.f||!boxes[i].near(boxes[j],.924f))return;
        if(i>=base){
            if(i!=j&&i-base<m&&j-base<m)separate(i-base,j-base);
            return;
        }
        visit(2*i,2*j);
        visit(2*i,2*j+1);
        if(i!=j)visit(2*i+1,2*j);
        visit(2*i+1,2*j+1);
    }
    void detect(){
        walls.clear();
        for(int j=0;j<m;++j){
            auto &q=boxes[base+j];
            q.a=q.b=x[face[j].i[0]];
            for(int k=1;k<4;++k)q.visit(x[face[j].i[k]]);
        }
        for(int j=base-1;j>0;--j){
            auto &q=boxes[j];q=boxes[2*j];
            q.visit(boxes[2*j+1].a);q.visit(boxes[2*j+1].b);
        }
        visit(1,1);
    }
    void solve(int steps,float attach,float pad){
        base=1;while(base<m)base*=2;
        boxes.resize(base*2,Range{{6000,6000,6000},{6000,6000,6000}});
        walls.reserve(4500);scratch.resize(n);
        for(int i=0;i<n;++i)x[i]=start[i];
        for(int k=0;k<steps;++k){
            // Small increments keep the direction of the discrete contacts.
            detect();
            float a=std::min(1.f,1.32f*(k+1.f)/steps);
            float move=std::clamp((steps-k)*.032f,.026f,.356f);
            for(int i=0;i<n;++i){
                scratch[i]=x[i];
                V p=start[i]*(1.f-a)+wanted[i]*a;
                x[i]=x[i]+((p-x[i])*attach).clamp(move);
            }
            for(int iter=0;iter<3;++iter){
                for(auto &t:links){
                    V d=x[t.b]-x[t.a];float len=d.len();
                    if(len<1.e-7f)continue;
                    V r=d*((1.f-t.rest/len)*t.w*.5f);
                    x[t.a]=x[t.a]+r;x[t.b]=x[t.b]-r;
                }
                for(auto &t:walls){
                    float dist=t.n.dot(x[t.b]-x[t.a]);
                    if(dist<t.offset){
                        V r=t.n*((t.offset-dist)*.496f);
                        x[t.a]=x[t.a]-r;x[t.b]=x[t.b]+r;
                    }
                }
                for(int i=0;i<n;++i)obstacles(x[i],plane,height,pad);
            }
            for(int i=0;i<n;++i)x[i]=scratch[i]+(x[i]-scratch[i]).clamp(.463f);
        }
    }
};
extern "C" __declspec(dllexport)
void fit_rubber(int count,int n,int m,const Poly* f,int edgecount,const Constraint* edges,
        const V* old,const V* seed,const V* targets,const float* table,int steps,float attach,float pad,int threads,V* positions){
#pragma omp parallel for num_threads(threads) schedule(dynamic,1)
    for(int t=0;t<count;++t){
        Body obj;
        obj.m=m;obj.n=n;obj.face=f;
        obj.x=positions+t*n;obj.start=seed+t*n;obj.wanted=targets+t*n;
        const float *p=table+t*4;obj.plane={p[0],p[1],p[2]};obj.height=p[3];
        obj.links.reserve(edgecount);
        for(int j=0;j<edgecount;++j){
            const Constraint &e=edges[j];
            float r=(old[t*n+e.b]-old[t*n+e.a]).len()*e.ratio;
            obj.links.push_back({e.a,e.b,r,e.stiffness});
        }
        obj.solve(steps,attach,pad);
    }
}
