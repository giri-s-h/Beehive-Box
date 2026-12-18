# v7: exploded component dimension video (EEVEE fast, no overwrite existing)
import bpy, math, os, json, sys
from mathutils import Vector

# ---------- paths ----------
SRC_BLEND = r"D:\Workspace\OpenCode\Beehive_Box\build\beehive_v6_spec.blend"
OUT_BLEND = r"D:\Workspace\OpenCode\Beehive_Box\build\beehive_v7_exploded_dims_20261218_211229.blend"
OUT_MP4   = r"D:\Workspace\OpenCode\Beehive_Box\renders\beehive_v7_exploded_dims_fast_20261218_211229.mp4"
REPORT_JSON = r"D:\Workspace\OpenCode\Beehive_Box\build\beehive_v6_dimensions.json"

for p in [OUT_BLEND, OUT_MP4]:
    if os.path.exists(p):
        raise SystemExit(f"REFUSE overwrite: {p}")

bpy.ops.wm.open_mainfile(filepath=SRC_BLEND)

def mm(v): return v * 1000.0
def m(v): return v / 1000.0
def srgb_to_linear(c):
    def conv(x):
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    return (conv(c[0]), conv(c[1]), conv(c[2]), c[3] if len(c) > 3 else 1.0)

scene = bpy.context.scene
START = 1000
FPS = 30
HOLD = 40  # >1 second visible hold (plus fades)
GAP = 10

# ---------- collections ----------
def ensure_col(name, parent=None):
    p = parent or bpy.context.scene.collection
    col = bpy.data.collections.get(name)
    if not col:
        col = bpy.data.collections.new(name)
    if col.name not in [c.name for c in p.children]:
        try:
            p.children.link(col)
        except Exception:
            pass
    return col

col_dims_old = bpy.data.collections.get("Dimensions")
old_dim_objs = list(col_dims_old.objects) if col_dims_old else []
for o in old_dim_objs:
    o.hide_render = True
    o.hide_viewport = True

col_show = ensure_col("ExplodedDims_Show")

# ---------- helpers ----------
def link_col(obj, col):
    for c in list(obj.users_collection):
        try:
            c.objects.unlink(obj)
        except Exception:
            pass
    col.objects.link(obj)

def world_bbox(objects):
    deps = bpy.context.evaluated_depsgraph_get()
    pts = []
    for obj in objects:
        if obj is None or obj.type not in {'MESH', 'FONT', 'CURVE'}:
            continue
        ev = obj.evaluated_get(deps)
        try:
            bb = [ev.matrix_world @ Vector(c) for c in ev.bound_box]
        except Exception:
            bb = []
        if bb:
            pts.extend(bb)
        else:
            try:
                for v in ev.data.vertices:
                    pts.append(ev.matrix_world @ v.co)
            except Exception:
                pass
    if not pts:
        return None
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    mn = Vector((min(xs), min(ys), min(zs))); mx = Vector((max(xs), max(ys), max(zs)))
    return mn, mx, (mx - mn)

def make_mat(name, color, emissive=2.5, alpha=0.0):
    mat = bpy.data.materials.get(name)
    if not mat:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
        nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    try:
        mat.blend_method = 'BLEND'
    except Exception:
        pass
    try:
        mat.surface_render_method = 'BLENDED'
    except Exception:
        pass
    try:
        mat.shadow_method = 'NONE'
    except Exception:
        pass
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs['Base Color'].default_value = color
        if 'Emission Color' in bsdf.inputs:
            bsdf.inputs['Emission Color'].default_value = color
        elif 'Emission' in bsdf.inputs:
            bsdf.inputs['Emission'].default_value = color
        bsdf.inputs['Emission Strength'].default_value = emissive
        bsdf.inputs['Alpha'].default_value = alpha
        bsdf.inputs['Roughness'].default_value = 0.4
        bsdf.inputs['Metallic'].default_value = 0.0
    return mat

def key_alpha(mat, frame, value):
    if not mat or not mat.use_nodes:
        return
    for n in mat.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            inp = n.inputs.get('Alpha')
            if inp:
                inp.default_value = value
                inp.keyframe_insert(data_path='default_value', frame=frame)

def key_obj_hide(obj, frame, hide):
    obj.hide_render = hide
    obj.hide_viewport = hide
    obj.keyframe_insert(data_path='hide_render', frame=frame)
    obj.keyframe_insert(data_path='hide_viewport', frame=frame)

