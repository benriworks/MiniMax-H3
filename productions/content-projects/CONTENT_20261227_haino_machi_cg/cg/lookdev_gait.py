import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from movement import *
from renderlib import *
arg=sys.argv[sys.argv.index('--')+1:]
s=Set.start(1)
a=Actor('nagi',hood=True,fine=False)
sky('9fb5cb',.58)
area('Key',(-1.8,-2.6,2.56),(0,0,1.1),'ffddb8',212,2)
area('Edge',(1.9,1.3,2.0),(0,0,1.35),'c8eaff',353,1.9)
area('Bounce',(1.9,-1.71,1.2),(0,0,1.1),'cde9ff',73,2.)
box('Wall',(0,2,0),(8,.1,6),'53696e')
box('Floor',(0,0,-.041),(8,6,.08),'3c5055')
for f in range(1,121):
    opt=gait((f-1)/120,'walk' not in arg,1.18 if 'walk' in arg else 2.25,lean=3 if 'walk' in arg else 19)
    if (f-1)%12==0:print(f,'hand',tuple(round(x,2) for x in opt['arms'][1][0]),'foot',tuple(round(x,2) for x in opt['feet'][1][0]))
    a.pose(f,rot=(0,0,-81),head=(-3 if 'walk' in arg else -13,0,0),hood=0 if 'hood' in arg else 1,**opt)
a.report()
camera((0,-3.9,1.388),(0,0,.911),34)
configure(s,288,7,'gpu')
still(s,list(range(1,120,12)),DAILY/arg[0])
