'''Shicheng exteriors, fitted to the scene, not a measured reconstruction.

References: gmp, National Museum of China, west court and section;
Windmemories, 20251026 Great Hall of the People; David Castor, Mao Memorial.
'''
from math import cos, sin, pi, tau

import bpy


def xunyou_facades():
    data = bpy.data
    name = 'Xunyou | Square facades'
    if name in data.collections:
        if not data.collections[name].get('complete'):
            raise RuntimeError('Incomplete or unrelated collection: ' + name)
        print('XUNYOU FACADES already built', flush=True)
        return

    # Local x runs right as seen from outside, y recedes into each building.
    west, east = pi/2, -pi/2
    sides = (-1, 1)
    around = (0, west, pi, east)
    stone, ashlar, dark, marble, bronze, brass, rose, green, clay, honey, glass = (
        data.materials[key] for key in (
            'Pale granite | plucked', 'Travertine | face bed', 'Basalt | honed steps',
            'Marble', 'Facade | Blackened bronze', 'Oxidised brass | window members',
            'Facade | Porphyry', 'Facade | Mineral green', 'Facade | Glazed umber',
            'Facade | Honey glaze', 'Bronze glass | bay 1'))

    # Original 04 meshes mix buildings and street furniture. Check the known
    # corners before any write and never move those objects as a whole.
    edits, moves, replaced = [], [], []

    def adjust(label, count, change):
        obj = data.objects[label]
        mesh = obj.data
        if (mesh.users != 1 or mesh.is_editmode or mesh.library or obj.parent or
                not obj.matrix_basis.is_identity):
            raise RuntimeError('Unexpected shared or transformed batch: ' + label)
        points = []
        for v in mesh.vertices:
            co = change(*v.co)
            if co is not None:
                points.append((v.index, co))
        if len(points) != count:
            raise RuntimeError(f'{label}: expected {count} coordinates, got {len(points)}')
        edits.append((mesh, points))

    def group(label, prefix, n):
        found = [o for o in data.collections[label].objects if o.type == 'MESH'
                 and o.name.startswith(prefix) and not o.parent and not o.library]
        if len(found) != n:
            raise RuntimeError(f'{label}: expected {n} {prefix}, got {len(found)}')
        return found

    doors = '48 | East and west | bronze door bays'
    for key in ('cut nosings and joints', 'stepped cheek', 'brushed rail'):
        replaced.extend(group(doors, 'Stair | ' + key, 2))
    for key in ('deep jambs', 'anodised bronze', 'separate reflecting lights', 'paired pulls'):
        a, b = group(doors, 'Entrance | ' + key, 2)
        if a.data.vertices[0].co.x * b.data.vertices[0].co.x >= 0:
            raise RuntimeError('Cannot isolate museum entrance: ' + key)
        moves.append((a if a.data.vertices[0].co.x > 0 else b, (35, 0, 0)))

    # Keep the original twenty granite blocks per flight. The Hall has a
    # half landing; the Museum narrows between its two pylons.
    def flight(hall):
        if hall:
            return [202.6 + .42*j + (1.68 if j >= 14 else 0) for j in range(28)] + [216]
        return [202.6 + .48*j for j in range(27)]

    for hall, label in ((True, '04W | Great Hall | '), (False, '04E | Museum | ')):
        runs = flight(hall)
        edges = {round(203+.71*j+s*.36, 3): (j, runs[j+(s > 0)])
                 for j in range(20) for s in sides}

        def reshape(x, y, z):
            if abs(abs(y+400)-62) < .001 and round(abs(x), 3) in edges:
                j, r = edges[round(abs(x), 3)]
                if z == 0 or abs(z-.2*(j+1)) < .001:
                    return (-r if hall else r), y, (j+1)*4/(len(runs)-1) if z else 0

        adjust(label+'Granite', 160, reshape)

    # Open the court in plan and roof. Only the near four corners of each
    # bounding solid change. Reinstate both flanking wings below.
    museum = '04E | Museum | '
    for mat, x0, half, low, high in (('Granite', 238, 165, 0, 36), ('Marble', 232.5, 169, 36, 38)):
        adjust(museum+mat, 4, lambda x, y, z: (x+35, y, z) if
               x == x0 and abs(y+400) == half and z in (low, high) else None)
    for mat, boxes in (('Black lacquer', 15), ('Gilt bronze', 30), ('Patinated bronze', 180)):
        adjust(museum+mat, 8*boxes, lambda x, y, z: (x+35, y, z) if
               235.4 < x < 238.2 and abs(y+400) < 56 and 3.9 < z < 29.2 else None)
    for ob in group('Facades | Museum', 'Museum | Set-back entrance lights', 13):
        moves.append((ob, (35, 0, 0)))

    # Recess all four wall layers together to free the corner ambulatory.
    base = '04D | Paving and monuments | '
    podium = '15B | South podium and colonnade | '
    inset = 4.8
    k = (43-inset)/43

    def recess(x, y, z):
        if abs(x) < 43.5 and abs(y+646) < 43.5 and 3.99 < z < 28.01:
            return x*k, -646+(y+646)*k, z

    for prefix, parts in ((base, (('Granite', 1), ('Black lacquer', 34),
                                  ('Patinated bronze', 102), ('Marble', 136))),
                          (podium, (('Recessed window glass', 38), ('Patinated bronze', 114),
                                    ('Marble', 152)))):
        for mat, boxes in parts:
            adjust(prefix+mat, 8*boxes, recess)
    for ob in group('Facades | Memorial', 'Memorial | Recessed bronze lights', 28):
        a = ob.rotation_euler.z
        moves.append((ob, (-inset*sin(a), inset*cos(a), 0)))
    corners = group('Facades | Memorial', 'Memorial | Stone corner returns', 4)

    # district_v8 defines boxes by BASE z. The last marble tread ends at
    # 3.24, not 4. Reuse all 18 on each approach and add six more.
    steps = [(-63.033+.435*i, .18*(i+1)) for i in range(5)]
    steps += [(-60.858+.294*i, 1.08+2.92*i/18) for i in range(19)]
    rims = {round(62.8-.435*i+s*.2325, 4): (i, -steps[i+(s < 0)][0])
            for i in range(18) for s in sides}

    def marble_stairs(x, y, z):
        if abs(x) == 26.5 and 55 < abs(y+646) < 64 and z < 3.25:
            j, r = rims[round(abs(y+646), 4)]
            return x, -646+(r if y > -646 else -r), (steps[j][1] if z > .18*j+.09 else 0)

    adjust(podium+'Marble', 36*8, marble_stairs)

    col = data.collections.new(name)
    verts, faces, slots, indices = [], [], {}, []

    def solid(mat, rings):
        a, n = len(verts), len(rings[0])
        for row in rings:
            verts.extend(row)
        faces.append(tuple(reversed(range(a, a+n))))
        for _ in rings[1:]:
            for i in range(n):
                p, q = a+i, a+(i+1) % n
                faces.append((p, q, q+n, p+n))
            a += n
        faces.append(tuple(range(a, a+n)))
        indices.extend([slots.setdefault(mat, len(slots))]*(2+(len(rings)-1)*n))

    def block(mat, x, y, z, w, d, h, rise=0):
        solid(mat, [[(x+i*w/2, y+j*d/2, z+t*h/2+j*rise/2)
                     for i, j in ((-1,-1),(1,-1),(1,1),(-1,1))] for t in sides])

    center = -400

    def put(label, places):
        mesh = data.meshes.new('Xunyou | '+label)
        mesh.from_pydata(verts, [], faces)
        for mat in slots:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set('material_index', indices)
        mesh.update()
        for a, x, y in places:
            obj = data.objects.new(mesh.name, mesh)
            col.objects.link(obj)
            obj.rotation_euler.z = a
            obj.location = (x*cos(a)-y*sin(a), center+x*sin(a)+y*cos(a), 0)
        for buf in (verts, faces, slots, indices):
            buf.clear()

    for hall, angle, tag in ((True, west, 'Hall'), (False, east, 'Museum')):
        runs = flight(hall)
        n = len(runs)-1
        for j, (a, b) in enumerate(zip(runs, runs[1:])):
            top = (j+1)*4/n
            w = 124 if hall or j < 20 else 94.92
            if j >= 20:
                block(stone, 0, (a+b)/2, (top-.03)/2, w, b-a, top-.03)
            cap = top if j == n-1 else top+.009
            block(stone if hall else ashlar, 0, (a+b)/2-.008, cap-.051, w+.016, b-a+.016, .102)
            block(dark, 0, a-.008, top-.109, w-.012, .022, .038)
        for s in sides:
            for lo, hi in ([(0,14),(14,28)] if hall else [(0,26)]):
                a, b = runs[lo], runs[hi]
                z, rise = 4*lo/n, 4*(hi-lo)/n
                end = b-(1.68 if hall and not lo else 0)
                for x in ([18.7, 37.4, 58.4] if hall else [17.28, 34.56, 46.25]):
                    for j in range(lo, hi, 3):
                        block(brass, s*x, runs[j]+.15, 4*(j+1)/n+.46, .068, .068, .96)
                    for h in (.52, 1.02):
                        block(brass, s*x, (a+end)/2, z+rise/2+h, .079, end-a, .074, rise)
                        if end < b:
                            block(brass, s*x, (end+b)/2, z+rise+h, .079, b-end, .074)
                x = s*(61.73 if hall else 47.18)
                block(stone, x, (a+end)/2, z+rise/2-.03, .79, end-a, .74, rise)
                block(ashlar, x, (a+end)/2, z+rise/2+.33, .92, end-a, .16, rise)
                if end < b:
                    block(stone, x, (end+b)/2, z+rise+.176, .91, b-end, .47)
        if not hall:
            for s in sides:
                block(stone, s*55.43, 214.4, 2.03, 16.18, 5.74, 4.06)
                block(ashlar, s*55.43, 211.67, 3.88, 16.42, .96, .46)
            block(stone, 0, 215.54, 1.984, 94.95, 1.08, 3.968)
        put(tag+' | flights and strings', [(angle, 0, 0)])

    # Hall: a secondary round order in front of the recessed wing bays.
    profile = [(4,1.46),(4.34,1.46),(4.49,1.31),(4.54,1.35),(4.74,1.13),
               (5.22,1.09),(29.72,.96),(29.81,1.08),(30.04,1.04),(30.56,1.43),(30.76,1.43)]
    solid(ashlar, [[(r*cos(tau*i/24),r*sin(tau*i/24),z) for i in range(24)] for z,r in profile])
    block(stone, 0, 0, 31.14, 3.22, 3.22, .81)
    block(rose, 0, 0, 4.13, 3.1, 3.1, .27)
    put('Hall | wing order', [(west,s*x,219.65) for s in sides for x in range(76,164,8)])
    for s in sides:
        block(stone, s*116, 225.3, 31.72, 96.3, 13.25, .64)
        block(ashlar, s*116, 218.72, 32.04, 96.42, 1.82, .33)
        block(green, s*116, 218.61, 33.52, 96.23, 1.29, .26)
        block(stone, s*116, 217.1, 2.02, 96.3, .58, 4.06)
        for z in (.32, 3.81):
            block(ashlar, s*116, 216.85, z, 96.38, .71, .33)
        block(ashlar, s*164, 228.2, 17.81, 2.52, 19.74, 27.65)
    put('Hall | wing returns', [(west,0,0)])

    # Bronze door pairs, transom lights and hoods. Keep the actual pulls
    # at 234.95 and the original individual reflecting panes behind these.
    for s in sides:
        block(ashlar, s*2.46, 233.63, 6.48, .41, 1.46, 4.96)
        block(bronze, s*2.19, 234.25, 6.37, .18, 1.46, 4.74)
        block(brass, s*2.23, 233.48, 6.36, .084, .15, 4.71)
        for u in (.62,1.69):
            block(bronze, s*u, 234.93, 4.47, 1.01, .3, .77)
            block(brass, s*u, 234.77, 4.5, .81, .055, .39)
        block(bronze, s*1.14, 234.89, 6.14, .13, .35, 4.18)
    for z in (7.43,8.47):
        block(brass, 0, 234.64, z, 4.45, .79, .16)
    for i in range(-5,6):
        block(bronze, i*.385, 234.8, 7.94, .058, .34, .96)
    block(ashlar, 0, 233.67, 8.92, 5.55, 2.06, .43)
    block(stone, 0, 233.84, 4.064, 5.17, 2.38, .13)
    put('Hall | bronze portals', [(west,i*7.45,0) for i in range(-7,8)])

    # Return the cornice along both sides, clear of the crest and relief.
    for s in sides:
        block(stone, s*55.21, 226.46, 16.77, .94, 15.66, 25.62)
        for depth, z, w, h, mat in ((226.97,30.13,68.12,.38,ashlar),
                                    (226.9,33.97,68.31,.24,ashlar),
                                    (225.52,35.73,69.25,.27,green)):
            block(mat, s*w, depth, z, .52, 2*(238-depth), h)
    block(stone, 0, 236.56, 29.14, 109.65, 6.1, .55)
    put('Hall | end abutments', [(west,0,0)])

    # Museum: continue the original building around the open entrance court.
    # The existing end windows, rooftop plant and parapets stay where they are.
    for s in sides:
        block(data.materials['Granite'], s*106.25, 255.5, 18, 117.5, 35, 36)
        block(marble, s*108, 250, 37, 122, 35, 2)
        block(stone, s*54.95, 237.4, 17.84, 15.2, 1.58, 27.75)
        block(ashlar, s*47.26, 252.07, 17.98, .73, 32.72, 28.01)
        block(ashlar, s*46.46, 253.96, 34, 2.16, 26.94, 4.03)
        block(bronze, s*46.83, 253.39, 37.98, .63, 28.43, .41)
        block(ashlar, s*161.86, 230.41, 17.8, 4.62, 15.34, 27.65)
        block(stone, s*111.61, 216.92, 2, 97.72, .44, 4.03)
    block(marble, 0, 237.9, 37, 94, 10.8, 2)
    block(stone, 0, 239.87, 33.7, 95.06, 7.63, 4.66)
    block(stone, 0, 237.65, 29.98, 95.17, 3.05, 3.36)
    block(stone, 0, 259.97, 2, 95.12, 26.14, 4)
    block(ashlar, 0, 242.58, 3.956, 94.86, 55, .106)
    block(ashlar, 0, 270.56, 32.4, 94.98, 5.32, 7.42)
    block(bronze, 0, 267.44, 37.99, 94.25, .78, .47)
    for i in range(-5,6):
        block(dark, 8.64*i, 248.77, 4.02, .098, 38.34, .021)
        block(ashlar, 8.64*i, 235.6, 27.99, .53, 6.89, .72)
    for i in range(5):
        block(dark, 0, 232+i*8.64, 4.02, 93.8, .084, .02)
    put('Museum | open west court', [(east,0,0)])

    # Deep jambs cast onto the court side lights. Bronze fins project
    # independently of the glass. Keep a clear 5-bay central entrance.
    for s in sides:
        block(glass, s*46.81, 0, 17.63, .28, 5.92, 25.14)
        block(stone, s*46.18, 3.07, 17.94, 2.07, .74, 28.01)
        block(stone, s*46.4, 0, 4.61, 1.73, 6.12, 1.24)
        for i in range(-2,3):
            block(brass, s*46.31, i*1.13, 17.62, .88, .108, 25.17)
        for z in (8.72,13.1,17.46,21.84,26.21,30.09):
            block(bronze, s*46.56, 0, z, .32, 5.66, .175)
    put('Museum | court side lights', [(east,0,240.46+6.12*i) for i in range(5)])
    for i in range(-6,7):
        x = 7.45*i
        block(bronze, x, 268.41, 29.02, 7.44, 3.08, .84)
        if abs(i) > 2:
            block(stone, x, 268.67, 5.39, 7.43, 2.01, 2.78)
            for j in range(-3,4):
                block(brass, x+j*.97, 267.74, 17.6, .128, 1.91, 22.08)
        else:
            for s in sides:
                block(bronze, x+s*3.06, 268.72, 6.18, .3, 2.21, 4.36)
                block(brass, x+s*3.03, 267.52, 6.21, .16, .48, 4.4)
            block(dark, x, 268.59, 4.063, 6.21, 3.23, .104)
    block(bronze, 0, 266.93, 8.58, 37.91, 5.83, .48)
    block(brass, 0, 264.03, 8.64, 38.16, .22, .24)
    for j in range(-5,6):
        block(brass, j*3.65, 266.97, 8.22, .21, 5.57, .32)
    put('Museum | bronze entrance canopy', [(east,0,0)])

    # Memorial: the broken approach climbs right over the old concentric
    # podium. Both flights terminate on the original four metre floor.
    center = -646
    for j, (a, top) in enumerate(steps):
        b = steps[j+1][0] if j < 23 else -55
        if j >= 18:
            block(marble, 0, (a+b)/2, (top-.03)/2, 53, b-a, top-.03)
        cap = top if j == 23 else top+.012
        block(ashlar, 0, (a+b)/2-.009, cap-.04, 53.04, b-a+.018, .08)
    for s in sides:
        for x in (9.95,26.36):
            for j, end in ((0,5),(5,23)):
                a, z = steps[j]
                b, h = steps[end]
                block(rose, s*x, (a+b)/2, (z+h)/2-.031, .84, b-a, .56, h-z)
                block(marble, s*x, (a+b)/2, (z+h)/2+.233, .91, b-a, .136, h-z)
            block(marble, s*x, -55.02, 4.15, .928, 1.12, .32)
        # New side skirts stop below the existing cedar beds. Keep the
        # planter feet, their contact planes and both historic railings.
        block(rose, s*43.55, -57.83, 1.99, 33.57, 4.97, 1.67)
        block(stone, s*43.55, -60.14, 1.25, 33.66, .69, .26)
        block(ashlar, s*43.55, -58.51, 2.785, 33.69, 4.12, .156)
        block(marble, s*40.31, -53.11, 4.47, 25.78, .26, .64)
        block(marble, s*40.31, -53.11, 4.095, 25.87, .49, .19)
        block(marble, s*51.35, -53.11, 4.92, 3.41, .32, .188)
        for j in range(9):
            x = s*(27.68+3.15*j)
            block(marble, x, -53.11, 4.66, .42, .42, 1.34)
            block(marble, x, -53.11, 5.36, .51, .51, .163)
    put('Memorial | paired approaches', [(a,0,0) for a in (0, pi)])
    block(rose, 0, -58.01, 2.02, 110.69, 4.58, 1.67)
    block(stone, 0, -60.14, 1.25, 110.72, .69, .26)
    block(ashlar, 0, -58.61, 2.835, 110.76, 3.88, .16)
    block(marble, 0, -53.12, 4.39, 106.44, .31, .79)
    block(marble, 0, -53.12, 4.92, 106.55, .46, .22)
    for j in range(-16,17):
        block(marble, 3.31*j, -53.12, 4.68, .427, .42, 1.39)
        block(marble, 3.31*j, -53.12, 5.38, .51, .51, .16)
    put('Memorial | lateral terraces', [(a,0,0) for a in (west,east)])

    for s in sides:
        block(stone, s*3.56, -39.86, 7.05, .56, 1.35, 6.1)
        block(brass, s*3.24, -39.53, 6.07, .16, 1.31, 4.14)
        block(bronze, s*2.28, -39.18, 6.07, .124, .57, 4.01)
    for j in range(6):
        block(brass, (j-2.5)*1.14, -39.31, 4.58, 1.04, .24, .86)
    block(bronze, 0, -39.99, 8.57, 7.72, 2.41, .65)
    block(honey, 0, -41.23, 8.63, 7.83, .19, .155)
    block(dark, 0, -39.8, 4.061, 6.56, 1.91, .123)
    put('Memorial | entrance portals', [(a,j*8.31,0) for a in (0,pi) for j in (-1,0,1)])
    block(stone, 0, -39.71, 5.26, 7.52, 1.36, 2.52)
    block(ashlar, 0, -39.84, 6.57, 7.68, 1.58, .22)
    put('Memorial | raised sills', [(a,j*8.31,0) for a in around for j in range(-3,4)
                                     if a in (west,east) or abs(j) > 1])

    # Carry the entablature back to the recessed walls, on the original
    # unequal pier axes. Leave the inscription and ceramic spandrels clear.
    for s in sides:
        for x in (5.35,14.22,22.85,31.2,39.25):
            block(stone, s*x, -43.12, 26.36, 1.26, 8.34, .84)
            block(ashlar, s*x, -43.12, 25.97, 1.47, 8.45, .23)
    block(ashlar, 0, -40.21, 26.29, 80.64, 1.14, 1.01)
    block(bronze, 0, -40.24, 25.82, 80.29, 1.27, .12)
    put('Memorial | radial beams', [(a,0,0) for a in around])

    # Hipped shoulders on both roof decks. Stop short of the moulded flowers.
    roofs = ((54.45,31.13,12.64,1.39),(44.87,40.54,8.14,1.18))
    for half, z, run, rise in roofs:
        solid(clay, [[(i*r,j*r,h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
                     for r,h in ((half,z-.11),(half,z+.07),(half-run,z+rise))])
    put('Memorial | hipped shoulders', [(0,0,0)])
    for half, z, run, rise in roofs:
        for i in range(-int(half-1), int(half)):
            d = min(run, half-abs(i+.5))
            block(honey, i+.5, -half+d/2, z+.07+(rise-.07)*d/(2*run),
                  .128, d, .11, (rise-.07)*d/run)
        put('Memorial | glazed rolls', [(a,0,0) for a in around])

    for mesh, points in edits:
        for i, co in points:
            mesh.vertices[i].co = co
        mesh.update()
    for ob, delta in moves:
        for i, d in enumerate(delta):
            ob.location[i] += d
    for ob in corners:
        ob.scale.x = ob.scale.y = .695
        ob.location.x *= 34.5/37
        ob.location.y = -646+(ob.location.y+646)*34.5/37
    for ob in replaced:
        ob.hide_render = ob.hide_viewport = True
    bpy.context.scene.collection.children.link(col)
    col['complete'] = True
    meshes = {o.data for o in col.objects}
    print('XUNYOU FACADES', len(col.objects), 'objects,', len(meshes), 'meshes,',
          sum(len(m.polygons) for m in meshes), 'unique faces,',
          sum(len(o.data.polygons) for o in col.objects), 'placed faces,',
          sum(len(p) for _, p in edits), 'refit vertices', flush=True)


if __name__ == '__main__':
    xunyou_facades()
