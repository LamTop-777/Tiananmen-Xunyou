'''Square-facing exteriors for Tiananmen-Guangying.blend. Run once with -P.

Fitted by eye to the existing scene. Wikimedia Commons photo references:
Windmemories, 20251026 Great Hall of the People; Daniel Case, National Museum
of China west facade, straight view; David Castor, Mausoleum of Mao Zedong.
'''
from math import cos, sin, pi, tau
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector


D = bpy.data
scene = bpy.context.scene
if Path(D.filepath).name != 'Tiananmen-Guangying.blend':
    raise RuntimeError('Expected the Guangying exterior meshes')
if any('Facade | ' + key in D.objects for key in ('museum', 'hall', 'memorial')):
    raise RuntimeError('Facade cameras already present')


def remove_parts(name, match, expected):
    # Source batches contain unrelated buildings, steps and railings. Never
    # cut through a solid or edit a mesh used by another object.
    mesh = D.objects[name].data
    if mesh.users != 1:
        raise RuntimeError('Shared source: ' + name)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    discard = []
    count = 0
    for v in bm.verts:
        if v.tag:
            continue
        part = [v]
        v.tag = True
        for p in part:
            for edge in p.link_edges:
                q = edge.other_vert(p)
                if not q.tag:
                    q.tag = True
                    part.append(q)
        mid = sum((p.co for p in part), Vector()) / len(part)
        if match(*mid, len(part)):
            discard.extend(part)
            count += 1
    if count != expected:
        bm.free()
        raise RuntimeError(f'{name}: expected {expected} parts, found {count}')
    bmesh.ops.delete(bm, geom=discard, context='VERTS')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def retire(name):
    ob = D.objects[name]
    ob.hide_render = ob.hide_viewport = True


def group(label):
    col = D.collections.new('Facades | ' + label)
    scene.collection.children.link(col)
    return col


def finish(label, rgb, rough, metallic=0):
    mat = D.materials.new('Facade | ' + label)
    mat.diffuse_color = tuple((c / 255) ** 2.2 for c in bytes.fromhex(rgb)) + (1,)
    p = mat.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = mat.diffuse_color
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metallic
    return mat


stone = D.materials['Pale granite | plucked']
light = D.materials['Travertine | face bed']
brass = D.materials['Oxidised brass | window members']
gold = D.materials['Gilt bronze']
granite = D.materials['Granite']
bronze = finish('Blackened bronze', '40362d', .32, .64)
green = finish('Mineral green', '345049', .51, .26)
clay = finish('Glazed umber', '9d5129', .28, .11)
amber = finish('Honey glaze', 'c8873f', .31, .19)
rose = finish('Porphyry', '804e43', .39)
porcelain = finish('Shiwan enamel', 'c5a776', .37)
glass = finish('Blue grey spandrel glass', '233844', .16, .27)
glass.node_tree.nodes.get('Principled BSDF').inputs['Coat Weight'].default_value = .68

# Local X goes right as seen from the square, Y recedes into the portico.
# Batch a whole repeat in one mesh, including all its material assignments.
verts, faces, slots, indices = [], [], {}, []


def relief(mat, outline, front, back):
    a, n = len(verts), len(outline)
    for y in (front, back):
        verts.extend((x, y, z) for x, z in outline)
    faces.append(tuple(range(a, a+n)))
    faces.append(tuple(reversed(range(a+n, a+2*n))))
    for i in range(n):
        j, k = a+i, a+(i+1) % n
        faces.append((j, j+n, k+n, k))
    indices.extend([slots.setdefault(mat, len(slots))] * (n+2))


def box(mat, x, y, z, w, d, h):
    relief(mat, [(x-w/2, z-h/2), (x+w/2, z-h/2),
                 (x+w/2, z+h/2), (x-w/2, z+h/2)], y-d/2, y+d/2)


def rosette(mat, x, y, z, r):
    for i in range(8):
        a = i*pi/4
        relief(mat, [(x+r*s*cos(a+t), z+r*s*sin(a+t))
                     for s, t in ((.16, 0), (.62, -.31), (1, 0), (.62, .31))], y-.07, y+.03)
    relief(mat, [(x+r*.24*cos(i*pi/4), z+r*.24*sin(i*pi/4)) for i in range(8)], y-.12, y+.02)


