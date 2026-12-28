"""Move the front ribbing and pocket with the changing torso pitch in C04."""
import numpy as np

def ease(v,x,y):
    u=np.clip((v-x)/(y-x),0.,1.)
    return u*u*(3.-2.*u)
def bias(co,raise_by):
    x,y,z=np.moveaxis(co,-1,0)
    slope=ease(y,.133,-.077)
    rise=raise_by*(.41+.59*slope)
    b=ease(z,.255,.013)
    top=ease(abs(x),.12,.17)
    angle=ease(y,.047,-.046)
    wrinkle=np.sin(34*x-2.17*np.cos(54*z))
    y-=raise_by*b*(.054+.030*wrinkle)*angle
    x+=.081*x*ease(z,.076,.008)*ease(np.abs(x),.10,.167)*ease(y,-.132,-.049)
    z+=rise*b+raise_by*.064*top*ease(z,.186,.022)*angle
    return co
