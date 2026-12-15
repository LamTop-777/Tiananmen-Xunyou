"""Local finish pass for Tiananmen-Guangying.blend. Run with -P; never save or render."""
from math import cos, sin, tau

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

D = bpy.data
CAMERA = 'Hall | crafted light'


def bind(socket, value):
    if isinstance(value, bpy.types.NodeSocket):
        socket.id_data.links.new(value, socket)
    else:
        socket.default_value = value


def node(tree, kind, x, y, *inputs):
    n = tree.nodes.new('ShaderNode' + kind)
    n.location = x, y
    for i, value in enumerate(inputs):
        bind(n.inputs[i], value)
    return n


def surface(label):
    mat = D.materials.new('Hall | ' + label)
    t = mat.node_tree
    p = t.nodes.get('Principled BSDF')
    p.location = 540, 400
    t.nodes.get('Material Output').location = 900, 400
    return mat, t, p.inputs


def remap(t, x, y, value, a, b, low, high):
    return node(t, 'MapRange', x, y, value, a, b, low, high).outputs[0]


def mix(t, x, y, f, a, b, mode='MIX'):
    n = node(t, 'MixRGB', x, y, f, a, b)
    n.blend_type = mode
    return n.outputs[0]


def noise(t, x, y, pos, scale, detail=2):
    vec = node(t, 'VectorMath', x-210, y, pos, scale)
    vec.operation = 'MULTIPLY'
    n = node(t, 'TexNoise', x, y, vec.outputs[0])
    bind(n.inputs['Scale'], 1)
    bind(n.inputs['Detail'], detail)
    return n.outputs['Fac']


def relief(t, p, height, depth, strength):
    n = node(t, 'Bump', 265, -385)
    bind(n.inputs['Height'], height)
    bind(n.inputs['Distance'], depth)
    bind(n.inputs['Strength'], strength)
    bind(p['Normal'], n.outputs[0])


def timber_uv(mesh):
    # The builders used separate solids for the stiles, rails and swept rods.
    # Keep V down the length of each member, even across a bent crest rail.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    layer = bm.loops.layers.uv.new('Cut timber')
    for start in bm.verts:
        if start.tag:
            continue
        start.tag = True
        part = [start]
        for v in part:
            for edge in v.link_edges:
                other = edge.other_vert(v)
                if not other.tag:
                    other.tag = True
                    part.append(other)
        offset = (start.index * .618034) % 1
        if len(part) == 8:
            # Choose the long edge, not a world axis: this includes the diagonal tenons.
            e = max(start.link_edges, key=lambda edge: edge.calc_length())
            along = (e.other_vert(start).co - start.co).normalized()
            for v in part:
                for loop in v.link_loops:
                    normal = loop.face.normal
                    axis = along if abs(normal.dot(along)) < .9 else normal.orthogonal().normalized()
                    u = v.co.dot(normal.cross(axis))
                    loop[layer].uv = (offset + u/.46, v.co.dot(axis)/.94)
        else:
            # Tube vertices are ring-major, with an n-gon cap at either end.
            n = max(len(f.verts) for f in start.link_faces)
            ordered = sorted(part, key=lambda v: v.index)
            length = 0
            for i in range(0, len(ordered), n):
                ring = ordered[i:i+n]
                center = sum((v.co for v in ring), Vector()) / n
                if i:
                    length += (center - prev).length
                prev = center
                radius = (ring[0].co-center).length
                for j, v in enumerate(ring):
                    for loop in v.link_loops:
                        if len(loop.face.verts) == n:
                            angle = tau*j/n
                            loop[layer].uv = (offset + radius*cos(angle)/.46, radius*sin(angle)/.94)
                            continue
                        seam = j == 0 and any((a.index-start.index) % n == n-1 for a in loop.face.verts)
                        loop[layer].uv = (offset + (n if seam else j)*tau*radius/(n*.46), length/.94)
    bm.to_mesh(mesh)
    bm.free()


def reveal_uv(mesh):
    # In the source, the two sets of rails have coplanar ends over the stiles.
    # Butt the short rails into the uprights, and the long uprights into the sills.
    for v in mesh.vertices:
        if abs(abs(v.co.x) - .7225) < .0001:
            v.co.x *= .70795 / .7225
        elif abs(v.co.z - 15.592) < .0001:
            v.co.z = 15.61705
        elif abs(v.co.z - 18.576) < .0001:
            v.co.z = 18.53595
    mesh.update()
    timber_uv(mesh)


