"""Near traffic only. Run in memory after loading Tiananmen-Guangying.blend."""
from math import ceil, cos, hypot, sin, tau

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


RUBBER, LINER, ALLOY, GRAPHITE, STEEL, SEAL, BRIGHT = range(1, 8)


def wheel_stations(bm):
    # motorpool.py puts +X forward and the road at local z=0. Pool both
    # tracks, rejecting rounded shoulders before fitting the tread arc.
    x, y, z = np.array([v.co[:] for v in bm.verts]).T
    for end in (-1, 1):
        foot = (end*x > .7) & (z < .11)
        inside, outside = abs(y[foot]).min(), abs(y[foot]).max()
        tread = (abs(y) > inside+.038) & (abs(y) < outside-.038)
        cx = (x[foot].min()+x[foot].max())/2
        radius = .36
        for k in range(4):
            err = np.hypot(x-cx, z-radius)-radius
            mask = tread & (z < (.155 if not k else radius+.10)) & (abs(err) < (.085 if not k else .014))
            u, v = x[mask], z[mask]
            cx, radius, _ = np.linalg.lstsq(np.c_[2*u, 2*v, np.ones_like(u)], u*u+v*v, rcond=None)[0]
        assert 1.2 < end*cx < 1.6 and .32 < radius < .44 and len(u) > 70
        for side in (-1, 1):
            track = side*y[foot & (side*y > 0)]
            yield cx, radius, side, track.min(), track.max()


def strip_wheels(bm, stations):
    remove = set()
    for cx, radius, side, inside, _ in stations:
        seed = min((v for v in bm.verts if v.co.x*cx > 0 and v.co.y*side > 0), key=lambda v: v.co.z)
        island, queue = {seed}, [seed]
        for v in queue:
            if v.co.z > 1:
                # Burgundy and one crossover wheel are fused to the liner.
                # Cut behind the shoulder, inside the arch, then cap it.
                radial, axial = (.027, .009) if radius > .4 else (.013, .018)
                island = {w for w in bm.verts if w.co.y*side > inside-axial and
                          hypot(w.co.x-cx, w.co.z-radius) < radius+radial}
                break
            for edge in v.link_edges:
                w = edge.other_vert(v)
                if w not in island:
                    island.add(w)
                    queue.append(w)
        assert 600 < len(island) < 1100
        remove.update(island)
    bmesh.ops.delete(bm, geom=list(remove), context='VERTS')
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if e.is_wire], context='EDGES')
    holes = [e for e in bm.edges if e.is_boundary]
    if holes:
        for f in bmesh.ops.holes_fill(bm, edges=holes)['faces']:
            f.material_index = LINER
    assert min(v.co.z for v in bm.verts) > .14


def surface(bm, verts, slot, smooth=False):
    f = bm.faces.new(verts)
    f.material_index = slot
    f.smooth = smooth


def bridge(bm, a, b, slot, smooth=False):
    for j in range(len(a)):
        surface(bm, (a[j-1], a[j], b[j], b[j-1]), slot, smooth)


