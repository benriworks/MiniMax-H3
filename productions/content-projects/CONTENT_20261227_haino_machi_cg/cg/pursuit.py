"""Shots 5-12. Keep modules local so old scenes can reopen independently."""
def pursuit(n):
    if n==5:from breach import breach as act
    elif n==6:from breach import pickup as act
    elif n==7:from close_roof import glance as act
    elif n==8:from hands_up import parley as act
    elif n==9:from sling import shoulder_load as act
    elif n==10:from last_step import dash as act
    elif n==11:from plunge import launch as act
    elif n==12:from ram_air import deploy as act
    else:raise ValueError(n)
    return act()
