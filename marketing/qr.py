from reportlab.graphics.barcode.qrencoder import QRCode, QRErrorCorrectLevel
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os; HERE=os.path.dirname(os.path.abspath(__file__))
URL='https://jaahuursystems.github.io/Alle-aamin-management-system/'
for ver in range(4, 12):
    try:
        q=QRCode(ver, QRErrorCorrectLevel.H); q.addData(URL); q.make(); break
    except Exception as e: pass
N=q.getModuleCount(); M=[[q.isDark(r,c) for c in range(N)] for r in range(N)]
EM=(10,100,102); EMD=(5,63,65); SAF=(67,197,158); INK=(16,27,43)
def qr_img(cell=28, quiet=4, rad=0.3, padf=0.06, logo_on=True, lzf=0.2):
    S=(N+2*quiet)*cell; im=Image.new('RGBA',(S,S),(255,255,255,255)); d=ImageDraw.Draw(im)
    finders=[(0,0),(0,N-7),(N-7,0)]
    inF=lambda r,c: any(fr<=r<fr+7 and fc<=c<fc+7 for fr,fc in finders)
    # logo area (center clear)
    lz=int(N*lzf)|1; c0=(N-lz)//2
    inLogo=lambda r,c: c0-1<=r<c0+lz+1 and c0-1<=c<c0+lz+1
    for r in range(N):
        for c in range(N):
            if not M[r][c] or inF(r,c) or (logo_on and inLogo(r,c)): continue
            x=(c+quiet)*cell; y=(r+quiet)*cell; pad=cell*padf
            d.rounded_rectangle([x+pad,y+pad,x+cell-pad,y+cell-pad],radius=cell*rad,fill=EMD)
    for fr,fc in finders:
        x=(fc+quiet)*cell; y=(fr+quiet)*cell
        d.rounded_rectangle([x,y,x+7*cell,y+7*cell],radius=cell*0.8,fill=EM)
        d.rounded_rectangle([x+cell,y+cell,x+6*cell,y+6*cell],radius=cell*0.55,fill=(255,255,255))
        d.rounded_rectangle([x+2*cell,y+2*cell,x+5*cell,y+5*cell],radius=cell*0.4,fill=EMD)
    if not logo_on: return im
    logo=Image.open(HERE+'/../icons/icon-512.png').convert('RGBA'); ls=int(lz*cell*1.0)
    logo=logo.resize((ls,ls),Image.LANCZOS)
    cx=(c0+quiet)*cell+(lz*cell-ls)//2
    im.alpha_composite(logo,(cx,cx))
    return im
qr=qr_img(); qr.save(HERE+'/qr-code.png')
# poster (A5-ish portrait 1240x1754)
W,H=1240,1754
P=Image.new('RGB',(W,H),(255,255,255)); d=ImageDraw.Draw(P)
for y in range(H):
    t=y/H; c=tuple(int((16,150,150)[k]*(1-t)+EMD[k]*t) for k in range(3)); d.line([(0,y),(W,y)],fill=c)
FB='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; FM='/usr/share/fonts/opentype/inter/Inter-Medium.otf'; FS='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
def ctext(y,txt,font,fill):
    bb=d.textbbox((0,0),txt,font=font); d.text(((W-(bb[2]-bb[0]))/2-bb[0],y),txt,font=font,fill=fill)
# top logo + name
lg=Image.open(HERE+'/../icons/icon-512.png').convert('RGBA').resize((170,170),Image.LANCZOS); P.paste(lg,((W-170)//2,90),lg)
ctext(285,'Alla Aamin Pharmacy',ImageFont.truetype(FB,74),(255,255,255))
ctext(380,'Maamulka farmashiyaha · Daawo aamin ah',ImageFont.truetype(FM,38),(208,240,236))
# white card with QR
cw=860; cx=(W-cw)//2; cy=470
sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([cx,cy+18,cx+cw,cy+cw+60+18],radius=60,fill=(0,0,0,90)); sh=sh.filter(ImageFilter.GaussianBlur(24))
P.paste(sh,(0,0),sh); d=ImageDraw.Draw(P)
d.rounded_rectangle([cx,cy,cx+cw,cy+cw+60],radius=60,fill=(255,255,255))
qs=cw-60; q2=qr.resize((qs,qs),Image.LANCZOS); P.paste(q2,(cx+30,cy+10),q2)
ctext(cy+cw-60,'Ku sawir kamaradda taleefanka',ImageFont.truetype(FS,40),INK)
ctext(cy+cw-8,'Scan with your phone camera',ImageFont.truetype(FM,30),(94,107,123))
# bottom steps
yb=cy+cw+60+45
ctext(yb,'1. Sawir  ·  2. Fur linkiga  ·  3. Ku rakib app-ka',ImageFont.truetype(FS,36),(255,255,255))
pill_font=ImageFont.truetype(FM,30); txt='jaahuursystems.github.io/Alle-aamin-management-system'
bb=d.textbbox((0,0),txt,font=pill_font); pw=bb[2]-bb[0]+70
d.rounded_rectangle([(W-pw)/2,yb+70,(W+pw)/2,yb+130],radius=30,fill=SAF)
ctext(yb+80,txt,pill_font,(42,26,0))

print(N)
# Jaahuur credit strip
JG=(15,59,54); JC=(211,138,44); CR=(242,238,229)
sy=H-128
d.rectangle([0,sy,W,H],fill=JG); d.rectangle([0,sy,W,sy+5],fill=JC)
mk=Image.open(HERE+'/../icons/jaahuur-mark.png').convert('RGBA'); mh=78; mk=mk.resize((int(mk.width*mh/mk.height),mh),Image.LANCZOS)
f1=ImageFont.truetype(FM,24); f2=ImageFont.truetype(FB,34); f3=ImageFont.truetype(FM,24)
t1='Waxaa sameeyey · Built by'; t2a='JAAHUUR '; t2b='&'; t2c=' Co.'
def tw(t,f): b=d.textbbox((0,0),t,font=f); return b[2]-b[0]
sp=lambda t: ' '.join(t)  # letter spacing feel
w2=tw(sp('JAAHUUR')+'  ',f2)+tw('&',f2)+tw(' Co.',f2)
blockw=mk.width+28+max(w2,tw(t1,f1))
x0=70; P.paste(mk,(x0,sy+26),mk); tx=x0+mk.width+28
d.text((tx,sy+26),t1,font=f1,fill=(185,204,198))
x=tx; d.text((x,sy+58),sp('JAAHUUR')+'  ',font=f2,fill=CR); x+=tw(sp('JAAHUUR')+'  ',f2)
d.text((x,sy+58),'&',font=f2,fill=JC); x+=tw('&',f2); d.text((x,sy+58),' Co.',font=f2,fill=CR)
# right side contact
r1='BUILDING WHAT LASTS'; r2='WhatsApp  063 305 1018'
fr1=ImageFont.truetype(FS,22); fr2=ImageFont.truetype(FB,30)
d.text((W-70-tw(sp(r1),fr1),sy+30),sp(r1),font=fr1,fill=JC)
d.text((W-70-tw(r2,fr2),sy+62),r2,font=fr2,fill=CR)
P.save(HERE+'/AllaAamin-QR-poster.png'); P.save(HERE+'/AllaAamin-QR-poster.pdf',resolution=150); P.save(HERE+'/../icons/qr-poster.png',optimize=True)
