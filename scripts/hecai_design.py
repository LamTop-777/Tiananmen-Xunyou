from pathlib import Path
from math import pi,tau,sin,cos
import cv2 as cv
import numpy as np

root=Path(__file__).resolve().parent
W,H=4096,416
blue=(29,63,83);green=(34,79,68);ink=(30,39,38);ochre=(141,101,48)
gold=(216,176,91);bright=(232,201,127);aqua=(90,137,129);sky=(65,108,132)
ivory=(181,191,169);red=(143,57,38)

def draw(i):
    rng=np.random.default_rng(9064+i);art=np.empty((H,W,3),np.uint8)
    ground,outer,fade=(blue,green,sky) if i!=1 else (green,blue,aqua)
    art[:]=ground
    def line(path,c,w=1,closed=False):
        q=np.rint(np.asarray(path)*2).astype(np.int32)
        cv.polylines(art,[q],closed,c,max(1,round(w*2)),cv.LINE_AA)
    def fill(path,c):cv.fillPoly(art,[np.rint(np.array(path)*2).astype(np.int32)],c,cv.LINE_AA)
    def dot(x,y,r,c):cv.circle(art,(round(x*2),round(y*2)),max(1,round(2*r)),c,-1,cv.LINE_AA)
    def arc(x,y,rx,ry,start=0,end=tau,n=64):
        return [(x+rx*cos(a),y+ry*sin(a)) for a in np.linspace(start,end,n)]
    def cloud(cx,cy,r,sign):
        for k in range(3):
            x=cx+sign*(k-1)*r*.9;y=cy+(.44 if k!=1 else 0)*r;rad=r*(.7 if k!=1 else 1)
            path=[(x+sign*rad*(1-t)*cos(8.2*t),y+rad*(1-t)*sin(8.2*t)) for t in np.linspace(0,1,36)]
            line(path,ink,4.6);line(path,ochre,2.6);line(path,gold,1)
        for j in range(2):
            line([(cx+sign*r*(1.31-4*t),cy+r*(1.23+.25*j+.33*sin(6*t+j*.3))) for t in np.linspace(0,1,45)],gold,.85)
    def frame(border):
        z=border;d=.97*border
        a=[(632+d,z),(604+d,38+.3*z),(618+d,58),(577+d,78),(559+d,104)]
        a+=list((x,208-y) for x,y in a[:-1][::-1])
        return a+[(2048-x,y) for x,y in reversed(a)]
    art[:]=outer
    for j in range(46):
        x=rng.uniform(4,2044);y=rng.uniform(22,186)
        cloud(x,y,rng.uniform(4,11),1 if j%2 else -1)
    for border,c in [(7,ink),(10,gold),(13,ground),(21,fade),(29,ivory),(31,ink),(34,ochre),(37,gold),(39,ink),(42,ground)]:
        fill(frame(border),c)
    for j in range(21):
        x=629+(j%11)*79;y=(55 if j<11 else 149)+rng.uniform(-4,5)
        cloud(x,y,rng.uniform(5.6,9.8),(-1)**j)
    for sign in (-1,1):
        def xy(x,y):return (x if sign==1 else 2048-x,y)
        def stripe(x0,x1,c):fill([xy(x0,0),xy(x1,0),xy(x1,208),xy(x0,208)],c)
        stripe(0,169,ground)
        for k in (14,143,174):
            for t,c in [(0,ink),(3,gold),(6,fade),(10,ivory),(12,ground),(17,gold)]:stripe(k+t,k+t+4,c)
        for k in range(3):
            cx,cy=xy(86,104);r=48-6*k
            line([(cx+(r+9*cos(4*t))*cos(t),cy+(r+9*cos(4*t))*sin(t)) for t in np.linspace(0,tau,145)],(ivory,ink,gold)[k],2)
        for k in range(12):
            a=k*tau/12
            path=[(cx+34*sin(t)*cos(a+.235*cos(t)),cy+34*sin(t)*sin(a+.235*cos(t))) for t in np.linspace(0,pi,22)]
            fill(path,ochre);line(path,gold,1.7)
        for r,c in ((13,ink),(11,gold),(8,red),(5,bright)):dot(cx,cy,r,c)
        # Opposed dragons on the central field and in the flanking reserves.
        for end in (False,True):
            dx=235 if end else 645;dy=103
            scale=.903 if end else 1
            def point(x,y):
                if end:y=1.18*y+(x-162)*.14*sign
                return xy(dx+x*scale,dy+y)
            def loc(seq):return [point(x,y) for x,y in seq]
            def stroke(seq,c,w):line(loc(seq),c,w)
            def spot(x,y,r,c):dot(*point(x,y),r,c)
            def center(u):
                angle=(3.42+.15*sign)*pi*u+.32*i+.2
                return np.array([245*u+9.7*sin(2*angle),25*sin(angle)-5*cos(1.84*angle)])
            def side(u):
                a=center(u+.0003)-center(u-.0003);return np.array([-a[1],a[0]])/np.linalg.norm(a)
            def ribbon(u,h):return center(u)+side(u)*h*(.19+.81*min(1,u*4))
            path=np.linspace(0,1,156)
            for hi,lo,c in [(16,-16,ink),(14,-14,bright),(12,-12,ochre),(11,-10,gold),(10,6,ink),(8,7,bright)]:
                fill(loc([ribbon(u,hi) for u in path]+[ribbon(u,lo) for u in path[::-1]]),c)
            for j,u in enumerate(np.linspace(.055,.967,40)):
                stroke([ribbon(u,6),ribbon(u+.008,14)],ochre,.9)
                for h in (-8,-2,4):
                    base=u+(.012 if h==-2 else 0)
                    stroke([ribbon(base-.011*sin(a),h-3.35*cos(a)) for a in np.linspace(0,pi,8)],ochre,.72)
                if j%2==0:
                    edge=ribbon(u,-12);tip=ribbon(u,-21)+np.array([-6,0])
                    fill(loc([edge,tip,ribbon(u+.023,-12)]),gold)
            for n in range(7):
                stroke([(8-36*t,1+4*n-1.4*n*n+(.23*n-.62)*26*sin(pi*t)-11*t) for t in np.linspace(0,1,28)],gold,1.9)
            for q,sgn in ((.31,-1),(.52,1),(.81,-1),(.92,1)):
                x,y=center(q);r=-1 if q<.62 else 1
                paw=(x+28*r,sgn*36)
                arm=[(x,y),(x+17*r,y+5*sgn),(x+14*r,27*sgn),paw]
                for w,c in [(9,ink),(6,gold),(1.6,ochre)]:stroke(arm,c,w)
                for a in np.linspace(-1.38,1.38,5):
                    px,py=paw
                    nail=[(px+r*(12*t*cos(a)+2*t*t),py+13*t*sin(a)+4*t**3) for t in np.linspace(0,1,13)]
                    stroke(nail,ink,3.7);stroke(nail[:10],gold,2);stroke(nail[8:],bright,1.1)
            neck=[tuple(center(u)) for u in np.linspace(.985,1,6)]+[(247,-19),(259,-12),(271,-9)]
            for w,c in [(29,ink),(25,bright),(19,ochre),(12,gold)]:stroke(neck,c,w)
            for n in range(10):
                t=np.linspace(0,1,40)
                hair=[(276-45*u,2.5*n-23+u*(6.4*n-27)+5*sin(7*u+.72*n)) for u in t]
                stroke(hair,ink,4);stroke(hair,gold,2.1)
            for n in (0,1):
                horn=[(281+6*n,-18),(269,-36-n*4),(249,-34-7*n),(235,-43-4*n)]
                stroke(horn,ink,5);stroke(horn,bright,2.8);stroke([(259,-35-5*n),(255,-46-3*n)],gold,2)
            head=[(268,-20),(277,-29),(292,-25),(299,-13),(310,-12),(317,-17),(322,-8),(316,-1),(301,0),(299,6),(317,11),(312,17),(290,16),(280,12),(266,0)]
            fill(loc(head),gold);line(loc(head),ink,1.6,True)
            stroke([(274,-20),(286,-22),(294,-18),(301,-19)],ochre,3.4)
            for r,c in [(4.7,ink),(3.5,ivory),(2.6,ink)]:spot(292,-13,r,c)
            spot(293,-14,1,bright);spot(313,-10,2.5,ink)
            for n in range(4):
                stroke([(298-18*u,-15-1.9*n-4*sin(pi*u)-3*u) for u in np.linspace(0,1,24)],ink if n%2==0 else bright,1.1)
                stroke([(287-2*n+8*u,-10+5.7*n+2*sin(pi*u)-4*u) for u in np.linspace(0,1,24)],ochre,1.1)
            stroke([(286,0),(296,5),(312,6),(324,3)],red,3.2)
            for x in (302,309,315):fill(loc([(x,-1),(x+4,-1),(x+2,5)]),ivory)
            for n in range(6):
                stroke([(282+3*n+16*u+6*sin(6*u+.7*n),11+u*(30-1.5*n)) for u in np.linspace(0,1,28)],gold,1.7)
            for sg in (-1,1):
                whisker=[(311+37*t+7*sin(2*pi*t),-5+sg*(34*t+8*sin(3*pi*t))) for t in np.linspace(0,1,53)]
                stroke(whisker,ink,3);stroke(whisker[:25],gold,2.3);stroke(whisker[23:],bright,1.13)
        for y in (10,198):
            for h,c,w in [(0,ink,9),(0,bright,4),(6 if y<104 else -6,ivory,1.3)]:line([xy(0,y+h),xy(570,y+h)],c,w)
    for j in range(10):
        a=j*tau/10
        petals=[(1024+(20+24*v)*cos(a+.53*v+.13*sin(5*v)),104+(20+24*v)*sin(a+.53*v+.13*sin(5*v))) for v in np.linspace(0,1,18)]
        line(petals,ochre,4);line(petals,gold,2)
    for r,c in [(25,ink),(22,bright),(19,ochre),(16,red),(12,gold),(9,red)]:dot(1024,104,r,c)
    line(arc(1024,104,7,7,3,5.5),bright,2)
    for y in (3,204):line([(0,y),(2048,y)],gold,3)

    def noise(w,h):return cv.resize(rng.normal(0,1,(h,w)).astype('f'),(W,H),interpolation=cv.INTER_CUBIC)
    x,y=np.meshgrid(np.arange(W,dtype='f'),np.arange(H,dtype='f'))
    art=cv.remap(art,x+.56*noise(307,33)+1.11*noise(60,8),y+.44*noise(471,44)+1.18*noise(33,6),cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT)
    leaf=np.clip((art[:,:,0].astype('f')-art[:,:,2]-15)/82,0,1)*np.clip((art[:,:,1].astype('f')-64)/64,0,1)
    slurry=noise(88,28)*.056+noise(190,384)*.029+noise(1702,273)*.055+noise(W,H)*.048
    groundcoat=noise(380,123)*.53+noise(1344,400)*.35+noise(98,26)*.38+noise(W,H)*.19
    chip=np.clip((groundcoat-1.32)*2.24,0,.88)
    lamp=cv.resize(cv.imread(str(root/f'hexi_{i}.png'),0),(W,H),interpolation=cv.INTER_CUBIC).astype('f')
    pigment=art.astype('f')*(.86+slurry+.19*(lamp/np.maximum(cv.GaussianBlur(lamp,(0,0),29),10)-1))[:,:,None]
    pigment+=np.array([111,91,64],dtype='f')*chip[:,:,None]-pigment*chip[:,:,None]
    result=np.clip(pigment,8,245).astype('uint8')
    mask=(leaf*255*(1-chip)).astype('uint8')
    assert cv.imwrite(str(root/f'hecai_{i}.png'),cv.cvtColor(result,cv.COLOR_RGB2BGR))
    assert cv.imwrite(str(root/f'hecai_leaf_{i}.png'),mask)
    print(i,round(float(mask.mean()/255),3),result.shape)
    return cv.cvtColor(result,cv.COLOR_RGB2BGR)

if __name__=='__main__':
    cv.setNumThreads(2)
    boards=[draw(i) for i in range(3)]
    sheet=[cv.resize(cv.imread(str(root/'hexi_0.png')),(1638,166))]
    sheet+=[cv.resize(a,(1638,166),interpolation=cv.INTER_AREA) for a in boards]
    sheet.append(boards[0][:,1229:2867])
    cv.imwrite(str(root/'Inspection'/'hecai-check.png'),np.vstack(sheet))
