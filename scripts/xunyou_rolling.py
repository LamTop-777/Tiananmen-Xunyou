'''Run in memory on Xunyou R3 at frame 1.'''
import bmesh
import bpy
from mathutils import Matrix, Vector


def fleet_axles(mesh):
    labels = ('Rubber', 'Liner', 'Turned alloy', 'Graphite', 'Brake steel')
    assert all(mesh.materials[i].name == 'Fleet | '+label for i, label in enumerate(labels, 1)), mesh.name
    bm = bmesh.new()
    bm.from_mesh(mesh)
    # Liner also caps the body arches. Follow whole islands from wheel-only
    # finishes, including the separate spokes, bolts and hub cap.
    rolling = {v for f in bm.faces if f.material_index in (1, 3, 4, 5) for v in f.verts}
    queue = list(rolling)
    for v in queue:
        for edge in v.link_edges:
            w = edge.other_vert(v)
            if w not in rolling:
                rolling.add(w)
                queue.append(w)
    assert all(1 <= f.material_index <= 5 for v in rolling for f in v.link_faces), mesh.name
    # fleet_finish.wheel: four turned sections, five bolts, cap, 24 verts per spoke.
    base = 64*(27+7) + 40*5 + 32*6 + 5*12 + 48
    axles = []
    for end in (-1, 1):
        pair = [v for v in rolling if end*v.co.x > 0]
        sides = [[v for v in pair if side*v.co.y > 0] for side in (-1, 1)]
        assert len(sides[0]) == len(sides[1]) in [base+24*n for n in (6, 8, 10)], mesh.name
        lo, hi = min(v.co.x for v in pair), max(v.co.x for v in pair)
        cx, radius = (lo+hi)/2, (hi-lo)/2
        # The bottom is clipped at the road. X extrema and the crown are intact.
        cz = max(v.co.z for v in pair)-radius
        assert 1.2 < end*cx < 1.6 and .32 < radius < .44 and abs(cz-radius+.003) < 1e-5, mesh.name
        probes = [max(side, key=lambda v: v.co.x).index for side in sides]
        axles.append((Vector((cx, 0, cz)), radius, sorted(v.index for v in pair), probes))
    assert sum(len(a[2]) for a in axles) == len(rolling)
    bm.free()
    print('ROLLING', mesh.name, 'axles (x, radius, vertices)',
          [(round(c.x, 4), round(r, 4), len(ids)) for c, r, ids, _ in axles], flush=True)
    return axles


def roll_fleet():
    scene = bpy.context.scene
    assert scene.frame_current_final == 1
    traffic = ('77 | Chang An | afternoon street life','98 | Shicheng | through traffic')
    cars = [o for name in traffic for o in bpy.data.collections[name].objects if o.type == 'MESH' and o.data.name.endswith(' | Fleet')]
    assert cars and all(not o.modifiers for o in cars)
    models = {mesh: fleet_axles(mesh) for mesh in {o.data for o in cars}}
    checks = []
    for car in cars:
        axis = 0 if 'lane' in car else 1
        lane = car.animation_data.drivers.find('location', index=axis)
        assert lane and lane.driver.is_valid, car.name
        # Use actual driven travel, including its sine term. Undo only the
        # offscreen teleport, with the same exposure rounding as xunyou_motion.
        span = 1010 if axis == 0 else 614
        motion, reset, tail = lane.driver.expression.partition(f'-{span}*floor(')
        assert reset and 'floor(frame+.5)' in tail, car.name
        start, distance = motion.split('+',1)
        delta = float(start)-car.location[axis]
        assert abs(delta-round(delta/span)*span)<.0002,(car.name,delta)
        forward = car.matrix_world.to_3x3().col[0]
        assert abs(forward.normalized()[axis]) > .999 and max(car.scale)-min(car.scale) < 1e-5, car.name
        for center, radius, indices, probes in models[car.data]:
            pivot = bpy.data.objects.new('Xunyou | rolling axle', None)
            scene.collection.objects.link(pivot)
            pivot.parent = car
            pivot.location = center
            pivot.empty_display_size = .12
            spin = pivot.driver_add('rotation_euler', 1).driver
            # Local +Y rotation cancels forward +X motion at the contact point.
            spin.expression = f'({distance})*({forward[axis]/forward.length_squared/radius:.12g})'
            hook = car.modifiers.new('Rolling axle', 'HOOK')
            hook.object = pivot
            hook.matrix_inverse = Matrix.Translation(-center)
            hook.falloff_type = 'NONE'
            hook.vertex_indices_set(indices)
            checks.append((car, lane, pivot, spin, probes))

    try:
        for frame in (1, 2):
            scene.frame_set(frame)
            deps = bpy.context.evaluated_depsgraph_get()
            for car, lane, pivot, spin, probes in checks:
                angle = pivot.rotation_euler.y
                assert lane.driver.is_valid and spin.is_valid, car.name
                assert abs(angle) < 1e-5 if frame == 1 else .5 < angle < 2, (car.name, frame, angle)
                evaluated = car.evaluated_get(deps).data.vertices
                for i in probes:
                    expected = pivot.location + Matrix.Rotation(angle, 3, 'Y') @ (car.data.vertices[i].co-pivot.location)
                    assert (evaluated[i].co-expected).length < .0002, (car.name, frame, i)
    finally:
        scene.frame_set(1)
    assert len(checks) == 2*len(cars)
    print('XUNYOU ROLLING', len(cars), 'cars,', len(models), 'shared meshes,', 2*len(checks),
          'wheels,', len(checks), 'valid axle drivers; lanes and both treads verified at 1, 2', flush=True)


roll_fleet()
