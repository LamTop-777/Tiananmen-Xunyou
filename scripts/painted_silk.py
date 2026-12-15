from pathlib import Path
from math import sin,cos,pi,tau
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter
import random

folder=Path(__file__).resolve().parent/'Hall-art'
folder.mkdir(exist_ok=True)
r=random.Random(68695);rand=r.uniform;gen=np.random.default_rng(9408)

def patina(im,amount):
    W,H=im.size
    a=np.asarray(im).astype('f');grain=gen.normal(0,amount,(H,W)).astype('f')
    for size in (4,22,105):
        grain+=cv2.resize(gen.normal(0,amount*.42,(H//size,W//size)).astype('f'),(W,H),interpolation=cv2.INTER_CUBIC)
    grain[::2]+=.24*amount
    return Image.fromarray(np.clip(a+grain[:,:,None],0,255).astype('uint8'))

def pine(d,x,y,h,col):
    lean=rand(-.24,.24)*h;d.line([(x,y),(x+.6*lean,y-.43*h),(x+lean,y-h)],col,max(1,int(h*.034)))
    for a in range(11):
        t=rand(.28,1);u=x+lean*t;v=y-t*h
        dx=rand(.1,.46)*h*(1.3-t)*(-1)**a
        d.line((u,v,u+dx,v-h*.06),col,max(1,int(h*.016)))
        for j in range(16):
            X=u+dx+rand(-.124,.124)*h;Y=v-rand(.026,.116)*h
            d.ellipse((X-h*.044,Y-h*.021,X+h*.045,Y+h*.018),col)

def landscape(k):
    W,H=2816,1280;paper=(234,221,184);im=Image.new('RGB',(W,H),paper)
    d=ImageDraw.Draw(im);x=np.linspace(0,1,W);px=np.arange(W)
    u=[.63,.24,.78,.41][k]*W;d.ellipse((u-56,152,u+56,264),(197,93,60))
    for layer in range(6):
        z=425+layer*114+47*np.sin(x*17+k*6)
        for j in range(9):z-=rand(80,357)*np.exp(-abs((x-r.random())/rand(.017,.09))**1.36)
        for n in [14,31,85,183,482,1200]:z+=np.interp(x,np.linspace(0,1,n),gen.normal(0,102/(n**.53),n))
        z=93+layer*62+np.logaddexp(0,(z-93-layer*62)/88)*88+22*np.sin(15*x+layer*1.2)+11*np.sin(69*x+layer)+4*np.sin(172*x)
        floor=640+layer*82
        if layer>=3:z+=np.exp(-((x-.55-.07*sin(k*3))/.193)**2)*layer*59
        ink=np.array([(181,187,167),(142,157,144),(102,133,127),(72,101,98),(60,82,74),(37,62,59)][layer]);a=np.array(im)
        for j in range(0,H,80):
            Y=np.arange(j,j+80)[:,None];mask=np.clip((Y-z)*.58,0,1)*np.clip((floor-Y)/203,0,1)
            erosion=np.clip(.66+.018*np.gradient(cv2.GaussianBlur(z[:,None],(1,53),8)[:,0])*13,.14,1)
            b=a[j:j+80];b[:]=b+(ink-b)*(mask*erosion)[:,:,None]
        im=Image.fromarray(a);d=ImageDraw.Draw(im,'RGBA')
        for i in range(2300):
            j=r.randrange(W);v=z[j];l=min(rand(8,190),floor-v)
            if l<1:continue
            sign=1 if z[min(j+6,W-1)]>v else -1
            d.line([(j+sign*(t*26+7*sin(t*7))+rand(-3,3),v+l*t) for t in np.linspace(0,1,10)],(*ink.tolist(),r.randrange(24,84)),r.randrange(1,4))
        for i in range(98):
            j=r.randrange(W)
            if z[j]<floor-36:pine(d,j,z[j]+6,rand(4,8+layer*6),(*ink.tolist(),175))
        im=im.filter(ImageFilter.GaussianBlur(.28+(5-layer)*.37))
    d=ImageDraw.Draw(im,'RGBA')
    for i in range(1210):
        a=rand(0,W);y=rand(993,1279);d.line((a,y,a+rand(12,179),y+rand(-1,1)),(55,83,89,r.randint(9,57)),1)
    for sign in (-1,1):
        length=rand(761,1281);anchor=0 if sign==1 else W
        for j in range(7):
            p=anchor+length*rand(.63,1)*sign;Y=1100+j*23
            d.polygon([(anchor,Y-rand(75,312)),(p-sign*111,Y-23),(p,Y),(anchor,Y+13)],(39,63,54,137))
            for _ in range(22):
                f=rand(.01,.85);pine(d,anchor+(p-anchor)*f,Y-(1-f)*95,rand(43,309)*(1.3-f),(34,51,42,205))
    for j in range(4):
        X=1440+k*63+j*82;Y=1070+sin(j*13)*55;h=rand(19,62)
        d.line((X,Y-h,X,Y),(65,61,49),2);d.polygon([(X-3,Y-h),(X-3,Y-8),(X-h*.43,Y-7)],(158,83,48,170));d.polygon([(X-29,Y-5),(X-18,Y+1),(X+13,Y+2),(X+28,Y-5)],(52,47,39))
    for i in range(9):
        x0=rand(1361,1700);y0=rand(208,289);d.line((x0-9,y0-4,x0,y0,x0+11,y0-7),(58,58,49,190),2)
    if k in (0,2):
        ridge=[]
        for j in range(321):
            f=j/320;X=2110-1790*f+197*sin(f*23);Y=411+737*f+58*cos(f*21)
            ridge.append((X,Y))
        for j,(X,Y) in enumerate(ridge):
            f=j/320;w=5+48*f*f
            d.line((X,Y+11,X+23,Y+33+w*2),(45,64,53,170),int(39+135*f))
            if j%3==0:pine(d,X+rand(-1,1)*w*2,Y+w,rand(18,52)*(1+f),(46,68,51,200))
        for j in range(320):
            X,Y=ridge[j];u,v=ridge[j+1];f=j/320;w=5+48*f*f
            d.polygon([(X,Y),(u,v),(u,v+w),(X,Y+w)],(91,80,62,240))
            d.line((X,Y,u,v),(224,207,162),max(3,int(w*.45)))
            if j%2==0:d.rectangle((X-w*.1,Y-w*.32,X+w*.1,Y),(81,73,59))
            if j in (18,68,124,175,232,291):
                t=w*1.58;d.rectangle((X-t,Y-t,X+t,Y+t*.38),(141,118,83),outline=(57,49,36),width=3)
                for m in (-1,0,1):d.rectangle((X+m*.59*t-t*.12,Y-t*.67,X+m*.59*t+t*.12,Y-t*.12),(51,49,39))
                d.polygon([(X-t*1.24,Y-t),(X-.55*t,Y-t*1.46),(X+.55*t,Y-t*1.46),(X+t*1.24,Y-t)],(55,62,58))
                d.line((X-t*1.21,Y-t,X+t*1.21,Y-t),(205,182,132),max(1,int(w*.13)))
    patina(im,4.1).save(folder/('Misty peaks '+str(k)+'.jpg'),quality=97)

def branch_panel(k):
    im=Image.new('RGB',(864,1792),(227,215,182));d=ImageDraw.Draw(im,'RGBA')
    def branch(x,y,a,l,n):
        for i in range(5):
            a+=rand(-.335,.35);u=x+cos(a)*l*.2;v=y+sin(a)*l*.2
            d.line((x,y,u,v),(55,42,29,219),max(1,int(l*.041*(1-.11*i))))
            if n>0 and i in (1,3,4):branch(u,v,a+rand(.25,1.13)*(-1)**(i+n+k),l*rand(.48,.72),n-1)
            if n<2 and r.random()<.65:
                R=rand(7,20);col=r.choice([(162,42,30,166),(190,37,30,185),(229,131,81,176)]) if k==0 else (250,241,218,213)
                for j in range(5):
                    q=j*tau/5;X=u+R*cos(q);Y=v+R*sin(q);d.ellipse((X-R*.69,Y-R*.6,X+R*.68,Y+R*.62),col)
                d.ellipse((u-3,v-3,u+3,v+3),(194,127,42))
            x,y=u,v
    for j in range(4):branch(rand(0,640),1810,rand(-1.99,-1.18),rand(439,901),4)
    patina(im,4).save(folder/('Prunus '+str(k)+'.jpg'),quality=96)

def brocade():
    W,H=4096,2048;im=Image.new('RGB',(W,H),'#9c1420');d=ImageDraw.Draw(im)
    gold='#ddb67b';blue='#2c4550';ox='#72111d';rust='#bf562f';cream='#eccf95';jade='#728274'
    def blossom(x,y,R,palette):
        for i,count in enumerate((14,10,7,5)):
            a=R*(1-.203*i)
            for j in range(count):
                theta=(j+.17*i)*tau/count
                pts=[]
                for t in np.linspace(0,tau,17):
                    radius=a*(.696+.289*cos(t)-.027*cos(4*t));q=theta+2.85*sin(t)/count
                    pts.append((x+radius*cos(q),y+radius*sin(q)))
                d.polygon(pts,palette[i],outline=ox,width=max(1,int(R*.009)))
        d.ellipse((x-.17*R,y-.17*R,x+.17*R,y+.17*R),gold,outline=ox,width=2)
    for m,c,g in [(9,cream,7),(25,ox,194),(31,gold,8),(51,rust,6),(62,gold,4),(174,gold,4),(190,rust,4),(206,gold,7),(238,ox,13),(257,rust,4)]:
        d.rectangle((m,m,W-m,H-m),outline=c,width=g)
    for y0 in (122,H-122):
        for j in range(41):blossom(128+j*96,y0,42,[jade,cream,rust,ox] if j%2 else [rust,gold,jade,blue])
    for x0 in (122,W-122):
        for j in range(1,19):blossom(x0,120+100*j,41,[rust,cream,jade,blue])
    for x,y,R in [(2048,1024,527),(682,630,185),(3414,630,185),(682,1418,185),(3414,1418,185)]:
        for m,c in [(1,gold),(.984,ox),(.943,blue),(.912,gold),(.904,ox),(.707,gold),(.685,rust),(.662,ox)]:
            a=m*R;d.ellipse((x-a,y-a,x+a,y+a),c)
        for n,distance,scale in [(32,.805,.095),(12,.506,.16)]:
            for j in range(n):
                t=j*tau/n;blossom(x+R*distance*cos(t),y+R*distance*sin(t),R*scale,[jade,gold,rust,ox] if j%2 else [rust,cream,jade,blue])
        blossom(x,y,.39*R,[gold,blue,rust,cream])
    patina(im,8).save(folder/'Madder rosettes.jpg',quality=98)

for k in range(4):landscape(k)
for k in range(2):branch_panel(k)
brocade()
sheet=Image.new('RGB',(1360,958))
for k,path in enumerate(sorted(folder.glob('*.jpg'))):
    with Image.open(path) as image:
        image.thumbnail((448,465));sheet.paste(image,(k%3*452,k//3*235 if k<6 else 477))
sheet.save(folder/'studies.png')