def wood(label, dark, light, lacquer=False):
    m, t, p = surface(label)
    uv = node(t, 'UVMap', -1570, 475)
    uv.uv_map = 'Cut timber'
    seed = node(t, 'ObjectInfo', -1570, 225).outputs['Random']
    vec = node(t, 'VectorMath', -1330, 460, uv.outputs[0], seed).outputs[0]
    scan = node(t, 'TexImage', -1080, 655, vec)
    scan.image = D.images['fine_grained_wood_Diffuse.jpg']
    # Linear luminance of the packed scan, approximately 1st to 99th percentile.
    dye = remap(t, -710, 655, scan.outputs[0], .017, .059, 0, 1)
    fibres = noise(t, -895, 190, vec, (28, 3.4, 1), 4)
    pores = noise(t, -895, -275, vec, (232, 31, 1))
    figure = mix(t, -422, 500, .52, dye, remap(t, -650, 160, fibres, .27, .73, 0, 1))
    bind(p['Base Color'], mix(t, 25, 485, figure, (*dark, 1), (*light, 1)))
    finish = mix(t, -392, -76, .36, pores, figure)
    bind(p['Roughness'], remap(t, 8, 98, finish, .19, .81, .397, .235))
    bind(p['Coat Weight'], .28 if lacquer else .145)
    bind(p['Coat Roughness'], .235 if lacquer else .205)
    relief(t, p, finish, .000075 if lacquer else .000165, .37)
    return m


def damask_tile():
    # A staggered 132 mm repeat. Store the float direction, not baked lighting.
    size = 512
    y, x = (np.indices((size, size), dtype='f') + .5) / size
    def flower(x, y):
        x, y = (x+.5) % 1 - .5, (y+.5) % 1 - .5
        r, a = np.hypot(x, y), np.arctan2(y, x)
        petal = .156 + .053*np.cos(8*a)
        lotus = (r < petal) & (r > .057) & (np.cos(8*a) > -.58)
        return lotus | (abs(r-.246) < .009) | (r < .034) | (abs(r-petal-.026) < .006)
    mask = flower(x, y) | flower(x-.5, y-.5)
    braid = abs(np.cos(tau*x) + np.cos(tau*y))
    mask |= (braid < .045) | (abs(braid-.19) < .026)
    pixels = np.ones((size, size, 4), dtype='f')
    pixels[:, :, :3] = mask[:, :, None]
    im = D.images.new('Hall | eight petal damask', size, size, alpha=False)
    im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(pixels.ravel())
    im.pack()
    return im


def silk_uv(mesh):
    back = 'back' in mesh.name
    center = (0, .281, .925) if back else (0, -.015, .548)
    half = (.303, .295) if back else (.357, .32)
    # Work in the cutting plane before the back cushion was tilted into its frame.
    xyz = np.empty((len(mesh.vertices), 3), dtype='f')
    mesh.vertices.foreach_get('co', xyz.ravel())
    xyz -= center
    if back:
        xyz = xyz @ np.array(Matrix.Rotation(1.436, 3, 'X'))
    xy = xyz[:, :2]
    # Unroll each rounded edge to the welt instead of projecting vertically.
    roll = (.054 if back else .064) - np.abs(xyz[:, 2:3])
    uv = (xy + (xy/half)**7 * roll) / .132
    indices = np.empty(len(mesh.loops), dtype='i')
    mesh.loops.foreach_get('vertex_index', indices)
    layer = mesh.uv_layers.new(name='Silk repeat')
    layer.data.foreach_set('uv', np.asarray(uv[indices], dtype='f').ravel())


def brocade():
    m, t, p = surface('Honey silk | figured satin')
    uv = node(t, 'UVMap', -1350, 360)
    uv.uv_map = 'Silk repeat'
    tile = node(t, 'TexImage', -1040, 635, uv.outputs[0])
    tile.image = damask_tile()
    motif = tile.outputs[0]
    warp = noise(t, -878, 165, uv.outputs[0], (196, 7, 1), 1)
    weft = noise(t, -878, -292, uv.outputs[0], (8, 218, 1), 1)
    weave = mix(t, -552, -59, motif, warp, weft)
    gold = mix(t, -421, 510, motif, (.664, .315, .069, 1), (.825, .479, .146, 1))
    slub = remap(t, -280, 100, weave, .2, .8, .77, 1.13)
    bind(p['Base Color'], mix(t, 71, 510, .82, gold, slub, 'MULTIPLY'))
    bind(p['Roughness'], remap(t, 35, 125, motif, 0, 1, .545, .369))
    bind(p['Sheen Weight'], .245)
    bind(p['Sheen Roughness'], .48)
    bind(p['Anisotropic'], .34)
    bind(p['Anisotropic Rotation'], remap(t, -264, -342, motif, 0, 1, 0, .25))
    tangent = node(t, 'Tangent', -575, -401)
    tangent.direction_type = 'UV_MAP'
    tangent.uv_map = 'Silk repeat'
    bind(p['Tangent'], tangent.outputs[0])
    relief(t, p, mix(t, 15, -292, .32, weave, motif), .000225, .48)
    return m