def batch(label, bevel=0):
    mesh = D.meshes.new(label)
    mesh.from_pydata(verts, [], faces)
    for mat in slots:
        mesh.materials.append(mat)
    mesh.polygons.foreach_set('material_index', indices)
    if bevel:
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, affect='EDGES')
        bm.to_mesh(mesh)
        bm.free()
    mesh.update()
    for buf in (verts, faces, slots, indices):
        buf.clear()
    return mesh


def place(mesh, angle, x=0, y=0):
    ob = D.objects.new(mesh.name, mesh)
    col.objects.link(ob)
    ob.location = (x*cos(angle)-y*sin(angle), center+x*sin(angle)+y*cos(angle), 0)
    ob.rotation_euler.z = angle


east, west = -pi/2, pi/2
center = -400

# The bronze entrance grids in collection 48 are intact. Build the reveals
# around their existing panes (depth 235.27), keeping the paired pulls clear.
for angle, label in ((west, 'Hall'), (east, 'Museum')):
    col = group(label)
    jamb = 1.34 if angle == west else .74
    for side in (-1, 1):
        box(stone, side*(3.725-jamb/2), 234.44, 16.51, jamb-.012, 1.82, 25.02)
        box(bronze, side*(3.71-jamb), 234.95, 16.51, .14, .63, 24.93)
        box(brass, side*(3.68-jamb), 234.59, 16.51, .07, .11, 24.91)
    for z, h in ((9.52, 1.69), (20.32, .38), (28.13, 1.92)):
        box(stone, 0, 234.51, z, 7.45-2*jamb, 1.63, h)
        box(brass, 0, 233.65, z-h/2+.06, 7.45-2*jamb, .19, .1)
    if angle == west:
        for z in (10.58, 19.91, 20.92, 26.86):
            box(light, 0, 234.2, z, 7.47-2*jamb, 1.46, .48)
    surround = batch(label + ' | Set-back entrance lights', .014)
    limit = 7 if angle == west else 6
    for i in range(-limit, limit+1):
        place(surround, angle, i*7.45)

    # Glazed wing bays stop short of the two end elevations.
    w = 4.18 if angle == west else 4.94
    for sign in (-1, 1):
        box(light, sign*(4+w/2)/2, 224.48, 17.83, 3.988-w/2, 4.14, 27.67)
        box(bronze, sign*w/2, 225.28, 17.8, .19, .46, 27.6)
    for i in range(3):
        z = 8.8 + i*9.1
        box(stone, 0, 224.28, z-4.08, w, 3.73, 1.44)
        box(light, 0, 223.68, z-3.41, w+.42, 3.13, .22)
        box(D.materials['Bronze glass | bay ' + str(i+1)], 0, 225.62, z+.55, w, .16, 7.76)
        for u in (-1, 0, 1):
            box(bronze, u*w/4, 225.41, z+.55, .089, .29, 7.76)
        for dz in (-1.63, .58, 2.8, 4.37):
            box(brass, 0, 225.36, z+dz, w, .18, .095)
    box(light, 0, 224.24, 30.96, w, 3.78, 1.28)
    wing = batch(label + ' | Recessed wing windows', .012)
    start = 72 if angle == west else 68
    for sign in (-1, 1):
        for u in range(start, 161, 8):
            place(wing, angle, sign*u)
    box(green if angle == west else bronze, 0, 218.71, 34.63, 7.99, 3.36, 1.49)
    box(clay, 0, 218.75, 35.87, 7.99, 4.29, 1.03)
    box(amber, 0, 218.71, 36.46, 7.99, 4.67, .2)
    for i in range(24):
        box(amber, (i-11.5)/3, 216.57, 35.87, .088, .17, .98)
    edge = batch(label + ' | Wing tile course')
    for sign in (-1, 1):
        for u in range(start, 161, 8):
            place(edge, angle, sign*u)

    if angle == west:
        hall = col
    else:
        museum = col


# Great Hall: leave the original crest, twelve tapered shafts and soffit
# coffers exposed. The end walls return behind the outermost shafts.
col = hall
box(rose, 0, 221, 4.28, 4.57, 4.57, .55)
box(rose, 0, 221, 4.62, 4.33, 4.33, .18)
foot = batch('Hall | Porphyry plinth', .04)
for k in range(12):
    place(foot, west, (k-5.5)*9.35)

