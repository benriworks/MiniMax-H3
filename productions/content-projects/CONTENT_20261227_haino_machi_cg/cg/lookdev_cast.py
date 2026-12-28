import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from actor import *
from renderlib import *
arg=sys.argv[sys.argv.index('--')+1:]
s=Set.start({'nagi':4,'soldier':6,'anchor':19,'doctor':28}[arg[1]])
A=Actor(arg[1],mask='mask' in arg,hood=True,armed='arm' in arg,pack='pack' in arg)
sky('9fb5cb',.47)
area('Key',(-1.8,-2.6,2.56),(0,0,1.1),'ffddb8',212,2)
area('Edge',(1.9,1.3,2.0),(0,0,1.35),'c8eaff',353,1.9)
area('Bounce',(1.9,-1.71,1.2),(0,0,1.1),'cde9ff',73,2.)
box('Wall',(0,2,0),(8,.1,6),'53696e')
box('Floor',(0,0,-.041),(8,6,.08),'3c5055')
for f in (1,24,48,72,96,120):
    turn={1:0,24:43,48:84,72:148,96:-20,120:12}[f]
    arms=feet=None
    if 'run' in arg:
        feet={-1:((-.101,-.475,.235),(0,0,0)),1:((.116,.483,.297),(58,0,0))}
        arms={-1:((-.24,.372,.941),(110,20,-116),.52),1:((.18,-.473,1.309),(1,80,6),.73)}
    h=0 if 'hood' in arg else 1
    if 'fold' in arg:
        h=(f-1)/119
        grip=A.hood.grip(h)+V((-.035,-.016,0))
        arms={-1:(V((0,0,HIP))+grip,(14,30,60),.64,.17,(-1,0,-.65))}
        turn=0
    A.pose(f,rot=(0,0,turn),arms=arms,feet=feet,torso=(12,0,-8) if 'run' in arg else (0,0,0),hood=h,
           weapon=((-.076,-.281,1.309),(1,0,5)) if 'arm' in arg else None)
A.report()
if 'cu' in arg:camera((.06,-1.53,1.47),(0,0,1.329),37)
else:camera((0,-3.2,1.15),(0,0,.87),33)
configure(s,int(arg[2]),int(arg[3]),arg[4])
still(s,[1,24,48,72,96,120],DAILY/arg[0])
