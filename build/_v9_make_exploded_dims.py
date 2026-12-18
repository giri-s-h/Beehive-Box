# v8: exploded dimension video with screen-space billboard labels (no overlaps, all inside frame)
import bpy, math, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c

SRC_BLEND = r"D:\Workspace\OpenCode\Beehive_Box\build\beehive_v6_spec.blend"
OUT_BLEND = r"D:\Workspace\OpenCode\Beehive_Box\build\beehive_v9_exploded_dims_20261218_214907.blend"
OUT_MP4 = r"D:\Workspace\OpenCode\Beehive_Box\renders\beehive_v9_exploded_dims_fast_20261218_214907.mp4"
REPORT_JSON = r"D:\Workspace\OpenCode\Beehive_Box\build\beehive_v6_dimensions.json"

for p in (OUT_BLEND, OUT_MP4):
    if os.path.exists(p):
        raise SystemExit("REFUSE overwrite: " + p)

bpy.ops.wm.open_mainfile(filepath=SRC_BLEND)

def m(v):
    return v / 1000.0

scene = bpy.context.scene
W, H = scene.render.resolution_x, scene.render.resolution_y
START, FPS, HOLD, GAP = 2000, 30, 45, 12

# ---------- collections ----------
def ensure_col(name, parent=None):
    p = parent or scene.collection
    col = bpy.data.collections.get(name)
    if not col:
        col = bpy.data.collections.new(name)
    if col.name not in [c.name for c in p.children]:
        try:
            p.children.link(col)
        except Exception:
            pass
    return col

def link_col(obj, col):
    for c in list(obj.users_collection):
        try:
            c.objects.unlink(obj)
        except Exception:
            pass
    col.objects.link(obj)

col_old_dims = bpy.data.collections.get("Dimensions")
old_dim_objs = list(col_old_dims.objects) if col_old_dims else []
for o in old_dim_objs:
    o.hide_render = True
    o.hide_viewport = True

col_show = ensure_col("ExplodedDims9_Show")

# ---------- helpers ----------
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
    return (Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs))),
            Vector((max(xs)-min(xs), max(ys)-min(ys), max(zs)-min(zs))))

def make_mat(name, color, emissive=3.0, alpha=0.0):
    mat = bpy.data.materials.get(name)
    if not mat:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not bsdf:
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
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs['Base Color'].default_value = color
        if 'Emission Color' in bsdf.inputs:
            bsdf.inputs['Emission Color'].default_value = color
        elif 'Emission' in bsdf.inputs:
            bsdf.inputs['Emission'].default_value = color
        bsdf.inputs['Emission Strength'].default_value = emissive
        bsdf.inputs['Alpha'].default_value = alpha
        bsdf.inputs['Roughness'].default_value = 0.5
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

def key_hide(obj, frame, hide):
    obj.hide_render = hide
    obj.hide_viewport = hide
    obj.keyframe_insert(data_path='hide_render', frame=frame)
    obj.keyframe_insert(data_path='hide_viewport', frame=frame)

# ---------- component groups ----------
all_objects = list(bpy.data.objects)
st_low = [o for o in all_objects if o.name.startswith('Frame_Lower_01_') and o.parent is None and ('Shoulder' in o.name or 'Tenon' in o.name)]
st_up = [o for o in all_objects if o.name.startswith('Frame_Upper_01_') and o.parent is None and ('Shoulder' in o.name or 'Tenon' in o.name)]

def descendants(root_names):
    roots = [bpy.data.objects.get(n) for n in root_names]
    roots = [r for r in roots if r]
    out = []
    for o in bpy.data.objects:
        if o in roots:
            out.append(o); continue
        p = o.parent
        hit = False
        while p:
            if p in roots:
                hit = True; break
            p = p.parent
        if hit:
            out.append(o)
    seen = set(); uniq = []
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
G('lower_frame', 'Lower Deep Frame (representative x10)', ['Frame_Lower_01'], extra=st_low)
G('qe', 'Queen Excluder (x1)', ['QueenExcluder'])
G('upper', 'Upper Brood Box (x1)', ['UpperHiveBox'])
G('upper_frame', 'Upper Frame — no wax, 3 wires (representative x10)', ['Frame_Upper_01'], extra=st_up)
G('inner', 'Inner Cover (x1)', ['InnerCover'])
G('roof', 'Telescoping Roof (x1)', ['Roof_Telescoping_Wood'])
G('clearance', 'Key Clearances / Joints / Fits (assembly reference)',
  ['LowerBroodBox','Frame_Lower_01','QueenExcluder','UpperHiveBox','InnerCover','Roof_Telescoping_Wood','Base_BottomBoard','Base_EntranceRamp'], extra=st_low)

