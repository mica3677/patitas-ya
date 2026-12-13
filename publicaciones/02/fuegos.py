import numpy as np, math, random
from PIL import Image, ImageFilter
W,H=1080,660
rng=np.random.default_rng(3)
L=np.zeros((H,W,3),np.float32)
def dot(x,y,c,b):
    xi,yi=int(x),int(y)
    if 0<=xi<W and 0<=yi<H: L[yi,xi]+=np.array(c)*b
def burst(cx,cy,R,col,n=140,steps=60,tw=0.0):
    for i in range(n):
        a=rng.uniform(0,2*math.pi); sp=R*rng.uniform(0.75,1.0)
        vx,vy=math.cos(a)*sp,math.sin(a)*sp*0.95
        for s in range(steps):
            t=s/steps
            x=cx+vx*(1-(1-t)**2); y=cy+vy*(1-(1-t)**2)+28*t*t*(R/150)
            b=(0.25+0.75*t)*(1 if t<0.85 else (1-t)/0.15)
            if rng.random()<tw and t>0.7: b*=rng.uniform(0,2)
            # nucleo blanco caliente al final de cada chispa
            c=np.array(col)*(1-0.5*t)+np.array([1,1,1])*0.5*t if t>0.8 else np.array(col)
            dot(x,y,c,b*1.6); dot(x+1,y,c,b*0.6)
    # destello central
    for k in range(60):
        dot(cx+rng.normal(0,R*0.06),cy+rng.normal(0,R*0.06),(1,0.95,0.8),1.2)
def trail(x,y0,y1,col):
    for s in range(300):
        t=s/300; y=y0+(y1-y0)*t; xx=x+math.sin(t*6)*3
        dot(xx+rng.normal(0,1.2),y,col,0.15+0.6*t)
GOLD=(1.0,0.78,0.25); RED=(1.0,0.25,0.25); PINK=(1.0,0.45,0.7); BLUE=(0.45,0.7,1.0); ORANGE=(1,0.55,0.15)
# grandes y detras del perro (el perro tapa el centro)
burst(540,250,300,GOLD,900,110,0.3)
burst(250,200,230,RED,650,100,0.2)
burst(840,190,230,BLUE,650,100,0.2)
burst(170,470,160,PINK,420,75)
burst(930,470,170,ORANGE,450,75,0.3)
core=L.copy()
glow=np.zeros_like(L)
for r,w in [(2,1.1),(7,0.8),(20,0.5)]:
    g=np.stack([np.asarray(Image.fromarray(np.clip(L[...,k]*60,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255 for k in range(3)],-1)
    glow+=g*w
tot=core*1.6+glow*1.3
a=np.clip(tot.max(-1),0,1)
col=np.where(a[...,None]>1e-4, np.clip(tot/np.maximum(a[...,None],1e-4),0,1),0)
# blanquear los puntos mas intensos
hot=np.clip(tot.max(-1)-1,0,1)[...,None]
col=col*(1-hot)+hot
img=np.dstack([col*255,a*255]).astype(np.uint8)
img[img[...,3]==0]=0
Image.fromarray(img,'RGBA').save('/home/user/patitas-ya/publicaciones/02/fuegos.png',optimize=True)