def wheel(bm, station, style):
    cx, radius, side, inside, outside = station
    lip, count, split = style
    width = min(outside-inside, .71*radius)
    # Radius fractions; depths in metres from the outboard sidewall.
    def point(r, depth, a, tangent=0):
        x = r*cos(a)-tangent*sin(a)
        z = r*sin(a)+tangent*cos(a)
        return bm.verts.new((cx+radius*x, side*(outside-depth), max(0., radius*(1+z)-.003)))

    def turn(section, segments=64):
        rows = [[point(r, d, tau*j/segments) for j in range(segments)] for r, d, _ in section]
        for i, (_, _, slot) in enumerate(section):
            bridge(bm, rows[i], rows[(i+1) % len(rows)], slot, True)

    # Rolled bead, moulded rib, rounded shoulders and three recessed rain channels.
    profile = [(lip-.017,.023,RUBBER), (lip+.008,.008,RUBBER), (lip+.035,.005,RUBBER),
               (lip+.040,.002,RUBBER), (lip+.049,.002,RUBBER), (lip+.055,.004,RUBBER),
               (.84,0,RUBBER), (.91,.004,RUBBER), (.969,.013,RUBBER), (.995,.026,RUBBER)]
    for fraction in (.30, .50, .70):
        d = width*fraction
        profile.extend([(1,d-.005,LINER), (.982,d-.003,LINER), (.982,d+.003,LINER), (1,d+.005,RUBBER)])
    profile.extend([(.995,width-.026,RUBBER), (.965,width-.012,RUBBER), (.88,width,RUBBER),
                    (lip,width-.007,LINER), (lip-.017,width-.017,LINER)])
    turn(profile)
    turn([(lip-.027,.022,ALLOY), (lip-.018,.009,ALLOY), (lip,.009,ALLOY), (lip+.004,.014,GRAPHITE),
          (lip-.008,width-.012,LINER), (lip-.04,width-.012,GRAPHITE), (lip-.045,.028,ALLOY)])
    turn([(.17,.075,STEEL), (.45,.075,STEEL), (.46,.078,GRAPHITE), (.46,.096,LINER), (.17,.096,LINER)], 40)
    turn([(.09,.013,GRAPHITE), (.105,.018,ALLOY), (.195,.018,ALLOY), (.21,.024,GRAPHITE),
          (.21,.099,LINER), (.09,.099,GRAPHITE)], 32)

    # Tapered spokes seat inside both the hub shoulder and the rim barrel.
    for j in range(count):
        a = tau*j/count + .19*cx
        for hand in ((-1, 1) if split else (0,)):
            last = None
            for r, d, spread, w in [(.18,.025,.049,.046), (.32,.014,.055,.037),
                                    (lip-.11,.012,.109,.031), (lip-.032,.021,.14,.042)]:
                w *= 1 if split else 8/count
                shift = hand*spread
                row = [point(r, d+depth, a, shift+offset*w) for offset, depth in
                       ((-1,.034), (-1,.006), (-.7,0), (.7,0), (1,.006), (1,.034))]
                if last:
                    for k in range(6):
                        surface(bm, (last[k-1], last[k], row[k], row[k-1]), ALLOY if 2 <= k <= 4 else GRAPHITE)
                else:
                    surface(bm, row, GRAPHITE)
                last = row
            surface(bm, last, GRAPHITE)

    for j in range(6):
        a = tau*j/5 + .19*cx
        r, size, n = (.146, .023, 6) if j < 5 else (0, .095, 24)
        rows = [[point(r+size*cos(tau*i/n), depth, a, size*sin(tau*i/n)) for i in range(n)]
                for depth in (.010,.023)]
        bridge(bm, *rows, GRAPHITE)
        surface(bm, rows[0], STEEL if j < 5 else GRAPHITE)
        surface(bm, rows[1], GRAPHITE)


# Traced in local metres from the CC0 side elevations. Rim radius ratio,
# spoke groups, paired spokes; pillar feet/heads; then (x, sill z, header z).
FIT = {
    'silver-sedan-car': ((.693, 5, True), [(-.97,-.96), (-.21,-.25)], [
        (-1.302,1.216,1.216), (-1.28,1.162,1.254), (-1.23,1.073,1.288),
        (-1.02,1.069,1.377), (-.76,1.063,1.438), (-.49,1.058,1.455),
        (-.22,1.053,1.461), (.012,1.047,1.455), (.185,1.041,1.43),
        (.32,1.035,1.39), (.52,1.025,1.28), (.69,1.014,1.16), (.862,.997,.997)]),
    'burgundy-sedan-car': ((.705, 10, False), [(-.99,-.91), (-.197,-.224)], [
        (-1.348,1.195,1.195), (-1.313,1.127,1.222), (-1.244,1.072,1.254),
        (-1.1,1.066,1.318), (-.87,1.06,1.38), (-.55,1.054,1.413),
        (-.31,1.05,1.423), (-.03,1.046,1.42), (.17,1.041,1.405),
        (.31,1.035,1.366), (.49,1.022,1.286), (.72,1.009,1.14), (.885,.995,.995)]),
    'black-sedan-car': ((.676, 5, True), [(-.89,-.875), (-.16,-.183)], [
        (-1.25,1.229,1.229), (-1.232,1.167,1.262), (-1.18,1.089,1.286),
        (-.94,1.078,1.38), (-.72,1.073,1.418), (-.48,1.066,1.441),
        (-.23,1.06,1.45), (.016,1.055,1.444), (.188,1.05,1.43),
        (.332,1.045,1.393), (.52,1.039,1.305), (.71,1.033,1.198), (.862,1.027,1.027)]),
    'gray-crossover-suv': ((.63, 6, False), [(-1.13,-1.01), (-.235,-.28)], [
        (-1.66,1.469,1.469), (-1.626,1.409,1.52), (-1.578,1.374,1.566),
        (-1.42,1.36,1.675), (-1.1,1.344,1.725), (-.71,1.325,1.745),
        (-.17,1.303,1.76), (.10,1.296,1.746), (.29,1.283,1.708),
        (.48,1.272,1.60), (.65,1.264,1.465), (.87,1.25,1.25)]),
    'minivan': ((.649, 8, False), [(-1.08,-1.07), (-.05,-.05), (.74,.82)], [
        (-2.02,1.296,1.296), (-1.984,1.27,1.51), (-1.88,1.266,1.67),
        (-1.77,1.263,1.696), (-1.28,1.252,1.716), (-.61,1.231,1.722),
        (.03,1.206,1.714), (.33,1.19,1.69), (.53,1.182,1.66),
        (.78,1.166,1.58), (1.03,1.154,1.449), (1.47,1.139,1.139)]),
    'white-crossover-suv': ((.649, 5, True), [(-1.16,-1.06), (-.268,-.314)], [
        (-1.485,1.402,1.402), (-1.38,1.363,1.501), (-1.26,1.34,1.57),
        (-1.08,1.30,1.604), (-.77,1.263,1.625), (-.39,1.231,1.637),
        (-.10,1.21,1.635), (.16,1.197,1.61), (.36,1.186,1.55),
        (.56,1.175,1.431), (.74,1.166,1.273), (.824,1.16,1.16)])
}