all_meshes = [o for o in bpy.data.objects
              if o.type == 'MESH'
              and not any(c.name == 'Dimensions' for c in o.users_collection)
              and not any(c.name == 'Studio' for c in o.users_collection)]

orig_hide_r = {o.name: bool(o.hide_render) for o in bpy.data.objects}
orig_hide_v = {o.name: bool(o.hide_viewport) for o in bpy.data.objects}

# ---------- camera / lights ----------
cam_data = bpy.data.cameras.new("Cam_ExplodedDims9")
cam_data.type = 'ORTHO'
cam_data.clip_start = 0.001
cam_data.clip_end = 100
cam = bpy.data.objects.new("Cam_ExplodedDims9", cam_data)
link_col(cam, ensure_col('Studio'))
scene.camera = cam

tgt = bpy.data.objects.new("Tgt_ExplodedDims8", None)
tgt.empty_display_type = 'PLAIN_AXES'
link_col(tgt, ensure_col('Studio'))
con = cam.constraints.new('TRACK_TO')
con.target = tgt
con.track_axis = 'TRACK_NEGATIVE_Z'
con.up_axis = 'UP_Y'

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

ensure_sun('DimSunKey9', (2, -2, 4), 3.2, (math.radians(55), math.radians(5), math.radians(35)))
ensure_sun('DimSunFill9', (-3, -1, 3), 1.4, (math.radians(60), math.radians(-10), math.radians(-35)))
for n in ('Key','Fill','Rim','Kick'):
    o = bpy.data.objects.get(n)
    if o:
        o.hide_render = False
        o.hide_viewport = False

def iso_pos(center, size):
    d = max(size.x, size.y, size.z, 0.15)
    dirv = Vector((1.0, -1.0, 0.85)).normalized()
    return center + dirv * max(d * 4.0, 1.5)

# ---------- accurate annotation specs ----------
DIM = (1.0, 0.95, 0.55, 1.0)
NOTE = (1.0, 0.93, 0.72, 1.0)

def specs_base(bb):
    mn, mx, sz = bb; x0,x1,y0,y1,z0,z1 = mn.x,mx.x,mn.y,mx.y,mn.z,mx.z
    return [
        (Vector(((x0+x1)/2, y1, z0)), 'L 558.8 mm — overall base/deck length', DIM),
        (Vector((x1, (y0+y1)/2, z0)), 'B/W 412.75 mm — full base width', DIM),
        (Vector((x0, y0, (z0+z1)/2)), 'D/H 39.0 mm — deck 19.0 + cleat/rail 20.0', DIM),
        (Vector((x0+m(250), y0+m(25), z1)), 'Cleat/rail height 20.0 mm; rail width 22.0 mm', NOTE),
        (Vector((x0+m(320), y1-m(40), z0+m(19))), 'Deck thickness 19.0 mm', NOTE),
        (Vector((x0+m(390), 0, z0+m(19))), 'Entrance opening B/W 300.0 mm × H 15.0 mm', NOTE),
        (Vector((x0+m(315), 0, z0+m(31))), 'Entrance reducer strip 8.0(L) × 120.0(W) × 12.0(H) mm', NOTE),
    ]

def specs_ramp(bb):
    mn, mx, sz = bb; x0,x1,y0,y1,z0,z1 = mn.x,mx.x,mn.y,mx.y,mn.z,mx.z
    return [
        (Vector(((x0+x1)/2, y1, z0)), 'L 90.0 mm — landing 50.0 + extra 40.0', DIM),
        (Vector((x1, (y0+y1)/2, z0)), 'B/W 412.75 mm — full base width', DIM),
        (Vector((x1, y0, (z0+z1)/2)), 'D/H 19.0 mm at rear — meets deck top edge', DIM),
        (Vector((x0, 0, z0+m(2))), 'Front lip height 2.0 mm — solid wedge start', NOTE),
        (Vector(((x0+x1)/2, 0, z1)), 'Solid block wedge (filled): flat bottom, sloped top to 19.0 mm', NOTE),
    ]

