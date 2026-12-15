'''Run once on Changan or a descendant with the original square facade batches.

Guancheng 07: Tsinghua Academy of Arts & Design, Chang Shana, lintel photo
https://www.ad.tsinghua.edu.cn/info/1223/28788.htm
08/09: Beijing Central Axis, west portico and north elevation photographs
https://bjaxiscloud.com.cn/web/build/details/1560092873245106178.html
https://bjaxiscloud.com.cn/web/build/details/1560092489097191425.html
The ornament is a shallow, camera-scale interpretation, not a measured survey.
'''
from math import cos, hypot, pi, sin, tau

import bpy


D = bpy.data
stone = 'Pale granite | plucked'
light = 'Travertine | face bed'
enamel = 'Facade | Shiwan enamel'
jobs = []


def batch(group, label, copies, discard, expected):
    # Keep complete solids from the original local-space batch. Validate every
    # target before changing any mesh, including the users outside this group.
    global verts, faces, indices, slots
    col = D.collections[group]
    objects = [o for o in col.objects if o.type == 'MESH' and o.data.name == label]
    if len(objects) != copies:
        raise RuntimeError(f'{label}: expected {copies} instances, found {len(objects)} in {group}')
    mesh = objects[0].data
    if mesh.users != copies:
        raise RuntimeError(f'{label}: expected {copies} users, found {mesh.users}')
    if mesh.get('square_joints') or mesh.is_editmode or mesh.library:
        raise RuntimeError('Already processed or not editable: ' + label)
    slots = {m.name: i for i, m in enumerate(mesh.materials)}
    verts, faces, indices = [], [], []
    keep = {}
    for v in mesh.vertices:
        if not discard(*v.co):
            keep[v.index] = len(verts)
            verts.append(tuple(v.co))
    removed = len(mesh.vertices) - len(verts)
    if removed != expected:
        raise RuntimeError(f'{label}: expected {expected} old vertices, found {removed}')
    for p in mesh.polygons:
        face = tuple(keep[i] for i in p.vertices if i in keep)
        if face:
            if len(face) != len(p.vertices):
                raise RuntimeError('Selection crosses a face: ' + label)
            faces.append(face)
            indices.append(p.material_index)
    jobs.append((mesh, verts, faces, indices))


def loft(mat, rings, closed=False):
    # Local front is -Y. The first section faces out of the solid.
    start, n, count = len(verts), len(rings[0]), len(rings)
    for ring in rings:
        verts.extend(ring)
    if not closed:
        faces.append(tuple(range(start, start+n)))
        faces.append(tuple(reversed(range(len(verts)-n, len(verts)))))
    for k in range(count if closed else count-1):
        a, b = start+k*n, start+(k+1)%count*n
        for i in range(n):
            j = (i+1)%n
            faces.append((a+i, b+i, b+j, a+j))
    indices.extend([slots[mat]] * (len(faces)-len(indices)))


def slab(mat, x, y, z, w, d, h, bevel=.012):
    loft(mat, [[(x+i*(w/2-t), depth, z+j*(h/2-t))
                for i, j in ((-1,-1), (1,-1), (1,1), (-1,1))]
               for depth, t in ((y, bevel), (y+bevel, 0), (y+d, 0))])


def boss(mat, x, y, z, rx, rz, lobes=0):
    # Rounded edge and scalloped, overlapping courses rather than flat stars.
    n = max(20, 6*lobes)
    rings = []
    for size, depth in ((.58, 0), (.9, .018), (1, .048), (1, .115)):
        ring = []
        for i in range(n):
            a = tau*i/n
            r = size*(1+.095*sin(lobes*a))
            ring.append((x+rx*r*cos(a), y+depth, z+rz*r*sin(a)))
        rings.append(ring)
    loft(mat, rings)


