p = r"D:\Workspace\OpenCode\Beehive_Box\build\_v7_make_exploded_dims.py"
s = open(p, encoding="utf-8").read()

old = """# ---------- original transforms ----------
orig_locs = {o.name: o.location.copy() for o in bpy.data.objects}

def center_group(group):
    bb = world_bbox(group['objs'])
    if not bb:
        return Vector((0, 0, 0)), Vector((0.2, 0.2, 0.2)), (Vector((0,0,0)), Vector((0,0,0)), Vector((0.2,0.2,0.2)))
    mn, mx, sz = bb
    center = (mn + mx) / 2
    # center X/Y at origin, place bottom on small pedestal height
    offset = Vector((-center.x, -center.y, -mn.z + 0.02))
    return offset, sz, bb

# Build annotations (in centered coords)
for g in groups:
    offset, sz, bb = center_group(g)
    key = g['key']
    ann = []
    if bb:
        ann = builders[key](bb)
        for o, mat in ann:
            o.location = o.location + offset
    # title + subtitle
    title_h = max(sz.z, 0.1) + 0.12
    tobj, tmat = make_text(f"Title_{key}", g['title'], (0, -max(sz.y, 0.18) * 0.75, title_h), size=0.020, color=(1, 0.97, 0.82, 1), align='CENTER')
    ann.append((tobj, tmat))
    sobj, smat = make_text(f"Sub_{key}", "L = Length   B/W = Breadth/Width   D/H = Depth/Height   (all dimensions shown >= 1 second)", (0, -max(sz.y, 0.18) * 0.75, title_h - 0.04), size=0.0095, color=(0.86, 0.92, 1.0, 1), align='CENTER')
    ann.append((sobj, smat))
    annotations[key] = ann"""

new = """# ---------- original transforms (preserve; no object moves) ----------
orig_locs = {o.name: o.location.copy() for o in bpy.data.objects}
orig_hide_r = {o.name: bool(o.hide_render) for o in bpy.data.objects}
orig_hide_v = {o.name: bool(o.hide_viewport) for o in bpy.data.objects}

def center_group(group):
    bb = world_bbox(group['objs'])
    if not bb:
        return Vector((0, 0, 0)), Vector((0.2, 0.2, 0.2)), (Vector((0,0,0)), Vector((0,0,0)), Vector((0.2,0.2,0.2)))
    mn, mx, sz = bb
    return Vector((0, 0, 0)), sz, bb

# Build annotations in place (original positions) so existing animation/geometry is untouched
for g in groups:
    offset, sz, bb = center_group(g)
    key = g['key']
    ann = []
    if bb:
        mn, mx, sz = bb
        center = (mn + mx) / 2
        ann = builders[key](bb)
        # place title/subtitle relative to component bbox
        title_h = mx.z + 0.10
        title_y = mn.y - 0.10
        tobj, tmat = make_text(f"Title_{key}", g['title'], (center.x, title_y, title_h), size=0.020, color=(1, 0.97, 0.82, 1), align='CENTER')
        ann.append((tobj, tmat))
        sobj, smat = make_text(f"Sub_{key}", "L = Length   B/W = Breadth/Width   D/H = Depth/Height   (all dimensions shown >= 1 second)", (center.x, title_y, title_h - 0.04), size=0.0095, color=(0.86, 0.92, 1.0, 1), align='CENTER')
        ann.append((sobj, smat))
    annotations[key] = ann"""
if old not in s:
    print('NOT FOUND')
    raise SystemExit(1)
s = s.replace(old, new, 1)