def specs_lower(bb):
    mn, mx, sz = bb; x0,x1,y0,y1,z0,z1 = mn.x,mx.x,mn.y,mx.y,mn.z,mx.z
    return [
        (Vector(((x0+x1)/2, y1, z0)), 'L 504.825 mm — outer box length', DIM),
        (Vector((x1, (y0+y1)/2, z0)), 'B/W 412.75 mm — outer box width', DIM),
        (Vector((x0, y0, (z0+z1)/2)), 'D/H 244.475 mm — brood box height', DIM),
        (Vector((x0+m(9.5), y1-m(20), z0+m(120))), 'Wall thickness 19.05 mm — all four sides', NOTE),
        (Vector(((x0+x1)/2, 0, z0+m(20))), 'Inner cavity 466.725(L) × 374.65(B/W) mm', NOTE),
        (Vector((x0+m(8), 0, z1)), 'End-wall frame rabbet/groove: 16.0 wide × 12.0 deep mm', NOTE),
        (Vector((x1, y1-m(70), z0+m(150))), 'Handhold recess (blind cut): 110 × 30 mm, 8 mm deep', NOTE),
    ]

def frame_specs_common(bb, lower=True):
    mn, mx, sz = bb; x0,x1,y0,y1,z0,z1 = mn.x,mx.x,mn.y,mx.y,mn.z,mx.z
    s = [
        (Vector(((x0+x1)/2, y1, z1)), 'L 482.6 mm — top bar, ear-to-ear', DIM),
        (Vector((x0, y0, (z0+z1)/2)), 'D/H 231.775 mm — frame height', DIM),
        (Vector((x0, (y0+y1)/2, z1)), 'B/W 22.0 mm — top bar width/depth', DIM),
        (Vector(((x0+x1)/2, y0, z1)), 'Top bar 22.0(W) × 19.0(T) mm — continuous', NOTE),
        (Vector((x1-m(25), 0, (z0+z1)/2)), 'Side bar 35.0(depth) × 9.5(thickness) mm', NOTE),
        (Vector(((x0+x1)/2, 0, z0+m(5))), 'Bottom bar 19.0(W) × 9.5(T) mm', NOTE),
    ]
    if lower:
        s.append((Vector(((x0+x1)/2, 0, (z0+z1)/2)), 'Wax foundation sheet 3.0 mm thick — lower frames only', NOTE))
    else:
        s.append((Vector(((x0+x1)/2+m(50), 0, z0+m(70))), 'Steel support wires: 3 pcs — NO wax foundation (upper)', NOTE))
    if lower:
        s.append((Vector(((x0+x1)/2+m(50), 0, z0+m(70))), 'Steel support wires: 3 pcs, dia ≈1.5 mm', NOTE))
    s += [
        (Vector((x1-m(10), 0, z1-m(12))), 'Joint: top-bar tenon/notch 14.0 mm + 3.0 mm shoulder cut', NOTE),
        (Vector((x1, 0, z1+m(1))), 'Ear rest 7.94 mm per side — sits on box rabbet/groove', NOTE),
        (Vector(((x0+x1)/2, y1+m(10), z0+m(90))), 'Representative ×10 — frame spacing 35.0 mm c/c (span 315.0 mm)', NOTE),
    ]
    return s

def specs_qe(bb):
    mn, mx, sz = bb; x0,x1,y0,y1,z0,z1 = mn.x,mx.x,mn.y,mx.y,mn.z,mx.z
    return [
        (Vector(((x0+x1)/2, y1, z0)), 'L 504.825 mm — matches box', DIM),
        (Vector((x1, (y0+y1)/2, z0)), 'B/W 412.75 mm — matches box', DIM),
        (Vector((x0, y0, (z0+z1)/2)), 'D/H 12.0 mm — excluder thickness', DIM),
        (Vector(((x0+x1)/2, 0, z1)), 'Grid: 4.2 mm gap, 2.0 mm bar width, 8.0 mm rim', NOTE),
    ]

def specs_upper(bb):
    mn, mx, sz = bb; x0,x1,y0,y1,z0,z1 = mn.x,mx.x,mn.y,mx.y,mn.z,mx.z
    return [
        (Vector(((x0+x1)/2, y1, z0)), 'L 504.825 mm — outer box length', DIM),
        (Vector((x1, (y0+y1)/2, z0)), 'B/W 412.75 mm — outer box width', DIM),
        (Vector((x0, y0, (z0+z1)/2)), 'D/H 244.475 mm — brood box height', DIM),
        (Vector((x0+m(9.5), y1-m(20), z0+m(120))), 'Wall thickness 19.05 mm', NOTE),
        (Vector((x0+m(8), 0, z1)), 'End-wall frame rabbet/groove: 16.0 wide × 12.0 deep mm', NOTE),
        (Vector(((x0+x1)/2, y1, z0)), 'Stack joint: upper box mates on queen excluder / lower assembly', NOTE),
    ]