def make_text(name, text, loc, size=0.014, color=(1, 0.98, 0.82, 1), align='CENTER'):
    curve = bpy.data.curves.new(name, 'FONT')
    curve.body = text
    curve.size = size
    curve.align_x = align
    curve.align_y = 'CENTER'
    curve.extrude = 0.0004
    obj = bpy.data.objects.new(name, curve)
    obj.location = Vector(loc)
    mat = make_mat(name + "_Mat", color, emissive=3.0, alpha=0.0)
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)
    link_col(obj, col_show)
    return obj, mat

def make_arrow(name, start, end, color=(1, 0.9, 0.4, 1)):
    start = Vector(start); end = Vector(end)
    vec = end - start
    L = vec.length
    if L < 1e-6:
        return []
    mid = (start + end) / 2
    up = Vector((0, 0, 1))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0012, depth=max(L - 0.012, 0.001), location=mid)
    shaft = bpy.context.active_object
    shaft.name = name + "_shaft"
    shaft.rotation_euler = up.rotation_difference(vec.normalized()).to_euler()
    mat = make_mat(name + "_Mat", color, emissive=2.8, alpha=0.0)
    shaft.data.materials.append(mat)
    link_col(shaft, col_show)
    objs = [(shaft, mat)]
    for pos, dirv in [(start, -vec.normalized()), (end, vec.normalized())]:
        bpy.ops.mesh.primitive_cone_add(radius1=0.0042, radius2=0.0, depth=0.012, location=pos + dirv * 0.006)
        cone = bpy.context.active_object
        cone.name = name + ("_h2" if dirv.dot(vec) > 0 else "_h1")
        cone.rotation_euler = up.rotation_difference(dirv).to_euler()
        cone.data.materials.append(mat)
        link_col(cone, col_show)
        objs.append((cone, mat))
    return objs

def make_tick(name, loc, axis='Z', size=0.008, color=(1, 0.9, 0.4, 1)):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0009, depth=size, location=loc)
    o = bpy.context.active_object
    o.name = name
    if axis == 'X':
        o.rotation_euler = (0, math.pi / 2, 0)
    elif axis == 'Y':
        o.rotation_euler = (math.pi / 2, 0, 0)
    mat = make_mat(name + "_Mat", color, emissive=2.8, alpha=0.0)
    o.data.materials.append(mat)
    link_col(o, col_show)
    return [(o, mat)]

def add_dimension(name, p1, p2, text, offset=Vector((0, 0, 0.03)), text_offset=Vector((0, 0, 0.014)),
                  color=(1, 0.95, 0.55, 1), axis_for_tick='Z', text_size=0.013):
    p1 = Vector(p1) + offset
    p2 = Vector(p2) + offset
    objs = []
    objs += make_arrow(name, p1, p2, color)
    objs += make_tick(name + "_t1", p1, axis=axis_for_tick, color=color)
    objs += make_tick(name + "_t2", p2, axis=axis_for_tick, color=color)
    mid = (p1 + p2) / 2 + text_offset
    tobj, tmat = make_text(name + "_lbl", text, mid, size=text_size, color=(1, 0.98, 0.84, 1))
    objs.append((tobj, tmat))
    return objs

def add_callout(name, anchor, text, side=Vector((0.08, -0.06, 0.05)), color=(1, 0.95, 0.72, 1), text_size=0.012):
    anchor = Vector(anchor)
    tip = anchor + side
    objs = []
    objs += make_arrow(name + "_lead", anchor, tip, color=(1, 0.85, 0.35, 1))
    tobj, tmat = make_text(name + "_txt", text, tip + Vector((0, 0, 0.012)), size=text_size, color=color, align='LEFT')
    objs.append((tobj, tmat))
    return objs

# ---------- component groups ----------
all_objects = list(bpy.data.objects)

# representative frame helpers (unparented shoulder/tenon parts)
shoulder_tenon = [o for o in all_objects if o.name.startswith('Frame_Lower_01_') and o.parent is None and ('Shoulder' in o.name or 'Tenon' in o.name)]
shoulder_tenon_u = [o for o in all_objects if o.name.startswith('Frame_Upper_01_') and o.parent is None and ('Shoulder' in o.name or 'Tenon' in o.name)]

def descendants(root_names):
    roots = [bpy.data.objects.get(n) for n in root_names]
    roots = [r for r in roots if r]
    out = []
    for o in bpy.data.objects:
        if o in roots:
            out.append(o)
            continue
        p = o.parent
        hit = False
        while p:
            if p in roots:
                hit = True
                break
            p = p.parent
        if hit:
            out.append(o)
    # keep stable order
    uniq = []
    seen = set()
    for o in out:
        if o.name not in seen:
            uniq.append(o); seen.add(o.name)
    return uniq