# fix timeline: don't move objects, and preserve hide state before START-1
old2 = """# ---------- timeline / visibility ----------
frame = START

# hide everything initially at START-1
for o in all_meshes:
    o.hide_render = True
    o.hide_viewport = True
    o.keyframe_insert(data_path='hide_render', frame=START - 1)
    o.keyframe_insert(data_path='hide_viewport', frame=START - 1)

for key, items in annotations.items():
    for o, mat in items:
        o.hide_render = True
        o.hide_viewport = True
        o.keyframe_insert(data_path='hide_render', frame=START - 1)
        o.keyframe_insert(data_path='hide_viewport', frame=START - 1)
        key_alpha(mat, START - 1, 0.0)

# reset locations at start
for o in bpy.data.objects:
    if o.name in orig_locs and o.type in {'MESH', 'EMPTY'} and not any(c.name == 'Studio' for c in o.users_collection):
        o.location = orig_locs[o.name]
        o.keyframe_insert(data_path='location', frame=START - 1)

segments = []
for g in groups:
    key = g['key']
    offset, sz, bb = center_group(g)
    seg_start = frame
    seg_end = frame + HOLD + 10  # fade in/out + >=1s hold
    segments.append((key, seg_start, seg_end))

    # move group objects to centered position
    for o in g['objs']:
        if o.name not in orig_locs:
            continue
        o.location = orig_locs[o.name] + offset
        o.keyframe_insert(data_path='location', frame=seg_start)
        o.keyframe_insert(data_path='location', frame=seg_end)
        # restore after segment
        o.location = orig_locs[o.name]
        o.keyframe_insert(data_path='location', frame=seg_end + 1)

    showset = {o.name for o in g['objs']}
    for o in all_meshes:
        visible = o.name in showset
        o.hide_render = not visible
        o.hide_viewport = not visible
        o.keyframe_insert(data_path='hide_render', frame=seg_start)
        o.keyframe_insert(data_path='hide_viewport', frame=seg_start)
        o.keyframe_insert(data_path='hide_render', frame=seg_end)
        o.keyframe_insert(data_path='hide_viewport', frame=seg_end)
        o.hide_render = True
        o.hide_viewport = True
        o.keyframe_insert(data_path='hide_render', frame=seg_end + 1)
        o.keyframe_insert(data_path='hide_viewport', frame=seg_end + 1)

    # annotation visibility/alpha
    for o, mat in annotations.get(key, []):
        o.hide_render = False
        o.hide_viewport = False
        o.keyframe_insert(data_path='hide_render', frame=seg_start)
        o.keyframe_insert(data_path='hide_viewport', frame=seg_start)
        o.keyframe_insert(data_path='hide_render', frame=seg_end)
        o.keyframe_insert(data_path='hide_viewport', frame=seg_end)
        o.hide_render = True
        o.hide_viewport = True
        o.keyframe_insert(data_path='hide_render', frame=seg_end + 1)
        o.keyframe_insert(data_path='hide_viewport', frame=seg_end + 1)
        key_alpha(mat, seg_start, 0.0)
        key_alpha(mat, seg_start + 4, 1.0)
        key_alpha(mat, seg_end - 4, 1.0)
        key_alpha(mat, seg_end, 0.0)

    # camera framing
    if bb:
        mn, mx, sz = bb
        center = ((mn + mx) / 2) + offset
        size = sz
    else:
        center = Vector((0, 0, 0.1))
        size = Vector((0.2, 0.2, 0.2))

    # orthographic scale to fit with margin
    margin = 1.55
    cam.data.ortho_scale = max(size.x, size.y, size.z, 0.2) * 2.2 * margin
    cam.data.keyframe_insert(data_path='ortho_scale', frame=seg_start)
    cam.data.keyframe_insert(data_path='ortho_scale', frame=seg_end)

    cam_loc = iso_pos(center, size, cam.data.ortho_scale)
    cam.location = cam_loc
    cam.keyframe_insert(data_path='location', frame=seg_start)
    cam.keyframe_insert(data_path='location', frame=seg_end)
    tgt.location = center
    tgt.keyframe_insert(data_path='location', frame=seg_start)
    tgt.keyframe_insert(data_path='location', frame=seg_end)

    frame = seg_end + GAP + 1

END = frame + 5

# restore original locations at end (safety)
for o in bpy.data.objects:
    if o.name in orig_locs and o.type in {'MESH', 'EMPTY'} and not any(c.name == 'Studio' for c in o.users_collection):
        o.location = orig_locs[o.name]
        o.keyframe_insert(data_path='location', frame=END + 10)"""