def glazing(original, lines, pillar):
    # Shade the existing hull, including its curved normals. No second pane.
    mat = original.copy()
    mat.name = 'Fleet | ' + original.name
    t = mat.node_tree
    def node(kind, x, y, *inputs):
        n = t.nodes.new('ShaderNode'+kind)
        n.location = x, y
        for socket, value in zip(n.inputs, inputs):
            if isinstance(value, bpy.types.NodeSocket):
                t.links.new(value, socket)
            else:
                socket.default_value = value
        return n

    def calc(op, x, y, a, b):
        n = node('Math', x, y, a, b)
        n.operation = op
        return n.outputs[0]

    pos = node('TexCoord', -1710, -800).outputs['Object']
    x, y, z = node('SeparateXYZ', -1490, -800, pos).outputs
    left, right = lines[0][0], lines[-1][0]
    u = node('MapRange', -1280, -620, x, left, right, 0., 1.).outputs[0]
    h = calc('SUBTRACT', -1280, -960, z, .90)
    masks, bounds = [], []
    for k, op in enumerate(('GREATER_THAN', 'LESS_THAN'), 1):
        n = node('FloatCurve', -1050, -40-410*k, 1., u)
        curve = n.mapping.curves[0]
        curve.points[0].location = (0, lines[0][k]-.90)
        curve.points[1].location = (1, lines[-1][k]-.90)
        for line in lines[1:-1]:
            curve.points.new((line[0]-left)/(right-left), line[k]-.90)
        for p in curve.points:
            p.handle_type = 'VECTOR'
        n.mapping.update()
        bounds.append(n.outputs[0])
        masks.append(calc(op, -760, -430-225*k, h, n.outputs[0]))
    aperture = calc('MULTIPLY', -550, -720, *masks)
    # Exclude outboard mirror housings from the projection.
    half = calc('ABSOLUTE', -1040, -1280, y, 0)
    body = calc('LESS_THAN', -760, -1150, half, .918)
    mask = calc('MULTIPLY', -340, -720, aperture, body)
    # Retain some of the original interior shading under sky reflections.
    # Measure height between the two curves, not from the vehicle floor.
    rise = node('MapRange', -520, -1020, h, *bounds, 0., 1.).outputs[0]
    roll = node('FloatCurve', -320, -1020, 1., rise)
    curve = roll.mapping.curves[0]
    curve.points[0].location = (0, .16)
    curve.points[1].location = (1, .38)
    curve.points.new(.28, .43)
    curve.points.new(.77, .95)
    roll.mapping.update()
    weight = calc('MULTIPLY', 75, -385, mask, roll.outputs[0])
    # Keep the change from privacy tint to clear glass behind the B pillar.
    front = node('MapRange', -520, -1430, x, min(pillar)-.01, max(pillar)+.01, 0., 1.)
    tint = node('MixRGB', -310, -1460, front.outputs[0], (.005,.011,.016,1), (.042,.073,.091,1))
    glass = node('BsdfPrincipled', -70, -670)
    t.links.new(tint.outputs[0], glass.inputs[0])
    for key, value in [('Metallic',.18), ('Roughness',.075), ('IOR',1.52),
                       ('Coat Weight',.4), ('Coat Roughness',.06)]:
        glass.inputs[key].default_value = value
    output = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
    paint = output.inputs[0].links[0].from_socket
    mix = node('MixShader', 390, -270, weight, paint, glass.outputs[0])
    output.location = (635, -270)
    t.links.new(mix.outputs[0], output.inputs[0])
    return mat


