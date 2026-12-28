"""Shots 1–4. A single jump. Shots 2 and 3 use one continuous 10-second camera path."""
from movement import *
from roof import *

def opening(n):
    return {1:leap,2:pov,3:pov,4:uncover}[n]()
def leap():
    roofs()
    evening(power=3.64)
    with group('Nagi • final stride'):
        a=Actor(hood=True,fine=True,wind=.31)
    # Shadow across the safety line. A small source on the skyline separates the dark hood.
    area('Last light',(7.72,3.8,4.2),(7,-1.5,1.8),'ffebcb',79,1.7)
    from launch import launch
    c=camera((8.735,-6.94,5.893),(5.37,0,.319),98.1)
    return launch(a,c,START)

from landing import pov

from uncover import uncover
