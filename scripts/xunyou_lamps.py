"""Execute after loading Shicheng. Retain the six shared architecture.py mesh IDs."""


def _xunyou_lamps():
    import bpy
    from math import cos, sin, pi, tau, hypot
    from array import array

    data = bpy.data
    collection = data.collections['28 | Lotus and cotton-bud standards']
    parts = ('fluted shaft', 'swept arms, finials and mouldings', 'opaline shades')
    standards = {name: [data.meshes[name+' | '+part] for part in parts]
                 for name in ('Lotus 9', 'Cotton 13')}
    # Refuse partial assemblies and unrelated users before touching any geometry.
    for group in standards.values():
        sites = []
        for g in group:
            users = [o for o in collection.objects if o.data == g]
            if not users or len(users) != g.users or g.is_editmode or g.library:
                raise RuntimeError('Check shared lamp mesh: '+g.name)
            sites.append(sorted(tuple(o.location) for o in users))
        if not sites[0] == sites[1] == sites[2]:
            raise RuntimeError('Inconsistent lamp locations: '+group[0].name)

    def rgb(h):
        return tuple((v/255)**2.2 for v in bytes.fromhex(h))+(1,)

    def material(name, color, rough, metal=0, coat=0):
        key = 'Xunyou | Huadeng | '+name
        if key in data.materials:
            return data.materials[key]
        m = data.materials.new(key)
        m.use_nodes = True
        m.diffuse_color = rgb(color)
        tree = m.node_tree
        p = tree.nodes.get('Principled BSDF')
        p.inputs['Base Color'].default_value = rgb(color)
        p.inputs['Metallic'].default_value = metal
        p.inputs['Roughness'].default_value = rough
        p.inputs['Coat Weight'].default_value = coat
        p.inputs['Coat Roughness'].default_value = .18
        if name == 'Opal':
            # Unlit by day: scatter incident skylight through the milky diffuser.
            trans = tree.nodes.new('ShaderNodeBsdfTranslucent')
            trans.inputs[0].default_value = rgb('fff6e9')
            trans.location = (0, 320)
            mix = tree.nodes.new('ShaderNodeMixShader')
            mix.location = (370, 220)
            mix.inputs[0].default_value = .19
            tree.links.new(p.outputs[0], mix.inputs[1])
            tree.links.new(trans.outputs[0], mix.inputs[2])
            out = tree.nodes.get('Material Output')
            out.location = (610, 220)
            tree.links.new(mix.outputs[0], out.inputs['Surface'])
        if name == 'Granite':
            coord = tree.nodes.new('ShaderNodeTexCoord')
            noise = tree.nodes.new('ShaderNodeTexNoise')
            ramp = tree.nodes.new('ShaderNodeValToRGB')
            bump = tree.nodes.new('ShaderNodeBump')
            coord.location, noise.location = (-1000, 80), (-800, 80)
            ramp.location, bump.location = (-530, 160), (-450, -180)
            noise.inputs['Scale'].default_value = 185
            noise.inputs['Detail'].default_value = 2
            for e, at, h in zip(ramp.color_ramp.elements, (.29, .7), ('837e78', 'e6ddce')):
                e.position, e.color = at, rgb(h)
            bump.inputs['Strength'].default_value = .27
            bump.inputs['Distance'].default_value = .0012
            tree.links.new(coord.outputs['Object'], noise.inputs['Vector'])
            tree.links.new(noise.outputs[0], ramp.inputs[0])
            tree.links.new(noise.outputs[0], bump.inputs['Height'])
            tree.links.new(ramp.outputs[0], p.inputs['Base Color'])
            tree.links.new(bump.outputs[0], p.inputs['Normal'])
        return m

    gold = material('Satin bronze', 'b58a51', .34, .69, .15)
    edge = material('Burnished rims', 'd6a45c', .26, .78)
    dark = material('Recesses and ties', '47382b', .46, .48)
    paint = material('Enamel steel', 'd5cebb', .38, .06, .16)
    stone = material('Granite', 'bcb6ac', .65)
    glass = material('Opal', 'efeeea', .28, 0, .32)
    mirror = material('Reflector', 'b7bdbe', .25, .78)
    lens = material('Flood lens', '636869', .19, .29, .47)

    verts, faces, slots = [], [], {}
    indices, smooth = array('i'), array('b')

    def loft(m, rows, flat=False):
        start, n = len(verts), len(rows[0])
        for row in rows:
            verts.extend(row)
        last = len(verts)-n
        for k in range(start, last, n):
            for j in range(n):
                u, v = k+j, k+(j+1)%n
                faces.append((u, v, v+n, u+n))
        faces.extend((tuple(reversed(range(start, start+n))), tuple(range(last, last+n))))
        count = len(faces)-len(indices)
        indices.extend([slots.setdefault(m, len(slots))]*count)
        smooth.extend([not flat]*(count-2)+[0, 0])

    def replace(g):
        g.clear_geometry()
        g.materials.clear()
        for m in slots:
            g.materials.append(m)
        g.from_pydata(verts, [], faces, shade_flat=False)
        g.polygons.foreach_set('material_index', indices)
        g.polygons.foreach_set('use_smooth', smooth)
        g.update()
        g.set_sharp_from_angle(angle=.92)
        verts.clear()
        faces.clear()
        slots.clear()
        del indices[:], smooth[:]

    def angles(n, phase=0):
        return [phase+j*tau/n for j in range(n)]

    def xyz(a, d, y, z):
        return d*cos(a)-y*sin(a), d*sin(a)+y*cos(a), z

    def turn(m, profile, n=32, x=0, y=0, phase=0):
        circle = [(cos(a), sin(a)) for a in angles(n, phase)]
        loft(m, [[(x+r*u, y+r*v, z) for u, v in circle] for z, r in profile], n <= 10)

    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))

    def box(m, a, d, y, z, depth, width, height):
        loft(m, [[xyz(a, d+i*depth/2, y+j*width/2, z+h*height/2)
                  for i, j in corners] for h in (-1, 1)], True)

    # Cross sections normal to a radial path. Width and thickness differ for leaves.
    def sweep(m, a, path, n=10):
        rows = []
        for i, (d, z, w, t) in enumerate(path):
            prev, nxt = path[max(0, i-1)], path[min(i+1, len(path)-1)]
            dx, dz = nxt[0]-prev[0], nxt[1]-prev[1]
            h = t/hypot(dx, dz)
            rows.append([xyz(a, d-dz*h*sin(q), w*cos(q), z+dx*h*sin(q)) for q in angles(n)])
        loft(m, rows)

    def arm(a, radius, *points):
        path = []
        for i in range(0, len(points)-1, 3):
            for j in range(7):
                t, s = j/7, 1-j/7
                weights = (s**3, 3*s*s*t, 3*s*t*t, t**3)
                d, z = [sum(w*p for w, p in zip(weights, axis)) for axis in zip(*points[i:i+4])]
                path.append((d, z, radius, radius))
        sweep(gold, a, path+[(*points[-1], radius, radius)])

    def calyx(x, y, z, scale, petals):
        rows = []
        for h, r, flare in [(0, .35, 0), (.12, .55, .2), (.46, .85, .7), (.76, .96, 1),
                            (.87, .91, 1), (.84, .76, 1), (.45, .55, .25)]:
            row = []
            for a in angles(petals*6):
                f = flare*cos(petals*a)
                radius = scale*(r+.075*f)
                row.append((x+radius*cos(a), y+radius*sin(a), z+scale*(h+.095*f)))
            rows.append(row)
        loft(gold, rows)

    def pedestal(lotus):
        # Chamfered plinth, recessed panels and a carved flower on each face.
        steps = [(0,.56),(.13,.56),(.17,.54),(.19,.49),(.225,.49),(.275,.423),
                 (.31,.416),(1.435,.416),(1.48,.438),(1.52,.493),(1.61,.493),
                 (1.65,.455),(1.675,.38)]
        loft(stone, [[xyz(a,r,y,z) for a in angles(4) for y in (.032-r,r-.032)]
                     for z,r in steps], True)
        for a in angles(4):
            for sign in (-1,1):
                box(stone,a,.424,sign*.345,.87,.032,.045,1.07)
                box(stone,a,.424,0,.87+sign*.51,.032,.646,.05)
            carving = stone if lotus else gold
            for q in angles(8 if lotus else 6):
                rows = []
                for length, width, relief in [(.023,.018,.019),(.115,.056,.041),
                                              (.187,.061,.036),(.231,.012,.007)]:
                    rows.append([xyz(a,.415+relief*sin(t), length*cos(q)-width*sin(q)*cos(t),
                                     1.035+length*sin(q)+width*cos(q)*cos(t)) for t in angles(8)])
                loft(carving, rows)
            loft(carving, [[xyz(a,d,r*cos(q),1.035+r*sin(q)) for q in angles(16)]
                           for d,r in [(.411,.055),(.449,.071),(.475,.049),(.481,.02)]])
            for s in (-1,1):
                loft(carving, [[xyz(a,.415-h*sin(t),s*y+w*cos(t),z) for t in angles(8)]
                               for y,z,w,h in [(.01,.57,.012,.012),(.11,.68,.089,.031),
                                               (.201,.739,.055,.022),(.25,.81,.008,.008)]])
            box(carving,a,.418,0,.704,.029,.022,.372)

        turn(paint, [(1.665,.359),(1.716,.359),(1.75,.33),(1.8,.315),(1.84,.266),
                     (1.924,.233),(2.12,.222),(10.6,.148),(11.1,.148)])
        for z,r in [(1.724,.355),(1.9,.25),(2.08,.232),(10.49,.166)]:
            turn(edge, [(z,r-.013),(z+.012,r),(z+.037,r),(z+.048,r-.013)])
        for a in angles(8,pi/8):
            turn(gold, [(1.708,.021),(1.74,.021)], 6, .319*cos(a), .319*sin(a))
        if lotus:
            for z in (7.57,10.45):
                turn(gold, [(z-.065,.194),(z+.065,.194)])
                box(gold,0,0,0,z,1.73,.126,.115)
            for x in (-.879,.879):
                box(paint,0,x,0,9.01,.463,.35,3.085)
                box(gold,-pi/2,.18,x,9.01,.035,.355,2.94)
                box(dark,-pi/2,.197,x,9.01,.015,.31,2.884)
                for j in (-1.5,-.5,.5,1.5):
                    box(edge,-pi/2,.209,x+.098*j,9.01,.021,.018,2.876)
                for z in (8.167,8.21,10.114,10.157):
                    box(gold,-pi/2,.21,x,z,.023,.321,.022)
                for z in (7.45,10.57):
                    box(paint,0,x,0,z,.531,.438,.135)
                    box(edge,0,x,0,z+.072,.545,.45,.033)
                turn(gold,[(7.05,.03),(7.21,.07),(7.3,.059),(7.33,.107),(7.395,.148)],12,x)

    def flood(a, d, z, y=0, pitch=.31):
        # Downward glass face, dark gasket and a pitched metal rain hood.
        for m, profile in [(lens,[(-.082,.214,.167),(-.062,.214,.167)]),
                           (dark,[(-.068,.242,.189),(-.041,.246,.193)]),
                           (gold,[(-.045,.263,.211),(-.01,.263,.211),(.085,.194,.193),
                                  (.124,.102,.137)])]:
            loft(m, [[xyz(a,d+i*r,y+j*w,z+h+pitch*i*r) for i,j in corners]
                     for h,r,w in profile], True)
        if y >= 0:
            box(gold,a,d/2,0,z+.043,d,.113,.105)
            if y:
                box(gold,a,d,0,z+.043,.087,2*y,.085)

    def cotton():
        turn(gold, [(10.5,.158),(10.59,.206),(10.88,.206),(10.94,.178),
                    (11.16,.218),(11.44,.147),(11.97,.147),(12.17,.174),
                    (12.47,.092),(13.19,.08),(13.41,.057)])
        for z,r,h in [(10.56,.218,.28),(11.51,.172,.345)]:
            for a in angles(16):
                box(edge,a,r-.016,0,z+.5*h,.043,.036,h)
            for k in (z,z+h):
                turn(edge,[(k-.023,r-.016),(k-.012,r+.011),(k+.012,r+.011),(k+.023,r-.017)])
        calyx(0,0,10.93,.441,8)
        calyx(0,0,11.96,.322,8)
        for a in angles(8,pi/8):
            arm(a,.034, (.135,11.145),(.908,12.072),(.548,10.965),(1.054,10.965),
                (1.36,10.965),(1.485,11.233),(1.485,11.55))
            sweep(edge,a,[(.421,11.436,.033,.026),(.464,11.51,.071,.046),
                          (.545,11.59,.123,.036),(.676,11.573,.02,.009)])
            sweep(gold,a,[(.891,11.011,.032,.023),(1.035,10.972,.063,.048),
                          (1.15,10.945,.093,.043),(1.276,10.869,.013,.009)])
            hubs.append((a,1.485,12.04))
        for a in angles(4,pi/4):
            arm(a,.027, (.078,12.602),(.495,12.907),(.47,12.29),(.774,12.29),
                (.863,12.29),(.93,12.344),(.93,12.47))
            sweep(edge,a,[(.241,12.671,.026,.022),(.325,12.765,.069,.035),
                          (.439,12.841,.092,.029),(.501,12.894,.012,.008)])
            sweep(gold,a,[(.636,12.32,.023,.016),(.81,12.264,.071,.031),
                          (.914,12.197,.018,.01)])
            hubs.append((a,.93,12.96))
        hubs.append((0,0,13.86))
        for a,z in [(-pi/2,10.26),(pi/2,9.545)]:
            turn(gold,[(z-.036,.175),(z+.114,.175)])
            flood(a,.513,z)

    def lotus():
        # Eight recessed projector bays; the white ninth lamp sits ABOVE the roof.
        turn(gold, [(10.82,.158),(10.89,.242),(11.29,.255),(11.44,.552),(11.51,.655)])
        turn(dark, [(11.46,.61),(12.733,.63)], 8, phase=pi/8)
        turn(edge, [(11.416,.56),(11.448,.695),(11.494,.705),(11.536,.669)], 8, phase=pi/8)
        turn(gold, [(12.671,.654),(12.707,.713),(12.776,.779),(12.806,.779),
                    (12.85,.573),(12.92,.23)], 8, phase=pi/8)
        turn(edge, [(12.907,.2),(12.942,.175),(12.975,.102),(13.05,.102),
                    (13.065,.144),(13.104,.144)])
        for a in angles(8):
            for z in (12.03,12.454):
                for m, profile in [(gold,[(.56,.203),(.67,.203),(.677,.189),(.59,.178)]),
                                   (mirror,[(.582,.183),(.677,.185),(.685,.174),(.634,.124),(.588,.05)]),
                                   (lens,[(.585,.055),(.642,.056),(.667,.044),(.675,.018)])]:
                    loft(m, [[xyz(a,d,r*cos(q),z+r*sin(q)) for q in angles(20)] for d,r in profile])
            box(gold,a,.612,0,11.683,.137,.414,.247)
            box(lens,a,.679,0,11.683,.026,.372,.194)
            for j in (-1,0,1):
                box(mirror,a,.693,0,11.683+j*.052,.009,.307,.018)
            for j in range(-3,4):
                box(dark,a,.646,j*.071,12.71,.045,.035,.037)

        for a in angles(8,pi/8):
            box(gold,a,.642,0,12.109,.122,.1,1.185)
            for z in (11.786,12.417):
                box(edge,a,.706,0,z,.057,.144,.098)
            arm(a,.023, (.703,12.41),(1.05,12.92),(1.046,11.51),(1.533,11.51),
                (1.846,11.51),(1.86,11.736),(1.86,11.924))
            arm(a,.017, (.704,11.79),(.95,11.59),(.952,12.324),(1.139,12.347),
                (1.293,12.366),(1.35,12.204),(1.241,12.193))
            arm(a,.015, (.874,11.881),(.868,11.644),(.692,11.632),(.723,11.751))
            hubs.append((a,1.86,12.397))
        for a in angles(4,pi/4):
            flood(a,.694,11.215)
        for z in (8.842,9.883):
            for offset in (-.228,.228):
                flood(-pi/2,.635,z,offset,.83)

    def socket(x,y,z,lotus):
        turn(edge, [(z-.508,.033),(z-.492,.059),(z-.468,.059),(z-.457,.04),
                    (z-.435,.046),(z-.409,.073)], 16, x,y)
        if lotus:
            turn(gold, [(z-.436,.052),(z-.405,.084),(z-.259,.122),(z-.23,.146)], 8, x,y)
            turn(dark, [(z-.238,.147),(z-.213,.147),(z-.203,.131)], 20, x,y)
        else:
            calyx(x,y,z-.44,.202,8)
            turn(edge, [(z-.301,.143),(z-.279,.164),(z-.25,.173)], 24, x,y)

    def globe(x,y,z,lotus):
        # Thin retaining ties share vertices with the diffuser, no layered spheres.
        radius = .25 if lotus else .3
        quarter = [-.005,.005]+[pi*j/16 for j in range(1,8)]
        azimuth = [a+t for a in angles(4,pi/8) for t in quarter]
        rows = []
        for i in range(19):
            q = -1.19+2.728*i/18
            r = radius*cos(q)*(1 if lotus else 1-.045*sin(q))
            rows.append([(x+r*cos(a),y+r*sin(a),z+radius*sin(q)) for a in azimuth])
        start = len(faces)
        loft(glass, rows)
        for j in range(start,len(faces)-2,len(quarter)):
            indices[j] = slots.setdefault(dark,len(slots))

    for name,(shaft,crown,shades) in standards.items():
        is_lotus = name == 'Lotus 9'
        pedestal(is_lotus)
        replace(shaft)
        hubs = []
        if is_lotus:
            lotus()
        else:
            cotton()
        centers = [xyz(a,d,0,z) for a,d,z in hubs]
        for x,y,z in centers:
            socket(x,y,z,is_lotus)
        replace(crown)
        for x,y,z in centers:
            globe(x,y,z,is_lotus)
        if is_lotus:
            turn(glass, [(13.083,.113),(13.108,.155),(13.151,.175),(13.207,.182),
                         (13.573,.182),(13.591,.198),(13.632,.198),(13.68,.166),
                         (13.724,.094),(13.747,.017)])
        replace(shades)
        print('XUNYOU', name, shaft.users, 'standards;',
              sum(len(g.polygons) for g in (shaft,crown,shades)), 'shared faces', flush=True)


_xunyou_lamps()
del _xunyou_lamps