def brightwork(bm, lines, posts):
    # Sample from inside towards the skin, so a mirror cannot pull the
    # weatherstrip out to the tip of the housing. Embed the return in the skin.
    hull = BVHTree.FromBMesh(bm)
    def strip(path, width, slot):
        previous = None
        for j, (x, z) in enumerate(path):
            dx, dz = path[min(j+1,len(path)-1)]-path[max(0,j-1)]
            scale = width/hypot(dx,dz)
            row = []
            for offset, depth in ((-1,-.009), (-1,.002), (-.8,.006), (.8,.006), (1,.002), (1,-.009)):
                u, h = x-dz*scale*offset, z+dx*scale*offset
                p = hull.ray_cast((u,0,h), (0,side,0))[0]
                assert p and .48 < abs(p.y) < .96, (u,h,p)
                row.append(bm.verts.new((u,p.y+side*depth,h)))
            if previous:
                for i in range(6):
                    surface(bm, (previous[i-1], previous[i], row[i], row[i-1]), slot if i==3 else SEAL, True)
            else:
                surface(bm, row, SEAL)
            previous = row
        surface(bm, previous, SEAL)

    x, lo, hi = np.array(lines).T
    # Stop at the mirror sail. Include every corner in the traced elevation.
    def trace(curve, stop):
        knots = [u for u in x if u < stop]+[stop]
        samples = np.concatenate([np.linspace(a,b,ceil((b-a)/.036),endpoint=False)
                                  for a,b in zip(knots,knots[1:])] + [[stop]])
        return np.c_[samples, np.interp(samples,x,curve)]
    outline = np.r_[trace(lo, .86 if x[-1]>1 else .594)[::-1], trace(hi, x[-1]-.12)[1:]]
    for side in (-1, 1):
        strip(outline, .008, BRIGHT)
        for i, (foot, head) in enumerate(posts):
            strip(np.linspace((foot,np.interp(foot,x,lo)), (head,np.interp(head,x,hi)), 16),
                  .052 if i==1 else .018, SEAL)


def finishes():
    for label, rgb, rough, metal in [
        ('Rubber', (.014,.015,.017), .59, 0), ('Liner', (.005,.006,.007), .76, 0),
        ('Turned alloy', (.58,.61,.64), .23, .85), ('Graphite', (.055,.064,.076), .31, .68),
        ('Brake steel', (.19,.183,.171), .39, .76), ('Piano black', (.006,.009,.012), .235, .08),
        ('Satin window bead', (.32,.35,.37), .255, .82)]:
        m = bpy.data.materials.new('Fleet | '+label)
        p = m.node_tree.nodes.get('Principled BSDF')
        p.inputs[0].default_value = m.diffuse_color = (*rgb,1)
        p.inputs['Roughness'].default_value = rough
        p.inputs['Metallic'].default_value = metal
        yield m


def rebuild(source, fit, materials):
    style, posts, lines = fit
    bm = bmesh.new()
    bm.from_mesh(source)
    # The GLB splits vertices at UV seams; loop UVs survive welding.
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.00002)
    stations = list(wheel_stations(bm))
    strip_wheels(bm, stations)
    bm.normal_update()
    for face in bm.faces:
        face.tag = True
    brightwork(bm, lines, posts)
    for station in stations:
        wheel(bm, station, style)
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if not f.tag])
    assert all(e.is_manifold for e in bm.edges), source.name
    mesh = source.copy()
    mesh.name = source.name+' | Fleet'
    mesh.materials[0] = glazing(source.materials[0], lines, posts[1])
    for m in materials:
        mesh.materials.append(m)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    print('Fleet', source.name, 'axles (x,r)', np.round(np.array(stations)[::2,:2],4).tolist(), len(mesh.polygons))
    return mesh


def finish_fleet():
    data = bpy.data
    traffic = data.collections['77 | Chang An | afternoon street life']
    views = [(c.matrix_world.inverted(), .5*c.data.sensor_width/c.data.lens)
             for c in (data.objects['Capital | '+name] for name in ('west light', 'axial panorama', 'east walk'))]
    selected = {}
    for car in traffic.objects:
        if car.type != 'MESH' or 'pavement_z' not in car:
            continue
        key = car.data.name.removeprefix('Avenue | ')
        if key not in FIT:
            continue
        for view, slope in views:
            x, _, z = view @ car.matrix_world.translation
            if 0 < -z < 80 and abs(x) < 2.5-z*slope:
                selected.setdefault(car.data, []).append(car)
                break
    if not selected:
        return
    materials = list(finishes())
    for source, cars in selected.items():
        mesh = rebuild(source, FIT[source.name.removeprefix('Avenue | ')], materials)
        for car in cars:
            car.data = mesh
    print('Fleet | near vehicles:', sum(map(len,selected.values())), 'shared variants:', len(selected), flush=True)


if __name__ == '__main__':
    finish_fleet()
