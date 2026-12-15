from pathlib import Path
import ast

root=Path(__file__).resolve().parent
for mod in ('court_finish.py','daylight.py'):
    tree=ast.parse((root/mod).read_text(encoding='utf8'))
    tree.body=[n for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
    exec(compile(tree,mod,'exec'))
D=b.data;s=b.context.scene;M=D.materials;verts=[];faces=[];rng=random.Random(4106)
col=D.collections['Facades | Museum']
# The red plaques fold back towards the wings. Keep the boss in front of the folds.
boss=D.objects['Museum | Enamel frieze and gilt boss']
before=len(boss.data.vertices)
cut(boss,lambda x,y,z:min(abs(z-h) for h in (33.33,37.21,33.345,37.215))<.0005 and y>212.51)
assert before-len(boss.data.vertices)==400
lacquer=M['Facade | Red enamel']
for side in (-1,1):
    for j in range(6):
        rows=[]
        for f in np.linspace(0,1,21):
            x=2.14+1.83*j+2.36*f
            height=38.81-.149*j+.34*sin(f*pi)-.22*f
            y=212.32+.018*j-.22*sin(f*pi)+.051*f
            rows.append([(y,-side*x,height),(y+.56,-side*x,height-.07),
                         (y+.56,-side*(x-.83),33.31),(y+.18,-side*(x-.83),33.31)])
        rings(rows if side<0 else rows[::-1])
        tube([(212.31+.018*j-.22*sin(f*pi)+.051*f,-side*(2.14+1.83*j+2.36*f),
               38.81-.149*j+.34*sin(f*pi)-.22*f) for f in np.linspace(0,1,28)],.043,10)
folds=mesh('Museum | folded enamel relief',lacquer)
put(folds,(0,-400,0))
for side in (-1,1):
    text=D.curves.new('Museum | bronze lettering','FONT');text.body='NATIONAL MUSEUM OF CHINA'
    text.align_x='CENTER';text.align_y='CENTER';text.space_character=1.11
    text.extrude=.019;text.bevel_depth=.003;text.bevel_resolution=2
    text.materials.append(M['Facade | Blackened bronze'])
    o=put(text,(211.915,-400+side*55.24,26.97));o.rotation_euler=(pi/2,0,-pi/2)
    b.context.view_layer.update();scale=9.98/o.dimensions.x;o.scale=(scale,)*3
    assert .32<scale<1.15,scale

col=D.collections['Facades | Memorial']
leaves=[new('Memorial | cedar '+str(i),h,.64) for i,h in enumerate(['122d26','1a382a','2a4934','455b39','354b36'])]
for m in leaves:
    p=shader(m);p.inputs['Sheen Weight'].default_value=.065;p.inputs['Specular IOR Level'].default_value=.24
def cedar(idx):
    tube([(0,0,-.09),(.022,0,2.7),(-.084,0,5.1),(.06,-.04,8.66)],lambda q:.146-.129*q,10)
    branch=[]
    for k in range(119):
        u=k/119;a=k*2.4+rng.random()*.44
        z=.91+u*7.72;r=(1.83-.99*u)*sqrt(1-u)*rng.uniform(.72,1.12)
        direction=V((cos(a),sin(a),0));axis=V((-sin(a),cos(a),0));up=V((0,0,1))
        p=V((0,0,z));bend=rng.uniform(-.36,.18)
        chain=[p+r*(direction*q+axis*(.081*sin(q*4.3))+up*(bend*q+.36*q**4)) for q in (i/8 for i in range(9))]
        tube(chain,lambda v:.008+.027*(1-v)*(1-u),6)
        for j in range(2,9):
            for sign in (1,-1):
                width=rng.uniform(.18,.44)*(.44+r*.57)
                tip=chain[j]+width*(sign*axis+.53*direction+rng.uniform(.01,.64)*up)
                branch.append((chain[j],tip,up,direction,axis))
    wood=mesh('Memorial | cedar boughs '+str(idx),M['Ash bark | silver furrows'])
    indices=[]
    for start,end,up,direction,axis in branch:
        for j in range(8):
            q=j/8;p=start.lerp(end,q);w=rng.uniform(.046,.126)*(1-.38*q)
            v=w*(axis*rng.uniform(-.74,.72)+up*rng.uniform(-.78,.54)+direction)
            tip=p.lerp(end,.53)+v*1.6;cross=(tip-p).cross(direction+axis*.37+up*rng.random()).normalized()*w*.68
            a=len(verts);verts.extend([p,p.lerp(tip,.46)+cross,p.lerp(tip,.54)+up*.037,p.lerp(tip,.46)-cross,tip]);faces.extend([(a,a+1,a+2,a+3),(a+1,a+4,a+2),(a+2,a+4,a+3)])
            indices.extend([rng.choice((0,1,1,2,2,2,3,4))]*3)
    g=mesh('Memorial | cedar sprays '+str(idx),leaves[0],False)
    for mat in leaves[1:]:g.materials.append(mat)
    g.polygons.foreach_set('material_index',np.array(indices,dtype='i'));return wood,g
trees=[cedar(i) for i in range(3)]
base=skin('Memorial | planter stone','817c70','b8b4a6',1.64,(.53,.79),.001,('rock_01',1.39))
turn(0,0,[(0,1.09),(.09,1.15),(.19,1.05),(.67,1.28),(.72,1.32),(.79,1.32),(.813,1.27)],44)
pot=mesh('Memorial | stone planters',base)
turn(0,0,[(.807,1.185),(.83,1.16)],48);soil=mesh('Memorial | planting beds',M['Planting | friable soil'])
deps=b.context.evaluated_depsgraph_get()
for side in (-1,1):
    for j,(x,y) in enumerate(((31.7,-589.9),(36.1,-590.1),(40.8,-590.1),(45.3,-590.1),(50.2,-590.3),(54.3,-590.4))):
        x*=side
        hit,ground,_,_,support,_=s.ray_cast(deps,V((x,y,6)),V((0,0,-1)),distance=7)
        assert hit and -.5<ground.z<4.6,(ground,support)
        z=ground.z-.034
        for m in (pot,soil):put(m,(x,y,z))
        scale=rng.uniform(.74,1.06);angle=rng.random()*tau
        for m in trees[(j+side)%3]:put(m,(x,y,z+.81),angle,(scale,)*3)
        print('PLANT',round(x,2),round(z,2),support.name,flush=True)
b.context.view_layer.update()
assert sum(o.name.startswith('Memorial | cedar sprays') for o in col.objects)==12
