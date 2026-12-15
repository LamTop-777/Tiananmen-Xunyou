"""Replace the four full-size Jinshui guardians and their plinths, in memory."""


def _carve_shishi():
    from math import cos, sin, pi, tau
    import bpy
    import numpy as np

    data = bpy.data
    group = data.collections['86 | Jinshui | carved cloud standards']
    lions, bases, bands = ([o for o in group.objects if o.name.startswith(prefix)
                             and abs(o.scale.z-1) < .001 and abs(abs(o.location.x)-20.3) < .01]
                            for prefix in ('Jinshui | temple guardian', 'Lion | profiled stone plinth',
                                           'Lion | pierced cash and pendent tassels'))
    assert len(lions) == len(bases) == len(bands) == 4
    if all(o.data.name.startswith('Shishi | Jinshui carving') for o in lions):
        return

    # One signed stone volume in local metres. Brush operations touch only their
    # own bounds; no context-sensitive remesh operator or temporary scene objects.
    step = .0075
    origin = np.array([-.825, -1.185, -.06])
    field = np.full((221, 288, 351), .16, np.float32)
    axes = [a+step*np.arange(n, dtype=np.float32) for a, n in zip(origin, field.shape)]

    def region(lo, hi, margin):
        start = np.maximum(0, np.floor((np.asarray(lo)-margin-origin)/step).astype(int))
        end = np.ceil((np.asarray(hi)+margin-origin)/step).astype(int)+1
        box = tuple(map(slice, start, end))
        return field[box], *(a[s] for a, s in zip(axes, box))

    def blend(block, distance, edge, cut=False):
        if cut:
            block *= -1
        overlap = np.maximum(edge-np.abs(block-distance), 0)
        block[:] = np.minimum(block, distance) - (.25/edge)*overlap*overlap
        if cut:
            block *= -1

    def form(center, radii, edge=.024, cut=False, power=2, tilt=0):
        a, b, c = radii
        x, y, z = center
        ext = np.array((a, b, c+abs(tilt)*a))
        block, u, v, w = region(center-ext, center+ext, edge+.022)
        dx = u[:,None,None]-x
        dz = w-z-tilt*dx if tilt else w-z
        q = abs(dx/a)**power + abs((v[None,:,None]-y)/b)**power + abs(dz/c)**power
        blend(block, (q**(1/power)-1)*min(radii), edge, cut)

    def loft(rows, edge=.06, power=2.25):
        # Section: elevation, centre, half width and half depth. Hermite tangents
        # let the wrist turn into the palm without a chain of round joints.
        z, x, y, a, b = np.array(rows).T
        lo = ((x-a).min(), (y-b).min(), z[0])
        hi = ((x+a).max(), (y+b).max(), z[-1])
        block, u, v, w = region(lo, hi, edge+.04)
        i = np.clip(z.searchsorted(w)-1, 0, len(z)-2)
        dz = z[i+1]-z[i]
        t = np.clip((w-z[i])/dz, 0, 1)
        def cubic(values):
            d = np.gradient(values, z)
            return (values[i]+(values[i+1]-values[i])*t*t*(3-2*t)
                    +dz*t*(1-t)*(d[i]*(1-t)-d[i+1]*t)).astype('f')
        cx, cy, rx, ry = map(cubic, (x, y, a, b))
        q = abs((u[:,None,None]-cx)/rx)**power + abs((v[None,:,None]-cy)/ry)**power
        dist = (q**(1/power)-1)*np.minimum(rx, ry)
        blend(block, np.maximum(dist, np.maximum(z[0]-w, w-z[-1])), edge)

    def stroke(points, r, tip, edge=.009, cut=False):
        # Radius-tapered continuous gouge or arris, with interpolated control points.
        pts = np.array(points)
        if len(pts) < 12:
            p = np.vstack((pts[0], pts, pts[-1]))
            a, b, c, d = p[:-3], p[1:-2], p[2:-1], p[3:]
            t = np.arange(4)[:,None,None]/4
            path = b + .5*t*((c-a) + t*((2*a-5*b+4*c-d) + t*(3*(b-c)+d-a)))
            pts = np.vstack((path.transpose(1,0,2).reshape(-1,3), pts[-1]))
        radii = np.linspace(r, tip, len(pts))
        for p, q, r1, r2 in zip(pts, pts[1:], radii, radii[1:]):
            block, x, y, z = region(np.minimum(p,q), np.maximum(p,q), max(r1,r2)+edge+.012)
            x, y, z = x[:,None,None]-p[0], y[None,:,None]-p[1], z-p[2]
            u, v, w = q-p
            t = np.clip((x*u+y*v+z*w)/(u*u+v*v+w*w), 0, 1)
            dist = np.sqrt((x-u*t)**2+(y-v*t)**2+(z-w*t)**2)-r1-t*(r2-r1)
            blend(block, dist, edge, cut)

    def curl(center, normal, radius, angle):
        # Tangent-plane relief. The spiral is incised into the lock, not a
        # length of wire wrapped around a separate sphere.
        n = np.array(normal, dtype=float)
        n /= np.linalg.norm(n)
        u = np.cross((0,0,1),n)
        u /= np.linalg.norm(u)
        v = np.cross(n,u)
        p = np.asarray(center)
        block, x, y, z = region(p-radius, p+radius, .032)
        def project(axis):
            return (x[:,None,None]-p[0])*axis[0] + (y[None,:,None]-p[1])*axis[1] + (z-p[2])*axis[2]
        a, b, h = project(u), project(v), project(n)
        d = np.hypot(a, b)/radius
        phase = np.arctan2(b,a)-angle-9*d
        channel = np.maximum(0, np.cos(phase))**3 * np.minimum(1,d*5)
        cap = radius*(.51-.36*d*d-.19*channel)
        dist = np.maximum((d-1)*radius, np.maximum(h-cap, -h-.09))
        blend(block, dist, .025)

    def body():
        loft([(.012,0,.26,.31,.39), (.23,0,.24,.45,.55), (.56,0,.19,.45,.59),
              (.81,0,.05,.436,.55), (1.06,0,-.09,.475,.552), (1.34,0,-.147,.528,.534),
              (1.6,0,-.18,.50,.47), (1.83,0,-.2,.37,.35)], .082)
        for h in (-1,1):
            loft([(.003,h*.41,.112,.159,.343), (.09,h*.422,.105,.197,.406),
                  (.225,h*.436,.185,.186,.402), (.425,h*.415,.314,.205,.433),
                  (.665,h*.375,.31,.206,.392), (.83,h*.325,.24,.142,.249),
                  (.9,h*.315,.19,.05,.075)], .083)
            for j in range(3):
                x = h*(.34+j*.09)
                form((x,-.211+.03*j,.095),(.075,.139,.099),.019,power=2.45)
            for j in range(3):
                stroke([(h*.55,.037,.36+j*.047),(h*.617,.231,.49+j*.057),
                        (h*.562,.48,.647+j*.036),(h*.47,.551,.754)],.015,.005,.006,True)

            raised = h>0
            z, x = (.295,.331) if raised else (0,.391)
            loft([(z+.008,h*x,-.586,.157,.161), (z+.106,h*x,-.582,.195,.231),
                  (z+.23,h*(x+.01),-.528,.158,.174), (z+.32,h*(x+.027),-.467,.14,.15),
                  (.77+.052*raised,h*.421,-.305,.17,.194), (1.042,h*.402,-.235,.185,.24),
                  (1.264,h*.347,-.202,.162,.203), (1.39,h*.31,-.203,.102,.118)],.058)
            for j in range(4):
                t = j-1.5
                xx, yy = h*(x+.087*t), -.751+.024*t*t
                zz = .099+z*(.901-.072*t*t)
                form((xx,yy,zz),(.061,.111,.105),.016,power=2.4)
                stroke([(xx,yy-.064,zz+.038),(xx+h*.004,yy-.106,zz+.008),
                        (xx-h*.006,yy-.119,zz-.048)],.033,.014,.007)
            # Shallow cash mark carved into the outward face of each forearm.
            cy, cz = (-.366,.758) if raised else (-.344,.686)
            stroke([(h*(.564+.004*cos(a)),cy+.064*cos(a),cz+.06*sin(a))
                    for a in np.linspace(0,tau,36)],.014,.014,.009)
            form((h*.57,cy,cz),(.027,.02,.02),.006,True,power=3.5)
            for j in (-1,0,1):
                stroke([(h*(.413+.04*j),-.49,.82+.063*raised),
                        (h*(.402+.049*j),-.56,.582+.154*raised),
                        (h*(x+.057*j),-.608,.372+z),
                        (h*(x+.077*j),-.694,.225+z)],.013,.005,.006,True)
        stroke([(-.13,.634,.265),(.245,.71,.412),(.373,.724,.722),(.306,.635,.922),
                (.114,.524,1.054),(-.094,.505,.964),(-.059,.535,.856)],.107,.049,.032)
        for j in range(4):
            stroke([(.379,.75,.69),(.329-j*.026,.684, .958+j*.023),
                    (.11-j*.049,.58,1.109),(-.091,.546,.943)],.041,.013,.014)

    def mane():
        # Broader at the temples than at the jaw. The ears fold forward over
        # staggered rows of locks with a continuous backing at the nape.
        loft([(1.32,0,-.16,.425,.402), (1.54,0,-.184,.546,.491),
              (1.81,0,-.202,.603,.566), (2.06,0,-.213,.584,.556),
              (2.255,0,-.183,.496,.48), (2.358,0,-.155,.397,.372),
              (2.406,0,-.127,.181,.19)],.065,2.5)
        for j, (z,r) in enumerate(((1.39,.502),(1.568,.573),(1.76,.61),(1.96,.613),(2.158,.569))):
            for i in range(11):
                a = (i-5)*.355 + .1*(j%2)
                curl((r*sin(a),-.194+r*cos(a),z+.023*cos(3*a)),
                     (sin(a),cos(a),z-1.8),.118+.009*cos(2*i+j),i+j*1.2)
        for j, (z,r,count) in enumerate(((2.292,.478,15),(2.385,.304,10),(2.415,.112,5))):
            for i in range(count):
                a = (i+.35*j)*tau/count
                curl((r*sin(a),-.178-r*cos(a),z-.048*cos(a)*(j==0)),
                     (sin(a),-cos(a),.79+j),.112 if j<2 else .092,1.75*i)
        for h in (-1,1):
            for i in range(4):
                curl((h*(.514+.054*sin(i)), -.452-.016*i, 1.447+.174*i),
                     (h*.62,-.86,.1*i-.23),.127,h*i)
            form((h*.56,-.316,2.055),(.162,.146,.174),.058,tilt=h*.42)
            form((h*.615,-.458,2.086),(.096,.111,.107),.026,True,tilt=h*.44)
            stroke([(h*.488,-.451,2.084),(h*.568,-.445,2.19),(h*.685,-.39,2.223),
                    (h*.687,-.421,2.087),(h*.603,-.463,2.031)],.051,.021,.019)

    def face():
        form((0,-.552,1.856),(.492,.274,.408),.059,power=2.45)
        form((0,-.68,1.54),(.372,.244,.169),.043,power=2.55)
        # Lower lip and beard share a solid root; flutes roll back into the breast.
        loft([(1.167,0,-.649,.048,.052),(1.222,0,-.679,.122,.079),
              (1.363,0,-.752,.189,.117),(1.476,0,-.776,.248,.146),
              (1.564,0,-.737,.26,.116)],.047)
        for i in range(-3,4):
            stroke([(.065*i,-.891,1.475),(.064*i+.017,-.859,1.372),
                    (.046*i+.024,-.786,1.279),(.027*i,-.717,1.202+.015*abs(i))],.024,.011,.015)
        form((0,-.775,1.541),(.31,.174,.074),.027,power=2.55)
        form((0,-.769,1.782),(.31,.203,.157),.054,power=2.6)
        form((0,-.786,1.96),(.102,.097,.177),.033)
        for h in (-1,1):
            form((h*.365,-.623,1.727),(.177,.18,.201),.055,tilt=.31*h)
            form((h*.195,-.81,1.775),(.184,.19,.116),.037,power=2.45,tilt=h*.12)
            # Undercut orbit, tucked eyeball and heavy, upswept upper lid.
            form((h*.233,-.792,1.993),(.196,.152,.124),.018,True,tilt=h*.22)
            form((h*.226,-.735,1.982),(.126,.126,.098),.013,tilt=h*.19)
            stroke([(h*.092,-.824,2.005),(h*.19,-.836,2.067),(h*.302,-.787,2.082),
                    (h*.422,-.695,2.066),(h*.524,-.563,2.142)],.035,.017,.014)
            stroke([(h*.101,-.798,1.969),(h*.21,-.809,1.919),(h*.319,-.776,1.953),
                    (h*.403,-.703,2.024)],.019,.026,.014)
            form((h*.211,-.866,1.976),(.042,.038,.043),.007,True)
            stroke([(h*.057,-.815,2.016),(h*.152,-.815,2.103),(h*.262,-.764,2.133),
                    (h*.415,-.673,2.127),(h*.542,-.532,2.187)],.063,.041,.026)
            for j in range(3):
                stroke([(h*(.07+.019*j),-.875+.015*j,2.059+.024*j),
                        (h*.193,-.851+.019*j,2.11+.026*j), (h*.304,-.786+.016*j,2.116+.028*j),
                        (h*.43,-.689,2.122+.024*j), (h*.519,-.58,2.17+.018*j)],.012,.006,.006,True)
            stroke([(h*.055,-.84,2.057),(h*.026,-.8,2.145),(h*.062,-.747,2.204),
                    (h*.123,-.699,2.231)],.019,.008,.011)
            # Carve the swept commissure first, then put the canines inside it.
            stroke([(0,-.909,1.62),(h*.16,-.907,1.621),(h*.275,-.857,1.636),
                    (h*.376,-.779,1.668),(h*.433,-.753,1.742)],.071,.034,.016,True)
            stroke([(h*.288,-.852,1.588),(h*.399,-.775,1.624),(h*.471,-.72,1.733),
                    (h*.444,-.73,1.802),(h*.414,-.771,1.778)],.039,.014,.019)
            for j in range(3):
                stroke([(h*(.123+.032*j),-1,1.765+.027*j),(h*.249,-.992+.012*j,1.74+.031*j),
                        (h*.339,-.908+.019*j,1.757+.027*j),(h*.419,-.766,1.829+.022*j)],
                       .011,.007,.006,True)
        form((0,-.941,1.621),(.263,.158,.055),.01,True,power=2.8)
        for h in (-1,1):
            stroke([(h*.221,-.938,1.708),(h*.232,-.948,1.648),
                    (h*.216,-.936,1.607),(h*.195,-.908,1.589)],.044,.014,.01)
            for j in range(3):
                form((h*(.031+.056*j),-.907+.009*j,1.674-j*.003),(.032,.047,.04),.01,power=2.75)
                form((h*(.028+.055*j),-.886+.006*j,1.57),(.032,.036,.025),.01,power=2.8)
        # Recessed septum and oblique nostril cups under a broad nose pad.
        form((0,-.934,1.879),(.151,.112,.092),.02,power=2.6)
        for h in (-1,1):
            form((h*.122,-.938,1.886),(.084,.086,.068),.024,tilt=h*.18)
            form((h*.118,-1.018,1.879),(.05,.063,.025),.009,True,tilt=.45*h)
        stroke([(0,-1.044,1.873),(0,-1.019,1.811),(0,-.979,1.728),(0,-.965,1.681)],.01,.016,.007,True)

    def collar():
        def at(a,d,z):
            return ((.581+d)*sin(a), -.148-(.585+d)*cos(a), 1.241-.216*cos(a)+z)
        for dz, r in ((-.065,.023),(-.03,.039),(.027,.039),(.065,.023)):
            stroke([at(a,0,dz) for a in np.linspace(0,tau,86)], r,r,.016)
        for i in range(-15,16):
            a = i*.093
            stroke([at(a-.044,.036,.001),at(a,.034,.047),at(a+.044,.036,.001),
                    at(a,.036,-.046),at(a-.044,.036,.001)],.009,.009,.005,True)
        for j in range(-10,11):
            a = j*.239
            if j:
                x,y,z = at(a,.015,-.059)
                form((x,y,z),(.043,.042,.046),.012)
                for k in (-1,0,1):
                    stroke([at(a,.019,-.072),at(a+.031*k,.031,-.121),
                            at(a+.043*k,.008,-.15-.026*(k==0))],.019,.008,.009)
        loft([(.791,0,-.733,.117,.091),(.803,0,-.733,.139,.108),(.834,0,-.733,.129,.101),
              (.925,0,-.73,.105,.087),(.995,0,-.717,.064,.065), (1.03,0,-.708,.058,.055)],.019)
        for z,r in ((.822,.14),(.854,.127),(.944,.108)):
            stroke([(r*cos(t),-.729+.81*r*sin(t),z) for t in np.linspace(0,tau,46)],.011,.011,.006)
        form((0,-.739,.788),(.049,.05,.054),.008)

    def seat_paw():
        # The two pairs are repeated placements. Work in the adult's frame,
        # retaining a small bedding overlap instead of moving either prop.
        form((.336,-.632,.174),(.17,.17,.17),.008,True)
        cub = next(o for o in group.objects if o.name.startswith('Jinshui | temple guardian')
                   and o.scale.z<.2 and o.location.y < -60)
        dam = min(lions,key=lambda o:(o.location-cub.location).length)
        transform = dam.matrix_world.inverted() @ cub.matrix_world
        p = np.empty(len(cub.data.vertices)*3,'f')
        cub.data.vertices.foreach_get('co',p)
        xyz = p.reshape(-1,3) @ np.array(transform.to_3x3()).T + transform.translation[:]
        block,x,y,z = region((.02,-.89,.115),(.52,-.39,.425),.02)
        i,j = np.rint((xyz[:,:2]-[x[0],y[0]])/step).astype('i').T
        use = (i>=0)&(i<len(x))&(j>=0)&(j<len(y))
        roof = np.full(block.shape[:2],.08,'f')
        np.maximum.at(roof,(i[use],j[use]),xyz[use,2])
        windows = np.lib.stride_tricks.sliding_window_view
        roof = windows(np.pad(roof,1,'edge'),(3,3)).max(axis=(2,3))
        roof = windows(np.pad(roof,1,'edge'),(3,3)).mean(axis=(2,3))
        blend(block,z-roof[:,:,None]+.006,.006,True)

    def engraving():
        # Set the depth of the shallow V cuts from the carved surface. This
        # follows the cheek and wrist even where a straight tool would miss.
        depth = axes[1][np.argmax(field<0,axis=1)]
        def flute(side, path, radius):
            pts = np.array(path)
            s = np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
            a = np.linspace(0,s[-1],max(12,int(s[-1]/.014)))
            x = side*np.interp(a,s,pts[:,0])
            z = np.interp(a,s,pts[:,1])
            i = np.rint((x-origin[0])/step).astype(int)
            j = np.rint((z-origin[2])/step).astype(int)
            y = depth[i,j]-.004
            stroke(np.column_stack((x,y,z)),radius,.005,.004,True)
        for h in (-1,1):
            for j in range(3):
                flute(h,[(.109,2.088+.022*j),(.189,2.14+.022*j),(.276,2.15+.02*j),
                         (.409,2.123+.019*j),(.484,2.167+.014*j)],.011)
                flute(h,[(.125+.021*j,1.759+.028*j),(.244,1.737+.028*j),
                         (.332,1.75+.027*j),(.387,1.821+.02*j)],.012)
                flute(h,[(.044+.057*j,1.489),(.06+.057*j,1.43),(.04+.053*j,1.349),
                         (.016+.039*j,1.281+.017*j)],.013)
                lift = .284 if h>0 else 0
                x = .331 if h>0 else .391
                flute(h,[(.41+(j-1)*.044,.787+lift*.46),(.403+(j-1)*.052,.64+lift*.62),
                         (x+(j-1)*.048,.402+lift), (x+(j-1)*.073,.255+lift)],.012)

    def mesh(name, points, quads, smooth=True):
        g = data.meshes.new('Shishi | '+name)
        g.vertices.add(len(points))
        g.vertices.foreach_set('co', np.asarray(points,'f').ravel())
        g.loops.add(quads.size)
        g.loops.foreach_set('vertex_index', np.asarray(quads,'i').ravel())
        g.polygons.add(len(quads))
        g.polygons.foreach_set('loop_start', np.arange(0,quads.size,4,dtype='i'))
        g.polygons.foreach_set('use_smooth', np.full(len(quads),smooth,bool))
        g.update(calc_edges=True)
        return g

    def resolve_saddles():
        # A dual vertex cannot represent two disjoint sheets in the same cell.
        # Fill diagonal contacts on faces, then opposite corners of a cube.
        flat = field.ravel()
        stride = np.array(field.strides)//field.itemsize
        corners = np.array([i*stride[0]+j*stride[1]+k for i in range(2) for j in range(2) for k in range(2)])
        for _ in range(12):
            inside = field<0
            changed = False
            for i in range(3):
                k = np.ravel_multi_index(np.nonzero(np.diff(inside,axis=i)),field.shape)
                a = stride[i]
                for d in stride[i+1:]:
                    p = k[(flat[k]*flat[k+d] <= 0) & (flat[k+a]*flat[k+d+a] <= 0)]
                    if len(p):
                        diagonal = p[:,None]+[0,a,d,a+d]
                        flat[diagonal] = np.minimum(flat[diagonal], -step*.22)
                        changed = True
            if changed:
                continue
            # All such cubes touch an X crossing. Test just its four neighbours.
            k = np.ravel_multi_index(np.nonzero(np.diff(inside,axis=0)),field.shape)
            c = (k[:,None]-[0,1,stride[1],stride[1]+1]).ravel()[:,None]+corners
            bits = flat[c]<0
            bad = (bits[:,:4]==bits[:,7:3:-1]).all(axis=1) & np.isin(bits.sum(axis=1),(2,6))
            if not bad.any():
                return
            flat[c[bad]] = np.minimum(flat[c[bad]], -step*.22)
        raise ValueError('Unresolved stone surface')

    def sculpture():
        # Surface nets: each sign-changing grid edge joins the four adjacent
        # cells. Average their sub-cell crossings, then relax along the surface.
        resolve_saddles()
        inside = field < 0
        assert not any(a[[0,-1]].any() for a in (inside,inside.swapaxes(0,1),inside.swapaxes(0,2)))
        strides = np.array(field.strides)//field.itemsize
        ids, crossings = [], []
        flat = field.ravel()
        for i in range(3):
            idx = np.nonzero(np.diff(inside,axis=i))
            k = np.ravel_multi_index(idx, field.shape)
            a, b = strides[(i+1)%3], strides[(i+2)%3]
            face = k[:,None]-[0,a,a+b,b]
            flip = flat[k]>0
            face[flip] = face[flip,::-1]
            ids.append(face.astype('i'))
            p = np.array(idx,'f')
            p[i] += flat[k]/(flat[k]-flat[k+strides[i]])
            crossings.append(p)
        _, inverse = np.unique(np.vstack(ids).ravel(),return_inverse=True)
        q = inverse.reshape(-1,4).astype('i')
        count = np.bincount(inverse)
        xyz = np.array([np.bincount(inverse,np.repeat(row,4))/count for row in np.hstack(crossings)]).T
        for _ in range(3):
            centers = xyz[q].mean(axis=1)
            mean = np.array([np.bincount(inverse,np.repeat(c,4))/count for c in centers.T]).T
            xyz += .66*(mean-xyz)
        # Discard sealed voids inside the scrollwork, retaining one stone shell.
        group = np.arange(len(xyz),dtype='i')
        while True:
            roots = group[q]
            targets = roots.min(axis=1)
            if (roots==targets[:,None]).all():
                break
            np.minimum.at(group, roots, targets[:,None])
            group = group[group]
        keep = group == np.bincount(group).argmax()
        q = (keep.cumsum()-1)[q[keep[q[:,0]]]]
        xyz = origin+step*xyz[keep]
        x, y, z = xyz.T
        # The old head leans slightly forward and turns over the working paw.
        t = np.clip((z-1.17)/.45,0,1)
        t = t*t*(3-2*t)
        y -= t*.078*(z-1.68)
        z += t*(.078*(y+.21)-.032*x)
        x += t*.051*(z-1.67)
        # Broad worn tool facets, smaller surface pitting is shaded separately.
        for j in range(3):
            xyz[:,j] += .00145*np.sin(31*x+2*j)*np.sin(39*y+j)*np.cos(36*z-j)
        z[:] = np.maximum(.003,z)
        return mesh('Jinshui carving', xyz, q)

    def pedestal():
        # Retain the original paving embed and cap level. The existing bevel
        # modifiers stay on the plain mouldings, not on the fine relief.
        profile = [(-.015,.819),(.073,.819),(.093,.8),(.114,.8),(.123,.781),
                   (.145,.764),(.282,.682),(.29,.693),(.305,.693),(.314,.662),
                   (.348,.662),(.356,.635),(.37,.635),(.38,.607),(.56,.607),
                   (.57,.631),(.587,.631),(.598,.659),(.628,.659),(.639,.674),
                   (.752,.763),(.76,.779),(.78,.779),(.791,.77),(.81,.803),
                   (.845,.803),(.855,.786),(.873,.805),(.894,.794)]

        def courses(rows, closed):
            n = len(rows[0])
            i = np.arange((len(rows)-1)*n)
            j = i+1-((i+1)%n==0)*n
            q = np.column_stack((i,j,j+n,i+n))
            if closed:
                p = np.arange(n)
                q = np.vstack((q, np.column_stack((p+n*(len(rows)-1),np.roll(p,-1)+n*(len(rows)-1),np.roll(p,-1),p))))
            else:
                q = np.vstack((q,[3,2,1,0],np.arange(4)+n*(len(rows)-1)))
            return np.vstack(rows), q

        corners = np.array([[-1,-1],[1,-1],[1,1],[-1,1]])
        stone = [np.c_[corners*(r,r+.17),np.full(4,z)] for z,r in profile]
        base = mesh('Lotus throne', *courses(stone,False),smooth=False)

        # Continuous bas-relief on each face. Run out to a plain mitred edge
        # at every corner so adjacent sides meet even on the sloping courses.
        levels = np.unique(np.r_[np.linspace(.136,.754,115), np.array(profile)[5:21,0]])
        radii = np.interp(levels,*np.array(profile).T)
        z = levels[:,None]
        faces = []
        for side in range(4):
            length = 7 if side%2 else 5
            u = np.linspace(-1,1,44*length,endpoint=False)[None,:]
            a = u*length*pi
            t = ((u*length+.5)%1-.5)*2
            relief = 0
            # Facing and pendant lotus, with a central rib and folded margin.
            for start, end in ((.278,.146),(.642,.748)):
                v = np.clip((z-start)/(end-start),0,1)
                width = .15+.74*np.sin(pi*v**.73)**.64
                petal = np.maximum(0, 1-(t/width)**2)
                ridge = np.exp(-55*t*t)+np.exp(-95*(abs(t)-width*.8)**2)
                relief += np.sin(pi*v)**.58*(.031*petal**.62+.007*ridge)
            v = (z-.47)/.087
            dx = (a+pi)%(2*pi)-pi
            rho = np.hypot(dx/1.03,v)
            petal = .49+.14*np.cos(7*np.arctan2(v,dx))
            flower = .026*np.exp(-24*(rho-petal)**2)+.029*np.exp(-25*rho**2)
            border = .014*np.exp(-130*(rho-.914)**2)
            scroll = np.exp(-39*(v-.48*np.sin(2*a))**2)+np.exp(-47*(v+.58*np.sin(a))**2)
            relief += flower+border+.021*scroll*np.clip((abs(dx)-.87)*4,0,1)
            for level in (.33,.613):
                relief += .012*np.sqrt(np.maximum(0,1-((z-level)/.015)**2-((u*length*5+.5)%1-.5)**2*5))
            relief *= np.clip((1-abs(u))*23,0,1)
            r = radii[:,None]
            x, y = (r+.17*(side%2))*u, -(r+.17*(1-side%2)+.002+relief)
            for _ in range(side):
                x, y = -y,x
            faces.append(np.stack((x,y,np.broadcast_to(z,x.shape)),axis=2))
        rows = np.concatenate(faces,axis=1)
        back = rows[[-1,0]].copy()
        back[:,:,:2] *= .70
        belt = mesh('Paired lotus and scrolling peonies',*courses(np.vstack((rows,back)),True))
        return base,belt

    def limestone():
        # The original stone also belongs to the cub and the ball. A dedicated
        # world-space texture keeps each guardian different and continues across
        # the joints in the throne, without editing the shared source shader.
        m = data.materials.new('Shishi | Jinshui weathered grey-green stone')
        tree = m.node_tree
        bsdf = tree.nodes['Principled BSDF']
        m.diffuse_color = (.424,.416,.37,1)
        bsdf.inputs['Specular IOR Level'].default_value = .306

        def node(kind,x,y,**inputs):
            n = tree.nodes.new('ShaderNode'+kind)
            n.location = x,y
            for key, value in inputs.items():
                if isinstance(value,bpy.types.NodeSocket):
                    tree.links.new(value,n.inputs[key])
                else:
                    n.inputs[key].default_value = value
            return n

        geo = node('NewGeometry',-1830,530)
        pos = geo.outputs['Position']
        def noise(y,scale,detail,rough):
            return node('TexNoise',-1570,y,Vector=pos,Scale=scale,Detail=detail,Roughness=rough).outputs['Fac']

        def ramp(src,x,y,lo,hi,dark,light):
            n = node('ValToRGB',x,y,Fac=src)
            a, b = n.color_ramp.elements
            a.position, b.position = lo,hi
            a.color, b.color = (*dark,1),(*light,1)
            return n.outputs[0]

        def modulate(c,mask,f,x):
            n = node('MixRGB',x,530,Fac=f,Color1=c,Color2=mask)
            n.blend_type='MULTIPLY'
            return n.outputs[0]

        bloom = noise(850,3.35,5.3,.65)
        veins = noise(430,16.8,4.4,.66)
        pits = noise(0,114,3.7,.63)
        sand = noise(-390,587,2.2,.52)
        color = ramp(bloom,-1250,880,.30,.706,(.273,.296,.261),(.566,.541,.472))
        oxide = ramp(veins,-1250,530,.265,.554,(.46,.485,.441),(1.035,1.032,1.019))
        pores = ramp(pits,-1250,165,.308,.445,(.12,.12,.119),(1,1,1))
        patina = ramp(geo.outputs['Pointiness'],-1240,1170,.414,.55,(.407,.433,.412),(1.12,1.11,1.09))
        color = modulate(modulate(color,oxide,.69,-908),pores,.69,-680)
        tree.links.new(modulate(color,patina,.71,-447),bsdf.inputs['Base Color'])
        rough = ramp(veins,-910,850,.315,.698,(.84,)*3,(.51,)*3)
        tree.links.new(rough,bsdf.inputs['Roughness'])
        normal = geo.outputs['Normal']
        for i,(height,depth,strength) in enumerate(((veins,.0033,.44),(pores,.0016,.53),(sand,.00047,.46))):
            normal = node('Bump',-955+i*246,-180-i*130,Height=height,Normal=normal,
                          Distance=depth,Strength=strength).outputs[0]
        tree.links.new(normal,bsdf.inputs['Normal'])
        return m

    body()
    mane()
    face()
    collar()
    seat_paw()
    engraving()
    lion = sculpture()
    del field
    base, belt = pedestal()
    stone = limestone()
    for parts, g in ((lions,lion),(bases,base),(bands,belt)):
        g.materials.append(stone)
        for o in parts:
            o.data = g
    print('Shishi | 4 adult guardians, 4 plinths; shared faces:',
          [len(g.polygons) for g in (lion,base,belt)], flush=True)


_carve_shishi()
del _carve_shishi