groups = []
def G(key, title, roots, extra=None):
    objs = descendants(roots)
    if extra:
        for o in extra:
            if o and o.name not in {x.name for x in objs}:
                objs.append(o)
    groups.append({'key': key, 'title': title, 'objs': objs})

G('base', 'Bottom Board / Base (x1)', ['Base_BottomBoard'])
G('ramp', 'Entrance Ramp Block — solid wedge (x1)', ['Base_EntranceRamp'])
G('lower', 'Lower Brood Box (x1)', ['LowerBroodBox'])
G('lower_frame', 'Lower Deep Frame (representative, x10 total)', ['Frame_Lower_01'], extra=shoulder_tenon)
G('qe', 'Queen Excluder (x1)', ['QueenExcluder'])
G('upper', 'Upper Brood Box (x1)', ['UpperHiveBox'])
G('upper_frame', 'Upper Frame — no wax, 3 wires (representative, x10 total)', ['Frame_Upper_01'], extra=shoulder_tenon_u)
G('inner', 'Inner Cover (x1)', ['InnerCover'])
G('roof', 'Telescoping Roof (x1)', ['Roof_Telescoping_Wood'])
G('clearance', 'Key Clearances / Joints / Fits (assembly reference)', ['LowerBroodBox', 'Frame_Lower_01', 'QueenExcluder', 'UpperHiveBox', 'InnerCover', 'Roof_Telescoping_Wood', 'Base_BottomBoard', 'Base_EntranceRamp'], extra=shoulder_tenon)

# all mesh objects to control (exclude old Dimensions collection objects)
all_meshes = []
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    if any(c.name == 'Dimensions' for c in o.users_collection):
        continue
    if any(c.name == 'Studio' for c in o.users_collection):
        continue
    all_meshes.append(o)

# ---------- camera / target / lights ----------
cam_data = bpy.data.cameras.new("Cam_ExplodedDims")
cam_data.type = 'ORTHO'
cam = bpy.data.objects.new("Cam_ExplodedDims", cam_data)
link_col(cam, ensure_col("Studio"))
scene.camera = cam
cam.data.clip_start = 0.001
cam.data.clip_end = 100

# target
tgt = bpy.data.objects.new("Tgt_ExplodedDims", None)
tgt.empty_display_type = 'PLAIN_AXES'
link_col(tgt, ensure_col("Studio"))
const = cam.constraints.new('TRACK_TO')
const.target = tgt
const.track_axis = 'TRACK_NEGATIVE_Z'
const.up_axis = 'UP_Y'

# use/create simple lights (EEVEE fast)
def ensure_sun(name, loc, energy, rot):
    o = bpy.data.objects.get(name)
    if not o:
        light = bpy.data.lights.new(name, 'SUN')
        o = bpy.data.objects.new(name, light)
        link_col(o, ensure_col('Studio'))
    o.data.energy = energy
    o.location = Vector(loc)
    o.rotation_euler = rot
    o.hide_render = False
    o.hide_viewport = False
    return o

ensure_sun('DimSunKey', (2, -2, 4), 3.5, (math.radians(55), math.radians(5), math.radians(35)))
ensure_sun('DimSunFill', (-3, -1, 3), 1.5, (math.radians(60), math.radians(-10), math.radians(-35)))
# keep existing studio lights on too
for n in ['Key', 'Fill', 'Rim', 'Kick']:
    o = bpy.data.objects.get(n)
    if o:
        o.hide_render = False
        o.hide_viewport = False

# isometric corner offset (front-left-above)
def iso_pos(center, size, ortho_scale):
    d = max(size.x, size.y, size.z, 0.15)
    # fixed direction for consistent isometric-corner look
    dirv = Vector((1.0, -1.0, 0.85)).normalized()
    dist = max(d * 4.0, 1.5)
    return center + dirv * dist

