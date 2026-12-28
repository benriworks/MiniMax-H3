import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from portrait import *
from renderlib import *
arg=sys.argv[sys.argv.index('--')+1:]
s=Set.start({'nagi':7,'doctor':28,'anchor':19}[arg[1]])
cast=Head(arg[1],mask='mask' in arg)
sky('9fb5cb',.54)
area('Key',(-.38,-.45,.54),(0,0,.025),'ffddb8',8,.44)
area('Edge',(.28,.19,.25),(0,0,.06),'c8eaff',13,.28)
area('Bounce',(.5,-.61,.03),(0,0,.035),'cde9ff',4,.66)
box('Wall',(0,1,0),(3,.1,3),'4f696f')
lathe('Neck',[(-.31,.08),(-.12,.057),(-.025,.042),(.01,.039)],cast.sk)
ball('Hoodie',(0,0,-.217),(.22,.12,.116),'323840')
camera((0,-.62,.04),(0,0,.01),34,fstop=0)
for f in (1,24,48,72,96,120):
    put(cast.root,f,rot=(0,0,{1:0,24:35,48:82,72:-10,96:-24,120:0}[f]))
    cast.expression(f,blink=1 if f==72 else 0,jaw=1 if f==96 else .24,look=(-10 if f==24 else 0,0),closed=1 if f==120 else 0)
configure(s,int(arg[2]),int(arg[3]),arg[4])
still(s,[1,24,48,72,96,120],DAILY/arg[0])