box(stone, 0, 227.22, 16.72, 13.18, 19.82, 25.46)
for row in range(16):
    for k in range(-2, 3):
        box(light, k*2.64, 217.22, 4.79+row*1.58, 2.619, .34, 1.56)
box(granite, 0, 216.94, 4.49, 13.26, .74, .98)
end = batch('Hall | Coursed return', .009)
for sign in (-1, 1):
    place(end, west, sign*61.4)

for mat, z, depth, w, h in ((light, 29.64, 214.36, 136.4, .55),
                            (stone, 32.07, 214.74, 136, 4.34),
                            (light, 34.32, 214.13, 136.53, .29),
                            (green, 35.07, 213.91, 137.3, 1.24),
                            (bronze, 35.76, 213.58, 138.1, .22),
                            (green, 36.07, 212.66, 139.62, .45),
                            (clay, 36.67, 211.94, 141.4, .76),
                            (amber, 37.15, 211.78, 141.73, .26),
                            (stone, 37.78, 215.16, 135.7, 1.08),
                            (green, 38.36, 214.91, 136.2, .22),
                            (clay, 38.79, 214.14, 137.6, .68),
                            (amber, 39.2, 213.92, 138.1, .19)):
    box(mat, 0, (depth+238)/2, z, w, 238-depth, h)
place(batch('Hall | Returned glazed cornice', .024), west)

# Set the carved fields behind the raised stone margins, below the tile drip.
box(granite, 0, 214.57, 32.07, 7.16, .42, 2.94)
for sign in (-1, 1):
    box(light, sign*3.61, 214.28, 32.07, .17, .41, 3.19)
    box(light, 0, 214.28, 32.07+sign*1.53, 7.12, .41, .15)
    for k in range(3):
        box(stone, sign*(1.43+.64*k), 214.24, 32.07, .22, .26, 1.65-.31*k)
for u in (-2.35, 0, 2.35):
    rosette(stone, u, 214.12, 32.07, 1.24 if not u else .91)
panel = batch('Hall | Floral stone relief')
for i in range(-7, 8):
    if i:
        place(panel, west, i*9.16)
for i in range(-4, 5):
    box(green, i*.34, 211.91, 36.67, .102, .2, .74)
    box(amber, i*.34, 214.1, 38.78, .084, .18, .63)
for i in (-1, 0, 1):
    box(brass, i*1.02, 213.82, 35.28, .28, .35, .73)
    box(light, i*1.02, 214, 34.68, .49, .4, .51)
tiles = batch('Hall | Eave comb and modillions')
for i in range(-22, 23):
    place(tiles, west, 3.06*i)

# The deeper eave would clip the top of the crest. Offset only the Hall
# instances, never the linked relief meshes shared with Tiananmen.
for ob in D.collections['49 | Hall | fluted capitals and soffits'].objects:
    if ob.name.startswith('Crest | '):
        ob.location.x += 1.35
relief(brass, [(3.47*cos(t*tau/64), 34.56+3.47*sin(t*tau/64)) for t in range(64)], 211.36, 214.81)
place(batch('Hall | Crest mounting drum'), west)


# Museum: the original marble batch also contains the Hall plinth. Replace
# only the mismatched short piers and full-span header, not the west solids.
col = museum
remove_parts('04E | Museum | Marble', lambda x,y,z,n: 210 < x < 230 and z > 4, 65)
remove_parts('04E | Museum | Granite', lambda x,y,z,n: 222 < x < 224 and z > 27, 2)
remove_parts('04E | Museum | Patinated bronze', lambda x,y,z,n: x < 215, 49)
for name in ('Museum | bronze thunder fret', 'Museum | ashlar and column bases',
             'Museum | name frieze'):
    retire(name)

pitch = 8.64
for z, w, h in ((4.28, 2.73, .56), (4.72, 2.51, .34), (14.52, 2.05, 19.28),
                (24.18, 2.39, .27), (24.45, 2.65, .32), (26.48, 1.91, 3.88)):
    box(light, 0, 0, z, w, w+.27, h)
for k in range(1, 9):
    box(stone, 0, -1.163, 4.88+k*2.14, 2.03, .026, .027)