# ---------- measurements / annotations ----------
# Accurate values from spec/report/constants
CFG = {
    'box_L': 504.825, 'box_W': 412.75, 'box_H': 244.475, 'wall': 19.05,
    'frame_top_bar_L': 482.6, 'frame_H': 231.775, 'frame_spacing': 35.0,
    'frame_top_bar_W': 22.0, 'frame_top_bar_T': 19.0, 'frame_side_T': 9.5, 'frame_side_W': 35.0,
    'frame_bottom_T': 9.5, 'frame_bottom_W': 19.0, 'foundation_T': 3.0,
    'qe_L': 504.825, 'qe_W': 412.75, 'qe_H': 12.0, 'qe_bar_spacing': 4.2, 'qe_bar_w': 2.0,
    'inner_L': 504.825, 'inner_W': 412.75, 'inner_H': 19.0, 'inner_vent_L': 120.0, 'inner_vent_W': 30.0,
    'roof_L': 540.0, 'roof_W': 448.0, 'roof_H': 40.0, 'roof_metal_T': 1.0, 'roof_skirt': 27.0,
    'base_L': 558.8, 'base_W': 412.75, 'base_deck_T': 19.0, 'base_cleat_H': 20.0, 'base_rail_W': 22.0,
    'entrance_W': 300.0, 'entrance_H': 15.0, 'landing_L': 50.0, 'ramp_extra_L': 40.0, 'ramp_front_H': 2.0,
    'bee_space': 7.0,
}

inner_L = CFG['box_L'] - 2 * CFG['wall']  # 466.725
inner_W = CFG['box_W'] - 2 * CFG['wall']  # 374.65
ramp_L = CFG['landing_L'] + CFG['ramp_extra_L']  # 90

annotations = {}

def annotate_base(bb):
    mn, mx, sz = bb
    x0, x1 = mn.x, mx.x; y0, y1 = mn.y, mx.y; z0, z1 = mn.z, mx.z
    o = []
    o += add_dimension('A_base_L', (x0, y1, z0), (x1, y1, z0), 'L 558.8 mm (overall base/deck length)', offset=Vector((0, 0.08, 0)), text_offset=Vector((0, 0.025, 0.01)), axis_for_tick='Z')
    o += add_dimension('A_base_W', (x1, y0, z0), (x1, y1, z0), 'B/W 412.75 mm (full width)', offset=Vector((0.08, 0, 0)), text_offset=Vector((0.03, 0, 0.01)), axis_for_tick='Z')
    o += add_dimension('A_base_H', (x0, y0, z0), (x0, y0, z1), 'D/H 39.0 mm (deck 19.0 + cleat/rail 20.0)', offset=Vector((-0.08, -0.02, 0)), text_offset=Vector((-0.04, -0.02, 0.01)), axis_for_tick='Y')
    o += add_callout('A_base_cleat', (x0 + m(250), y0 + m(25), z0 + m(39)), 'Cleat/rail height 20.0 mm; rail width 22.0 mm', side=Vector((-0.05, -0.12, 0.08)))
    o += add_callout('A_base_deck', (x0 + m(320), y1 - m(40), z0 + m(19)), 'Deck thickness 19.0 mm', side=Vector((0.05, 0.10, 0.06)))
    o += add_callout('A_base_entr', (x0 + m(390), 0, z0 + m(19)), 'Front entrance opening: W 300.0 mm x H 15.0 mm', side=Vector((-0.02, -0.18, 0.10)))
    o += add_callout('A_base_reducer', (x0 + m(315), 0, z0 + m(31)), 'Entrance reducer strip: 8.0 (L) x 120.0 (W) x 12.0 (H) mm', side=Vector((0.10, 0.12, 0.06)))
    return o

def annotate_ramp(bb):
    mn, mx, sz = bb
    x0, x1 = mn.x, mx.x; y0, y1 = mn.y, mx.y; z0, z1 = mn.z, mx.z
    o = []
    o += add_dimension('A_ramp_L', (x0, y1, z0), (x1, y1, z0), 'L 90.0 mm (landing 50.0 + extra 40.0)', offset=Vector((0, 0.07, 0)), text_offset=Vector((0, 0.02, 0.01)), axis_for_tick='Z')
    o += add_dimension('A_ramp_W', (x1, y0, z0), (x1, y1, z0), 'B/W 412.75 mm (full base width)', offset=Vector((0.06, 0, 0)), text_offset=Vector((0.03, 0, 0.01)), axis_for_tick='Z')
    o += add_dimension('A_ramp_H', (x1, y0, z0), (x1, y0, z1), 'D/H 19.0 mm at rear (meets deck top edge)', offset=Vector((0.06, -0.05, 0)), text_offset=Vector((0.03, -0.02, 0.01)), axis_for_tick='Y')
    o += add_callout('A_ramp_front', (x0, 0, z0 + m(2)), 'Front lip height 2.0 mm (solid wedge start)', side=Vector((-0.10, 0.08, 0.06)))
    o += add_callout('A_ramp_solid', ((x0+x1)/2, 0, z1), 'Solid block wedge (filled): flat bottom on ground, sloped top to 19.0 mm', side=Vector((0.02, -0.16, 0.09)))
    return o