def specs_inner(bb):
    mn, mx, sz = bb; x0,x1,y0,y1,z0,z1 = mn.x,mx.x,mn.y,mx.y,mn.z,mx.z
    return [
        (Vector(((x0+x1)/2, y1, z0)), 'L 504.825 mm — inner cover length', DIM),
        (Vector((x1, (y0+y1)/2, z0)), 'B/W 412.75 mm — inner cover width', DIM),
        (Vector((x0, y0, (z0+z1)/2)), 'D/H 25.0 mm — board 19.0 + rim 6.0', DIM),
        (Vector(((x0+x1)/2, 0, z1)), 'Central vent/cut opening 120.0(L) × 30.0(W) mm', NOTE),
        (Vector((x0+m(30), y0+m(20), z0+m(20))), 'Rim 22.0 mm wide × 6.0 mm high', NOTE),
    ]

def specs_roof(bb):
    mn, mx, sz = bb; x0,x1,y0,y1,z0,z1 = mn.x,mx.x,mn.y,mx.y,mn.z,mx.z
    return [
        (Vector(((x0+x1)/2, y1, z0)), 'L 540.0 mm — telescoping roof length', DIM),
        (Vector((x1, (y0+y1)/2, z0)), 'B/W 448.0 mm — telescoping roof width', DIM),
        (Vector((x0, y0, (z0+z1)/2)), 'D/H 40.0 mm — overall roof height', DIM),
        (Vector(((x0+x1)/2, 0, z1)), 'Galvanized metal cap thickness 1.0 mm', NOTE),
        (Vector(((x0+x1)/2, y0, z0+m(13))), 'Telescoping skirt/overhang depth 27.0 mm', NOTE),
        (Vector((x1, y1, z0)), 'Overhang clearance vs box: +35.175 mm (L), +35.25 mm (W)', NOTE),
    ]

def specs_clearance(bb):
    return [
        (Vector((0, -m(206.375)+m(20), m(48.7))), 'Bee space / bottom clearance 7.0 mm — frame above box floor', NOTE),
        (Vector((0, 0, m(280.475)+m(10))), 'Frame spacing 35.0 mm c/c — 10 frames = 315.0 mm span', NOTE),
        (Vector((-m(233.36), 0, m(283.475)-m(6))), 'Ear/rabbet joint: 7.94 mm ear rest/side; rabbet 16.0 × 12.0 mm', NOTE),
        (Vector((m(120), m(206.375), m(283.475))), 'Stack joint: queen excluder 12.0 mm between brood boxes', NOTE),
        (Vector((m(120), m(206.375), m(564.95))), 'Top stack: inner cover 25.0 mm + telescoping roof overhang', NOTE),
        (Vector((0, 0, m(160))), 'Inner cavity 466.725(L) × 374.65(W) mm; wall 19.05 mm', NOTE),
        (Vector((-m(260), 0, m(10))), 'Ramp joint: solid wedge 2.0 → 19.0 mm rise, L 90.0 mm, full width', NOTE),
        (Vector((-m(225), 0, m(28))), 'Entrance reducer cut/strip 8.0 × 120.0 × 12.0 mm at 300.0 mm entrance', NOTE),
    ]

spec_builders = {
    'base': specs_base, 'ramp': specs_ramp, 'lower': specs_lower,
    'lower_frame': lambda bb: frame_specs_common(bb, True),
    'qe': specs_qe, 'upper': specs_upper,
    'upper_frame': lambda bb: frame_specs_common(bb, False),
    'inner': specs_inner, 'roof': specs_roof, 'clearance': specs_clearance,
}

# ---------- screen-space label layout ----------
def projection_basis(cam_eval, plane_center):
    M = cam_eval.matrix_world
    right = M.to_3x3() @ Vector((1, 0, 0))
    up = M.to_3x3() @ Vector((0, 1, 0))
    fwd = -(M.to_3x3() @ Vector((0, 0, 1)))
    pc = w2c(scene, cam_eval, plane_center)
    pu = w2c(scene, cam_eval, plane_center + right)
    pv = w2c(scene, cam_eval, plane_center + up)
    du = pu.x - pc.x
    dv = pv.y - pc.y
    return right, up, fwd, pc, du, dv

