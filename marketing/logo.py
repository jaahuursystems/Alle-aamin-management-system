"""Alla Aamin Pharmacy logo: a shield (aamin = safe, trusted) holding a medical cross, with a capsule. Run in this folder: python3 logo.py"""
import math, os
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'icons')
T1=(16,150,150); T2=(5,70,74); MINT=(67,197,158); MINT2=(40,168,131); W=(255,255,255); DT=(10,100,102)
def grad(S, c1, c2):
    g=Image.new('RGB',(S,S)); d=ImageDraw.Draw(g)
    for i in range(2*S):
        t=i/(2*S); d.line([(i,0),(0,i)],fill=tuple(int(c1[k]*(1-t)+c2[k]*t) for k in range(3)),width=2)
    return g
def shield(X,Y,top,bot,l,r):
    """Classic shield: gently arched top, straight sides, convex curves meeting in a point."""
    cx=(l+r)/2; mid=top+(bot-top)*0.42; pts=[]
    for i in range(0,21):                        # top edge: slight dip toward the middle
        t=i/20; x=l+(r-l)*t; pts.append((X(x),Y(top+3*(1-math.sin(math.pi*t))*0.0+2.5*math.sin(math.pi*t)*0)))
    pts=[(X(l),Y(top+3)),(X(cx),Y(top-2)),(X(r),Y(top+3))]
    pts.append((X(r),Y(mid)))
    for i in range(1,41):                        # right side down to the point (quadratic bezier, bulging outward)
        t=i/40; P0=(r,mid); C=(r,bot-(bot-mid)*0.18); P2=(cx,bot)
        x=(1-t)**2*P0[0]+2*(1-t)*t*C[0]+t*t*P2[0]; y=(1-t)**2*P0[1]+2*(1-t)*t*C[1]+t*t*P2[1]; pts.append((X(x),Y(y)))
    for i in range(39,-1,-1):
        t=i/40; P0=(l,mid); C=(l,bot-(bot-mid)*0.18); P2=(cx,bot)
        x=(1-t)**2*P0[0]+2*(1-t)*t*C[0]+t*t*P2[0]; y=(1-t)**2*P0[1]+2*(1-t)*t*C[1]+t*t*P2[1]; pts.append((X(x),Y(y)))
    return pts
def emblem(S, rounded=True, pad=0.0):
    SS=S*4; img=Image.new('RGBA',(SS,SS),(0,0,0,0))
    m=Image.new('L',(SS,SS),0); ImageDraw.Draw(m).rounded_rectangle([0,0,SS-1,SS-1],radius=int(SS*0.23) if rounded else 0,fill=255)
    img.paste(grad(SS,T1,T2).convert('RGBA'),(0,0),m)
    p=SS*pad; u=(SS-2*p)/100.0; X=lambda v:p+v*u; Y=lambda v:p+v*u
    g=Image.new('RGBA',(SS,SS),(0,0,0,0)); ImageDraw.Draw(g).ellipse([X(12),Y(8),X(88),Y(84)],fill=(255,255,255,26)); img=Image.alpha_composite(img,g)
    sh=shield(X,Y,15,88,21,79)
    s2=Image.new('RGBA',(SS,SS),(0,0,0,0)); ImageDraw.Draw(s2).polygon([(x,y+2.5*u) for x,y in sh],fill=(0,0,0,80)); s2=s2.filter(ImageFilter.GaussianBlur(3*u)); img=Image.alpha_composite(img,s2)
    d=ImageDraw.Draw(img); d.polygon(sh,fill=W)
    # inner thin teal line for a crafted look
    inner=shield(X,Y,20.5,81.5,26,74); d.line(inner+[inner[0],inner[1]],fill=(208,236,234),width=max(1,int(1.2*u)),joint='curve')
    # medical cross (mint, rounded)
    cx,cy=50,45; a,b=6.4,16.5
    d.rounded_rectangle([X(cx-a),Y(cy-b),X(cx+a),Y(cy+b)],radius=int(2.6*u),fill=MINT)
    d.rounded_rectangle([X(cx-b),Y(cy-a),X(cx+b),Y(cy+a)],radius=int(2.6*u),fill=MINT)
    d.rounded_rectangle([X(cx-a),Y(cy-a),X(cx+a),Y(cy+a)],radius=0,fill=MINT)
    # highlight on cross
    d.rounded_rectangle([X(cx-a+1.6),Y(cy-b+1.6),X(cx-a+3.4),Y(cy-a)],radius=int(0.9*u),fill=(160,232,208))
    # capsule, diagonal, bottom-right over the shield edge
    cap=Image.new('RGBA',(SS,SS),(0,0,0,0)); cd=ImageDraw.Draw(cap)
    L,R=24*u,6.2*u; c0=(SS/2,SS/2)
    cd.rounded_rectangle([c0[0]-L/2,c0[1]-R,c0[0]+L/2,c0[1]+R],radius=int(R),fill=W)
    cd.rounded_rectangle([c0[0]-L/2+1.3*u,c0[1]-R+1.3*u,c0[0],c0[1]+R-1.3*u],radius=int(R-1.3*u),fill=DT)
    cd.rectangle([c0[0]-R,c0[1]-R+1.3*u,c0[0],c0[1]+R-1.3*u],fill=DT)
    cd.rounded_rectangle([c0[0]+0.0,c0[1]-R+1.3*u,c0[0]+L/2-1.3*u,c0[1]+R-1.3*u],radius=int(R-1.3*u),fill=MINT2)
    cd.rectangle([c0[0],c0[1]-R+1.3*u,c0[0]+R,c0[1]+R-1.3*u],fill=MINT2)
    cd.line([(c0[0]-L/2+R*0.9,c0[1]-R*0.45),(c0[0]-2*u,c0[1]-R*0.45)],fill=(255,255,255,110),width=int(1.3*u))
    cap=cap.rotate(38,resample=Image.BICUBIC,center=c0)
    dx,dy=X(68)-c0[0],Y(76)-c0[1]
    capm=Image.new('RGBA',(SS,SS),(0,0,0,0)); capm.paste(cap,(int(dx),int(dy)),cap)
    shc=Image.new('RGBA',(SS,SS),(0,0,0,0)); shc.paste((0,0,0,90),(int(dx),int(dy)+int(2*u)),cap.split()[3]); shc=shc.filter(ImageFilter.GaussianBlur(2.5*u))
    img=Image.alpha_composite(img,shc); img=Image.alpha_composite(img,capm)
    if rounded: img.putalpha(Image.fromarray(__import__('numpy').minimum(__import__('numpy').array(img.split()[3]),__import__('numpy').array(m))))
    return img.resize((S,S),Image.LANCZOS)
if __name__=='__main__':
    emblem(512).save(OUT+'/icon-512.png'); emblem(192).save(OUT+'/icon-192.png'); emblem(48).save(OUT+'/favicon.png')
    emblem(512,rounded=False,pad=0.1).save(OUT+'/maskable-512.png'); emblem(180,rounded=False).save(OUT+'/apple-touch-icon.png')
    emblem(360).save(OUT+'/logo.png')