pier = batch('Museum | Stepped square pier', .011)
for i in range(10):
    for depth in (218.82, 229.9):
        place(pier, east, (i-4.5)*pitch, depth)

for depth in (218.82, 229.9):
    box(light, 0, depth, 24.91, 95.22, 2.46, .79)
    box(stone, 0, depth, 25.38, 95.22, 2.7, .19)
    box(light, 0, depth, 28.08, 95.22, 2.94, .56)
for i in range(-5, 6):
    box(light, i*pitch, 225, 28.23, .42, 18.3, .52)
box(stone, 0, 225.5, 30.02, 95.22, 21.82, 3.36)
box(rose, 0, 225, 31.84, 96, 23.5, .58)
box(clay, 0, 224.25, 32.61, 96.32, 25.22, 1.03)
box(amber, 0, 224, 33.19, 96.83, 25.88, .19)
box(light, 0, 225, 34.9, 95.26, 22.55, 3.3)
box(stone, 0, 225, 36.68, 95.46, 23.04, .32)
place(batch('Museum | Open transom and tiled header', .019), east)

for sign in (-1, 1):
    box(light, sign*2.32, 218.7, 26.64, .33, 1.04, 2.36)
    for k in range(2):
        box(stone, sign*(.88+.23*k), 218.43, 26.62, .16, .46, 2.05-.46*k)
box(stone, 0, 218.74, 26.64, 1.56, .72, 2.35)
rosette(light, 0, 218.29, 26.64, .77)
for i in range(-10, 11):
    box(clay, i*.411, 211.61, 32.61, .091, .22, 1.01)
    box(brass, i*.411, 214.54, 30.72, .122, .25, 1.48)
transom = batch('Museum | Pierced transom and rafter ends')
for i in range(-5, 6):
    place(transom, east, i*pitch)

# Two ashlar pylons, with the existing raised inscription on each shoulder.
box(stone, 0, 224.44, 21.56, 15.52, 24.56, 37.2)
for row in range(22):
    for k in range(-2, 3):
        box(light, k*3.1, 212.11, 4.79+row*1.55, 3.079, .31, 1.531)
for z, w, h in ((4.25, 15.81, .51), (26.72, 15.77, .23), (28.95, 15.77, .19),
                (36.41, 15.99, .52), (38.16, 16.28, .55), (39.06, 16.86, .33),
                (39.62, 17.45, .45), (40.16, 17.85, .65), (40.7, 18.22, .44)):
    box(light, 0, 224.44, z, w, w+9.1, h)
box(granite, 0, 224.44, 41.04, 17.7, 26.67, .31)
tower = batch('Museum | Ashlar bookend', .008)
for sign in (-1, 1):
    place(tower, east, 55.24*sign)
landmarks = D.collections['30 | Landmark finishing']
letters = sorted((o for o in landmarks.objects if 208.6 < o.location.x < 208.8
                  and 31.4 < o.location.z < 31.5), key=lambda o: -o.location.y)
assert len(letters) == 7
for i, ob in enumerate(letters):
    ob.location = (211.94, -400+55.24+(3-i)*1.47, 27.86)
    ob.scale = (.39,)*3
    ob.material_slots[0].link = 'OBJECT'
    ob.material_slots[0].material = bronze
    other = ob.copy()
    col.objects.link(other)
    other.location.y -= 110.48

# A fixed gilded star boss on a ribbed red ceramic field. No flag geometry.
red = finish('Red enamel', '93242b', .27, .21)
box(red, 0, 213.22, 35.27, 26.12, 1.1, 3.88)
for i in range(-24, 25):
    box(red, i*.53, 212.65, 35.28, .17, .24, 3.87)
for radius, depth, mat in ((3.06, 212.19, brass), (2.84, 212.03, gold), (2.66, 211.96, red)):
    relief(mat, [(radius*cos(t*tau/48), 36.61+radius*sin(t*tau/48)) for t in range(48)], depth, depth+.56)
relief(gold, [(r*cos(a), 36.61+r*sin(a)) for i in range(10)
              for r, a in [(1.04 if i%2 else 2.46, pi/2+i*pi/5)]], 211.66, 212.11)
