import sys,os
from PIL import Image, ImageDraw, ImageOps, ImageFilter
S,M=sys.argv[1],sys.argv[2]
D=S+'/art/docx/word/media/'; PV=S+'/art/pv/'
def save(src,dst,maxw=1600,q=85):
    im=Image.open(src).convert('RGB'); im.thumbnail((maxw,maxw)); im.save(M+'/assets/'+dst,'WEBP',quality=q)
m={
 'art/cover-title.webp':D+'image35.png','art/starlite-awakened.webp':D+'image36.jpg',
 'art/tarot-ix-hermit.webp':D+'image37.jpg','art/tarot-xviii-luna.webp':D+'image38.jpg','art/tarot-vii-chariot.webp':D+'image44.jpg',
 'art/tarot-xvi-tower.webp':D+'image41.jpg','art/tarot-0-faerie.webp':D+'image43.jpg','art/card-back.webp':D+'image45.jpg',
 'art/night-clerk.webp':D+'image39.jpg','art/room-door-forge.webp':D+'image40.jpg','art/the-detour.webp':D+'image42.jpg',
 'art/lena-voss.webp':D+'image29.jpg','art/marcus-hale.webp':D+'image30.jpg','art/elena-ruiz.webp':D+'image31.jpg',
 'art/derek-cho.webp':D+'image32.jpg','art/calder-voss.webp':D+'image33.jpg','art/m20-character-sheet.webp':D+'image19.tiff',
 'art/sleeper-ruin.webp':PV+'p02_0.png','art/roadside-board.webp':PV+'p03_0.png','art/ruined-office.webp':PV+'p04_0.png',
 'art/camp-nobody-struck.webp':PV+'p05_0.png','art/teague-house.webp':PV+'p06_0.png','art/dellas-reading.webp':PV+'p07_0.png',
 'art/mothers-window.webp':PV+'p08_0.png',
}
for k,v in m.items(): save(v,k)
# tokens: circular crops with motel ring
def token(src,dst,center=(0.5,0.3),zoom=0.55,ring=(32,140,140)):
    im=Image.open(src).convert('RGB'); w,h=im.size; s=int(min(w,h)*zoom)
    cx,cy=int(w*center[0]),int(h*center[1]); box=(max(0,cx-s//2),max(0,cy-s//2)); box=(box[0],box[1],box[0]+s,box[1]+s)
    c=im.crop(box).resize((400,400),Image.LANCZOS)
    mask=Image.new('L',(400,400),0); ImageDraw.Draw(mask).ellipse((14,14,386,386),fill=255)
    out=Image.new('RGBA',(400,400),(0,0,0,0)); out.paste(c,(0,0),mask)
    d=ImageDraw.Draw(out); d.ellipse((6,6,394,394),outline=ring+(255,),width=14); d.ellipse((2,2,398,398),outline=(200,40,40,255),width=4)
    out.save(M+'/assets/tokens/'+dst,'WEBP',quality=90)
token(D+'image29.jpg','lena-voss.webp',(0.5,0.33),0.6,(60,60,70))
token(D+'image30.jpg','marcus-hale.webp',(0.5,0.3),0.55,(60,60,70))
token(D+'image31.jpg','elena-ruiz.webp',(0.62,0.42),0.42,(60,60,70))
token(D+'image32.jpg','derek-cho.webp',(0.48,0.25),0.5,(60,60,70))
token(D+'image33.jpg','calder-voss.webp',(0.5,0.28),0.55,(60,60,70))
token(D+'image39.jpg','night-clerk.webp',(0.42,0.22),0.42)
print('ok')