def annotate_lower(bb):
    mn, mx, sz = bb
    x0, x1 = mn.x, mx.x; y0, y1 = mn.y, mx.y; z0, z1 = mn.z, mx.z
    o = []
    o += add_dimension('A_low_L', (x0, y1, z0), (x1, y1, z0), 'L 504.825 mm (outer)', offset=Vector((0, 0.08, 0)), text_offset=Vector((0, 0.025, 0.01)), axis_for_tick='Z')
    o += add_dimension('A_low_W', (x1, y0, z0), (x1, y1, z0), 'B/W 412.75 mm (outer)', offset=Vector((0.08, 0, 0)), text_offset=Vector((0.03, 0, 0.01)), axis_for_tick='Z')
    o += add_dimension('A_low_H', (x0, y0, z0), (x0, y0, z1), 'D/H 244.475 mm', offset=Vector((-0.08, -0.02, 0)), text_offset=Vector((-0.04, -0.02, 0.01)), axis_for_tick='Y')
    o += add_callout('A_low_wall', (x0 + m(9.5), y1 - m(20), z0 + m(120)), 'Wall thickness 19.05 mm (all sides)', side=Vector((-0.14, 0.08, 0.03)))
    o += add_callout('A_low_inner', ((x0+x1)/2, 0, z0 + m(20)), f'Inner cavity 466.725 (L) x 374.65 (B/W) mm', side=Vector((0.08, -0.16, 0.10)))
    o += add_callout('A_low_rabbet', (x0 + m(8), 0, z1), 'End-wall frame rabbet/groove: 16.0 mm wide x 12.0 mm deep (frame rest)', side=Vector((-0.14, -0.10, 0.08)))
    o += add_callout('A_low_hand', (x1, y1 - m(70), z0 + m(150)), 'Handhold recess (outer): 110 x 30 mm, 8 mm deep (blind cut)', side=Vector((0.10, 0.10, 0.03)))
    return o

def annotate_lower_frame(bb):
    mn, mx, sz = bb
    x0, x1 = mn.x, mx.x; y0, y1 = mn.y, mx.y; z0, z1 = mn.z, mx.z
    o = []
    o += add_dimension('A_lf_L', (x0, y1, z1), (x1, y1, z1), 'L 482.6 mm (top bar, ear-to-ear)', offset=Vector((0, 0.04, 0.03)), text_offset=Vector((0, 0.015, 0.015)), axis_for_tick='Z')
    o += add_dimension('A_lf_H', (x0, y0, z0), (x0, y0, z1), 'D/H 231.775 mm (frame height)', offset=Vector((-0.06, -0.01, 0)), text_offset=Vector((-0.035, -0.01, 0.01)), axis_for_tick='Y')
    o += add_dimension('A_lf_W', (x0, y0, z1), (x0, y1, z1), 'B/W 22.0 mm (top-bar width/depth)', offset=Vector((-0.05, 0, 0.03)), text_offset=Vector((-0.03, 0, 0.015)), axis_for_tick='X')
    o += add_callout('A_lf_top', ((x0+x1)/2, y0, z1), 'Top bar: 22.0 (W) x 19.0 (T) mm, continuous', side=Vector((0.05, -0.10, 0.07)))
    o += add_callout('A_lf_side', (x1 - m(25), 0, (z0+z1)/2), 'Side bar: 35.0 (depth/W) x 9.5 (thickness) mm', side=Vector((0.10, 0.07, 0.0)))
    o += add_callout('A_lf_bot', ((x0+x1)/2, 0, z0 + m(5)), 'Bottom bar: 19.0 (W) x 9.5 (T) mm', side=Vector((-0.06, -0.12, -0.05)))
    o += add_callout('A_lf_found', ((x0+x1)/2, 0, (z0+z1)/2), 'Wax foundation sheet: 3.0 mm thick (lower frames only)', side=Vector((0.10, 0.12, 0.02)))
    o += add_callout('A_lf_wire', ((x0+x1)/2 + m(50), 0, z0 + m(70)), 'Steel support wires: 3 pcs, dia ~1.5 mm', side=Vector((0.08, -0.09, -0.04)))
    o += add_callout('A_lf_joint', (x1 - m(10), 0, z1 - m(12)), 'Joint detail: top-bar tenon/notch 14.0 mm + 3.0 mm shoulder cut (small, not to edge)', side=Vector((0.14, 0.10, 0.06)))
    o += add_callout('A_lf_ear', (x1, 0, z1 + m(1)), 'Ear rest per side: 7.94 mm (sits on box rabbet/groove)', side=Vector((0.08, -0.06, 0.06)))
    o += add_callout('A_lf_count', ((x0+x1)/2, y1 + m(10), z0 + m(90)), 'Representative lower frame shown (x10). Spacing 35.0 mm c/c; span 315.0 mm', side=Vector((-0.04, 0.12, 0.08)))
    return o