place(batch('Museum | Enamel frieze and gilt boss'), east)


# Chairman Mao Memorial Hall. Retain the original podium, balustrades,
# roof deck and stair treads, including those in the same mesh as the shafts.
col = group('Memorial')
center = -646
south = '15B | South podium and colonnade | '
remove_parts('04D | Paving and monuments | Marble', lambda x,y,z,n: n == 32, 76)
remove_parts(south + 'Limestone trim', lambda x,y,z,n: n == 160, 152)
remove_parts(south + 'Patinated bronze', lambda x,y,z,n: z > 31, 1)
retire('04D | Paving and monuments | Imperial yellow')
retire(south + 'Imperial yellow')
retire('Memorial | dark stone tablet')

# Eleven spans with a wider central approach. Count each corner once.
positions = [5.35, 14.22, 22.85, 31.2, 39.25, 47]
axes = [-x for x in reversed(positions)] + positions
box(granite, 0, 0, 4.34, 2.62, 2.62, .68)
box(stone, 0, 0, 4.78, 2.44, 2.44, .25)
box(stone, 0, 0, 15.79, 2.12, 2.12, 21.83)
for row in range(11):
    box(light, 0, 0, 5.9+row*1.98, 2.19, 2.19, 1.96)
box(stone, 0, 0, 26.79, 2.27, 2.27, .26)
box(light, 0, 0, 27.04, 2.6, 2.6, .31)
shaft = batch('Memorial | Jointed granite pier', .015)

# The opaque glass closes each bay. Its face is 1.17 m behind the returns
# but forward of the original window grilles, including the side elevations.
box(glass, 0, -43.64, 14.98, 6.88, .16, 21.96)
for side in (-1, 1):
    box(stone, side*3.8, -44.07, 15.54, .71, 1.64, 23.08)
    box(brass, side*3.42, -44.06, 14.99, .12, .83, 21.98)
for i in range(-2, 3):
    box(bronze, i*1.14, -43.87, 14.97, .12, .31, 21.94)
    box(brass, i*1.14, -44.04, 14.97, .04, .055, 21.94)
for z in (4.31, 7.88, 9.03, 11.86, 14.79, 17.72, 20.65, 23.58, 25.87):
    box(brass, 0, -43.83, z, 6.86, .22, .114)
for z, h in ((4.24, .48), (8.45, .92), (15.02, .64), (21.03, .71), (25.86, 2.49)):
    box(bronze, 0, -44.05, z, 6.85, .54, h)
    box(brass, 0, -44.35, z+h/2-.14, 6.86, .09, .12)
for i in (-1, 0, 1):
    for sign in (-1, 1):
        x = i*2.28+sign*.15
        box(brass, x, -44.19, 5.83, .054, .059, .99)
        for z in (5.38, 6.28):
            box(brass, x, -43.97, z, .062, .47, .06)
window = batch('Memorial | Recessed bronze lights', .009)

# Corner masonry closes the ends of the shadowed colonnade on both axes.
box(stone, 0, 0, 15.56, 15.82, 15.82, 23.12)
for row in range(12):
    box(light, 0, -7.91, 4.96+1.92*row, 15.78, .25, 1.89)
    box(light, -7.91, 0, 4.96+1.92*row, .25, 15.78, 1.89)
corner = batch('Memorial | Stone corner returns', .01)

# Shallow ceramic infill panels and projecting eaves. The bands turn the
# corners as complete slabs rather than overlapping coincident edge strips.
for z, half, h, mat in ((26.91, 51.3, .38, stone), (27.22, 52.35, .29, light),
                        (27.64, 53.06, .56, stone), (28.18, 53.46, .53, light),
                        (28.55, 53.55, .24, bronze), (29.29, 53.76, 1.26, clay),
                        (30.02, 54.04, .24, amber), (30.49, 54.23, .72, clay),
                        (30.99, 54.46, .32, amber), (34.3, 41.4, 6.36, granite),
                        (37.68, 42.3, .43, stone), (38.13, 43.28, .51, light),
                        (38.48, 43.93, .23, bronze), (39.08, 44.21, .98, clay),
                        (39.66, 44.51, .22, amber), (40.03, 44.65, .56, clay),
                        (40.42, 44.89, .26, amber), (40.63, 44.52, .18, granite)):
    box(mat, 0, 0, z, half*2, half*2, h)
