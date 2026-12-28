import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from actor import *
from roof import *
from renderlib import *
arg=sys.argv[sys.argv.index('--')+1:]
s=Set.start(1)
roofs(door='door' in arg)
evening()
A=Actor(hood=True)
for f in (1,2,3):
    p=(8.58,TRACK,START) if f<3 else (2.99,TRACK,0)
    A.pose(f,p,rot=(0,0,-90),torso=(18,0,3),hood=0 if f<3 else 1,head=(-10,0,0))
A.report()
c=camera((0,-5,2),(0,0,0),75,fstop=6.3)
shoot(c,1,(8.78,-6.76,5.92),(5.43,0,.52),99)
shoot(c,2,(3.105,.34,2.484),(-3.615,.596,-.352),65)
shoot(c,3,(.05,TRACK,1.57),(2.99,TRACK,1.073),29)
configure(s,int(arg[1]),int(arg[2]),'gpu')
still(s,[1,2,3],DAILY/arg[0])
