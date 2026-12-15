"""Read-only checks for the Xunyou R5 scene. Run with Blender, not system Python."""
from hashlib import sha256

import bpy

scene = bpy.context.scene
data = bpy.data
render = scene.render
assert render.engine == "CYCLES"
assert (render.resolution_x, render.resolution_y, render.resolution_percentage) == (3840, 2160, 100)
assert (scene.frame_start, scene.frame_end, render.fps, render.fps_base) == (1, 1440, 24, 1)
assert not data.libraries
assert all(image.packed_file for image in data.images if image.source == "FILE")
assert sum(bool(image.packed_file) for image in data.images) == 91
assert len(data.sounds) == 1
assert sha256(data.sounds[0].packed_file.data).hexdigest() == scene["score_sha256"]
markers = sorted(scene.timeline_markers, key=lambda m: m.frame)
assert len(markers) == 10
next_frame = 1
for marker in markers:
    first, last = marker.camera["range"]
    assert first == next_frame == marker.frame and first <= last
    print(marker.camera.name, first, last, marker.camera.data.lens, "mm")
    next_frame = last + 1
assert next_frame == scene.frame_end + 1
print("Xunyou R5 OK:", len(data.objects), "objects;", len(data.cameras), "cameras; packed audio verified")
