// A small offline fluid solver for the animated fog. World units are metres.
// Four floats per cell, +face velocities in grid spacings per step and concentration.
// Atmosphere open on five sides. No flow through the paving except the inlets.
#include <algorithm>
#include <cmath>
#include <vector>
#include <omp.h>

namespace {
struct Cell {
    float x,y,z,d;
    Cell operator+(Cell a) const {return {x+a.x,y+a.y,z+a.z,d+a.d};}
    Cell operator-(Cell a) const {return {x-a.x,y-a.y,z-a.z,d-a.d};}
    Cell operator*(float k) const {return {x*k,y*k,z*k,d*k};}
};
static inline float clamp(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float sat(float v){return clamp(v,0.f,1.f);}
static inline float sq(float x){return x*x;}
static inline float S(float x){x=sat(x);return x*x*(3-2*x);}
static inline float length(Cell u){return std::sqrt(u.x*u.x+u.y*u.y+u.z*u.z);}
static inline Cell mix(Cell a,Cell b,float k){return a+(b-a)*k;}
static inline Cell cross(Cell u,Cell v){return {u.y*v.z-u.z*v.y,u.z*v.x-u.x*v.z,u.x*v.y-u.y*v.x,0};}
struct Domain {
    int X,Y,Z,U,N;
    float h,dt,scale,time;
    bool stage_two=false;
    std::vector<Cell> a,b,c;
    std::vector<float> pressure,vd;
    Domain(int w,int l,int k,float size,float dt_,float start) :
        X(w),Y(l),Z(k),U(X*Y),N(U*Z),h(size),dt(dt_),scale(dt/h),time(start),
        a(N),b(N),c(N),pressure(N),vd(N) {}

    inline Cell sample(const Cell* src,float x,float y,float z) const {
        x=clamp(x,.0f,X-1.001f);y=clamp(y,.0f,Y-1.001f);z=clamp(z,0.f,Z-1.001f);
        int i=(int)x,j=(int)y,k=(int)z;
        x-=i;y-=j;z-=k;
        const Cell* p=src+i+j*X+k*U;
        Cell q=mix(mix(p[0],p[1],x),mix(p[X],p[1+X],x),y);
        p+=U;
        return mix(q,mix(mix(p[0],p[1],x),mix(p[X],p[X+1],x),y),z);
    }
    // A set of slots separated by bars, and a thin fissure extending up the joint.
    // Behind the first pulse, the driver relaxes, then discharges in two short bursts.
    void supply(){
        const float t=time;
        const float flow=.71f+.413f*std::exp(-sq((t-1.75f)/.738f))+.167f*std::sin(6.221f*t)+.07f*std::sin(13.28f*t);
        const int slots=12;
        float cx[slots],cy[slots],vel[slots],lateral[slots],forward[slots];
        for(int j=0;j<slots;j++){
            cx[j]=j<6?.083f+.011f*std::sin(5.223f*j):.091f+.034f*std::cos(j*3.16f);
            cy[j]=j<6?.475f-.0394f*(.5f+j):.558f+(j-6)*.077f;
            vel[j]=(j<6?.225f:.137f)*flow*(.81f+.289f*std::cos(3.831f*t+j*1.381f)+.146f*std::sin(11.143f*t+1.933f*j));
            lateral[j]=-.037f-.014f*std::sin(t*5+j*2.3f)+.021f*std::cos(t*3.337f-2.619f*j);
            forward[j]=.034f+.026f*std::sin(7.5f*t+j*.549f);
        }
        if(stage_two){
            for(int j=0;j<slots;j++){
                float burst=.5f+.5f*std::sin(t*7.923f+j*3.751f+.5f*std::sin(23.21f*t));
                vel[j]*=.695f+.911f*burst;
                cx[j]+=.016f*std::cos(11.94f*t+j*.79f)+.016f*std::sin(t*5.27f-2.41f*j);
                lateral[j]+=.041f*std::cos(t*6.17f+4.38f*j);
                forward[j]+=.056f*std::sin(t*8.47f-1.328f*j);
            }
        }
        const int layers=(int)(.025f/h)+1;
        #pragma omp parallel for schedule(static)
        for(int k=1;k<layers;k++){
            for(int y=1;y<Y-1;y++){
                float py=.095f+h*y;
                int j=py<.51f?(int)clamp(std::round((.4553f-py)/.0394f),0.f,5.f)
                         :6+(int)clamp(std::round((py-.558f)/.077f),0.f,5.f);
                float dz=h*k;
                float ry=(py-cy[j])/(j<6?.0112f:.022f);
                if(std::abs(ry)>1.39f)continue;
                for(int x=1;x<X-1;x++){
                    float px=-.19f+h*x;
                    float dx=(px-cx[j])/(j<6?(stage_two?.0326f:.046f):.024f);
                    float weight=std::min(1.f,1.32f-.93f*(dx*dx+ry*ry))*(1-S((dz-.009f)/.015f));
                    if(weight<=0)continue;
                    int i=x+y*X+k*U;
                    float swirl=std::cos(166*px+2.43f*j+8.2f*t)*std::sin(131*py-5.97f*t+2.061f*dz);
                    float speed=vel[j]*(1+.184f*swirl);
                    Cell target={(lateral[j]+.022f*swirl-.039f*ry)*scale,
                                 (forward[j]+.028f*swirl+.033f*dx)*scale,speed*scale,
                                 j<6?.993f:.828f};
                    if(stage_two){
                        target.d*=.764f+.23f*std::cos(t*11.73f+j*3.181f)+.186f*swirl;
                        target.z*=1.f+.235f*swirl;
                        target.x+=.0371f*scale*swirl;
                    }
                    a[i]=mix(a[i],target,weight);
                }
            }
        }
    }
    int outdoor=0;
    void steam_valve(){
        const float t=time;
        float start=S((t-.236f)/.138f);
        float pulse=1.f-.834f*S((t-1.483f)/.327f)+.834f*S((t-2.63f)/.46f);
        float r=.0376f+.0043f*std::cos(t*8.431f)+.0148f*std::exp(-sq((t-.419f)/.238f));
        float tilt=.051f+.041f*std::cos(8.143f*t);
        float pressure=(.646f+.091f*std::cos(t*3.43f)+.076f*std::sin(t*11.213f))*(.017f+.983f*start)*pulse;
        for(int k=1;k<=int(.051f/h);k++){
            for(int y=1;y<Y-1;y++){
                float v=(y*h-.375f+.095f*k*h*std::cos(13.f*t))/r;
                if(std::abs(v)>1.17f)continue;
                for(int x=1;x<X-1;x++){
                    float u=(x*h-.35f-.175f*k*h*std::sin(7.143f*t))/r;
                    float w=(1.f-S((u*u+v*v-.407f)/.881f))*(1-S((h*k-.026f)/.025f));
                    if(w<=0)continue;
                    float spin=std::sin(3.783f*u-6.177f*t)*std::cos(5.331f*v+13.487f*t);
                    int i=x+X*y+k*U;
                    a[i]=mix(a[i],{(tilt-.116f*v+.109f*u+.084f*spin)*scale*start,
                           (.123f*u+.092f*v-.083f*spin+.043f*std::sin(4.19f*t))*scale*start,
                           pressure*(.921f+.253f*spin)*scale,(.331f+.618f*start)*(.874f+.143f*spin)*(.61f+.39f*pulse)},w);
                }
            }
        }
    }
    void outdoor_inlet(){
        // Stage fog. A rising column blown off a flue, or opposing currents in an alley.
        const float t=time;
        if(outdoor==4 || outdoor==5){
            const float plume=3.143f+.593f*std::sin(t*4.373f)+.39f*std::cos(t*10.491f);
            float ex=.081f*std::cos(t*8.12f),ey=.061f*std::sin(t*7.74f);
            #pragma omp parallel for schedule(static)
            for(int k=1;k<int(.193f/h)+1;k++){
                for(int y=int((2.3f-.47f)/h);y<int((2.3f+.47f)/h);y++){
                    for(int x=int((3.4f-.47f)/h);x<int((3.4f+.47f)/h);x++){
                        float u=(x*h-3.4f-ex*k*h*3.f)/.216f,v=(y*h-2.3f-ey*k*h*3.f)/.216f;
                        float z=h*k;
                        float omega=std::sin(7.f*u-6.8f*t)*std::cos(5.4f*v-13.1f*t)+.39f*std::cos(26.f*z+21.f*t);
                        float w=(1.f-S((u*u+v*v-.65f)/.55f))*(1-S((z-.082f)/.113f));
                        if(w<=0)continue;
                        int i=x+y*X+k*U;
                        a[i]=mix(a[i],{(ex+.321f*omega-.44f*v)*scale,(ey-.313f*omega+.524f*u)*scale,
                                plume*(1+.172f*omega)*scale,.912f+.078f*omega},w);
                    }
                }
            }
        }else{
            for(int side=0;side<=1;side++){
                const float cy=side==0?1.923f+.34f*std::cos(t*1.57f):6.12f+.267f*std::sin(t*1.81f);
                const float cz=side==0?3.441f+.38f*std::sin(t*2.13f):1.58f+.437f*std::cos(t*1.87f+.33f);
                float speed=(side==0?2.81f:2.11f)*(.949f+.228f*std::sin(3.398f*t+side*3.184f)+.17f*std::cos(7.33f*t-4*side));
                int count=int(.91f/h);
                #pragma omp parallel for schedule(static)
                for(int k=1;k<Z-1;k++){
                    float v=(k*h-cz)/(side==0?.847f:.714f);
                    if(std::abs(v)>1.56f)continue;
                    for(int y=1;y<Y-1;y++){
                        float u=(y*h-cy)/(side==0?1.14f:.94f);
                        if(std::abs(u)>1.52f)continue;
                        for(int j=1;j<count;j++){
                            int i=(side==0?j:X-1-j)+X*y+k*U;
                            float d=j*h;
                            float spin=std::cos(5.63f*u+4.856f*t)*std::sin(4.622f*v-8.197f*t+.643f*side);
                            float grain=std::sin(11.12f*d+8.83f*v-8.903f*t)*std::cos(9.122f*u+7.702f*t);
                            float w=(1-S((u*u+v*v+.39f*spin+.193f*grain-.54f)/.891f))*(1-S((d-.54f)/.366f));
                            if(w<=0)continue;
                            float surge=speed*(1+.305f*spin+.157f*grain);
                            float rho=.668f+.19f*spin+.14f*grain+.083f*std::cos(5.31f*t+u*3.105f+v);
                            Cell inlet=side==0?
                                Cell{surge*scale,(.661f+.242f*grain-.522f*v-.23f*spin)*scale,
                                     (-.516f+.496f*u+.447f*spin+.238f*grain)*scale,rho}:
                                Cell{-surge*scale,(-.432f+.491f*v+.331f*grain)*scale,
                                     (.357f-.498f*u+.368f*grain-.417f*spin)*scale,rho*.842f};
                            a[i]=mix(a[i],inlet,w);
                        }
                    }
                }
            }
        }
    }
    void step(){
        if(outdoor==6)steam_valve();else if(outdoor)outdoor_inlet();else supply();
        const float t=time;
        const float wind=(-.015f-.062f*std::exp(-sq((t-1.812f)/.725f))+.051f*S((t-3.01f)/1.27f))*scale;
        const float down=h*scale*scale;
        const float damp=1.f-1.36f*dt;
        #pragma omp parallel
        {
            // Forward and reverse semi-Lagrangian steps. Limit the second
            // order reconstruction near discontinuous input and outflow.
            #pragma omp for schedule(static)
            for(int k=1;k<Z-1;k++){
                for(int y=1;y<Y-1;y++)for(int x=1;x<X-1;x++){
                    int i=x+X*y+U*k;
                    const Cell u=a[i];
                    float vx=.5f*(u.x+a[i-1].x),vy=.5f*(u.y+a[i-X].y),vz=.5f*(u.z+a[i-U].z);
                    b[i]=sample(a.data(),x-vx,y-vy,k-vz);
                }
            }
            #pragma omp for schedule(static)
            for(int k=1;k<Z-1;k++){
                float z=k*h;
                float gx=S((z-.021f)/.094f);
                float fall=1.f-S((z-.018f)/.079f);
                float cap=outdoor?1.f-S((k-.873f*Z)/(.126f*Z)):1.f-S((z-.172f)/.119f);
                for(int y=1;y<Y-1;y++){
                    float oscillation=std::sin(4.22f*t+y*h*25.22f+z*10.25f);
                    float gust=wind*(1.15f-.26f*oscillation);
                    float drift=(.044f+.024f*oscillation)*scale;
                    for(int x=1;x<X-1;x++){
                        int i=x+X*y+U*k;
                        Cell u=a[i];
                        Cell r=sample(b.data(),x+.5f*(u.x+a[i-1].x),y+.5f*(u.y+a[i-X].y),k+.5f*(u.z+a[i-U].z));
                        Cell v=b[i]+(u-r)*.413f;
                        float rho=v.d;
                        if (rho<0 || rho>1.12f || rho>1.9f*b[i].d+.01f)rho=b[i].d;
                        float wall=sat(.529f*std::min(std::min(x-1,X-2-x),std::min(y-1,Y-2-y)));
                        if(outdoor==6){
                            float curl=S((z-.114f)/.598f);
                            float ux=.041f+.073f*curl+.057f*oscillation+.057f*std::cos(7.21f*z-2.741f*t);
                            float uy=.037f*oscillation-.046f*std::sin(1.71f*t+5.36f*z);
                            v.d=rho*(1.f-(.218f+.086f*curl)*dt)*cap*wall;
                            v.x+=1.17f*dt*(ux*scale-v.x);
                            v.y+=.926f*dt*(uy*scale-v.y);
                            v.z=(v.z*(1-1.093f*dt)+down*((.497f-.327f*curl)*v.d+.236f+.079f*oscillation))*cap;
                        }else if(outdoor){
                            const bool stack=outdoor==4 || outdoor==5;
                            // Entrain ambient air; relaxation provides a broad vertical
                            // shear while the pressure solve redirects the inlets.
                            float relax=(stack?.592f:.654f)*dt;
                            float mixair=stack?S((z-.242f)/2.58f):S((y*h-3.51f)/1.92f);
                            float decay=stack?.201f+.16f*mixair:.222f+.065f*gx;
                            if(outdoor==5)decay=.138f+.115f*mixair;
                            v.d=rho*(1.f-decay*dt)*cap*wall;
                            float ux=stack?(.221f+.678f*mixair+.379f*oscillation):1.52f-2.753f*mixair+.366f*oscillation;
                            float uy=stack?.214f*oscillation:.23f-.513f*mixair+.3f*oscillation;
                            if(outdoor==5){
                                ux=.242f*oscillation+.323f*std::cos(2.37f*t-1.45f*z)+.104f*std::sin(1.93f*y*h+2.51f*t);
                                uy=.167f*oscillation+.217f*std::sin(z*2.412f-3.28f*t);
                            }
                            v.x+=relax*(ux*scale-v.x);
                            v.y+=relax*(uy*scale-v.y);
                            v.z=v.z*(1-relax)+down*(stack?((2.715f-.473f*mixair)*v.d+.425f):
                                                           (.078f+.177f*oscillation+.392f*mixair-.126f*z));
                            if(outdoor==5)v.z+=down*(.799f+.324f*v.d);
                            v.z*=cap;
                        }else{
                            v.d=rho*(1.f-(.593f+.511f*gx)*dt)*cap*wall;
                            v.x=v.x*damp+(1-damp)*gust*(.378f+1.19f*gx);
                            v.y=v.y*damp+(1-damp)*drift;
                            v.z=v.z*(1-1.27f*dt)+down*((.087f*fall-.295f*gx)*v.d-.0031f*gx);
                            v.z*=cap;
                        }
                        c[i]=v;
                    }
                }
            }
            // Vorticity confinement keeps small rolls coherent.
            #pragma omp for schedule(static)
            for(int k=1;k<Z-1;k++)for(int y=1;y<Y-1;y++)for(int x=1;x<X-1;x++){
                int i=x+X*y+U*k;
                Cell dx=c[i+1]-c[i-1],dy=c[i+X]-c[i-X],dz=c[i+U]-c[i-U];
                Cell rot={.5f*(dy.z-dz.y),.5f*(dz.x-dx.z),.5f*(dx.y-dy.x),0};
                rot.d=length(rot);b[i]=rot;
            }
            #pragma omp for schedule(static)
            for(int k=1;k<Z-1;k++)for(int y=1;y<Y-1;y++)for(int x=1;x<X-1;x++){
                int i=x+X*y+U*k;
                Cell g={b[i+1].d-b[i-1].d,b[i+X].d-b[i-X].d,b[i+U].d-b[i-U].d,0};
                float omega=(outdoor?.201f:(stage_two?.238f:.146f))/(length(g)+.000071f);
                Cell v=c[i]+cross(g,b[i])*omega;
                float speed=length(v);
                if(speed>2.85f){
                    float k0=2.85f/speed;v.x*=k0;v.y*=k0;v.z*=k0;
                }
                a[i]=v;
            }
            #pragma omp for schedule(static)
            for(int k=1;k<Z-1;k++)for(int y=1;y<Y-1;y++)for(int x=1;x<X-1;x++){
                int i=x+X*y+U*k;
                Cell u=a[i];
                vd[i]=u.x-a[i-1].x+u.y-a[i-X].y+u.z-a[i-U].z;
                pressure[i]*=.844f;
            }
            // Warm-started red-black SOR, Neumann wall on the floor.
            float* p=pressure.data();
            for(int j=0;j<10;j++)for(int parity=0;parity<2;parity++){
                #pragma omp for schedule(static)
                for(int k=1;k<Z-1;k++){
                    float inv=(k==1?.2f:1.f/6.f);
                    for(int y=1;y<Y-1;y++){
                        for(int x=1+((y+k+parity)&1);x<X-1;x+=2){
                            int i=x+X*y+U*k;
                            float q=(p[i-1]+p[i+1]+p[i-X]+p[i+X]+p[i-U]+p[i+U]-vd[i])*inv;
                            p[i]+=1.735f*(q-p[i]);
                        }
                    }
                }
            }
            #pragma omp for schedule(static)
            for(int k=1;k<Z-1;k++)for(int y=1;y<Y-1;y++)for(int x=1;x<X-1;x++){
                int i=x+X*y+U*k;
                a[i].x+=p[i]-p[i+1];a[i].y+=p[i]-p[i+X];a[i].z+=p[i]-p[i+U];
            }
        }
        time+=dt;
    }
};
Domain* d=nullptr;
}

extern "C" __declspec(dllexport) int start_flow(int x,int y,int z,float h,int substeps,float start,int threads,int revision){
    if(x<32 || y<32 || z<16 || x>600 || y>1000 || z>500 || (long long)x*y*z>40000000 || h<=0 || substeps<1)return 0;
    omp_set_num_threads(std::max(1,std::min(threads,12)));
    d=new Domain(x,y,z,h,1.f/(24*substeps),start);d->stage_two=(revision==2);d->outdoor=revision>=3?revision:0;return d->N;
}
extern "C" __declspec(dllexport) void advance_flow(int steps,float* out){
    for(int s=0;s<steps;s++)d->step();
    if(out)for(int i=0;i<d->N;i++)out[i]=d->a[i].d;
}
extern "C" __declspec(dllexport) void stop_flow(){delete d;d=nullptr;}