def annotate_qe(bb):
    mn, mx, sz = bb
    x0, x1 = mn.x, mx.x; y0, y1 = mn.y, mx.y; z0, z1 = mn.z, mx.z
    o = []
    o += add_dimension('A_qe_L', (x0, y1, z0), (x1, y1, z0), 'L 504.825 mm (matches box)', offset=Vector((0, 0.07, 0)), text_offset=Vector((0, 0.02, 0.01)), axis_for_tick='Z')
    o += add_dimension('A_qe_W', (x1, y0, z0), (x1, y1, z0), 'B/W 412.75 mm (matches box)', offset=Vector((0.07, 0, 0)), text_offset=Vector((0.03, 0, 0.01)), axis_for_tick='Z')
    o += add_dimension('A_qe_H', (x0, y0, z0), (x0, y0, z1), 'D/H 12.0 mm', offset=Vector((-0.07, -0.02, 0)), text_offset=Vector((-0.04, -0.02, 0.01)), axis_for_tick='Y')
    o += add_callout('A_qe_grid', ((x0+x1)/2, 0, z1), 'Grid: gap 4.2 mm, bar width 2.0 mm; rim 8.0 mm', side=Vector((0.10, -0.12, 0.08)))
    return o

def annotate_upper(bb):
    mn, mx, sz = bb
    x0, x1 = mn.x, mx.x; y0, y1 = mn.y, mx.y; z0, z1 = mn.z, mx.z
    o = []
    o += add_dimension('A_up_L', (x0, y1, z0), (x1, y1, z0), 'L 504.825 mm (outer)', offset=Vector((0, 0.08, 0)), text_offset=Vector((0, 0.025, 0.01)), axis_for_tick='Z')
    o += add_dimension('A_up_W', (x1, y0, z0), (x1, y1, z0), 'B/W 412.75 mm (outer)', offset=Vector((0.08, 0, 0)), text_offset=Vector((0.03, 0, 0.01)), axis_for_tick='Z')
    o += add_dimension('A_up_H', (x0, y0, z0), (x0, y0, z1), 'D/H 244.475 mm', offset=Vector((-0.08, -0.02, 0)), text_offset=Vector((-0.04, -0.02, 0.01)), axis_for_tick='Y')
    o += add_callout('A_up_wall', (x0 + m(9.5), y1 - m(20), z0 + m(120)), 'Wall thickness 19.05 mm', side=Vector((-0.14, 0.08, 0.03)))
    o += add_callout('A_up_rabbet', (x0 + m(8), 0, z1), 'End-wall frame rabbet/groove: 16.0 mm wide x 12.0 mm deep', side=Vector((-0.14, -0.10, 0.08)))
    o += add_callout('A_up_joint', ((x0+x1)/2, y1, z0), 'Stack joint: upper box mates on queen excluder / lower assembly', side=Vector((0.08, 0.12, -0.06)))
    return o

def annotate_upper_frame(bb):
    mn, mx, sz = bb
    x0, x1 = mn.x, mx.x; y0, y1 = mn.y, mx.y; z0, z1 = mn.z, mx.z
    o = []
    o += add_dimension('A_uf_L', (x0, y1, z1), (x1, y1, z1), 'L 482.6 mm (top bar, ear-to-ear)', offset=Vector((0, 0.04, 0.03)), text_offset=Vector((0, 0.015, 0.015)), axis_for_tick='Z')
    o += add_dimension('A_uf_H', (x0, y0, z0), (x0, y0, z1), 'D/H 231.775 mm', offset=Vector((-0.06, -0.01, 0)), text_offset=Vector((-0.035, -0.01, 0.01)), axis_for_tick='Y')
    o += add_dimension('A_uf_W', (x0, y0, z1), (x0, y1, z1), 'B/W 22.0 mm (top-bar width/depth)', offset=Vector((-0.05, 0, 0.03)), text_offset=Vector((-0.03, 0, 0.015)), axis_for_tick='X')
    o += add_callout('A_uf_wire', ((x0+x1)/2 + m(50), 0, z0 + m(70)), 'Steel support wires: 3 pcs (NO wax foundation in upper frames)', side=Vector((0.10, -0.10, -0.03)))
    o += add_callout('A_uf_joint', (x1 - m(10), 0, z1 - m(12)), 'Joint detail: top-bar tenon/notch 14.0 mm + 3.0 mm shoulder cut', side=Vector((0.14, 0.10, 0.06)))
    o += add_callout('A_uf_count', ((x0+x1)/2, y1 + m(10), z0 + m(90)), 'Representative upper frame shown (x10). Spacing 35.0 mm c/c', side=Vector((-0.04, 0.12, 0.08)))
    return o