def world_from_screen(u, v, plane_center, right, up, pc, du, dv):
    return plane_center + right * ((u - pc.x) / du) + up * ((v - pc.y) / dv)

def make_screen_text(name, text, u, v, target_h_px, align, color, cam_eval,
                     plane_center, right, up, pc, du, dv, max_w_frac=0.44):
    pos = world_from_screen(u, v, plane_center, right, up, pc, du, dv)
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = text
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.extrude = 0.0
    cu.size = 1.0
    obj = bpy.data.objects.new(name, cu)
    obj.location = pos
    obj.rotation_euler = cam_eval.matrix_world.to_euler()
    mat = make_mat(name + '_Mat', color, emissive=3.0, alpha=0.0)
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)
    link_col(obj, col_show)
    bpy.context.view_layer.update()
    bb = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    pts = [w2c(scene, cam_eval, p) for p in bb]
    pxh = max((max(p.y for p in pts) - min(p.y for p in pts)) * H, 1e-6)
    pxw = max((max(p.x for p in pts) - min(p.x for p in pts)) * W, 1e-6)
    scale = target_h_px / pxh
    if pxw * scale > max_w_frac * W:
        scale *= (max_w_frac * W) / (pxw * scale)
    cu.size = 1.0 * scale
    return obj, mat

def make_leader(name, anchor, tip, color):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 0.0009
    cu.bevel_resolution = 1
    sp = cu.splines.new('POLY')
    sp.points.add(1)
    sp.points[0].co = (anchor.x, anchor.y, anchor.z, 1.0)
    sp.points[1].co = (tip.x, tip.y, tip.z, 1.0)
    obj = bpy.data.objects.new(name, cu)
    mat = make_mat(name + '_Mat', color, emissive=2.6, alpha=0.0)
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)
    link_col(obj, col_show)
    return obj, mat

def make_anchor_dot(name, anchor, color):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0022, location=anchor)
    o = bpy.context.active_object
    o.name = name
    mat = make_mat(name + '_Mat', color, emissive=2.6, alpha=0.0)
    o.data.materials.append(mat)
    link_col(o, col_show)
    return o, mat

def layout_annotations(key, title, specs, cam_eval, plane_center):
    right, up, fwd, pc, du, dv = projection_basis(cam_eval, plane_center)
    ann = []
    # title / subtitle
    tobj, tmat = make_screen_text('T9_' + key, title, 0.5, 0.955, 44, 'CENTER',
                                  (1.0, 0.97, 0.82, 1.0), cam_eval, plane_center, right, up, pc, du, dv, 0.94)
    ann.append((tobj, tmat))
    sobj, smat = make_screen_text('S9_' + key,
        'L = Length   B/W = Breadth/Width   D/H = Depth/Height   (each dimension displayed >= 1 second)',
        0.5, 0.915, 25, 'CENTER', (0.86, 0.92, 1.0, 1.0), cam_eval, plane_center, right, up, pc, du, dv, 0.94)
    ann.append((sobj, smat))

    # sort labels by anchor screen position for intuitive order
    proj = []
    for idx, (anchor, text, color) in enumerate(specs):
        p = w2c(scene, cam_eval, anchor)
        proj.append((idx, anchor, text, color, p.x, p.y))
    left = [x for x in proj if x[4] < 0.5]
    right_side = [x for x in proj if x[4] >= 0.5]
    left.sort(key=lambda x: -x[5])
    right_side.sort(key=lambda x: -x[5])

    def place(items, u, align):
        n = len(items)
        if n == 0:
            return
        step = min(0.074, 0.74 / n)
        for i, (idx, anchor, text, color, ax, ay) in enumerate(items):
            v = 0.865 - i * step
            obj, mat = make_screen_text('A9_%s_%02d' % (key, idx), text, u, v, 38, align, color,
                                        cam_eval, plane_center, right, up, pc, du, dv, 0.44)
            tip = world_from_screen(u + (0.018 if align == 'LEFT' else -0.018), v,
                                    plane_center, right, up, pc, du, dv)
            lobj, lmat = make_leader('L9_%s_%02d' % (key, idx), anchor, tip, color)
            dobj, dmat = make_anchor_dot('D9_%s_%02d' % (key, idx), anchor, color)
            ann.extend([(obj, mat), (lobj, lmat), (dobj, dmat)])

    place(left, 0.025, 'LEFT')
    place(right_side, 0.975, 'RIGHT')
    return ann