new2 = """# ---------- timeline / visibility ----------
frame = START

# Preserve original animation state through frame 580, then control from 999 onward.
PRESERVE_UNTIL = 580
for o in all_meshes:
    # preserve original visibility up to end of old animation range
    o.hide_render = orig_hide_r.get(o.name, False)
    o.hide_viewport = orig_hide_v.get(o.name, False)
    o.keyframe_insert(data_path='hide_render', frame=1)
    o.keyframe_insert(data_path='hide_viewport', frame=1)
    o.keyframe_insert(data_path='hide_render', frame=PRESERVE_UNTIL)
    o.keyframe_insert(data_path='hide_viewport', frame=PRESERVE_UNTIL)
    # hide during exploded-dims range by default
    o.hide_render = True
    o.hide_viewport = True
    o.keyframe_insert(data_path='hide_render', frame=START - 1)
    o.keyframe_insert(data_path='hide_viewport', frame=START - 1)

for key, items in annotations.items():
    for o, mat in items:
        o.hide_render = True
        o.hide_viewport = True
        o.keyframe_insert(data_path='hide_render', frame=START - 1)
        o.keyframe_insert(data_path='hide_viewport', frame=START - 1)
        key_alpha(mat, START - 1, 0.0)

segments = []
for g in groups:
    key = g['key']
    offset, sz, bb = center_group(g)
    seg_start = frame
    seg_end = frame + HOLD + 10  # fade in/out + >=1s hold
    segments.append((key, seg_start, seg_end))

    showset = {o.name for o in g['objs']}
    for o in all_meshes:
        visible = o.name in showset
        o.hide_render = not visible
        o.hide_viewport = not visible
        o.keyframe_insert(data_path='hide_render', frame=seg_start)
        o.keyframe_insert(data_path='hide_viewport', frame=seg_start)
        o.keyframe_insert(data_path='hide_render', frame=seg_end)
        o.keyframe_insert(data_path='hide_viewport', frame=seg_end)
        o.hide_render = True
        o.hide_viewport = True
        o.keyframe_insert(data_path='hide_render', frame=seg_end + 1)
        o.keyframe_insert(data_path='hide_viewport', frame=seg_end + 1)

    # annotation visibility/alpha
    for o, mat in annotations.get(key, []):
        o.hide_render = False
        o.hide_viewport = False
        o.keyframe_insert(data_path='hide_render', frame=seg_start)
        o.keyframe_insert(data_path='hide_viewport', frame=seg_start)
        o.keyframe_insert(data_path='hide_render', frame=seg_end)
        o.keyframe_insert(data_path='hide_viewport', frame=seg_end)
        o.hide_render = True
        o.hide_viewport = True
        o.keyframe_insert(data_path='hide_render', frame=seg_end + 1)
        o.keyframe_insert(data_path='hide_viewport', frame=seg_end + 1)
        key_alpha(mat, seg_start, 0.0)
        key_alpha(mat, seg_start + 4, 1.0)
        key_alpha(mat, seg_end - 4, 1.0)
        key_alpha(mat, seg_end, 0.0)

    # camera framing (isometric corner, centered on component in original position)
    if bb:
        mn, mx, sz = bb
        center = (mn + mx) / 2
        size = sz
    else:
        center = Vector((0, 0, 0.1))
        size = Vector((0.2, 0.2, 0.2))

    # orthographic scale to fit with margin
    margin = 1.70
    cam.data.ortho_scale = max(size.x * 1.2, size.y * 1.2, size.z * 1.4, 0.25) * margin
    cam.data.keyframe_insert(data_path='ortho_scale', frame=seg_start)
    cam.data.keyframe_insert(data_path='ortho_scale', frame=seg_end)

    cam_loc = iso_pos(center, size, cam.data.ortho_scale)
    cam.location = cam_loc
    cam.keyframe_insert(data_path='location', frame=seg_start)
    cam.keyframe_insert(data_path='location', frame=seg_end)
    tgt.location = center
    tgt.keyframe_insert(data_path='location', frame=seg_start)
    tgt.keyframe_insert(data_path='location', frame=seg_end)

    frame = seg_end + GAP + 1

END = frame + 5

# restore original hide state after our range (safety)
for o in all_meshes:
    o.hide_render = orig_hide_r.get(o.name, False)
    o.hide_viewport = orig_hide_v.get(o.name, False)
    o.keyframe_insert(data_path='hide_render', frame=END + 10)
    o.keyframe_insert(data_path='hide_viewport', frame=END + 10)"""
if old2 not in s:
    print('NOT FOUND 2')
    # debug
    import sys
    sys.exit(1)
s = s.replace(old2, new2, 1)

# fix render settings
old3 = """# ---------- render settings (EEVEE FAST) ----------
scene.render.engine = 'BLENDER_EEVEE'
# Blender 4+ uses EEVEE_NEXT name internally sometimes; engine string may still be BLENDER_EEVEE
try:
    if scene.render.engine != 'BLENDER_EEVEE':
        scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception:
    pass
scene.frame_start = START
scene.frame_end = END
scene.render.fps = FPS
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.filepath = OUT_MP4
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'
scene.render.ffmpeg.ffmpeg_preset = 'GOOD'
scene.render.ffmpeg.gopsize = 18
scene.render.ffmpeg.audio_codec = 'NONE'"""

new3 = """# ---------- render settings (EEVEE FAST) ----------
try:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception:
    scene.render.engine = 'BLENDER_EEVEE'
scene.frame_start = START
scene.frame_end = END
scene.render.fps = FPS
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.filepath = OUT_MP4
img = scene.render.image_settings
try:
    img.media_type = 'VIDEO'
except Exception:
    pass
img.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
try:
    scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'
except Exception:
    pass
try:
    scene.render.ffmpeg.ffmpeg_preset = 'GOOD'
except Exception:
    pass
scene.render.ffmpeg.gopsize = 18
try:
    scene.render.ffmpeg.audio_codec = 'NONE'
except Exception:
    pass"""
if old3 not in s:
    print('NOT FOUND 3')
    raise SystemExit(1)
s = s.replace(old3, new3, 1)

open(p, 'w', encoding='utf-8').write(s)
print('patched')