def band(mat, y, path, depth=.11, closed=False):
    rings = []
    for i, (x, z, w) in enumerate(path):
        a = path[i-1] if i or closed else path[0]
        b = path[(i+1)%len(path)] if closed else path[min(i+1, len(path)-1)]
        dx, dz = b[0]-a[0], b[1]-a[1]
        s = w/hypot(dx, dz)
        rings.append([(x-u*dz*s, y+t, z+u*dx*s) for u, t in
                      ((-1, depth), (-1, .04), (-.52, .009), (0, 0),
                       (.52, .009), (1, .04), (1, depth))])
    loft(mat, rings, closed)


def leaf(mat, x, y, z, angle, length, width, bend=0):
    c, s = cos(angle), sin(angle)
    path = []
    for i in range(8):
        t = i/7
        u, v = length*t, bend*sin(pi*t)
        path.append((x+c*u-s*v, z+s*u+c*v, width*(.06+.94*sin(pi*t)**.72)))
    band(mat, y, path)


# 07. The west stair batch in colonnade.py also carries 22 vertical strips
# at X=-212.501, standing well in front of the new wall face at -217.05.
doors = '48 | East and west | bronze door bays'
west = [o for o in D.collections[doors].objects if o.type == 'MESH'
        and o.name.startswith('Stair | stepped cheek') and o.data.vertices[0].co.x < 0]
if len(west) != 1:
    raise RuntimeError(f'{doors}: expected one west Stair | stepped cheek, found {len(west)}')
batch(doors, west[0].data.name, 1,
      lambda x,y,z: abs(x+212.501) < .068 and 48 < abs(y+400) < 62 and z > 4.4, 22*8)

# Keep the four margins and backing. Three blooms joined by curling foliage.
batch('Facades | Hall', 'Hall | Floral stone relief', 14,
      lambda x,y,z: abs(x) < 3.5 and abs(z-32.07) < 1.35, 6*8+3*80)
for side in (-1, 1):
    for sign in (-1, 1):
        path = []
        for i in range(24):
            t = i/23
            a = -pi/2+1.7*pi*t
            r = 1-.81*t
            path.append((side*(2.06+1.22*r*cos(a)), 32.07+sign*(.39+.82*r*sin(a)), .12-.068*t))
        band(light, 214.28, path)
        for x, z, a in ((.73, .58, .51), (1.33, .38, .98), (2.36, .81, .32), (2.8, .18, .97)):
            leaf(light, side*x, 214.269, 32.07+sign*z, sign*a if side > 0 else pi-sign*a,
                 .72, .16, side*sign*.09)
    boss(light, side*2.27, 214.255, 32.07, .56, .52, 7)
    boss(light, side*2.27, 214.185, 32.07, .29, .26, 5)
for r, y, petals in ((1.19, 214.26, 11), (.91, 214.198, 8), (.6, 214.14, 6), (.31, 214.09, 4)):
    boss(light, 0, y, 32.07, r, .95*r, petals)


# 08. Retain the tile and rafter courses in the same mesh. Each opening has
# one narrow, pierced stone link, not a solid rosette flanked by extra posts.
batch('Facades | Museum', 'Museum | Pierced transom and rafter ends', 11,
      lambda x,y,z: z < 28, 7*8+80)
for sign in (-1, 1):
    slab(light, sign*.87, 218.21, 26.64, .19, .98, 2.36)
for z in (25.52, 26.64, 27.76):
    slab(light, 0, 218.19, z, 1.59, 1.02, .14)
for z in (26.08, 27.2):
    path = []
    for i in range(48):
        a = tau*i/48
        r = 1+.04*cos(6*a)
        path.append((.711*r*cos(a), z+.45*r*sin(a), .094))
    band(light, 218.14, path, .83, True)
    for i in range(4):
        a = pi/4+i*pi/2
        band(light, 218.17, [(0, z, .09), (.5*cos(a), z+.34*sin(a), .068),
                             (.68*cos(a), z+.42*sin(a), .092)], .62)
    boss(light, 0, 218.084, z, .27, .25, 6)