def wool():
    m, t, p = surface('Madder | clipped pile')
    coords = node(t, 'TexCoord', -1470, 395).outputs
    print_map = node(t, 'TexImage', -1110, 645, coords['UV'])
    print_map.image = D.images['Madder rosettes.jpg']
    nap = noise(t, -913, 145, coords['Object'], (1.7, 14, 3))
    knots = noise(t, -913, -287, coords['Object'], (410, 339, 140), 1)
    pile = mix(t, -623, 88, .29, knots, nap)
    density = remap(t, -346, 201, pile, .22, .78, .54, 1.12)
    bind(p['Base Color'], mix(t, 68, 521, 1, print_map.outputs[0], density, 'MULTIPLY'))
    bind(p['Roughness'], .824)
    bind(p['Sheen Weight'], remap(t, 34, 105, nap, .24, .76, .087, .216))
    relief(t, p, knots, .00118, .47)
    return m


def glazing():
    # Keep both interfaces of the existing 5 mm panes. Straight-through shadow
    # rays approximate the two Fresnel losses without requiring refractive caustics.
    m, t, p = surface('South | drawn glass')
    pos = node(t, 'TexCoord', -1420, 116).outputs['Object']
    vec = node(t, 'VectorMath', -1190, 115, pos, node(t, 'ObjectInfo', -1420, -220).outputs['Random'])
    draw = noise(t, -734, 68, vec.outputs[0], (9, .2, 1.65))
    polish = noise(t, -735, 543, vec.outputs[0], (29, 1, 18))
    bind(p['Transmission Weight'], 1)
    bind(p['Base Color'], (.943, .971, .964, 1))
    bind(p['IOR'], 1.516)
    bind(p['Roughness'], remap(t, -241, 511, polish, .2, .8, .027, .058))
    relief(t, p, draw, .00029, .42)
    shadow = node(t, 'LightPath', 418, 944).outputs['Is Shadow Ray']
    clear = node(t, 'BsdfTransparent', 688, 720, (.949, .956, .953, 1))
    bsdf = t.nodes['Principled BSDF']
    switch = node(t, 'MixShader', 959, 650, shadow, bsdf.outputs[0], clear.outputs[0])
    out = t.nodes['Material Output']
    out.location = 1180, 650
    bind(out.inputs['Surface'], switch.outputs[0])
    return m


def metal():
    m, t, p = surface('Hammered brass | chased rims')
    pos = node(t, 'TexCoord', -1290, 350).outputs['Object']
    tarnish = noise(t, -848, 540, pos, (31, 31, 31), 4)
    micro = noise(t, -848, 51, pos, (510, 510, 510), 1)
    shine = remap(t, -537, 476, tarnish, .24, .68, 0, 1)
    bind(p['Metallic'], 1)
    bind(p['Base Color'], mix(t, -75, 488, shine, (.285, .126, .033, 1), (.827, .504, .159, 1)))
    bind(p['Roughness'], remap(t, -79, 92, shine, 0, 1, .408, .235))
    relief(t, p, micro, .000059, .23)
    return m


class Profiles:
    """Turn a section or mitre it around a rectangular opening, in metres."""
    def __init__(self):
        self.vertices = []
        self.faces = []

    def add(self, profile, sides=64, rectangle=None, front=0, center=(0, 0, 0)):
        # Sections run up the outside, returning down the inside. For rectangular
        # beads each radius is the offset from the two half-extents.
        if rectangle:
            directions = [(-1,-1), (1,-1), (1,1), (-1,1)]
        else:
            directions = [(cos(i*tau/sides), sin(i*tau/sides)) for i in range(sides)]
        w, h = rectangle or (0, 0)
        n = len(directions)
        start = len(self.vertices)
        for r, z in profile:
            for u, v in directions:
                x, y = u*(w+r), v*(h+r)
                point = (x, front*z, -front*y) if front else (x, y, z)
                self.vertices.append(tuple(a+b for a, b in zip(point, center)))
        for i in range(len(profile) if rectangle else len(profile)-1):
            a = start + n*i
            b = start + n*((i+1) % len(profile))
            for j in range(n):
                k = (j+1) % n
                self.faces.append((a+j, a+k, b+k, b+j))
        if not rectangle:
            end = len(self.vertices)
            self.faces.extend((tuple(reversed(range(start, start+n))), tuple(range(end-n, end))))

    def mesh(self, name, material):
        g = D.meshes.new('Hall | ' + name)
        g.from_pydata(self.vertices, [], self.faces)
        g.materials.append(material)
        g.update()
        g.polygons.foreach_set('use_smooth', np.array([len(f)==4 for f in self.faces], dtype=bool))
        g.set_sharp_from_angle(angle=.84)
        return g


