"""Restore the glove padding, molded side of the thumb and finger contact."""
from rubber_grip import *

def mould(seed,name,extra,reserve,depth,stretch,corner=.0):
    source=CAST/f'glove_{seed}.npz'
    output=CAST/f'glove_{name}.npz'
    assert name.isalnum() and not output.exists()
    z=dict(np.load(source))
    a=np.load(CAST/'controller_chemE.npz')
    motion=a['frames']
    M=np.linalg.inv(motion[:,0])@motion[:,1]
    w=z['wrist_change']
    q=(world(M,z['hand'])+w[:,None])*1000.
    t=np.arange(1,121)[:,None]
    time=cyc(t,85.,101.)
    form=cyc(t,26.,60.)*cyc(t,103.,94.)
    x,y,h=q.transpose(2,0,1)
    # Give the thumb clearance at the upper corner, restoring the back of
    # the knuckle while keeping the pad pressed against the side.
    right=cyc(x,24.,38.)*cyc(x,55.,43.)*cyc(h,3.,15.)*cyc(h,32.,20.)
    x+=reserve*right
    h+=.886*reserve*right
    if corner:
        w0=cyc(-x,23.,38.)*cyc(x,-59.,-48.)*cyc(h,5.,16.)*cyc(h,33.,20.)
        f=cyc(t,36.,47.)*cyc(t,65.,53.)
        x-=w0*f*corner;h+=w0*f*corner
    # The pad is compressed on the inside. The looser rubber over the
    # knuckles rounds outward when the glove is closed around the case.
    level=cyc(t,22.,51.)
    rx=cyc(-x,39.9,65.)*cyc(-x,85.,68.)
    side=cyc(y,81.,31.)*cyc(h,64.,4.)
    x-=extra*rx*side*level
    x+=extra*.774*cyc(x,39.21,58.)*cyc(y,69.,8.)*cyc(h,75.,34.)
    # Thicken the heel of the hand along the dorsal surface. The lower
    # hand is left free to flex as the thumb approaches the switch.
    u=cyc(y,89.,45.)*cyc(y,-29.,1.)
    r=cyc(x,-67.,-42.)*cyc(x,50.,26.)
    fall=cyc(h,12.,40.)*cyc(h,88.,68.)
    h-=u*r*fall*form*depth
    y-=form*cyc(h,1.,31.)*cyc(h,85.,73.)*cyc(y,96.,16.)*4.69
    x+=cyc(y,111.,49.)*cyc(h,30.,78.)*cyc(t,14.,36.)*extra*.714*np.tanh((x+19.)*.036)
    # The fingertips now rest against the slightly lower backing plate.
    # Let each distal pad flare a little at the wrapped bottom.
    bottom=cyc(-h,6.,23.)*cyc(-x,15.,26.)*cyc(x,-58.,-24.)
    h+=time*.778*bottom
    low=cyc(-h,17.24,35.)*cyc(x,-55.,-39.)*cyc(x,38.,10.)
    h-=time*low*extra*.851
    x+=time*stretch*cyc(-h,11.,21.)*cyc(x,-28.,14.)*cyc(x,36.,22.)
    # Give the four digits room to read individually without opening the web.
    y+=cyc(y,79.,37.)*cyc(h,46.,.0)*cyc(-x,-28.,7.)*time*(y+11.)*.087
    B=a['table']@np.load(CAST/'controller_pose_lift2.npz')['matrix']
    I=np.linalg.inv(B)
    for k in range(3):
        block(q,[-.17,0.,1.],[38.705,67.5,15.5],.796)
        block(q,[0.,0.,-14.],[36.,63.,3.],.713)
        block(q,[0.,-22.,17.],[33.5,36.,2.],.833)
        block(q,[0.,-27.,21.],[21.,21.,2.],.826)
        capsule(q)
        temp=world(B,q*.001)*1000.
        block(temp,[.0,.0,.0],a['size']*1000.,.644)
        q=world(I,temp*.001)*1000.
    data=world(np.linalg.inv(M),q*.001-w[:,None])
    assert np.isfinite(data).all()
    print('GLOVE',name,'peak offset mm',np.max(np.linalg.norm(data-z['hand'],axis=-1))*1000.)
    z.update(hand=np.float32(data),version=name,before_pad=sha(source),padding=[extra,reserve,depth,stretch,corner])
    np.savez_compressed(output,**z)
if __name__=='__main__':mould(sys.argv[1],sys.argv[2],*map(float,sys.argv[3:]))