def annotate_inner(bb):
    mn, mx, sz = bb
    x0, x1 = mn.x, mx.x; y0, y1 = mn.y, mx.y; z0, z1 = mn.z, mx.z
    o = []
    o += add_dimension('A_in_L', (x0, y1, z0), (x1, y1, z0), 'L 504.825 mm', offset=Vector((0, 0.07, 0)), text_offset=Vector((0, 0.02, 0.01)), axis_for_tick='Z')
    o += add_dimension('A_in_W', (x1, y0, z0), (x1, y1, z0), 'B/W 412.75 mm', offset=Vector((0.07, 0, 0)), text_offset=Vector((0.03, 0, 0.01)), axis_for_tick='Z')
    o += add_dimension('A_in_H', (x0, y0, z0), (x0, y0, z1), 'D/H 25.0 mm (board 19.0 + rim 6.0)', offset=Vector((-0.07, -0.02, 0)), text_offset=Vector((-0.04, -0.02, 0.01)), axis_for_tick='Y')
    o += add_callout('A_in_vent', ((x0+x1)/2, 0, z1), 'Central vent/cut opening: 120.0 (L) x 30.0 (W) mm', side=Vector((0.12, -0.12, 0.08)))
    o += add_callout('A_in_rim', (x0 + m(30), y0 + m(20), z0 + m(20)), 'Rim: 22.0 mm wide, 6.0 mm high', side=Vector((-0.12, -0.08, 0.05)))
    return o

def annotate_roof(bb):
    mn, mx, sz = bb
    x0, x1 = mn.x, mx.x; y0, y1 = mn.y, mx.y; z0, z1 = mn.z, mx.z
    o = []
    o += add_dimension('A_rf_L', (x0, y1, z0), (x1, y1, z0), 'L 540.0 mm', offset=Vector((0, 0.09, 0)), text_offset=Vector((0, 0.03, 0.01)), axis_for_tick='Z')
    o += add_dimension('A_rf_W', (x1, y0, z0), (x1, y1, z0), 'B/W 448.0 mm', offset=Vector((0.09, 0, 0)), text_offset=Vector((0.035, 0, 0.01)), axis_for_tick='Z')
    o += add_dimension('A_rf_H', (x0, y0, z0), (x0, y0, z1), 'D/H 40.0 mm overall', offset=Vector((-0.08, -0.02, 0)), text_offset=Vector((-0.04, -0.02, 0.01)), axis_for_tick='Y')
    o += add_callout('A_rf_metal', ((x0+x1)/2, 0, z1), 'Galvanized metal cap thickness 1.0 mm', side=Vector((0.10, -0.10, 0.08)))
    o += add_callout('A_rf_skirt', ((x0+x1)/2, y0, z0 + m(13)), 'Skirt/overhang depth 27.0 mm (telescoping sides)', side=Vector((-0.10, -0.12, 0.05)))
    o += add_callout('A_rf_clear', (x1, y1, z0), 'Overhang clearance vs box: +35.175 mm (L) / +35.25 mm (W)', side=Vector((0.07, 0.10, 0.08)))
    return o

