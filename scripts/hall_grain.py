"""Tiananmen-Jinshui-revised: furniture and upholstery only. Run via exec or -P."""


def _hall_grain():
    import bmesh
    import bpy
    import numpy as np
    from math import tau
    from mathutils.bvhtree import BVHTree

    data = bpy.data
    seats = data.collections['71 | Reception | carved seating'].objects
    screens = data.collections['70 | Reception | painted silk screens'].objects
    prefix = 'Hall grain | '
    frames = [o for o in seats if o.name.partition('.')[0] == 'Yoke chair | carved rails']
    if frames[0].data.name.startswith(prefix):
        return
    stands = [o for o in seats if o.name.partition('.')[0] == 'Tea stand | apron and shelf']
    rugs = [o for o in screens if o.name.startswith('Rug | medallion ')]
    pads = [o for o in seats if o.name.partition('.')[0] in ('Yoke chair | brocade seat', 'Yoke chair | silk back')]
    cords = {(o.parent, o.name.partition('.')[0]): o for o in seats if o.name.startswith('Cord | ')}
    assert (len(frames), len(stands), len(rugs), len(pads), len(cords)) == (72, 38, 3, 144, 288)
    assert all(o.data == frames[0].data for o in frames)

    def plug(sock, value):
        if isinstance(value, bpy.types.NodeSocket):
            sock.id_data.links.new(value, sock)
        else:
            sock.default_value = value

    def new_surface(label):
        mat = data.materials.new(prefix + label)
        t = mat.node_tree
        bsdf = t.nodes['Principled BSDF']
        bsdf.location = (650, 430)
        t.nodes['Material Output'].location = (995, 430)
        return mat, t, bsdf.inputs

    def node(t, kind, x, y, *values):
        n = t.nodes.new('ShaderNode' + kind)
        n.location = (x, y)
        for i, v in enumerate(values):
            plug(n.inputs[i], v)
        return n

    def vec(t, x, y, op, a, b):
        v = node(t, 'VectorMath', x, y, a, b)
        v.operation = op
        return v.outputs[0]

    def blend(t, x, y, fac, a, b, op='MIX'):
        m = node(t, 'MixRGB', x, y, fac, a, b)
        m.blend_type = op
        return m.outputs[0]

    def scale(t, x, y, value, lo, hi, a=.22, b=.78):
        return node(t, 'MapRange', x, y, value, a, b, lo, hi).outputs[0]

    def noise(t, x, y, pos, freq, detail=2):
        v = vec(t, x-200, y, 'MULTIPLY', pos, freq)
        n = node(t, 'TexNoise', x, y, v)
        plug(n.inputs['Scale'], 1)
        plug(n.inputs['Detail'], detail)
        return n.outputs['Fac']

    def bump(t, p, h, depth):
        n = node(t, 'Bump', 400, -385)
        plug(n.inputs['Height'], h)
        plug(n.inputs['Strength'], .45)
        plug(n.inputs['Distance'], depth)
        plug(p['Normal'], n.outputs[0])

    def wood():
        m, t, p = new_surface('Waxed rosewood')
        cut = node(t, 'UVMap', -2340, 395)
        cut.uv_map = 'Cut timber'
        seed = node(t, 'ObjectInfo', -2340, 125).outputs['Random']
        board = vec(t, -2100, 420, 'ADD', cut.outputs[0], seed)
        # The scanned fibres run along V. Deflect the vessels together with the figure.
        bend = noise(t, -1750, 145, board, (3.8, 1.32, 1), 3)
        shift = vec(t, -1520, 167, 'MULTIPLY', bend, (.061, 0, 0))
        uv = vec(t, -1310, 485, 'ADD', board, shift)
        scan = node(t, 'TexImage', -1040, 946, uv)
        scan.image = data.images['fine_grained_wood_Diffuse.jpg']
        figure = scale(t, -718, 923, scan.outputs[0], 0, 1, .019, .054)
        bands = noise(t, -1025, 435, uv, (33, 3.1, 1), 3)
        streaks = scale(t, -726, 482, bands, 0, 1, .32, .68)
        pores = noise(t, -1005, -49, uv, (263, 26, 1), 1)
        diffuse = blend(t, -446, 622, .52, figure, streaks)
        stain = blend(t, -198, 662, diffuse, (.014,.003,.003,1), (.123,.033,.022,1))
        tone = scale(t, -183, 360, seed, .82, 1.16, 0, 1)
        plug(p['Base Color'], blend(t, 275, 510, 1, stain, tone, 'MULTIPLY'))
        rub = blend(t, -476, -40, .35, pores, streaks)
        plug(p['Roughness'], scale(t, 13, -44, rub, .424, .267))
        plug(p['Coat Weight'], .12)
        plug(p['Coat Roughness'], scale(t, -205, -399, bend, .206, .32))
        plug(p['Anisotropic'], .21)
        grain = node(t, 'Tangent', 75, -434)
        grain.direction_type = 'UV_MAP'
        grain.uv_map = 'Cut timber'
        plug(p['Tangent'], grain.outputs[0])
        bump(t, p, rub, .00014)
        return m


    def silk():
        m, t, p = new_surface('Silk | scattered florets')
        uv = node(t, 'UVMap', -1440, 460)
        uv.uv_map = 'Silk repeat'
        xy = uv.outputs[0]
        image = node(t, 'TexImage', -1130, 850, xy)
        image.image = data.images['Hall | eight petal damask']
        # Retain the woven flowers, leaving open satin between staggered rows.
        lattice = vec(t, -1170, 442, 'ADD', xy, (.5, .5, 0))
        dist = node(t, 'TexVoronoi', -911, 456, lattice)
        dist.voronoi_dimensions = '2D'
        plug(dist.inputs['Scale'], 1)
        plug(dist.inputs['Randomness'], 0)
        mask = scale(t, -641, 429, dist.outputs['Distance'], 1, 0, .248, .267)
        motif = node(t, 'Math', -362, 715, image.outputs[0], mask)
        motif.operation = 'MULTIPLY'
        float_dir = motif.outputs[0]
        warp = noise(t, -957, -99, xy, (390, 12, 1), 1)
        weft = noise(t, -959, -538, xy, (14, 420, 1), 1)
        weave = blend(t, -488, -141, float_dir, warp, weft)
        dye = blend(t, -124, 548, float_dir, (.728,.387,.045,1), (.884,.58,.17,1))
        fibre = scale(t, -218, 112, weave, .75, 1.17)
        plug(p['Base Color'], blend(t, 277, 513, .86, dye, fibre, 'MULTIPLY'))
        plug(p['Sheen Weight'], .205)
        plug(p['Sheen Roughness'], .424)
        plug(p['Roughness'], scale(t, 39, 183, float_dir, .513, .316, 0, 1))
        plug(p['Anisotropic'], .42)
        plug(p['Anisotropic Rotation'], scale(t, 29, -213, float_dir, 0, .25, 0, 1))
        tangent = node(t, 'Tangent', 44, -556)
        tangent.direction_type = 'UV_MAP'
        tangent.uv_map = 'Silk repeat'
        plug(p['Tangent'], tangent.outputs[0])
        bump(t, p, blend(t, -211, -331, .30, weave, float_dir), .00024)
        return m

    def wool():
        m, t, p = new_surface('Madder | knotted wool')
        uv = node(t, 'TexCoord', -1335, 297).outputs
        dye = node(t, 'TexImage', -1028, 772, uv['UV'])
        dye.image = data.images['Madder rosettes.jpg']
        red = blend(t, -572, 706, 1, dye.outputs[0], (.695,.54,.63,1), 'MULTIPLY')
        sweep = noise(t, -930, 241, uv['Object'], (2.4, 4.8, 3), 3)
        tufts = noise(t, -926, -238, uv['Object'], (325, 412, 100), 1)
        pile = blend(t, -593, 96, .17, tufts, sweep)
        density = scale(t, -289, 282, pile, .47, 1.21)
        plug(p['Base Color'], blend(t, 233, 485, 1, red, density, 'MULTIPLY'))
        plug(p['Roughness'], .84)
        plug(p['Sheen Weight'], scale(t, 93, 66, sweep, .045, .119))
        bump(t, p, blend(t, -152, -187, .23, tufts, dye.outputs[0]), .00165)
        return m

    def unit(v):
        return v / np.linalg.norm(v, axis=-1, keepdims=True)

    def frame(timber):
        mesh = frames[0].data.copy()
        mesh.name = prefix + 'Swept arms'
        mesh.materials[0] = timber
        bm = bmesh.new()
        bm.from_mesh(mesh)
        uv = bm.loops.layers.uv['Cut timber']
        # Remove only the two disconnected five-ring grips, not the rear uprights.
        old = [v for v in bm.verts if 184 <= v.index < 254 or 478 <= v.index < 548]
        assert len(old) == 140 and all(.30 < abs(v.co.x) < .43 and .41 < v.co.z < .88 for v in old)
        assert all(e.other_vert(v) in old for v in old for e in v.link_edges)
        bmesh.ops.delete(bm, geom=old, context='VERTS')
        # Piecewise cubic with matching tangents at the knuckle and palm rest.
        curve = np.array([[-.309,.431],[-.309,.505],[-.303,.556],[-.308,.609],
                          [-.313,.662],[-.292,.709],[-.206,.719],[-.120,.729],
                          [.034,.710],[.160,.727],[.286,.744],[.281,.805],[.350,.820]])
        t = np.arange(12)[:, None] / 12
        basis = np.hstack(((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3))
        yz = np.vstack([basis @ curve[i:i+4] for i in range(0,12,3)] + [curve[-1]])
        arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(yz, axis=0), axis=1))]
        grip = np.exp(-((arc-.549)/.25)**4)
        for side in (-1, 1):
            centers = np.column_stack((side*(.371 + .005*grip - .007*(arc/arc[-1])**6), yz))
            tangent = unit(np.gradient(centers, axis=0))
            up = unit(np.cross(tangent, (1,0,0)))
            across = np.cross(up, tangent)
            n = 24
            angles = np.arange(n)*tau/n
            rings = []
            for i, center in enumerate(centers):
                u = (.041 + .007*grip[i]) * np.cos(angles)
                v = (.043 - .004*grip[i]) * np.sin(angles)
                points = center + u[:,None]*across[i] + v[:,None]*up[i]
                rings.append([bm.verts.new(p) for p in points])
                if not i:
                    continue
                for j in range(n):
                    k = (j+1) % n
                    f = bm.faces.new((rings[i-1][j], rings[i-1][k], rings[i][k], rings[i][j]))
                    f.smooth = True
                    for loop, col, row in zip(f.loops, (j,j+1,j+1,j), (i-1,i-1,i,i)):
                        loop[uv].uv = (.59*col/n + .21*side, arc[row]/.94)
            for ring in (rings[0][::-1], rings[-1]):
                cap = bm.faces.new(ring)
                for loop, a in zip(cap.loops, angles):
                    loop[uv].uv = (.1*np.cos(a), .05*np.sin(a))
        bm.normal_update()
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        return mesh

    def mesh_of(label, vertices, faces, material):
        mesh = data.meshes.new(prefix + label)
        mesh.from_pydata(vertices.reshape(-1,3).tolist(), [], faces)
        mesh.update()
        mesh.polygons.foreach_set('use_smooth', np.ones(len(mesh.polygons), dtype=bool))
        mesh.materials.append(material)
        return mesh

    def strips(rows, count, closed=False):
        # Rows follow the section, columns close around the cushion or thread.
        a = np.arange(rows*count).reshape(rows, count)
        b = np.roll(a, -1, axis=1)
        c, d = np.roll(b, -1, axis=0), np.roll(a, -1, axis=0)
        faces = np.stack((a,b,c,d), axis=2)
        return (faces if closed else faces[:-1]).reshape(-1,4).tolist()

    def trim(label, rings, normals, cord, thread):
        # The welt and needle line share the deformed panel, including corner gathers.
        line = rings[0] + .0024*normals[0]
        tangent = unit(np.roll(line,-1,axis=0) - np.roll(line,1,axis=0))
        z = unit(np.cross(tangent, normals[0]))
        x = np.cross(z, tangent)
        a = (np.arange(10)*tau/10)[:, None]
        wrap = line[:,None] + .0034*(np.cos(a)*x[:,None] + np.sin(a)*z[:,None])
        welt = mesh_of(label+' | cord', wrap, strips(len(line),10,True), cord)

        # Resample at a fixed stitch pitch; tips dive into the seam rather than hovering.
        line = rings[1]
        delta = np.roll(line,-1,axis=0) - line
        arc = np.r_[0, np.cumsum(np.linalg.norm(delta, axis=1))]
        count = round(arc[-1]/.0082)
        t = (np.arange(count)[:,None] + [.112,.25,.75,.888]) * arc[-1]/count
        idx = np.searchsorted(arc, t)-1
        u = ((t-arc[idx]) / np.diff(arc)[idx])[:,:,None]
        norm = normals[1][idx]
        center = line[idx] + u*delta[idx] + norm*np.array([-.00056,.00039,.00039,-.00056])[None,:,None]
        along = unit(np.gradient(center, axis=1))
        side = unit(np.cross(along, norm))
        up = np.cross(side, along)
        a = (np.arange(5)*tau/5)[:,None]
        loops = center[:,:,None] + .00055*(np.cos(a)*up[:,:,None] + np.sin(a)*side[:,:,None])
        one = strips(4,5) + [[4,3,2,1,0], [15,16,17,18,19]]
        faces = [[i+20*j for i in f] for j in range(count) for f in one]
        stitches = mesh_of(label+' | stitches', loops, faces, thread)
        return welt, stitches


    def cushion(variation, support=None):
        back = support is not None
        rng = np.random.default_rng(3141 + variation*2 + int(back))
        label = ('Back ' if back else 'Seat ') + str(variation)
        # Bottom, boxing, pinched welt, inset needle track, then the crown.
        section = [(.055,-1),(.38,-1),(.70,-1),(.84,-.995),(.917,-.937),(.964,-.81),
                   (.989,-.59),(1,-.31),(.999,-.024),(.993,.22),(.984,.37),
                   (.972,.435),(.981,.504),(.976,.558),(.964,.612),(.956,.625),
                   (.949,.607),(.942,.649),(.928,.701),(.906,.76),(.875,.817),
                   (.835,.866),(.786,.914),(.724,.953),(.65,.98),(.56,.995),
                   (.46,1),(.36,1),(.26,1),(.16,1),(.07,1)]
        radius, height = np.array(section).T[:,:,None]
        count = 208
        angle = np.arange(count)*tau/count
        c, s = np.cos(angle), np.sin(angle)
        power = rng.uniform(3.4, 4.5) if back else rng.uniform(4.25, 5.3)
        shape = (abs(c)**power + abs(s)**power)**(-1/power)
        phase = rng.uniform(0,tau,5)
        edge = .007*np.sin(3*angle+phase[0]) + .004*np.sin(7*angle+phase[1])
        r = radius*(1+edge*radius**2)
        # Local darts pull away from the stitched edge, strongest near corners.
        gather = np.zeros_like(r)
        for j in range(19):
            a = rng.uniform(0,tau) if j < 7 else (j+.5)*tau/4 + rng.uniform(-.24,.24)
            q = (angle-a + rng.uniform(-.65,.65)*(1-radius) + np.pi) % tau - np.pi
            q /= rng.uniform(.031,.064) + .08*(1-radius)
            falloff = np.exp(-((radius-.93)/rng.uniform(.09,.205))**2)
            gather += (.48*q*q-1)*np.exp(-.56*q*q)*falloff*rng.uniform(.0014,.0048)
        w, d = (.301,.306) if back else (.341,.322)
        w += rng.uniform(-.003,.003)
        x = (w*r + .43*gather)*shape*c
        y = (d*r + .43*gather)*shape*s
        rise = np.clip((height+.26)*1.4,0,1)
        loft = (.061 if back else .064) + rng.uniform(-.002,.003)
        z = loft*height + rise*(gather + .0025*np.sin(6*angle+phase[2])*radius**4)
        z += .0018*np.sin(17*x+phase[3])*np.cos(21*y+phase[4])*rise
        if back:
            # A heavier lower edge seated in the seat roll, leaning against the slats.
            x *= 1-.11*y
            x += rng.uniform(-.005,.005) + rng.uniform(-.019,.019)*y
            y += .912 + rng.uniform(-.022,.022)*x - .025*np.clip(-y/.30,0,1)**3
            y = .60 + .5*((y-.60) + np.sqrt((y-.60)**2 + .006**2))
            world = np.stack((x, .262+.114*(y-.914)-z, y),axis=-1)
            world[:,:,1] = np.minimum(world[:,:,1], .3255)
            # Fit the underside to this seat before forming the piping. Sub-mm
            # allowance closes the contact shadow between the two sampled meshes.
            for pt in world.reshape(-1,3):
                if pt[2] < .624:
                    hit = support.ray_cast((pt[0],pt[1],.68), (0,0,-1))[0]
                    if hit is not None:
                        pt[2] = max(pt[2], hit.z-.00065)
        else:
            dish = np.exp(-((x/.197)**2+((y-.051)/.178)**2))
            z -= rng.uniform(.006,.011)*dish*rise
            z -= .008*rise*np.exp(-((y-.251)/.047)**2)
            z = .549+z
            z = np.maximum(z,.4857)
            world = np.stack((x, y-.015, z),axis=-1)
        # Keep a separate cut for the side band; lay the face fabric over the roll.
        normal = unit(np.cross(np.roll(world,-1,axis=1)-np.roll(world,1,axis=1), np.gradient(world,axis=0)))
        rim = [11,16]
        welt, stitches = trim(label,world[rim],normal[rim],cord,thread)
        rows = len(section)
        faces = strips(rows,count)
        faces.extend((list(reversed(range(count))),list(range((rows-1)*count,rows*count))))
        mesh = mesh_of(label,world,faces,fabric)
        xy = np.stack((x,y),axis=-1)
        spread = np.maximum(0, .94-height)*.042*radius**4
        xy += spread[:,:,None]*np.stack((c,s),axis=-1)
        face_uv = xy.reshape(-1,2)[np.asarray(faces[:-2])]
        path = np.linalg.norm(np.diff(world[11],axis=0),axis=1)
        arc = np.r_[0,np.cumsum(path),np.sum(path)+np.linalg.norm(world[11,-1]-world[11,0])]
        band = np.stack((arc[:-1],arc[1:],arc[1:],arc[:-1]),axis=-1)
        for i in range(11):
            strip = face_uv[i*count:(i+1)*count]
            strip[:,:,0] = band
            strip[:,:,1] = loft*height[[i,i,i+1,i+1],0]
        uv = np.vstack((face_uv.reshape(-1,2), xy[0,::-1], xy[-1]))
        uv = uv/.183 + rng.uniform(-.31,.31,2)
        mesh.uv_layers.new(name='Silk repeat').data.foreach_set('uv',np.asarray(uv,'f').ravel())
        return mesh, welt, stitches

    timber = wood()
    chair = frame(timber)
    stand = stands[0].data.copy()
    stand.name = prefix + 'Tea stand'
    stand.materials[0] = timber
    fabric = silk()
    cord, _, p = new_surface('Folded gold bias cord')
    plug(p['Base Color'], (.421,.168,.021,1))
    plug(p['Sheen Weight'], .26)
    thread, _, p = new_surface('Top stitch')
    plug(p['Base Color'], (.428,.192,.038,1))
    plug(p['Sheen Weight'], .29)
    pile = wool()
    variants = {}
    for i in range(12):
        variants[False,i] = cushion(i)
        pad = variants[False,i][0]
        support = BVHTree.FromPolygons([v.co for v in pad.vertices], [f.vertices[:] for f in pad.polygons])
        variants[True,i] = cushion(i, support)
    for pad in pads:
        back = pad.name.startswith('Yoke chair | silk back')
        number = int(pad.name.partition('.')[2] or '0')
        pad.data, cords[pad,'Cord | welt'].data, cords[pad,'Cord | stitches'].data = variants[back, number % 12]
    for obj in frames:
        obj.data = chair
    for obj in stands:
        obj.data = stand
    for obj in rugs:
        slot = obj.material_slots[0]
        slot.link = 'OBJECT'
        slot.material = pile
    print('Hall grain:', len(frames), 'chairs,', len(stands), 'tea stands,', len(variants), 'upholstery sets,', len(rugs), 'rugs')


_hall_grain()
