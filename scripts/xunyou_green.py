'''Run with exec in Shicheng. Metres, Z up; no file or timeline operations.'''


def _xunyou_green():
    import bpy
    import numpy as np
    from math import cos, sin, tau, hypot
    from random import Random

    scene = bpy.context.scene
    data = bpy.data
    name = 'Xunyou | Memorial lawns and cloud borders'
    if name in scene.collection.children:
        print(name, 'already installed')
        return
    group = data.collections.new(name)
    rng = Random(120927)
    rand = rng.uniform

    def rgb(code):
        return tuple((v / 255) ** 2.2 for v in bytes.fromhex(code)) + (1,)

    # World-space colour breaks up shared half/metre modules without tile seams.
    def tissue(label, low, high, scale, turf=False):
        mat = data.materials.new('Xunyou | ' + label)
        mat.diffuse_color = rgb(high)
        mat.use_nodes = True
        tree = mat.node_tree
        link = tree.links.new

        def node(kind, x, y):
            n = tree.nodes.new('ShaderNode' + kind)
            n.location = (x, y)
            return n

        bs = tree.nodes.get('Principled BSDF')
        bs.inputs['Roughness'].default_value = .82 if turf else .63
        bs.inputs['Specular IOR Level'].default_value = .18
        pos = node('NewGeometry', -1020, 80).outputs['Position']
        noise = node('TexNoise', -790, 80)
        noise.inputs['Scale'].default_value = scale
        noise.inputs['Detail'].default_value = 2
        link(pos, noise.inputs['Vector'])
        ramp = node('ValToRGB', -530, 80)
        for stop, at, code in zip(ramp.color_ramp.elements, (.24, .76), (low, high)):
            stop.position, stop.color = at, rgb(code)
        link(noise.outputs['Fac'], ramp.inputs[0])
        link(ramp.outputs[0], bs.inputs['Base Color'])
        if turf:
            nap = node('TexNoise', -780, -310)
            nap.inputs['Scale'].default_value = 83
            nap.inputs['Detail'].default_value = 1
            link(pos, nap.inputs['Vector'])
            bump = node('Bump', -400, -310)
            bump.inputs['Distance'].default_value = .004
            bump.inputs['Strength'].default_value = .38
            link(nap.outputs[0], bump.inputs['Height'])
            link(bump.outputs[0], bs.inputs['Normal'])
        else:
            back = node('BsdfTranslucent', 20, -650)
            link(ramp.outputs[0], back.inputs[0])
            mix = node('MixShader', 370, 40)
            mix.inputs[0].default_value = .13
            link(bs.outputs[0], mix.inputs[1])
            link(back.outputs[0], mix.inputs[2])
            out = tree.nodes.get('Material Output')
            out.location = (610, 40)
            link(mix.outputs[0], out.inputs['Surface'])
        return mat

    palette = [tissue('Sward', '385927', '80934b', .32, True),
               tissue('Juniper', '142e21', '456233', 5.3),
               tissue('Fescue', '284726', '63823a', .44),
               tissue('New shoots', '486829', '93a94d', .59),
               tissue('Madder', '9b1127', 'f53b44', .61),
               tissue('Marigold', 'df8615', 'ffdf55', .83)]
    verts, faces, slots, flex = [], [], [], []

    def point(x, y, z, bend=0):
        verts.append((x, y, z))
        flex.append(bend)
        return len(verts) - 1

    def face(tone, *indices):
        faces.append(indices)
        slots.append(tone)

    def finish(label):
        mesh = data.meshes.new('Xunyou | ' + label)
        mesh.from_pydata(verts, [], faces, shade_flat=False)
        for mat in palette:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set('material_index', np.array(slots, 'i'))
        mesh.update()
        obj = data.objects.new(mesh.name, mesh)
        group.objects.link(obj)
        if any(flex):
            # Quadrature pair: a travelling gust, not a rigid pendulum. Roots stay fixed.
            obj.shape_key_add(name='Basis', from_mix=False)
            xyz = np.asarray(verts, 'f')
            x, y = xyz[:, 0], xyz[:, 1]
            phase = .65*x + .39*y + .48*np.sin(1.53*x - .61*y)
            for wave, coeff, trig in (('East', np.cos(phase), 'sin'),
                                      ('Lag', -np.sin(phase), 'cos')):
                key = obj.shape_key_add(name=wave, from_mix=False)
                key.slider_min = -1
                shift = np.asarray(flex, 'f') * coeff
                bent = xyz.copy()
                bent[:, 0] += shift
                bent[:, 1] += .31*shift
                key.data.foreach_set('co', bent.ravel())
                key.driver_add('value').driver.expression = (
                    f'.79*{trig}(.121*frame)+.21*{trig}(.197*frame)')
        verts.clear()
        faces.clear()
        slots.clear()
        flex.clear()

    def tuft(x, y, z, height, blades=6):
        start = rand(0, tau)
        for i in range(blades):
            a = start + i*2.4 + rand(-.35, .35)
            u, v = cos(a), sin(a)
            h = height*rand(.61, 1.17)
            length, w = h*rand(.43, .92), h*rand(.035, .072)
            k = point(x+w*v, y-w*u, z)
            point(x-w*v, y+w*u, z)
            for side in (-1, 1):
                point(x+.33*length*u-side*w*v, y+.33*length*v+side*w*u, z+.72*h, .055*h)
            point(x+length*u, y+length*v, z+h, .18*h)
            tone = rng.choice((1, 2, 2, 3))
            face(tone, k, k+1, k+3, k+2)
            face(tone, k+2, k+3, k+4)

    # architecture.py: sod top .0955, stone lip .148, inside face .0785 from axis.
    def sod(u, v):
        roll = min(1, 10-abs(u), 11-abs(v))
        return .109 + roll*(.064 + .018*sin(.62*u+.27*v) + .012*cos(.81*v) + .006*sin(2.7*u-.22*v))

    def shrub(x, y, radius, height):
        # Uneven shoulders, an undercut foot and a lighter crown of new growth.
        offset, squash = rand(0, tau), rand(.73, 1.06)
        base = len(verts)
        for layer, (r, f) in enumerate(((.71, 0), (1, .36), (.83, .72), (.45, .93))):
            for i in range(11):
                a = offset + i*tau/11 + .13*layer
                w = radius*r*(1+.095*sin(3*a+offset)+rand(-.074, .074))
                point(x+w*cos(a), y+w*squash*sin(a), .102+height*f*rand(.94, 1.06))
            if layer:
                for i in range(11):
                    j, k = base+i, base+(i+1)%11
                    tone = 2 if layer == 3 and rng.random() < .68 else 1
                    face(tone, j, k, k+11, j+11)
                base += 11
        tip = point(x, y, .102+height)
        for i in range(11):
            face(2, base+i, base+(i+1)%11, tip)

    garden = data.collections.get('29 | Planted borders and memorial gardens')
    trees = [(o.location.x, o.location.y) for o in garden.objects
             if o.instance_type == 'COLLECTION' and abs(o.location.x) < 50] if garden else []
    for side in (-1, 1):
        for end in (-1, 1):
            cx, cy = side*39, -465+end*38
            label = f'{cx} {cy}'
            for j in range(34):
                for i in range(31):
                    u, v = 9.927*(i/15-1), 10.927*(2*j/33-1)
                    k = point(cx+u, cy+v, sod(u, v))
                    if i and j:
                        face(0, k-32, k-31, k, k-1)

            # Leave the inner sight line open. Low drifts turn the two outer corners.
            clumps = []
            for i in range(13):
                u = side*(7.16+.57*cos(.71*i)+rand(-.43, .43))
                v = 1.34*(i-6)+rand(-.26, .26)
                clumps.append((u, v, rand(.86, 1.29), rand(.47, .91)+.62*(i in (2, 9))))
            for i in range(8):
                u = side*(6.58-i*1.27)
                v = end*(8.60-.55*cos(.82*i)+rand(-.24, .24))
                clumps.append((u, v, rand(.72, 1.13), rand(.38, .76)))
            for x, y in trees:
                if abs(x-cx) < 8 and abs(y-cy) < 9:
                    clumps.append((x-cx, y-cy, 1.26, .47))
            for u, v, r, h in clumps:
                shrub(cx+u, cy+v, r, h)
            finish('Sod and clipped juniper ' + label)

            for u, v, r, h in clumps:
                for i in range(3):
                    a = (i+rand(.08, .92))*tau/3
                    tuft(cx+u+.43*r*cos(a), cy+v+.34*r*sin(a), .102+.79*h, .22*h+.06, 3)
                for i in range(6):
                    a = (i+rand(0, .9))*tau/6
                    x, y = u+.93*r*cos(a), v+.9*r*sin(a)
                    tuft(cx+x, cy+y, sod(x, y)-.03, rand(.22, .35))
            for sign in (-1, 1):
                for i in range(53):
                    u, v = sign*rand(9.56, 9.69), rand(-10.65, 10.65)
                    tuft(cx+u, cy+v, sod(u, v)-.026, rand(.071, .165), 5)
                    u, v = rand(-9.67, 9.67), sign*rand(10.56, 10.69)
                    tuft(cx+u, cy+v, sod(u, v)-.026, rand(.07, .158), 5)
            for i in range(112):
                u, v = rand(-9.43, 9.43), rand(-10.5, 10.5)
                tuft(cx+u, cy+v, sod(u, v)-.027, rand(.054, .109), 4)
            finish('Moving verge ' + label)

    def bloom(x, y, z, r, tone):
        # A tapered stem, two leaves and a single fluted five-lobed cup.
        a = rand(0, tau)
        u, v = cos(a), sin(a)
        sway = rand(.022, .047)
        for i in range(3):
            q = a+i*tau/3
            point(x-.04*u+.005*cos(q), y-.04*v+.005*sin(q), .104)
        centre = point(x, y, z, sway)
        for i in range(3):
            face(1, centre-3+i, centre-3+(i+1)%3, centre)
        for side in (-1, 1):
            h = .104 + .54*(z-.104)
            k = point(x-.018*u, y-.018*v, h, .54*sway)
            point(x+.042*side*u+.027*v, y+.042*side*v-.027*u, h+.037, .7*sway)
            point(x+.117*side*u, y+.117*side*v, h+.072, sway)
            point(x+.042*side*u-.027*v, y+.042*side*v+.027*u, h+.032, .7*sway)
            face(2, k, k+1, k+2, k+3)
        base = len(verts)
        for i in range(10):
            q = a+i*tau/10
            w = r*rand(.94, 1.07)*(1 if i%2 else .65)
            point(x+w*cos(q), y+w*sin(q), z+w*(.49+.21*cos(q-a)+rand(-.09, .09)), sway)
        for i in range(0, 10, 2):
            face(tone, centre, base+i, base+i+1, base+(i+2)%10)

    # garden_detail.py leaves 1.81 m clear of the cloud scrolls. Return the
    # pattern around the corners without overlaying another full carpet.
    fret = [(0, 1.48), (0, .43), (3.71, .43), (3.71, 1.48),
            (1.04, 1.48), (1.04, .95), (2.65, .95)]
    for side in (-1, 1):
        cx = side*117.5
        for end in (-1, 1):
            for run in range(8):
                for (a, b), (c, d) in zip(fret, fret[1:]):
                    n = round(hypot(c-a, d-b)/.151)
                    for j in range(n):
                        t = j/n
                        along = a+(c-a)*t+rand(-.023, .023)
                        inset = b+(d-b)*t+rand(-.044, .044)
                        if run < 6:
                            x, y = cx+side*(4.23*run+along-12.43), -304+end*(80-inset)
                        else:
                            x, y = cx+(1 if run == 6 else -1)*(15-inset), -304+end*(79.55-along)
                        bloom(x, y, rand(.353, .414), rand(.073, .094), 5)
            for i in range(165):
                x = cx + end*rand(13.42, 13.83)
                y = rand(-382.4, -225.6)
                tuft(x, y, .155, rand(.151, .258))
            for i in range(96):
                y = -378.7 + (i+rand(.09, .91))*149.4/96
                x = cx + end*rand(14.22, 14.62)
                for j in (-1, 0, 1):
                    bloom(x+rand(-.076, .076), y+.145*j, rand(.337, .432), rand(.054, .084), 4)

        # spring.py: three triplets per side, centre globe recessed by .76 m.
        for y0 in (-245.8, -304, -362.2):
            for j in (-1, 0, 1):
                x, y = side*(128.252 if j == 0 else 129.012), y0+3.98*j
                for i in range(24):
                    a = tau*(i+rand(-.24, .24))/24
                    r = rand(.91, 1.11)+.13*(j == 0)
                    tuft(x+r*cos(a), y+r*sin(a), .153, rand(.206, .337))
                    bloom(x+(r+.14)*cos(a), y+(r+.14)*sin(a), rand(.316, .39),
                          rand(.055, .079), 5 if j else 4)
        finish(f'Border and globe skirts {side}')

    # Redirect only the planted module slots; never edit a shared source shader.
    tones = {'Mown lawn 0': 2, 'Mown lawn 1': 1, 'Mown lawn 2': 3,
             'Floral silk 0': 4, 'Floral silk 1': 5}
    changed = 0
    for mesh in data.meshes:
        if not mesh.name.startswith('Flowering groundcover | rooted ') or not mesh.users:
            continue
        for slot, old in enumerate(mesh.materials):
            if old and old.name in tones:
                mesh.materials[slot] = palette[tones[old.name]]
                changed += 1
    scene.collection.children.link(group)
    print(name, len(group.objects), 'objects,', sum(len(o.data.polygons) for o in group.objects),
          'faces,', changed, 'bedding material slots')


_xunyou_green()
del _xunyou_green
