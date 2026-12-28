"""At the waterworks. Ground plant, split chain link and spent parachute."""
from report import *

def walkway(b,x,ya,yb,z,steel,h=.935):
    b.pipe((x,ya,z+h),(x,yb,z+h),.028,steel)
    b.pipe((x,ya,z+.436*h),(x,yb,z+.436*h),.017,steel)
    for y in np.linspace(ya,yb,ceil(abs(yb-ya)/1.12)+1):b.pipe((x,y,z),(x,y,z+h),.02,steel)

def enter_yard():
    from through_wire import through
    from inlet import perimeter
    perimeter()
    through(jget(SOURCE/'wire.json'),light=False)
