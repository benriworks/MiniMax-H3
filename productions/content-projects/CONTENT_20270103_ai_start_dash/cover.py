"""9:16 poster, using the story's characters, pixel landscape and palette."""
from art import *
def cover():
    im=base(0).copy()
    sky=game.scene('win',.40)
    im.paste(sky,(0,0))
    d=ImageDraw.Draw(im)
    a=actors.sample('male-nod',83,.67).crop((174,260,582,968)).resize((563,977),RZ.LANCZOS)
    b=actors.sample('female-guide',12,.56).crop((159,244,601,1012)).resize((564,978),RZ.LANCZOS)
    im.paste(a,(0,932));im.paste(b,(522,932))
    im.paste(base(0).crop((0,1752,W,H)),(0,1752))
    d.polygon([(0,592),(W,523),(W,1083),(0,1169)],INK)
    d.polygon([(0,550),(W,493),(W,562),(0,619)],SUN)
    d.polygon([(0,1105),(W,1017),(W,1037),(0,1127)],CYAN)
    paste(im,tag("AIで",126),524,622)
    paste(im,resize(head(True),983),538,827)
    text(im,530,977,'ChatGPT  ×  Claude',57,CYAN,3)
    paste(im,tag('最初の5ステップ',90),521,1717)
    for x,y in [(150,718),(900,643),(995,1331),(437,1296)]:
        star(d,x,y,19,SUN)
    return im
if __name__=='__main__':
    im=cover()
    dest=R/sys.argv[1]/'AI-Start-Dash-thumbnail.jpg'
    with dest.open('xb') as f:im.save(f,'JPEG',quality=96,subsampling=0,optimize=True)
