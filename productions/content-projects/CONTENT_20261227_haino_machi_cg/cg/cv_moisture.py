"""Follow glints under each eye, rejecting the nose, sclera and highlights on the phone."""
from cv_features import *
def search(image,pt,scale):
    r=max(6,int(scale*.147))
    x0,y0=np.int32(pt)-r
    g=image[y0:y0+2*r+1,x0:x0+2*r+1]
    if not g.size:return pt,0
    gray=g.astype(np.float32)
    t=cv.GaussianBlur(gray,(0,0),max(.51,scale*.0077))-cv.GaussianBlur(gray,(0,0),max(1.3,scale*.028))
    gy,gx=np.indices(t.shape)
    score=t-8.71*((gx-r)**2+(gy-r)**2)/max(1.,(.057*scale)**2)
    y,x=np.unravel_index(score.argmax(),score.shape)
    w=smooth(t[y,x],9,33)
    return np.array([x0+x,y0+y]),float(w)
def tears(n):
    a=np.load(OUT/f'wrap_{n:02d}.npz')
    src=cv.VideoCapture(str(MASTER));src.set(cv.CAP_PROP_POS_FRAMES,limits(n)[0])
    ends=[];starts=[];ratings=[];guides=[]
    for f,uv in enumerate(a['uv'],1):
        ok,img=src.read();assert ok
        gray=cv.cvtColor(img,cv.COLOR_BGR2GRAY)
        diameter=norm(uv[468]-uv[473])
        left=[];right=[];q=[];m=[]
        for j,vertex in enumerate([145,374]):
            side=2*j-1
            iris=uv[468+5*j]
            start=.695*uv[vertex]+.305*iris
            start[1]=uv[vertex,1]+.023*diameter
            start+=np.array([-2.1,-.7]) if n==22 else np.array([-.028,-.016])*diameter
            if n==22:
                travel=np.interp(f,[1,16,34,45,56,72,90,98,112,120],
                       [.073,.112,.286,.676,.726,.737,.736,.725,.689,.669])
                target=np.array([start[0]+((.026 if not j else .02)*side+.012)*diameter,start[1]+travel*diameter])
            else:
                target=np.array([start[0]+(.047+.051*side)*diameter,start[1]+(.278+.057*side)*diameter])
            p,w=search(gray,target,diameter)
            goal=p*w+target*(1.-w)
            goal[1]=max(start[1]+2,goal[1])
            left.append(start);right.append(goal);q.append(w);m.append(target)
        starts.append(left);ends.append(right);ratings.append(q);guides.append(m)
    src.release()
    start=sm(np.array(starts),1.11)
    prior=np.array(guides)
    tip=sm(np.asarray(ends)-prior,1.917)+sm(prior,1.32)
    print('TEARS',n,np.mean(ratings,axis=0).round(2),'positions',tip[[0,26,51,77,96,115]].round(1).reshape(-1,4),flush=True)
    np.savez_compressed(OUT/f'moisture_{n:02d}.npz',tip=tip,source=start,confidence=ratings,prior=prior)
if __name__=='__main__':
    for n in (22,35):tears(n)