def porcelain():
    m, t, p = surface('Feldspar glaze | ivory')
    pos = node(t, 'TexCoord', -1230, 204).outputs['Object']
    peel = noise(t, -739, 221, pos, (710, 710, 710), 1)
    bind(p['Base Color'], (.866, .84, .774, 1))
    bind(p['Roughness'], remap(t, -52, 223, peel, .2, .8, .159, .244))
    bind(p['Coat Weight'], .34)
    bind(p['Coat Roughness'], .117)
    relief(t, p, peel, .000034, .32)
    # Foot sits on the scaled stand. Match the original cobalt lines and petals.
    a = Profiles()
    a.add([(.020,.657),(.041,.656),(.043,.652),(.047,.65195),(.049,.655),
           (.055,.658),(.084,.664),(.098,.672),(.104,.677),(.1045,.679),
           (.103,.680),(.099,.678),(.085,.6705),(.057,.6655),(.041,.665),(.021,.665)])
    a.add([(.019,.67),(.023,.669),(.024,.665),(.028,.665),(.029,.666),
           (.029,.669),(.027,.671),(.027,.675),(.032,.679),(.034,.685),
           (.0388,.704),(.0628,.763),(.0658,.779),
           (.068,.784),(.068,.7855),(.067,.7865),(.065,.786),(.063,.78),
           (.060,.764),(.036,.705),(.029,.691),(.022,.688)])
    a.add([(.024,.797),(.041,.791),(.059,.782),(.061,.781),(.062,.784),
           (.061,.787),(.057,.797),(.042,.803),(.022,.808),(.013,.812),
           (.010,.818),(.011,.822),(.017,.828),(.017,.831),(.014,.832),
           (.012,.83),(.007,.825),(.004,.824)])
    return a.mesh('Gaiwan | turned saucer, bowl and lid', m)


def escutcheon(brass):
    a = Profiles()
    for side in (-1, 1):
        # Rosette bedding, rolled perimeter and the retaining cap on the spindle.
        a.add([(.077,.100),(.132,.100),(.135,.102),(.135,.106),(.133,.109),
               (.130,.110),(.127,.108),(.125,.106),(.122,.109),(.119,.110),
               (.115,.109),(.113,.112),(.078,.113)], front=side, center=(0,0,15.365))
        a.add([(.018,.205),(.029,.205),(.032,.207),(.033,.211),(.031,.215),
               (.025,.218),(.019,.224),(.009,.228),(.004,.229)], 32, front=side, center=(0,0,15.371))
    return a.mesh('Ring pull | spun backplates and pins', brass)


def rebate(material):
    a = Profiles()
    # Opening 1.485 x 2.919. A putty fillet outside and an ovolo stop inside.
    center = (0, 0, 17.0765)
    a.add([(.002,.04945),(.002,.079),(-.003,.078),(-.007,.075),
           (-.011,.068),(-.014,.065),(-.016,.064),(-.016,.04945)],
          rectangle=(.7425,1.4595), front=1, center=center)
    a.add([(.002,.027),(.002,.04455),(-.010,.04455),(-.010,.041)],
          rectangle=(.7425,1.4595), front=1, center=center)
    return a.mesh('South | fitted glazing stops', material)


def furniture_trim(brass):
    chair, stand = Profiles(), Profiles()
    # Narrow flush stringing, proud by less than a millimetre where it catches light.
    for half_x, half_y, z in [(.273,.260,.6515), (.266,.253,.6515), (.226,.225,.1625)]:
        stand.add([(.001,z-.00055),(.001,z+.00022),(.0006,z+.00048),
                   (-.0006,z+.00048),(-.001,z+.00022),(-.001,z-.00055)], rectangle=(half_x,half_y))
    for a, y, z, w, h in [(chair,.3725,.378,.292,.032), (stand,.248,.528,.173,.034)]:
        a.add([(.0013,y-.001),(.0013,y+.0002),(.0008,y+.0008),(-.0008,y+.0008),
               (-.0013,y+.0002),(-.0013,y-.001)], rectangle=(w,h), front=-1, center=(0,0,z))
    for side in (-1, 1):
        for z in (.352, .406):
            chair.add([(.0058,.381),(.006,.383),(.005,.3845),(.002,.385)], 16,
                      front=-1, center=(side*.37,0,z))
        # The existing crest scrolls stand forward of the rail. Seat them on bosses.
        chair.add([(.022,.303),(.026,.306),(.027,.31),(.024,.315),(.016,.319),(.016,.329)],
                  24, front=1, center=(side*.111,0,1.314))
    return chair.mesh('Chair | pinned apron and bosses', brass), stand.mesh('Stand | inlaid double line', brass)


