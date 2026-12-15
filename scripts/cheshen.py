from pathlib import Path
import ast

root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    src=ast.parse((root/mod).read_text(encoding='utf8'))
    src.body=[n for n in src.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(src,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[]
assert Path(D.filepath).name=='Tiananmen-Langshi.blend'
col=group('94 | Chang An | close exterior lamps and coachwork')
cars=[o for o in D.collections['77 | Chang An | afternoon street life'].objects if o.type=='MESH' and o.data.name=='Avenue | silver-sedan-car | Fleet']
assert len(cars)==3
body=cars[0]
def rear(y,z,off):
    ok,q,n,i=body.ray_cast(V((-3,y,z)),V((1,0,0)))
    assert ok and q.x< -1.65,(y,z,q.x)
    return q+V((-off,0,0))

def install(name,m,bevel=0):
    g=mesh(name,m,True)
    for car in cars:
        ob=put(g);ob.parent=car
        if bevel:ease(ob,bevel)

seal=M['Fleet | Piano black'];alloy=M['Fleet | Satin window bead']
red=new('Tail | pressed ruby lens','a91b1d',.18);p=shader(red)
p.inputs['Coat Weight'].default_value=.61;p.inputs['Coat Roughness'].default_value=.137
p.inputs['Transmission Weight'].default_value=.23;p.inputs['IOR'].default_value=1.51
reflector=new('Tail | red reflector prism','da3023',.232);shader(reflector).inputs['Metallic'].default_value=.36
plate=new('Tail | blue enamel insert','1e4074',.37)
ivory=new('Tail | embossed pale marks','e0e5db',.32)

def light(sign,u,v,h):
    lower=.808+.059*u-.017*sin(pi*u)
    upper=.944+.025*u+.008*sin(pi*u)
    y=.353+.439*u+.008*v+.029*(v-.5)*(1-u)
    z=lower+(upper-lower)*v
    return rear(y*sign,z,h)

for sign in (-1,1):
    for j in range(9):
        for i in range(41):
            u=i/40;v=j/8;verts.append(light(sign,u,v,.008+.006*sin(pi*u)*sin(pi*v)))
            n=len(verts)-1
            if i*j:
                ids=(n-42,n-41,n,n-1);faces.append(ids[::-1] if sign==1 else ids)
install('Glass | wraparound rear cluster',red)
for sign in (-1,1):
    for v in (0,1):tube([light(sign,u,v,.007) for u in np.linspace(0,1,65)],.005,8)
    for u in (0,1):tube([light(sign,u,v,.007) for v in np.linspace(0,1,19)],.005,8)
    tube([rear(y*sign,z,.0032) for y,z in [(0,.724),(.126,.726),(.23,.728),(.341,.73),(.393,.737),(.43,.747),(.465,.781),(.498,.81),(.51,.85),(.521,.91),(.526,.956),(.525,1.018),(.537,1.064)]],.0031,7)
    tube([rear(y*sign,.407+.04*y,.0031) for y in np.linspace(.004,.778,53)],.006,8)
install('Coachwork | trunk rebates and lamp seals',seal)
for sign in (-1,1):
    for k in range(2):
        tube([light(sign,u,.266+.369*k,.0163) for u in np.linspace(.031,.959,81)],.0066,9)
    for j in range(35):
        tube([light(sign,.06+j*.026,v,.0156) for v in np.linspace(.131,.847,7)],.0013,5)
    tube([rear(y*sign,.508+.022*y,.007) for y in np.linspace(.564,.767,25)],.0125,9)
install('Optics | flutes and bumper reflectors',reflector)
for sign in (-1,1):
    tube([light(sign,u,.817,.0158) for u in np.linspace(.06,.918,57)],.0068,8)
    tube([rear(y*sign,1.023-.036*y,.005) for y in np.linspace(0,.512,36)],.0058,9)
    tube([rear(y*sign,.418+.038*y,.006) for y in np.linspace(0,.707,57)],.006,8)
install('Coachwork | satin accents',alloy)
box(-2.293,0,.846,.026,.47,.157)
install('Plate | surround',seal,.006)
box(-2.308,0,.846,.005,.44,.14)
install('Plate | recessed enamel',plate,.002)
for side in (-1,1):
    box(-2.311,side*.211,.846,.002,.003,.123)
    box(-2.311,0,.846+.06*side,.002,.421,.003)
    for z in (.793,.899):bead((-2.314,side*.15,z),(.003,.005,.005),8)
# Abstract embossed marks remain illegible even from the close traffic camera.
for k in range(7):
    y=.172-.056*k
    for j in range(3):
        box(-2.312,y+(.011 if (k+j)%2 else -.011),.82+.026*j,.0025,.006,.024)
    for j in (0,1,2):
        if (j+k)%3:box(-2.312,y,.812+j*.034,.0025,.031,.005)
install('Plate | edge and figures',ivory)
print('COACHWORK',len(cars),len(col.objects),flush=True)
