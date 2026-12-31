"""Eleven 12-frame chapter marks. Each arrives on the next chapter's month bar."""
from visual import *
def change(previous,month,k):
    p=k/11
    im=back(0).copy()
    q=ease((k-7)/4)
    c=CORAL if month in (2,4,7,10,12) else MINT
    for sign in [-1,1]:
        u=(k+1)/12
        if month==2:
            for j in [-1,1]:
                x=960+sign*870*(1-1.45*u)
                y=530+j*(275-450*u)
                ln(im,[(960+sign*900,530+j*300),(x,y)],MINT if j>0 else CORAL,9)
                dot(im,x,y,24,WHITE)
        elif month==3:
            x=round(960+sign*(810-395*ease(u)))
            y=round(505+sign*(190-200*u))
            box(im,(x-93,y-131,x+93,y+131),MINT,18)
            for j in range(5):ln(im,[(x-61,y-73+36*j),(x+49,y-73+36*j)],INK,9)
        elif month==4:
            x=960+sign*(820-349*ease(u))
            ln(im,[(x-194*sign,212),(x,212),(x,843),(x-194*sign,843)],CORAL,19)
        elif month==5:
            y=554+sign*172
            ln(im,[(960+sign*825,y),(960+sign*(825-1650*ease(u)),y)],MINT,15)
        elif month==6:
            for j in range(38):
                yy=15+117*math.sin(j*.4-8*u)**4
                x=960+sign*(288+j*16)
                ln(im,[(x,540-yy),(x,540+yy)],MINT,10)
        elif month==7:
            y=516+sign*193
            box(im,(204,y-20,1716,y+20),ACCENT,20)
            box(im,(204,y-20,246+1470*ease(u*(1+.4*sign)),y+20),MINT if sign>0 else CORAL,20)
        elif month==8:
            label(im,960+sign*565,511,f'{round(1200*u*(sign+2)):,}',103,ACCENT if sign<0 else SOFT,900)
        elif month==9:
            x=960+sign*(300+816*u)
            ln(im,[(960+sign*265,533),(x,533)],MINT,6)
            dot(im,x,533,33,WHITE)
        elif month==10:
            for d in [-1,1]:
                x=960+sign*(265+565*u)
                y=537+d*216*u
                ln(im,[(960+sign*230,537),(x,y)],CORAL if d>0 else MINT,12)
                dot(im,x,y,27,WHITE)
        elif month==11:
            x=960+sign*(855-520*ease(u))
            pointer(im,x,470+sign*98,BLUE if sign>0 else MINT,1.62)
        else:
            x=960+sign*(838-404*ease(u))
            box(im,(x-159,441,x+159,622),CORAL if sign>0 else MINT,36)
            label(im,x,532,'Work' if sign>0 else 'Chat',78,INK,890)
    if q:im=Image.blend(im,back(0),q)
    x=round(960+(310+(month-1)*126-960)*q)
    y=round(529+(64-529)*q)
    scale=(.3+.7*ease((k-1)/5))*(1-q)
    if k>=2:
        size=round(35+177*scale)
        label(im,x,y,str(month)+'月',size,c,900)
    if k<=3:
        r=(k+1)/4
        w=round(1920*(1-.27*r))
        h=round(1080*(1-.27*r))
        pic=previous.resize((w,h),Image.Resampling.BILINEAR)
        bg=back(0).copy()
        bg.paste(pic,((1920-w)//2,(1080-h)//2))
        im=Image.blend(bg,im,r)
    return im
if __name__=='__main__':
    preview=Image.new('RGB',(4*300,11*171))
    for m in range(2,13):
        for k in range(12):
            im=change(back(0),m,k)
            if k in [1,4,7,9]:preview.paste(im.resize((297,167)),([1,4,7,9].index(k)*300,(m-2)*171))
    preview.save(FR/'bridges.jpg',quality=90)