def finish():
    if CAMERA in D.objects:
        return
    seats = D.collections['71 | Reception | carved seating']
    screens = D.collections['70 | Reception | painted silk screens']
    leaves = D.collections['54 | Gatehouse | vermilion linghua']
    # Neither the mixed north/south posts nor the exterior columns are separate
    # south objects. Only address the 36 individual operable leaves here.
    south = [o for o in leaves.objects if o.name.startswith('Linghua | ') and -8.61 < o.location.y < -8.54]
    panes = sum(o.name.startswith('Linghua | drawn glazing') for o in south)
    assert panes == 36
    blackwood = wood('Burnished blackwood', (.032,.009,.005), (.142,.048,.020))
    rose = wood('Oiled huanghuali', (.087,.025,.009), (.306,.106,.031))
    red = wood('South | vermilion lacquer', (.147,.012,.009), (.272,.032,.019), True)
    reveal = wood('South | oxblood reveals', (.069,.009,.006), (.153,.028,.012), True)
    silk, pile, brass, glass = brocade(), wool(), metal(), glazing()
    chair_trim, table_trim = furniture_trim(brass)
    tea, plate = porcelain(), escutcheon(brass)
    stop_mat, _, p = surface('South | rubbed glazing beads')
    bind(p['Base Color'], (.097,.012,.008,1))
    bind(p['Roughness'], .33)
    stops = rebate(stop_mat)
    copies = {}

    def coat(obj, material, unwrap=None):
        # Keep every source datablock intact; share one unwrapped copy per original.
        if unwrap:
            src = obj.data
            if src not in copies:
                g = src.copy()
                unwrap(g)
                g.name = 'Hall | ' + src.name
                g.materials[0] = material
                copies[src] = g
            obj.data = copies[src]
        else:
            slot = obj.material_slots[0]
            slot.link = 'OBJECT'
            slot.material = material

    def fit(collection, parent, mesh):
        obj = D.objects.new(mesh.name, mesh)
        collection.objects.link(obj)
        obj.parent = parent

    for o in list(seats.objects):
        name = o.name.partition('.')[0]
        if name == 'Yoke chair | carved rails':
            coat(o, blackwood, timber_uv)
            fit(seats, o, chair_trim)
        elif name == 'Tea stand | apron and shelf':
            coat(o, rose, timber_uv)
            fit(seats, o, table_trim)
        elif name == 'Tea stand | lidded cup':
            o.data = tea
        elif name in ('Yoke chair | silk back', 'Yoke chair | brocade seat'):
            coat(o, silk, silk_uv)
        elif name == 'Yoke chair | engraved ferrules':
            coat(o, brass)
    for o in screens.objects:
        if o.name.startswith('Partition | mortised frame '):
            coat(o, blackwood, timber_uv)
        elif o.name.startswith('Scroll | raised lip'):
            coat(o, rose, timber_uv)
        elif o.name.startswith('Rug | medallion '):
            coat(o, pile)
    for o in south:
        name = o.name.partition('.')[0]
        if name in ('Linghua | panelled leaf', 'Linghua | crossed red cedar bars'):
            coat(o, red, timber_uv)
        elif name == 'Linghua | stepped reveals':
            coat(o, reveal, reveal_uv)
            fit(leaves, o, stops)
        elif name == 'Linghua | bronze ring pull':
            coat(o, brass)
            fit(leaves, o, plate)
        elif name == 'Linghua | drawn glazing':
            coat(o, glass)

    lens = D.cameras.new(CAMERA)
    cam = D.objects.new(CAMERA, lens)
    seats.objects.link(cam)
    cam.location = (4.18, -1.15, 14.88)
    aim = Vector((8.96, .747, 14.57)) - cam.location
    cam.rotation_euler = aim.to_track_quat('-Z', 'Y').to_euler()
    lens.lens = 48
    lens.dof.use_dof = True
    lens.dof.focus_distance = aim.length
    lens.dof.aperture_fstop = 5.6
    lens.dof.aperture_blades = 9
    cam['exposure_ev'] = 2.10
    print('Hall finish:', len(copies), 'local mesh copies;', panes, 'south panes;', cam.name)


if __name__ == '__main__':
    finish()