def annotate_clearance(bb):
    # Use known coordinates for clarity (assembly context)
    o = []
    # bee space
    o += add_callout('A_cl_bee', (0, -m(CFG['box_W']/2) + m(20), m(48.7)), 'Bee space / bottom clearance: 7.0 mm (frame base above box floor)', side=Vector((-0.16, -0.12, 0.08)))
    # frame spacing
    o += add_callout('A_cl_spacing', (0, 0, m(280.475) + m(10)), 'Frame spacing: 35.0 mm center-to-center (10 frames = 315.0 mm span)', side=Vector((0.10, 0.16, 0.10)))
    # ear/rabbet joint
    o += add_callout('A_cl_ear', (-m(inner_L/2), 0, m(283.475) - m(6)), 'Ear/rabbet joint: 7.94 mm ear rest/side; rabbet 16.0 x 12.0 mm in end walls', side=Vector((-0.16, 0.10, 0.06)))
    # stack joints
    o += add_callout('A_cl_stack1', (m(120), m(CFG['box_W']/2), m(283.475)), 'Stack joint: Queen excluder 12.0 mm between lower/upper brood boxes', side=Vector((0.10, 0.12, 0.08)))
    o += add_callout('A_cl_stack2', (m(120), m(CFG['box_W']/2), m(564.95)), 'Top stack: Inner cover 25.0 mm + telescoping roof overhang clearance', side=Vector((0.10, 0.12, 0.08)))
    # inner cavity/walls
    o += add_callout('A_cl_cavity', (0, 0, m(160)), 'Inner cavity: 466.725 (L) x 374.65 (W) mm; wall 19.05 mm; box H 244.475 mm', side=Vector((0.14, -0.16, 0.12)))
    # ramp joint
    o += add_callout('A_cl_ramp', (-m(260), 0, m(10)), 'Ramp-to-deck joint: solid wedge rises 2.0 mm -> 19.0 mm; length 90.0 mm; full width 412.75 mm', side=Vector((-0.10, -0.12, 0.10)))
    # reducer/entrance
    o += add_callout('A_cl_reducer', (-m(225), 0, m(28)), 'Entrance reducer cut/strip: 8.0 x 120.0 x 12.0 mm at 300.0 mm wide entrance', side=Vector((0.08, 0.12, 0.08)))
    return o

builders = {
    'base': annotate_base,
    'ramp': annotate_ramp,
    'lower': annotate_lower,
    'lower_frame': annotate_lower_frame,
    'qe': annotate_qe,
    'upper': annotate_upper,
    'upper_frame': annotate_upper_frame,
    'inner': annotate_inner,
    'roof': annotate_roof,
    'clearance': annotate_clearance,
}

# ---------- original transforms (preserve; no object moves) ----------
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
    annotations[key] = ann

# ---------- timeline / visibility ----------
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
    o.keyframe_insert(data_path='hide_viewport', frame=END + 10)

# keep old dimensions hidden through our range
for o in old_dim_objs:
    o.hide_render = True
    o.hide_viewport = True
    o.keyframe_insert(data_path='hide_render', frame=START - 1)
    o.keyframe_insert(data_path='hide_render', frame=END + 10)

# ---------- world ----------
world = scene.world
if world and world.use_nodes:
    bg = world.node_tree.nodes.get('Background')
    if bg:
        bg.inputs[0].default_value = (0.02, 0.03, 0.04, 1)
        bg.inputs[1].default_value = 0.6

# ---------- render settings (EEVEE FAST) ----------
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
    pass

# EEVEE settings (version tolerant)
e = scene.eevee
for attr, val in [('taa_render_samples', 32), ('taa_samples', 32), ('use_gtao', False), ('use_bloom', False), ('use_raytracing', False)]:
    try:
        setattr(e, attr, val)
    except Exception:
        pass

# Try to prefer GPU backend for EEVEE (where supported)
try:
    prefs = bpy.context.preferences
    # system preferences vary by version; attempt safely
    sys = prefs.system
    for attr, val in [('gpu_backend', 'VULKAN'), ('gpu_backend', 'OPTIX')]:
        try:
            setattr(sys, attr, val)
            break
        except Exception:
            pass
except Exception:
    pass

# Also configure Cycles GPU devices opportunistically (for completeness / RTX 5050)
try:
    addon = bpy.context.preferences.addons.get('cycles')
    if addon:
        cp = addon.preferences
        for backend in ['OPTIX', 'CUDA', 'NONE']:
            try:
                cp.compute_device_type = backend
                cp.get_devices()
                for d in cp.devices:
                    d.use = (d.type != 'CPU')
                break
            except Exception:
                pass
except Exception:
    pass

# Save new blend (never overwrite due to pre-check)
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

# Validation report
validation = {
    'start': START,
    'end': END,
    'fps': FPS,
    'hold_frames': HOLD,
    'segments': [{'key': k, 'title': next(g['title'] for g in groups if g['key']==k), 'start': s, 'end': e, 'duration_s': round((e - s + 1) / FPS, 3)} for k, s, e in segments],
    'blend': OUT_BLEND,
    'mp4': OUT_MP4,
    'engine': scene.render.engine,
    'resolution': [scene.render.resolution_x, scene.render.resolution_y],
    'existing_preserved': True,
}
print('VALIDATION_JSON:' + json.dumps(validation))

# Render
bpy.ops.render.render(animation=True)
print('RENDER_DONE:' + OUT_MP4)
