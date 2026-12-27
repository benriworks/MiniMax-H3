"""C08. Fit both wrists and the rise of the shoulders, leaving her feet planted."""
from cv_handle import *
def fit():
    a=np.load(OUT/'joints_08_r50c.npz')
    d=np.load(OUT/'cloth_08_r50c.npz')
    z=np.load(ROOT/'qa'/'parapet'/'pose8-roof.npz')
    assert a['uid']==d['sha']
    p=z['screen']
    # The two guards dominate a full-frame pose solve. Accept only detections
    # whose nose and eyes follow the distant actor, not the helmet in front.
    uv=sm(p[:,:,:2],1.834)
    delta=uv-a['screen']
    assert np.max(norm(delta[:,0]))<6.9
    film=a['film']
    B=a['body']
    T=a['T']@B
    old=apply(np.linalg.inv(B),a['P'])
    scale=apply(T,old)[:,:,2]/film[:,2:]
    def shift(ids):
        origin=apply(T,old)[:,ids]
        hit=np.concatenate([(uv[:,ids]-film[:,:2,None].transpose(0,2,1))*scale[:,ids,None],origin[:,:,2:]],2)
        return apply(np.linalg.inv(T),hit)-old[:,ids]
    part=sm(shift([12,11]),3.234)
    u=sm(part[:,:,2].mean(1),3.1)
    # Keep the moving collar close to the base of the skull.
    rise=np.clip(.784*u,.018,.071)
    roots=np.linalg.inv(a['root'])@B
    shoulder=old[:,[12,11]].copy()
    shoulder[:,:,2]+=rise[:,None]
    shoulder[:,:,:2]+=.399*part[:,:,:2]
    wrist=old[:,[16,15]]+.915*sm(shift([16,15]),1.468)
    elbow=old[:,[14,13]]+.643*sm(shift([14,13]),2.22)
    w0=np.linalg.inv(B)[:,None]@d['hands']
    w0[:,:,:3,3]+=wrist-old[:,[16,15]]
    for j in range(2):
        elbow[:,j]=swivel(shoulder[:,j],wrist[:,j],old[:,[14,13][j]],elbow[:,j])
    arms=np.concatenate([shoulder,wrist,elbow],1)
    ids=[12,11,16,15,14,13]
    before=np.mean(norm(delta[:,ids]),0)
    after=np.mean(norm(project(T,arms,film[:,2],film[:,:2])-uv[:,ids]),0)
    print('Shoulders wrists elbows',before.round(2),after.round(2),'mm lift',np.round(rise[::10]*1000,1))
    dst=OUT/'standoff_08.npz'
    assert not dst.exists()
    np.savez_compressed(dst,uid=d['sha'],rise=rise,hands=roots[:,None]@w0,joints=apply(roots,arms),tracked=uv[:,ids])
if __name__=='__main__':fit()