place(batch('Memorial | Double eaves and upper drum', .027), 0)

box(stone, 0, -41.54, 34.35, 9.16, .42, 6.26)
for sign in (-1, 1):
    box(light, sign*4.09, -41.73, 34.35, .94, .8, 6.29)
    box(light, 0, -41.81, 34.35+sign*2.95, 7.29, .27, .24)
    rosette(porcelain, sign*2.31, -41.82, 35.22, 1.06)
rosette(light, 0, -41.86, 35.22, 1.64)
ceramic = batch('Memorial | Moulded ceramic panel')

box(stone, 0, -47, 21.9, 6.79, 1.46, .83)
box(stone, 0, -47, 26.43, 6.79, 1.51, .94)
box(porcelain, 0, -47, 24.13, 4.42, .84, 3.88)
for sign in (-1, 1):
    box(light, sign*2.21, -47.39, 24.13, .18, .44, 3.81)
    box(light, 0, -47.39, 24.13+sign*1.79, 4.35, .44, .16)
rosette(light, 0, -47.47, 24.13, 1.28)
screen = batch('Memorial | Pier spandrel')
angles = (0, pi/2, pi, -pi/2)
for r, z, h, pitch in ((53.76, 29.28, 1.18, 3.06), (44.21, 39.07, .94, 2.52)):
    for k in range(-4, 5):
        box(amber, k*pitch/9, -r-.016, z, .103, .14, h)
    for k in (-1, 0, 1):
        box(stone, k*pitch/3, -r+.24, z-h/2-.46, .24, .54, .49)
    drip = batch('Memorial | Glazed ribs and dentils')
    for angle in angles:
        for i in range(-17, 18):
            place(drip, angle, pitch*i)
for angle in angles:
    for x in axes[:-1]:
        place(shaft, angle, x, -47)
    for left, right in zip(axes, axes[1:]):
        if left*right > 0:
            place(screen, angle, (left+right)/2)
    for i in range(-3, 4):
        place(window, angle, 8.31*i)
    place(corner, angle, -37, -37)
    for i in range(-4, 5):
        place(ceramic, angle, 9.2*i)

# Linked inscriptions on the north and south elevations.
box(light, 0, -48.42, 24.05, 8.77, 1.05, 5.9)
box(stone, 0, -48.98, 24.05, 8.12, .24, 2.51)
for side in (-1, 1):
    box(light, side*4.06, -49.09, 24.05, .22, .29, 2.71)
    box(light, 0, -49.09, 24.05+side*1.32, 8.31, .29, .21)
    box(stone, 0, -48.42, 24.05+side*2.75, 8.84, 1.54, .41)
tablet = batch('Memorial | Inscription surround', .019)
for angle in (0, pi):
    place(tablet, angle)
inscription = sorted((o for o in landmarks.objects if -592.8 < o.location.y < -592.78
                      and 26 < o.location.z < 26.1), key=lambda o: -o.location.x)
assert len(inscription) == 6
for i, ob in enumerate(inscription):
    ob.location = ((2.5-i)*1.26, -596.88, 24.05)
    ob.scale = (.413,)*3
    other = ob.copy()
    col.objects.link(other)
    other.location = (-ob.location.x, center-49.12, 24.05)
    other.rotation_euler.z = 0


# Horizontal optical axes with lens rise, composed for the file's 16:9 frame.
# Exposure is metadata for the calling stack; never activate a camera here.
col = group('Views')
for key, eye, target, lens, ev in (
        ('museum', (76, -398, 4.8), (212, -400, 21.8), 33.3, .60),
        ('hall', (-72, -378, 4.9), (-214, -397.4, 21.6), 31.6, 1.02),
        ('memorial', (0, -494, 10.2), (0, -593, 19.4), 29, .65)):
    name = 'Facade | ' + key
    data = D.cameras.new(name)
    cam = D.objects.new(name, data)
    col.objects.link(cam)
    cam.location = eye
    direction = Vector(target) - cam.location
    rise, direction.z = direction.z, 0
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    data.lens = lens
    data.clip_end = 3000
    data.shift_y = rise*lens / (direction.length*data.sensor_width)
    cam['exposure_ev'] = ev