# ---------- timeline ----------
PRESERVE_UNTIL = 580
for o in all_meshes:
    key_hide(o, 1, orig_hide_r.get(o.name, False))
    key_hide(o, PRESERVE_UNTIL, orig_hide_r.get(o.name, False))
    key_hide(o, START - 1, True)

for o in old_dim_objs:
    # v6 original state: dimension objects were visible; preserve through old animation range
    key_hide(o, 1, False)
    key_hide(o, PRESERVE_UNTIL, False)
    key_hide(o, START - 1, True)

annotations = {}
segments = []
frame = START

for g in groups:
    key = g['key']
    bb = world_bbox(g['objs'])
    if not bb:
        bb = (Vector((-0.1,-0.1,0)), Vector((0.1,0.1,0.1)), Vector((0.2,0.2,0.1)))
    mn, mx, sz = bb
    center = (mn + mx) / 2
    seg_start = frame
    seg_end = frame + HOLD + 10
    mid = (seg_start + seg_end) // 2
    segments.append({'key': key, 'title': g['title'], 'start': seg_start, 'end': seg_end,
                     'duration_s': round((seg_end - seg_start + 1) / FPS, 3)})

    # camera framing for this component
    ortho = max(sz.x * 1.2, sz.y * 1.2, sz.z * 1.4, 0.28) * 1.65
    cam.data.ortho_scale = ortho
    cam.data.keyframe_insert(data_path='ortho_scale', frame=seg_start)
    cam.data.keyframe_insert(data_path='ortho_scale', frame=seg_end)
    cam.location = iso_pos(center, sz)
    cam.keyframe_insert(data_path='location', frame=seg_start)
    cam.keyframe_insert(data_path='location', frame=seg_end)
    tgt.location = center
    tgt.keyframe_insert(data_path='location', frame=seg_start)
    tgt.keyframe_insert(data_path='location', frame=seg_end)

    scene.frame_set(mid)
    bpy.context.view_layer.update()
    cam_eval = cam.evaluated_get(bpy.context.evaluated_depsgraph_get())
    cam_fwd = -(cam_eval.matrix_world.to_3x3() @ Vector((0, 0, 1)))
    plane_center = tgt.location - cam_fwd * 0.06

    specs = spec_builders[key](bb)
    ann = layout_annotations(key, g['title'], specs, cam_eval, plane_center)
    annotations[key] = ann

    # component visibility
    showset = {o.name for o in g['objs']}
    for o in all_meshes:
        vis = o.name in showset
        key_hide(o, seg_start, not vis)
        key_hide(o, seg_end, not vis)
        key_hide(o, seg_end + 1, True)

    # annotation visibility + alpha
    for o, mat in ann:
        key_hide(o, START - 1, True)
        key_hide(o, seg_start, False)
        key_hide(o, seg_end, False)
        key_hide(o, seg_end + 1, True)
        key_alpha(mat, START - 1, 0.0)
        key_alpha(mat, seg_start, 0.0)
        key_alpha(mat, seg_start + 5, 1.0)
        key_alpha(mat, seg_end - 5, 1.0)
        key_alpha(mat, seg_end, 0.0)

    frame = seg_end + GAP + 1

END = frame + 5
for o in all_meshes:
    key_hide(o, END + 10, orig_hide_r.get(o.name, False))
    key_hide(o, END + 10, orig_hide_r.get(o.name, False))
for o in old_dim_objs:
    key_hide(o, END + 10, False)

# ---------- world / render ----------
world = scene.world
if world and world.use_nodes:
    bg = world.node_tree.nodes.get('Background')
    if bg:
        bg.inputs[0].default_value = (0.02, 0.028, 0.04, 1)
        bg.inputs[1].default_value = 0.55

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
    scene.render.ffmpeg.constant_rate_factor = 'HIGH'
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

ee = scene.eevee
for attr, val in (('taa_render_samples', 32), ('taa_samples', 32), ('use_gtao', False), ('use_bloom', False)):
    try:
        setattr(ee, attr, val)
    except Exception:
        pass

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

validation = {
    'start': START, 'end': END, 'fps': FPS, 'resolution': [1920, 1080],
    'engine': scene.render.engine, 'hold_frames': HOLD,
    'segments': segments, 'blend': OUT_BLEND, 'mp4': OUT_MP4,
    'annotation_objects': sum(len(v) for v in annotations.values()),
}
print('VALIDATION9:' + json.dumps(validation))
bpy.ops.render.render(animation=True)
print('RENDER9_DONE:' + OUT_MP4)