# The original 22 x 5 beveled facing blocks stop just behind the lettering.
# Preserve that plane, the structural core and caps. Shallow beds and alternating
# half-blocks break the full-height joints. A bed falls between the two scripts.
batch('Facades | Museum', 'Museum | Ashlar bookend', 2,
      lambda x,y,z: abs(x) < 7.75 and 211.95 < y < 212.27 and 4 < z < 38.12, 110*24)
slab(stone, 0, 211.968, 21, 15.48, .22, 33.98, .004)
pitch = 15.48/8
levels = [4.01+i*(27.3-4.01)/23 for i in range(24)] + [28.5+1.055*i for i in range(10)]
for row, (low, high) in enumerate(zip(levels, levels[1:])):
    for k in range(8+row%2):
        left = (k-4-.5*(row%2))*pitch
        a, b = max(-7.74, left), min(7.74, left+pitch)
        slab(light, (a+b)/2, 211.955, (low+high)/2, b-a-.008, .04, high-low-.009, .003)


# 09. A pale sunflower and paired sprays between the eaves. The lower panels
# instead have a round, low-contrast moulding in the colour of their ground.
batch('Facades | Memorial', 'Memorial | Moulded ceramic panel', 36,
      lambda x,y,z: abs(x) < 3.5 and 33.4 < z < 37, 3*80)
for side in (-1, 1):
    band(stone, -41.82, [(side*(.55+2.23*i/16), 35.04-.38*sin(pi*i/16), .078)
                         for i in range(17)])
    for i in range(4):
        x = 1.02+.42*i
        for sign in (-1, 1):
            a = sign*(1.12-.17*i)
            leaf(stone, side*x, -41.838, 34.71, a if side > 0 else pi-a,
                 1.06-.09*i, .2, sign*side*.12)
for i in range(20):
    a = tau*i/20
    leaf(stone, .47*cos(a), -41.845, 35.06+.47*sin(a), a, .81, .143, .045)
boss(stone, 0, -41.909, 35.06, .68, .68, 15)
boss(stone, 0, -41.954, 35.06, .51, .51)

batch('Facades | Memorial', 'Memorial | Pier spandrel', 40,
      lambda x,y,z: abs(x) < 2, 80)
band(enamel, -47.495, [(1.38*cos(i*tau/48), 24.13+1.38*sin(i*tau/48), .076)
                       for i in range(48)], closed=True)
for i in range(16):
    a = tau*i/16
    leaf(enamel, .97*cos(a), -47.505, 24.13+.97*sin(a), a+1.02, .76, .12, .068)
boss(enamel, 0, -47.485, 24.13, .81, .81, 12)
boss(enamel, 0, -47.54, 24.13, .62, .62)

# Narrow the eleven courses' dark reveals (20 mm gap + two 15 mm chamfers).
# Only the end rings of the facing stones move, never the core, foot or cap.
batch('Facades | Memorial', 'Memorial | Jointed granite pier', 44,
      lambda x,y,z: False, 0)
changed = 0
for i, (x, y, z) in enumerate(verts):
    row = round((z-5.9)/1.98)
    mid = 5.9+row*1.98
    if 0 <= row < 11 and abs(max(abs(x), abs(y))-1.095) < .016 and abs(z-mid) > .96:
        dz = .987 if abs(z-mid) > .975 else .983
        verts[i] = (x, y, mid+(dz if z > mid else -dz))
        changed += 1
if changed != 11*24:
    raise RuntimeError(f'Memorial pier: expected 264 facing vertices, found {changed}')

for mesh, verts, faces, indices in jobs:
    mesh.clear_geometry()
    mesh.from_pydata(verts, [], faces)
    mesh.polygons.foreach_set('material_index', indices)
    mesh.update()
    mesh['square_joints'] = True
    print('SQUARE JOINTS', mesh.name, mesh.users, len(verts), len(faces), flush=True)
