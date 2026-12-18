# build_beehive_v2.py - Parametric Langstroth-style hive per user spec
# Units: mm in config, meters in Blender. 1 BU = 1 m.
import bpy, math, os, sys, json
from mathutils import Vector, Matrix

MM = 0.001
def mm(v): return v * MM

CFG = {
    # Boxes
    "box_L": 504.825,
    "box_W": 412.75,
    "box_H": 244.475,
    "wall": 19.05,
    # Frames (deep, Langstroth-style)
    "frame_count": 10,
    "frame_top_bar_L": 482.6,
    "frame_H": 231.775,
    "frame_spacing": 35.0, # center-to-center
    "frame_top_bar_W": 22.0,
    "frame_top_bar_T": 19.0,
    "frame_side_T": 9.5,
    "frame_side_W": 35.0, # depth of side bar
    "frame_bottom_T": 9.5,
    "frame_bottom_W": 19.0,
    "foundation_T": 3.0,
    # Queen excluder
    "qe_L": 504.825,
    "qe_W": 412.75,
    "qe_H": 12.0,
    "qe_bar_spacing": 4.2, # gap
    "qe_bar_w": 2.0,
    # Inner cover
    "inner_L": 504.825,
    "inner_W": 412.75,
    "inner_H": 19.0,
    "inner_vent_L": 120.0,
    "inner_vent_W": 30.0,
    # Roof
    "roof_L": 540.0,
    "roof_W": 448.0,
    "roof_H": 40.0,
    "roof_metal_T": 1.0,
    "roof_skirt": 27.0,
    # Base / bottom board
    "base_L": 558.8,
    "base_W": 412.75,
    "base_deck_T": 19.0,
    "base_cleat_H": 20.0,
    "base_rail_W": 22.0,
    "entrance_W": 300.0,
    "entrance_H": 15.0,
    "landing_L": 50.0,
    "ramp_extra_L": 40.0,          # ramp projects 40 mm beyond the landing
    "ramp_front_H": 2.0,           # solid front lip; top surface rises to deck height
    # Clearances
    "bee_space": 7.0,
}

OUT_DIR = r"D:\Workspace\OpenCode\Beehive_Box"
BUILD_DIR = os.path.join(OUT_DIR, "build")
RENDER_DIR = os.path.join(OUT_DIR, "renders")
WEB_DIR = os.path.join(OUT_DIR, "web")
os.makedirs(BUILD_DIR, exist_ok=True)
os.makedirs(RENDER_DIR, exist_ok=True)
os.makedirs(WEB_DIR, exist_ok=True)

def srgb_to_linear(c):
    def conv(x):
        return x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4
    return (conv(c[0]), conv(c[1]), conv(c[2]), c[3] if len(c)>3 else 1.0)

def clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def ensure_collection(name, parent=None):
    p = parent or bpy.context.scene.collection
    if name in bpy.data.collections:
        col = bpy.data.collections[name]
    else:
        col = bpy.data.collections.new(name)
    if col.name not in p.children:
        try: p.children.link(col)
        except: pass
    return col

def link_obj(obj, col):
    for c in list(obj.users_collection):
        try: c.objects.unlink(obj)
        except: pass
    col.objects.link(obj)
    return obj

def deselect_all():
    bpy.ops.object.select_all(action='DESELECT')

def set_active(obj):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)

def apply_xform(obj, loc=False, rot=True, scale=True):
    deselect_all(); set_active(obj)
    bpy.ops.object.transform_apply(location=loc, rotation=rot, scale=scale)

def set_origin_to_geometry(obj):
    deselect_all(); set_active(obj)
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')

def set_origin_to_base_center(obj):
    set_origin_to_geometry(obj)
    bbox = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    minz = min(v.z for v in bbox)
    cx = sum(v.x for v in bbox)/8
    cy = sum(v.y for v in bbox)/8
    target_world = Vector((cx, cy, minz))
    mw_inv = obj.matrix_world.inverted()
    local_target = mw_inv @ target_world
    obj.data.transform(Matrix.Translation(-local_target))
    obj.location += target_world - (obj.matrix_world @ Vector((0,0,0)))

def shade_smooth(obj):
    deselect_all(); set_active(obj)
    try:
        bpy.ops.object.shade_smooth()
    except: pass
    if obj.data and hasattr(obj.data, "use_auto_smooth"):
        try:
            obj.data.use_auto_smooth = True
            obj.data.auto_smooth_angle = math.radians(40)
        except: pass

def add_bevel(obj, width=0.0015, segments=2):
    mod = obj.modifiers.new("Bevel", 'BEVEL')
    mod.width = width
    mod.segments = segments
    mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(30)
    return mod

def boolean_diff(target, cutter, name="BoolDiff"):
    mod = target.modifiers.new(name, 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = cutter
    mod.solver = 'EXACT'
    deselect_all(); set_active(target)
    bpy.ops.object.modifier_apply(modifier=mod.name)

def make_box(name, size, location=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size[0], size[1], size[2])
    apply_xform(obj, loc=False, rot=True, scale=True)
    return obj

def assign_mat(obj, mat):
    if not obj or not obj.data: return
    if hasattr(obj.data, "materials"):
        if obj.data.materials:
            obj.data.materials[0] = mat
        else:
            obj.data.materials.append(mat)

# ---------------- Materials ----------------
def make_wood_material(name, base_hex, rough=0.6):
    mat = bpy.data.materials.get(name)
    if mat: return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nodes=nt.nodes; links=nt.links; nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial"); out.location=(500,0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location=(200,0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.3
    texcoord = nodes.new("ShaderNodeTexCoord"); texcoord.location=(-1000,0)
    mapping = nodes.new("ShaderNodeMapping"); mapping.location=(-800,0)
    mapping.inputs["Scale"].default_value = (10, 1.5, 1)
    noise = nodes.new("ShaderNodeTexNoise"); noise.location=(-600,120)
    noise.inputs["Scale"].default_value = 12.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.6
    noise.inputs["Distortion"].default_value = 0.25
    noise2 = nodes.new("ShaderNodeTexNoise"); noise2.location=(-600,-120)
    noise2.inputs["Scale"].default_value = 40.0
    noise2.inputs["Detail"].default_value = 6.0
    ramp = nodes.new("ShaderNodeValToRGB"); ramp.location=(-350,140)
    # base color +/- variation
    r,g,b = base_hex
    c1 = srgb_to_linear((min(1,r*1.08), min(1,g*1.08), min(1,b*1.08),1))
    c2 = srgb_to_linear((r*0.92, g*0.92, b*0.92,1))
    c3 = srgb_to_linear((r*0.75, g*0.75, b*0.75,1))
    ramp.color_ramp.elements[0].position=0.2; ramp.color_ramp.elements[0].color=c1
    ramp.color_ramp.elements[1].position=0.8; ramp.color_ramp.elements[1].color=c3
    mid = ramp.color_ramp.elements.new(0.5); mid.color=c2
    mix = nodes.new("ShaderNodeMix"); mix.data_type='RGBA'; mix.blend_type='MULTIPLY'; mix.inputs["Factor"].default_value=0.12; mix.location=(-50,60)
    ramp2 = nodes.new("ShaderNodeValToRGB"); ramp2.location=(-350,-120)
    ramp2.color_ramp.elements[0].color=(0.35,0.35,0.35,1); ramp2.color_ramp.elements[1].color=(0.7,0.7,0.7,1)
    bump = nodes.new("ShaderNodeBump"); bump.location=(0,-200); bump.inputs["Strength"].default_value=0.10; bump.inputs["Distance"].default_value=0.02
    links.new(texcoord.outputs["Object"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise2.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], mix.inputs[6])
    links.new(noise2.outputs["Fac"], ramp2.inputs["Fac"])
    links.new(ramp2.outputs["Color"], mix.inputs[7])
    links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    links.new(noise2.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def make_paint_material(name, base_hex, rough=0.58, stain_strength=0.18):
    """Painted wood with subtle weathering stains/rustiness."""
    mat = bpy.data.materials.get(name)
    if mat: return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nodes=nt.nodes; links=nt.links; nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial"); out.location=(700,0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location=(400,0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.25

    texcoord = nodes.new("ShaderNodeTexCoord"); texcoord.location=(-1200,0)
    mapping = nodes.new("ShaderNodeMapping"); mapping.location=(-1000,0)
    mapping.inputs["Scale"].default_value = (6, 2, 1)

    # base paint color (slightly off-white)
    base = nodes.new("ShaderNodeRGB"); base.location=(-500,220)
    base.outputs[0].default_value = srgb_to_linear((base_hex[0], base_hex[1], base_hex[2], 1))

    # subtle wood grain under paint
    noise = nodes.new("ShaderNodeTexNoise"); noise.location=(-800,60)
    noise.inputs["Scale"].default_value = 14.0
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.5
    rampg = nodes.new("ShaderNodeValToRGB"); rampg.location=(-600,60)
    rampg.color_ramp.elements[0].position = 0.3
    rampg.color_ramp.elements[1].position = 0.7
    rampg.color_ramp.elements[0].color = (0.85,0.85,0.85,1)
    rampg.color_ramp.elements[1].color = (1.0,1.0,1.0,1)
    grain_mix = nodes.new("ShaderNodeMix"); grain_mix.data_type='RGBA'; grain_mix.blend_type='MULTIPLY'
    grain_mix.inputs["Factor"].default_value = 0.12; grain_mix.location=(-250,160)

    # stains/rustiness (brownish patches)
    stain_noise = nodes.new("ShaderNodeTexNoise"); stain_noise.location=(-800,-180)
    stain_noise.inputs["Scale"].default_value = 5.0
    stain_noise.inputs["Detail"].default_value = 8.0
    stain_noise.inputs["Roughness"].default_value = 0.65
    stain_noise.inputs["Distortion"].default_value = 0.4
    stain_ramp = nodes.new("ShaderNodeValToRGB"); stain_ramp.location=(-600,-180)
    stain_ramp.color_ramp.elements[0].position = 0.45
    stain_ramp.color_ramp.elements[1].position = 0.72
    stain_ramp.color_ramp.elements[0].color = (0,0,0,1)
    stain_ramp.color_ramp.elements[1].color = (1,1,1,1)
    stain_color = nodes.new("ShaderNodeRGB"); stain_color.location=(-500,-360)
    stain_color.outputs[0].default_value = srgb_to_linear((0.36,0.24,0.16,1))  # brown/rust stain
    stain_mix = nodes.new("ShaderNodeMix"); stain_mix.data_type='RGBA'; stain_mix.blend_type='MIX'
    stain_mix.inputs["Factor"].default_value = stain_strength; stain_mix.location=(-50,-40)

    # roughness variation
    rough_ramp = nodes.new("ShaderNodeValToRGB"); rough_ramp.location=(-250,-260)
    rough_ramp.color_ramp.elements[0].color = (0.45,0.45,0.45,1)
    rough_ramp.color_ramp.elements[1].color = (0.80,0.80,0.80,1)

    bump = nodes.new("ShaderNodeBump"); bump.location=(150,-220)
    bump.inputs["Strength"].default_value = 0.05
    bump.inputs["Distance"].default_value = 0.015

    links.new(texcoord.outputs["Object"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    links.new(mapping.outputs["Vector"], stain_noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], rampg.inputs["Fac"])
    links.new(base.outputs["Color"], grain_mix.inputs[6])
    links.new(rampg.outputs["Color"], grain_mix.inputs[7])
    links.new(grain_mix.outputs[2], stain_mix.inputs[6])
    links.new(stain_color.outputs["Color"], stain_mix.inputs[7])
    # use stain ramp as factor blended
    stain_factor = nodes.new("ShaderNodeMath"); stain_factor.location=(-250,-140)
    stain_factor.operation = 'MULTIPLY'
    stain_factor.inputs[1].default_value = stain_strength
    links.new(stain_ramp.outputs["Color"], stain_factor.inputs[0])
    links.new(stain_factor.outputs[0], stain_mix.inputs["Factor"])
    links.new(stain_noise.outputs["Fac"], stain_ramp.inputs["Fac"])
    links.new(stain_mix.outputs[2], bsdf.inputs["Base Color"])
    links.new(stain_noise.outputs["Fac"], rough_ramp.inputs["Fac"])
    links.new(rough_ramp.outputs["Color"], bsdf.inputs["Roughness"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def make_metal_material(name="Metal_Galvanized"):
    mat = bpy.data.materials.get(name)
    if mat: return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes=True
    nt=mat.node_tree; nodes=nt.nodes; links=nt.links; nodes.clear()
    out=nodes.new("ShaderNodeOutputMaterial"); out.location=(300,0)
    bsdf=nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location=(0,0)
    bsdf.inputs["Base Color"].default_value = srgb_to_linear((0.78,0.79,0.80,1))
    bsdf.inputs["Metallic"].default_value=0.92
    bsdf.inputs["Roughness"].default_value=0.28
    noise=nodes.new("ShaderNodeTexNoise"); noise.location=(-400,-100); noise.inputs["Scale"].default_value=60
    bump=nodes.new("ShaderNodeBump"); bump.location=(-150,-200); bump.inputs["Strength"].default_value=0.03
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def make_plastic_material(name="Plastic_Dark", color=(0.15,0.14,0.13,1)):
    mat=bpy.data.materials.get(name)
    if mat: return mat
    mat=bpy.data.materials.new(name); mat.use_nodes=True
    bsdf=mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = srgb_to_linear(color)
    bsdf.inputs["Roughness"].default_value=0.35
    bsdf.inputs["Metallic"].default_value=0.0
    return mat

def make_metal_grid_material(name="Metal_Wire"):
    mat=bpy.data.materials.get(name)
    if mat: return mat
    mat=bpy.data.materials.new(name); mat.use_nodes=True
    bsdf=mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = srgb_to_linear((0.82,0.83,0.84,1))
    bsdf.inputs["Metallic"].default_value=1.0
    bsdf.inputs["Roughness"].default_value=0.25
    return mat
# ---------------- Geometry builders ----------------

def make_hive_box(name, L, W, H, wall, col, mat, add_handles=True, add_rabbet=True):
    """Hollow open-top/bottom hive body. Origin at bottom-center."""
    l,w,h,t = mm(L), mm(W), mm(H), mm(wall)
    front = make_box(f"{name}_Front", (l, t, h), (0, -w/2 + t/2, h/2))
    back  = make_box(f"{name}_Back",  (l, t, h), (0,  w/2 - t/2, h/2))
    left  = make_box(f"{name}_Left",  (t, w - 2*t, h), (-l/2 + t/2, 0, h/2))
    right = make_box(f"{name}_Right", (t, w - 2*t, h), ( l/2 - t/2, 0, h/2))
    parts = [front, back, left, right]

    # Finger joint detail (inset, not protruding past outer faces)
    finger_count = 7
    for sx_name, sx in [("L", -l/2), ("R", l/2)]:
        for fy_name, fy in [("F", -w/2), ("B", w/2)]:
            for i in range(finger_count):
                if i % 2 == 0:
                    z0 = (i + 0.5) * (h / finger_count)
                    # small inset notch on corner (within wall thickness, not reaching extreme outer edge)
                    fx = sx + (t*0.35 if sx < 0 else -t*0.35)
                    fy_pos = fy + (t*0.35 if fy < 0 else -t*0.35)
                    notch = make_box(f"{name}_Joint_{sx_name}{fy_name}_{i}", (t*0.50, t*0.50, h/finger_count*0.86), (fx, fy_pos, z0))
                    parts.append(notch)

    # Stacking edge detail: small top rim recess (fit for upper box) and bottom locating lip
    # top edge shallow recess around outer perimeter (visual stacking seat) - cut from top
    rim_h = mm(4.0); rim_d = mm(2.5)
    # top outer chamfer strips (separate small cuts on each wall)
    for target, axis, pos in [(front,'Y', -w/2+t/2),(back,'Y', w/2-t/2)]:
        cut = make_box(f"{name}_TopRim_{axis}{pos}", (l - mm(2), rim_d, rim_h), (0, (-w/2 + rim_d/2) if pos<0 else (w/2 - rim_d/2), h - rim_h/2))
        boolean_diff(target, cut, "TopRim")
        bpy.data.objects.remove(cut, do_unlink=True)
    for target, sx in [(left,-l/2),(right,l/2)]:
        cut = make_box(f"{name}_TopRimX_{sx}", (rim_d, w - 2*t - mm(2), rim_h), ((-l/2 + rim_d/2) if sx<0 else (l/2 - rim_d/2), 0, h - rim_h/2))
        boolean_diff(target, cut, "TopRimX")
        bpy.data.objects.remove(cut, do_unlink=True)
    # bottom locating chamfer (small) to suggest stacking fit
    bot_h = mm(3.0); bot_d = mm(2.0)
    for target, pos in [(front,-w/2+t/2),(back,w/2-t/2)]:
        cut = make_box(f"{name}_BotRim_{pos}", (l - mm(2), bot_d, bot_h), (0, (-w/2 + bot_d/2) if pos<0 else (w/2 - bot_d/2), bot_h/2))
        boolean_diff(target, cut, "BotRim")
        bpy.data.objects.remove(cut, do_unlink=True)
    for target, sx in [(left,-l/2),(right,l/2)]:
        cut = make_box(f"{name}_BotRimX_{sx}", (bot_d, w - 2*t - mm(2), bot_h), ((-l/2 + bot_d/2) if sx<0 else (l/2 - bot_d/2), 0, bot_h/2))
        boolean_diff(target, cut, "BotRimX")
        bpy.data.objects.remove(cut, do_unlink=True)

    # Frame rest rabbet on LEFT/RIGHT end walls (frame top bar runs along X; ears rest on end walls).
    # Cut a notch from the inner-top edge of end walls so ears have a shelf.
    if add_rabbet:
        rab_w = mm(16.0)  # how far rabbet extends into wall from inner face (shelf width for ear)
        rab_h = mm(12.0)  # rabbet depth down from top
        rab_z = h - rab_h/2
        # cutters remove inner-top corner of left/right walls
        for side, sx, target in [("L", -l/2, left), ("R", l/2, right)]:
            # cut on inner side of end wall: inner face is at sx + t (for left) or sx - t (for right)
            cx = sx + (t - rab_w/2) if sx < 0 else sx - (t - rab_w/2)
            cutter = make_box(f"{name}_RabbetCut_{side}", (rab_w, w - 2*t + mm(0.2), rab_h + mm(0.2)), (cx, 0, rab_z))
            boolean_diff(target, cutter, f"Rabbet_{side}")
            bpy.data.objects.remove(cutter, do_unlink=True)

    # Recessed handholds on left/right outer walls (shallow, do not pass through wall)
    if add_handles:
        hw = mm(100.0); hh = mm(22.0); hd = mm(8.0)  # shallow recess
        zc = h - mm(45.0)
        for side, sx, target in [("L", -l/2, left), ("R", l/2, right)]:
            # cutter positioned so it only bites into outer face, not through inner face
            cx = sx + (hd/2) if sx < 0 else sx - (hd/2)
            cutter = make_box(f"{name}_Hand_{side}", (hd, hw, hh), (cx, 0, zc))
            boolean_diff(target, cutter, "HandCut")
            bpy.data.objects.remove(cutter, do_unlink=True)
            # finger relief (smaller, also shallow)
            cx2 = sx + (hd*0.35) if sx < 0 else sx - (hd*0.35)
            cutter2 = make_box(f"{name}_Hand2_{side}", (hd*0.7, hw-mm(20), mm(7)), (cx2, 0, zc - hh/2 + mm(3)))
            boolean_diff(target, cutter2, "HandCut2")
            bpy.data.objects.remove(cutter2, do_unlink=True)

    deselect_all()
    for p in parts:
        if p.name in bpy.data.objects:
            p.select_set(True)
    bpy.context.view_layer.objects.active = front
    bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    set_origin_to_base_center(obj)
    add_bevel(obj, width=0.0012, segments=2)
    shade_smooth(obj)
    assign_mat(obj, mat)
    link_obj(obj, col)
    return obj

def make_frame(index, col, wood_mat, found_mat, name_prefix="Frame", include_foundation=True):
    """Single deep Langstroth-style frame. Origin at center-bottom of frame.
    Top bar runs along X (length of hive) so ears rest on rabbets on front/back walls.
    Frames are spaced along Y (width of hive).
    Spec: top bar length 482.6mm, overall frame height 231.775mm."""
    name = f"{name_prefix}_{index+1:02d}"
    top_L = mm(CFG["frame_top_bar_L"])  # 482.6mm along X
    H = mm(CFG["frame_H"])
    # Visual proportions tuned to reference: thinner top bar, thicker side bars
    topW = mm(22.0)    # depth of top bar (along Y)
    topT = mm(10.0)    # thinner top bar thickness Z
    sideT = mm(10.0)   # thickness along Y (visible edge)
    sideW = mm(35.0)   # side bar depth along X (matches spec)
    botT = mm(10.0)
    botW = mm(15.0)
    foundT = mm(CFG["foundation_T"])

    # Top bar (long along X). Ears extend beyond side bars. Continuous (no center break).
    top = make_box(f"{name}_TopBar", (top_L, topW, topT), (0,0, H - topT/2))

    # Side bars hang down; inset from top bar ends to leave ears
    inner_x = top_L/2 - mm(12)  # ear inset
    side_h = H - topT
    side_l = make_box(f"{name}_SideL", (sideW, sideT, side_h), (-inner_x + sideW/2, 0, side_h/2))
    side_r = make_box(f"{name}_SideR", (sideW, sideT, side_h), ( inner_x - sideW/2, 0, side_h/2))

    # Top bar pierces into side bars (tenon-like notch at top of side bars) - small cut, not to edge
    for side, sx in [("L", -inner_x + sideW/2), ("R", inner_x - sideW/2)]:
        notch = make_box(f"{name}_Tenon_{side}", (mm(14), sideT+mm(1), topT+mm(1)), (sx, 0, H-topT/2))
        # cut side bar to receive top bar visually
        # (side bars already below top bar; add a small shoulder cut for realism)
        shoulder = make_box(f"{name}_Shoulder_{side}", (sideW+mm(1), sideT+mm(1), mm(3)), (sx, 0, side_h - mm(1.5)))
        # don't cut through; just a small detail notch on inner face
    # add small inner shoulder detail blocks (not reaching outer edge)
    shoulder_l = make_box(f"{name}_ShoulderL", (mm(6), sideT, mm(6)), (-inner_x + sideW - mm(3), 0, side_h - mm(3)))
    shoulder_r = make_box(f"{name}_ShoulderR", (mm(6), sideT, mm(6)), ( inner_x - sideW + mm(3), 0, side_h - mm(3)))
    # these are small internal detail blocks; keep inside frame bounds

    # Bottom bar
    bot = make_box(f"{name}_BottomBar", ((inner_x*2 - sideW), botT, botW), (0,0, botW/2))
    # split bottom bar look (two thin rails) - small gap
    gap = make_box(f"{name}_BottomGap", ((inner_x*2 - sideW - mm(20)), mm(2.5), botW+mm(2)), (0,0, botW/2))
    boolean_diff(bot, gap, "BottomGap")
    bpy.data.objects.remove(gap, do_unlink=True)

    # 3 steel wires through side bars to hold wax/foundation sheet
    wires = []
    wire_zs = [side_h*0.25, side_h*0.5, side_h*0.75]
    wire_len = (inner_x*2 - sideW) - mm(4)
    for wi, wz in enumerate(wire_zs):
        bpy.ops.mesh.primitive_cylinder_add(radius=mm(0.8), depth=wire_len, location=(0,0,wz))
        w = bpy.context.active_object
        w.name = f"{name}_Wire_{wi+1}"
        w.rotation_euler = (0, math.radians(90), 0)  # along X
        # small holes in side bars (visual) - don't cut through outer edge; just shallow recess
        wires.append(w)

    # Foundation/wax sheet (removable) - sits in central space
    found = None
    if include_foundation:
        found_h = side_h - botW - mm(10)
        found_l = (inner_x*2 - sideW - mm(10))
        found = make_box(f"{name}_Foundation", (found_l, foundT, found_h), (0,0, botW + found_h/2 + mm(4)))

    # join wooden parts
    deselect_all()
    for p in [top, side_l, side_r, bot, shoulder_l, shoulder_r]: p.select_set(True)
    bpy.context.view_layer.objects.active = top
    bpy.ops.object.join()
    frame = bpy.context.active_object
    frame.name = name
    set_origin_to_base_center(frame)
    add_bevel(frame, width=0.0008, segments=2)
    shade_smooth(frame)
    assign_mat(frame, wood_mat)
    link_obj(frame, col)

    # foundation as separate child object (removable)
    if found is not None:
        found.name = f"{name}_Foundation"
        set_origin_to_base_center(found)
        assign_mat(found, found_mat)
        link_obj(found, col)
        found.parent = frame
        found.matrix_parent_inverse = frame.matrix_world.inverted()

    # wires as children
    for w in wires:
        assign_mat(w, None)
        # give wire metal material
        wire_mat = bpy.data.materials.get("Metal_Wire") or make_metal_grid_material("Metal_Wire")
        assign_mat(w, wire_mat)
        link_obj(w, col)
        w.parent = frame
        w.matrix_parent_inverse = frame.matrix_world.inverted()

    return frame, found
def make_bottom_board(col, wood_mat):
    name = "Base_BottomBoard"
    L = mm(CFG["base_L"]); W = mm(CFG["base_W"])
    deck_t = mm(CFG["base_deck_T"])
    cleat_h = mm(CFG["base_cleat_H"])
    rail_w = mm(CFG["base_rail_W"])
    boxL = mm(CFG["box_L"]); boxW = mm(CFG["box_W"])
    # Deck (full base footprint). Centered on hive X/Y but longer in +X? landing at front (-X)
    deck = make_box(f"{name}_Deck", (L, W, deck_t), (-(L-boxL)/2 + 0, 0, deck_t/2))
    # actually center deck so that rear aligns with box rear: box spans [-boxL/2, boxL/2]
    # base is longer by landing_L in front: shift deck by -landing/2
    landing_L = mm(CFG["landing_L"])
    deck.location.x = -landing_L/2

    # Side rails on top of deck (support hive body)
    rail_h = deck_t + cleat_h
    rail_l = make_box(f"{name}_RailL", (boxL, rail_w, rail_h), (0, -boxW/2 + rail_w/2, rail_h/2))
    rail_r = make_box(f"{name}_RailR", (boxL, rail_w, rail_h), (0,  boxW/2 - rail_w/2, rail_h/2))
    # back cleat
    back = make_box(f"{name}_BackCleat", (rail_w, boxW - 2*rail_w, rail_h), (boxL/2 - rail_w/2, 0, rail_h/2))
    # front entrance posts
    ent_w = mm(CFG["entrance_W"])
    post_w = (boxW - 2*rail_w - ent_w) / 2
    parts = [deck, rail_l, rail_r, back]
    if post_w > 0:
        fl = make_box(f"{name}_FrontPostL", (rail_w, post_w, rail_h), (-boxL/2 + rail_w/2, -ent_w/2 - post_w/2, rail_h/2))
        fr = make_box(f"{name}_FrontPostR", (rail_w, post_w, rail_h), (-boxL/2 + rail_w/2,  ent_w/2 + post_w/2, rail_h/2))
        parts += [fl, fr]
    # entrance reducer strip (small detail)
    reducer = make_box(f"{name}_EntranceReducer", (mm(8), mm(120), mm(12)), (-boxL/2 + rail_w + mm(4), 0, deck_t + mm(6)))
    parts.append(reducer)

    deselect_all()
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = deck
    bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    set_origin_to_base_center(obj)
    add_bevel(obj, width=0.001, segments=2)
    shade_smooth(obj)
    assign_mat(obj, wood_mat)
    link_obj(obj, col)

    # Ramp/landing slope at entrance: solid wedge block, not a thin sheet.
    # Bottom is flat on the ground plane; top rises from a small front lip
    # to the deck top edge, so the whole block is filled underneath.
    ramp_L = mm(CFG["landing_L"] + CFG["ramp_extra_L"])
    ramp_W = W  # full width of the base
    ramp_H = deck_t
    front_h = mm(CFG["ramp_front_H"])
    x0, x1 = -ramp_L/2, ramp_L/2
    y0, y1 = -ramp_W/2, ramp_W/2
    z0, zf, z1 = -ramp_H/2, -ramp_H/2 + front_h, ramp_H/2
    verts = [
        (x0,y0,z0), (x1,y0,z0), (x1,y1,z0), (x0,y1,z0),
        (x0,y0,zf), (x1,y0,z1), (x1,y1,z1), (x0,y1,zf),
    ]
    faces = [
        (0,3,2,1),  # flat bottom
        (0,4,7,3),  # vertical front face
        (1,2,6,5),  # vertical rear face, full deck height
        (0,1,5,4),  # left side
        (3,7,6,2),  # right side
        (4,5,6,7),  # sloping top surface
    ]
    mesh = bpy.data.meshes.new("Base_EntranceRamp_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    try:
        import bmesh
        bm = bmesh.new(); bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh); bm.free()
    except Exception:
        pass
    ramp = bpy.data.objects.new("Base_EntranceRamp", mesh)
    col.objects.link(ramp)
    ramp.location = (-boxL/2 - ramp_L/2 + mm(2), 0, ramp_H/2)
    set_origin_to_geometry(ramp)
    # No bevel here: keep the full-height rear edge and the solid front face exact.
    shade_smooth(ramp)
    assign_mat(ramp, wood_mat)
    link_obj(ramp, col)
    ramp.parent = obj
    ramp.matrix_parent_inverse = obj.matrix_world.inverted()
    return obj

def make_queen_excluder(col, frame_mat, wire_mat):
    name = "QueenExcluder"
    L = mm(CFG["qe_L"]); W = mm(CFG["qe_W"]); H = mm(CFG["qe_H"])
    t = mm(8.0)  # rim thickness
    # outer rim
    front = make_box(f"{name}_F", (L, t, H), (0, -W/2 + t/2, H/2))
    back  = make_box(f"{name}_B", (L, t, H), (0,  W/2 - t/2, H/2))
    left  = make_box(f"{name}_L", (t, W-2*t, H), (-L/2+t/2, 0, H/2))
    right = make_box(f"{name}_R", (t, W-2*t, H), ( L/2-t/2, 0, H/2))
    parts = [front,back,left,right]
    deselect_all()
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = front
    bpy.ops.object.join()
    rim = bpy.context.active_object
    rim.name = name
    set_origin_to_base_center(rim)
    add_bevel(rim, width=0.0008, segments=1)
    shade_smooth(rim)
    assign_mat(rim, frame_mat)
    link_obj(rim, col)

    # grid bars (parallel along Y, spaced along X)
    gap = mm(CFG["qe_bar_spacing"])
    bar_w = mm(CFG["qe_bar_w"])
    innerL = L - 2*t - mm(6)
    innerW = W - 2*t - mm(4)
    count = int(innerL / (gap + bar_w))
    # center bars
    total = count * bar_w + (count-1)*gap
    start_x = -total/2 + bar_w/2
    bars = []
    for i in range(count):
        x = start_x + i*(bar_w+gap)
        b = make_box(f"{name}_Bar_{i}", (bar_w, innerW, mm(3.0)), (x,0,H/2))
        bars.append(b)
    # also a few cross supports
    for y in [-innerW/3, 0, innerW/3]:
        s = make_box(f"{name}_Support_{y}", (innerL, mm(3.0), mm(2.0)), (0, y, H/2 - mm(1)))
        bars.append(s)
    deselect_all()
    for b in bars: b.select_set(True)
    bpy.context.view_layer.objects.active = bars[0]
    bpy.ops.object.join()
    grid = bpy.context.active_object
    grid.name = f"{name}_Grid"
    set_origin_to_base_center(grid)
    assign_mat(grid, wire_mat)
    link_obj(grid, col)
    grid.parent = rim
    grid.matrix_parent_inverse = rim.matrix_world.inverted()
    return rim, grid

def make_inner_cover(col, mat):
    name = "InnerCover"
    L=mm(CFG["inner_L"]); W=mm(CFG["inner_W"]); H=mm(CFG["inner_H"])
    board = make_box(f"{name}_Board", (L, W, H), (0,0,H/2))
    # central vent opening
    vL=mm(CFG["inner_vent_L"]); vW=mm(CFG["inner_vent_W"])
    cutter = make_box(f"{name}_VentCut", (vL, vW, H*2), (0,0,H/2))
    boolean_diff(board, cutter, "Vent")
    bpy.data.objects.remove(cutter, do_unlink=True)
    # small rim strips on top
    rim_h = mm(6)
    rim_t = mm(12)
    rf = make_box(f"{name}_RimF", (L-mm(10), rim_t, rim_h), (0, -W/2 + mm(20), H + rim_h/2))
    rb = make_box(f"{name}_RimB", (L-mm(10), rim_t, rim_h), (0,  W/2 - mm(20), H + rim_h/2))
    deselect_all()
    for p in [board, rf, rb]: p.select_set(True)
    bpy.context.view_layer.objects.active = board
    bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    set_origin_to_base_center(obj)
    add_bevel(obj, width=0.001, segments=2)
    shade_smooth(obj)
    assign_mat(obj, mat)
    link_obj(obj, col)
    return obj

def make_roof(col, wood_mat, metal_mat):
    name = "Roof_Telescoping"
    L=mm(CFG["roof_L"]); W=mm(CFG["roof_W"]); H=mm(CFG["roof_H"])  # overall depth 40mm
    skirt = mm(CFG["roof_skirt"])  # 27mm
    top_t = mm(12.0)
    metal_t = mm(CFG["roof_metal_T"])
    # wooden top panel: occupies top portion
    top = make_box(f"{name}_Top", (L, W, top_t), (0,0,H-top_t/2))
    # skirt boards hang down from underside of top panel
    skirt_h = H - top_t  # 28mm
    sf = make_box(f"{name}_SkirtF", (L, mm(12), skirt_h), (0, -W/2+mm(6), skirt_h/2))
    sb = make_box(f"{name}_SkirtB", (L, mm(12), skirt_h), (0,  W/2-mm(6), skirt_h/2))
    sl = make_box(f"{name}_SkirtL", (mm(12), W-mm(24), skirt_h), (-L/2+mm(6), 0, skirt_h/2))
    sr = make_box(f"{name}_SkirtR", (mm(12), W-mm(24), skirt_h), ( L/2-mm(6), 0, skirt_h/2))
    deselect_all()
    for p in [top,sf,sb,sl,sr]: p.select_set(True)
    bpy.context.view_layer.objects.active = top
    bpy.ops.object.join()
    wood = bpy.context.active_object
    wood.name = f"{name}_Wood"
    set_origin_to_base_center(wood)
    add_bevel(wood, width=0.0012, segments=2)
    shade_smooth(wood)
    assign_mat(wood, wood_mat)
    link_obj(wood, col)

    # metal cap (flush on top) - total depth stays 40mm (wood) + 1mm metal = 41mm? 
    # Spec says overall depth 40mm; make metal cap replace top 1mm visually by placing at H-metal_t/2 to H
    cap = make_box(f"{name}_MetalCap", (L+mm(4), W+mm(4), metal_t), (0,0,H - metal_t/2))
    # drip edges
    drip_f = make_box(f"{name}_DripF", (L+mm(4), mm(6), mm(10)), (0, -(W+mm(4))/2 + mm(3), H-mm(10)))
    drip_b = make_box(f"{name}_DripB", (L+mm(4), mm(6), mm(10)), (0,  (W+mm(4))/2 - mm(3), H-mm(10)))
    drip_l = make_box(f"{name}_DripL", (mm(6), W+mm(4), mm(10)), (-(L+mm(4))/2 + mm(3), 0, H-mm(10)))
    drip_r = make_box(f"{name}_DripR", (mm(6), W+mm(4), mm(10)), ( (L+mm(4))/2 - mm(3), 0, H-mm(10)))
    deselect_all()
    for p in [cap,drip_f,drip_b,drip_l,drip_r]: p.select_set(True)
    bpy.context.view_layer.objects.active = cap
    bpy.ops.object.join()
    metal = bpy.context.active_object
    metal.name = f"{name}_Metal"
    set_origin_to_base_center(metal)
    add_bevel(metal, width=0.0008, segments=1)
    shade_smooth(metal)
    assign_mat(metal, metal_mat)
    link_obj(metal, col)
    metal.parent = wood
    metal.matrix_parent_inverse = wood.matrix_world.inverted()
    return wood, metal

# ---------------- Labels / Dimensions ----------------
def make_text_label(name, text, location, size=0.018, color=(0.98,0.95,0.75,1), align='CENTER'):
    txt_data = bpy.data.curves.new(name=name+"_Curve", type='FONT')
    txt_data.body = text
    txt_data.align_x = align
    txt_data.size = size
    txt_data.extrude = 0.0008
    obj = bpy.data.objects.new(name, txt_data)
    obj.location = Vector(location)
    mat = bpy.data.materials.new(name+"_Mat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = srgb_to_linear(color)
    bsdf.inputs["Roughness"].default_value = 0.4
    bsdf.inputs["Emission Color"].default_value = srgb_to_linear(color)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 1.2
    obj.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(obj)
    return obj

def make_dim_line(name, start, end, label, col, label_offset=(0,0,0.02), color=(0.95,0.90,0.55,1)):
    # line as thin cylinder
    start=Vector(start); end=Vector(end)
    mid = (start+end)/2
    length = (end-start).length
    if length < 1e-6: return None, None
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0012, depth=length, location=mid)
    cyl = bpy.context.active_object
    cyl.name = name+"_Line"
    # orient along vector
    up = Vector((0,0,1))
    direction = (end-start).normalized()
    rot = up.rotation_difference(direction).to_euler()
    cyl.rotation_euler = rot
    mat = bpy.data.materials.new(name+"_LineMat")
    mat.use_nodes=True
    bsdf=mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = srgb_to_linear(color)
    bsdf.inputs["Emission Color"].default_value = srgb_to_linear(color)
    if "Emission Strength" in bsdf.inputs: bsdf.inputs["Emission Strength"].default_value = 1.0
    cyl.data.materials.append(mat)
    link_obj(cyl, col)
    # end ticks
    for i,p in enumerate([start,end]):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0012, depth=0.016, location=p)
        tick=bpy.context.active_object; tick.name=f"{name}_Tick{i}"
        # make tick perpendicular-ish (small cross)
        tick.rotation_euler = rot
        tick.data.materials.append(mat)
        link_obj(tick, col)
        tick.parent=cyl; tick.matrix_parent_inverse=cyl.matrix_world.inverted()
    # label
    txt = make_text_label(name+"_Lbl", label, mid + Vector(label_offset), size=0.014, color=color)
    link_obj(txt, col)
    txt.parent = cyl
    txt.matrix_parent_inverse = cyl.matrix_world.inverted()
    return cyl, txt

def add_dimensions(col, parts, positions):
    """Add dimension labels for key components."""
    dim_col = ensure_collection("Dimensions", col)
    labels = []
    Bx, By, Bz = CFG["box_L"], CFG["box_W"], CFG["box_H"]
    # Lower brood box dims
    z0 = positions["LowerBox"][2]
    # length (X)
    l = make_dim_line("Dim_Lower_L", (-mm(Bx)/2, -mm(By)/2-mm(30), z0), (mm(Bx)/2, -mm(By)/2-mm(30), z0), f"L {Bx} mm", dim_col, (0,0,-0.02))
    w = make_dim_line("Dim_Lower_W", (mm(Bx)/2+mm(30), -mm(By)/2, z0), (mm(Bx)/2+mm(30), mm(By)/2, z0), f"W {By} mm", dim_col, (0.02,0,0))
    h = make_dim_line("Dim_Lower_H", (-mm(Bx)/2-mm(30), mm(By)/2, z0), (-mm(Bx)/2-mm(30), mm(By)/2, z0+mm(Bz)), f"H {Bz} mm", dim_col, (-0.03,0,0))
    # wall thickness
    wt = make_dim_line("Dim_Wall", (-mm(Bx)/2, mm(By)/2-mm(CFG["wall"])/2, z0+mm(Bz)+mm(15)), (-mm(Bx)/2+mm(CFG["wall"]), mm(By)/2-mm(CFG["wall"])/2, z0+mm(Bz)+mm(15)), f"Wall {CFG['wall']} mm", dim_col, (0,0,0.015))
    # frame spacing (along Y)
    fz = positions["FramesBaseZ"] + mm(CFG["frame_H"]) + mm(10)
    fy0 = - (CFG["frame_count"]-1)*mm(CFG["frame_spacing"])/2
    fs = make_dim_line("Dim_FrameSpacing", (0, fy0, fz), (0, fy0+mm(CFG["frame_spacing"]), fz), f"Frame spacing {CFG['frame_spacing']} mm c/c", dim_col, (0,0.03,0.015))
    # frame size
    fr = make_dim_line("Dim_FrameH", (mm(Bx)/2+mm(60), 0, positions["FramesBaseZ"]), (mm(Bx)/2+mm(60), 0, positions["FramesBaseZ"]+mm(CFG["frame_H"])), f"Frame H {CFG['frame_H']} mm", dim_col, (0.03,0,0))
    frl = make_dim_line("Dim_FrameL", (-mm(CFG["frame_top_bar_L"])/2, -mm(By)/2-mm(60), positions["FramesBaseZ"]+mm(CFG["frame_H"])), (mm(CFG["frame_top_bar_L"])/2, -mm(By)/2-mm(60), positions["FramesBaseZ"]+mm(CFG["frame_H"])), f"Top bar {CFG['frame_top_bar_L']} mm", dim_col, (0,0,0.015))
    # roof
    rz = positions["RoofZ"]
    rl = make_dim_line("Dim_RoofL", (-mm(CFG["roof_L"])/2, -mm(CFG["roof_W"])/2-mm(30), rz+mm(CFG["roof_H"])), (mm(CFG["roof_L"])/2, -mm(CFG["roof_W"])/2-mm(30), rz+mm(CFG["roof_H"])), f"Roof L {CFG['roof_L']} mm", dim_col, (0,0,0.02))
    rw = make_dim_line("Dim_RoofW", (mm(CFG["roof_L"])/2+mm(30), -mm(CFG["roof_W"])/2, rz+mm(CFG["roof_H"])), (mm(CFG["roof_L"])/2+mm(30), mm(CFG["roof_W"])/2, rz+mm(CFG["roof_H"])), f"Roof W {CFG['roof_W']} mm", dim_col, (0.02,0,0))
    # base
    bz = 0
    bl = make_dim_line("Dim_BaseL", (-mm(CFG["base_L"])/2 - mm(CFG["landing_L"])/2, mm(CFG["base_W"])/2+mm(30), bz), (mm(CFG["base_L"])/2 - mm(CFG["landing_L"])/2, mm(CFG["base_W"])/2+mm(30), bz), f"Base L {CFG['base_L']} mm", dim_col, (0,0,-0.02))
    # clearance label
    clr = make_text_label("Lbl_Clearance", f"Bee space ~{CFG['bee_space']} mm (design clearance)", (0, -mm(By)/2-mm(90), z0+mm(Bz)+mm(40)), size=0.016, color=(0.98,0.95,0.75,1))
    link_obj(clr, dim_col)

    # component labels
    comp_labels = [
        ("Lbl_Roof","Telescoping Metal Roof",(0,0,positions["RoofZ"]+mm(CFG["roof_H"])+mm(25))),
        ("Lbl_Inner","Inner Cover (ventilated)",(0,0,positions["InnerZ"]+mm(CFG["inner_H"])+mm(20))),
        ("Lbl_Upper","Upper Hive Box",(0,0,positions["UpperBox"][2]+mm(CFG["box_H"])+mm(15))),
        ("Lbl_QE","Queen Excluder",(0,0,positions["QEZ"]+mm(CFG["qe_H"])+mm(15))),
        ("Lbl_Lower","Lower Brood Box",(0,0,positions["LowerBox"][2]+mm(CFG["box_H"])+mm(15))),
        ("Lbl_Base","Bottom Board / Base",(0,0,mm(5))),
        ("Lbl_Frames","Removable Frames (x10)",(mm(120),0,positions["FramesBaseZ"]+mm(CFG["frame_H"]/2))),
    ]
    for nm, txt, loc in comp_labels:
        t = make_text_label(nm, txt, loc, size=0.018, color=(0.98,0.95,0.75,1))
        link_obj(t, dim_col)
    return dim_col

# ---------------- Scene build ----------------

def build_scene():
    clean_scene()
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = 'MILLIMETERS'
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 570

    # Collections
    col_root = ensure_collection("Beehive")
    col_base = ensure_collection("Base", col_root)
    col_lower = ensure_collection("LowerBroodBox", col_root)
    col_frames = ensure_collection("Frames", col_root)
    col_qe = ensure_collection("QueenExcluder", col_root)
    col_upper = ensure_collection("UpperHiveBox", col_root)
    col_inner = ensure_collection("InnerCover", col_root)
    col_roof = ensure_collection("Roof", col_root)
    col_studio = ensure_collection("Studio")

    # Materials
    white = make_wood_material("Paint_White", (0.90,0.89,0.86), rough=0.55)
    blue = make_wood_material("Paint_Blue", (0.20,0.38,0.68), rough=0.55)
    yellow = make_wood_material("Paint_Yellow", (0.92,0.74,0.18), rough=0.55)
    # Darker realistic brown for internal frames
    wood_frame = make_wood_material("Wood_Frame_Dark", (0.42,0.28,0.16), rough=0.62)
    # Exterior wood painted off-white with subtle stains/rustiness
    wood_ext_white = make_paint_material("Paint_White_Exterior", (0.86,0.84,0.80), rough=0.62, stain_strength=0.22)
    metal = make_metal_material("Metal_Galvanized")
    found_mat = make_plastic_material("Foundation_Wax", (0.82,0.68,0.28,1))
    wire_mat = make_metal_grid_material("Metal_Wire")

    # Base (exterior wood painted white)
    base = make_bottom_board(col_base, wood_ext_white)
    base_z = 0.0
    base.location = (0,0,base_z)

    # Lower brood box (blue)
    lower = make_hive_box("LowerBroodBox", CFG["box_L"], CFG["box_W"], CFG["box_H"], CFG["wall"], col_lower, blue, add_handles=True, add_rabbet=True)
    lower_z = mm(CFG["base_deck_T"] + CFG["base_cleat_H"])  # sits on rails
    lower.location = (0,0,lower_z)

    # Frames inside lower box (with wax/foundation sheets)
    frames = []
    frame_count = CFG["frame_count"]
    spacing = mm(CFG["frame_spacing"])
    box_h = mm(CFG["box_H"])
    frame_h = mm(CFG["frame_H"])
    frame_top_z = lower_z + box_h - mm(3)  # top surface of top bar
    frame_base_z = frame_top_z - frame_h
    min_base = lower_z + mm(CFG["bee_space"])
    if frame_base_z < min_base:
        frame_base_z = min_base
        frame_top_z = frame_base_z + frame_h
    for i in range(frame_count):
        fr, found = make_frame(i, col_frames, wood_frame, found_mat, name_prefix="Frame_Lower", include_foundation=True)
        # Frames spaced along Y (width). Top bar runs along X and rests on front/back rabbets.
        y = - (frame_count-1)*spacing/2 + i*spacing
        fr.location = Vector((0, y, frame_base_z))
        frames.append((fr, found))

    # Queen excluder sits on top of lower box
    qe_z = lower_z + box_h
    qe, qe_grid = make_queen_excluder(col_qe, wood_ext_white, wire_mat)
    qe.location = (0,0,qe_z)

    # Upper hive box (yellow) sits on queen excluder
    upper = make_hive_box("UpperHiveBox", CFG["box_L"], CFG["box_W"], CFG["box_H"], CFG["wall"], col_upper, yellow, add_handles=True, add_rabbet=True)
    upper_z = qe_z + mm(CFG["qe_H"])
    upper.location = (0,0,upper_z)

    # Frames inside upper box (NO wax sheets, only 3 steel wires)
    frames_upper = []
    frame_top_z_u = upper_z + box_h - mm(3)
    frame_base_z_u = frame_top_z_u - frame_h
    min_base_u = upper_z + mm(CFG["bee_space"])
    if frame_base_z_u < min_base_u:
        frame_base_z_u = min_base_u
    for i in range(frame_count):
        fr, found = make_frame(i, col_frames, wood_frame, found_mat, name_prefix="Frame_Upper", include_foundation=False)
        y = - (frame_count-1)*spacing/2 + i*spacing
        fr.location = Vector((0, y, frame_base_z_u))
        frames_upper.append((fr, found))

    # Inner cover
    inner = make_inner_cover(col_inner, white)
    inner_z = upper_z + box_h
    inner.location = (0,0,inner_z)

    # Roof (exterior wood painted white)
    roof_wood, roof_metal = make_roof(col_roof, wood_ext_white, metal)
    roof_z = inner_z + mm(CFG["inner_H"]) + mm(6)  # rim sits on inner cover
    roof_wood.location = (0,0,roof_z)

    # No ground plane (floating in air). Add subtle shadow catcher? skip for clean float.

    positions = {
        "BaseZ": base_z,
        "LowerBox": (0,0,lower_z),
        "UpperBox": (0,0,upper_z),
        "FramesBaseZ": frame_base_z,
        "FramesUpperBaseZ": frame_base_z_u,
        "QEZ": qe_z,
        "InnerZ": inner_z,
        "RoofZ": roof_z,
    }
    parts = {
        "base": base, "lower": lower, "upper": upper,
        "frames": frames, "frames_upper": frames_upper, "qe": qe, "qe_grid": qe_grid,
        "inner": inner, "roof": roof_wood, "roof_metal": roof_metal,
    }
    return scene, col_root, col_studio, parts, positions

def setup_world():
    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        # neutral mid-grey to expose model clearly
        bg.inputs["Color"].default_value = srgb_to_linear((0.38,0.40,0.43,1))
        bg.inputs["Strength"].default_value = 1.0
    return world

def setup_lighting(col_studio):
    def area(name, loc, energy, size, color, rot):
        bpy.ops.object.light_add(type='AREA', location=loc)
        l=bpy.context.active_object; l.name=name
        l.data.energy=energy; l.data.size=size; l.data.color=color
        l.rotation_euler=rot
        link_obj(l,col_studio); return l
    key = area("Key",(1.5,-1.8,2.2), 220, 1.8, (1.0,0.96,0.90), (math.radians(50),0,math.radians(35)))
    fill= area("Fill",(-1.8,-1.0,1.6), 80, 2.2, (0.90,0.94,1.0), (math.radians(65),0,math.radians(-45)))
    rim = area("Rim",(1.0,1.8,2.4), 160, 1.4, (1.0,0.98,0.95), (math.radians(120),0,math.radians(160)))
    kick= area("Kick",(0.0,-2.4,0.8), 50, 1.2, (1.0,0.97,0.94), (math.radians(80),0,0))
    return key,fill,rim

def setup_camera(scene, target_z=0.35):
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0,0,target_z))
    target=bpy.context.active_object; target.name="Cam_Target"
    bpy.ops.object.camera_add(location=(2.8,-3.0,1.5))
    cam=bpy.context.active_object; cam.name="Camera_Main"
    cam.data.lens=42; cam.data.sensor_width=36; cam.data.clip_start=0.01; cam.data.clip_end=100
    con=cam.constraints.new('TRACK_TO'); con.target=target; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
    scene.camera=cam
    return cam, target

def kf_loc(obj, frame, loc):
    obj.location = Vector(loc)
    obj.keyframe_insert(data_path="location", frame=frame)

def kf_hide(obj, frame, hide):
    obj.hide_render = hide
    obj.hide_viewport = hide
    obj.keyframe_insert(data_path="hide_render", frame=frame)
    obj.keyframe_insert(data_path="hide_viewport", frame=frame)

def animate(scene, parts, positions, cam, target, dim_col):
    scene.frame_start = 1
    scene.frame_end = 570

    base = parts["base"]; lower = parts["lower"]; upper = parts["upper"]; qe = parts["qe"]
    inner = parts["inner"]; roof = parts["roof"]
    frames = parts["frames"]
    frames_upper = parts.get("frames_upper", [])
    P = {k: Vector(v) if isinstance(v, tuple) else v for k, v in positions.items()}

    # assembled positions
    roof_a = Vector((0, 0, P["RoofZ"]))
    inner_a = Vector((0, 0, P["InnerZ"]))
    upper_a = P["UpperBox"]
    qe_a = Vector((0, 0, P["QEZ"]))
    lower_a = P["LowerBox"]
    base_a = Vector((0, 0, P["BaseZ"]))

    # store assembled locations once so every stage can reference them
    for fr, _ in frames:
        fr["asm_loc"] = (fr.location.x, fr.location.y, fr.location.z)
    for fr, _ in frames_upper:
        fr["asm_loc"] = (fr.location.x, fr.location.y, fr.location.z)

    asm_lf = [Vector(fr["asm_loc"]) for fr, _ in frames]
    asm_uf = [Vector(fr["asm_loc"]) for fr, _ in frames_upper]

    # raised (still aligned) positions during stepwise disassembly
    roof_up = roof_a + Vector((0, 0, 0.42))
    inner_up = inner_a + Vector((0, 0, 0.34))
    upper_up = upper_a + Vector((0, 0, 0.30))
    qe_up = qe_a + Vector((0, 0, 0.22))
    uf_up = [p + Vector((0, 0, 0.30)) for p in asm_uf]

    # straight frame rows (no overlap): upper frames to +X, lower frames to -X
    y_row = [-(len(frames)-1)*0.05/2 + i*0.05 for i in range(len(frames))]
    uf_row = [Vector((0.62, y_row[i], asm_uf[i].z + 0.32 + i*0.003)) for i in range(len(frames_upper))]
    lf_row = [Vector((-0.62, y_row[i], asm_lf[i].z + 0.26 + i*0.003)) for i in range(len(frames))]

    # straight exploded stack: one component per level, clear vertical gaps
    box_h = mm(CFG["box_H"])
    qe_h = mm(CFG["qe_H"])
    inner_h = mm(CFG["inner_H"])
    lower_exp = Vector((0, 0, lower_a.z + 0.10))
    qe_exp = Vector((0, 0, lower_exp.z + box_h + 0.10))
    upper_exp = Vector((0, 0, qe_exp.z + qe_h + 0.10))
    inner_exp = Vector((0, 0, upper_exp.z + box_h + 0.10))
    roof_exp = Vector((0, 0, inner_exp.z + inner_h + 0.12))
    base_exp = base_a

    def stage(f, r, i, u, q, l, b, uf=None, lf=None):
        kf_loc(roof, f, r); kf_loc(inner, f, i); kf_loc(upper, f, u)
        kf_loc(qe, f, q); kf_loc(lower, f, l); kf_loc(base, f, b)
        if uf is None: uf = asm_uf
        if lf is None: lf = asm_lf
        for (fr, _), pos in zip(frames_upper, uf):
            kf_loc(fr, f, pos)
        for (fr, _), pos in zip(frames, lf):
            kf_loc(fr, f, pos)

    # 1. assembled hold
    stage(1, roof_a, inner_a, upper_a, qe_a, lower_a, base_a)
    stage(40, roof_a, inner_a, upper_a, qe_a, lower_a, base_a)

    # 2-5. stepwise straight lift (each layer clears the next)
    stage(70, roof_up, inner_a, upper_a, qe_a, lower_a, base_a)
    stage(100, roof_up, inner_up, upper_a, qe_a, lower_a, base_a)
    stage(130, roof_up, inner_up, upper_up, qe_a, lower_a, base_a, uf=uf_up)
    stage(160, roof_up, inner_up, upper_up, qe_up, lower_a, base_a, uf=uf_up)

    # 6-7. individual frames into two straight, fully separated rows
    stage(220, roof_up, inner_up, upper_up, qe_up, lower_a, base_a, uf=uf_row, lf=asm_lf)
    stage(280, roof_up, inner_up, upper_up, qe_up, lower_a, base_a, uf=uf_row, lf=lf_row)

    # 8. explode main parts into a straight vertical display
    stage(320, roof_exp, inner_exp, upper_exp, qe_exp, lower_exp, base_exp, uf=uf_row, lf=lf_row)

    # 9. held exploded display (2 s at 30 fps = frames 320-380)
    stage(380, roof_exp, inner_exp, upper_exp, qe_exp, lower_exp, base_exp, uf=uf_row, lf=lf_row)

    # 10. reassemble: frames first, then boxes/covers top-down
    stage(405, roof_exp, inner_exp, upper_exp, qe_exp, lower_exp, base_exp, uf=uf_up, lf=asm_lf)
    stage(410, roof_exp, inner_exp, upper_exp, qe_exp, lower_exp, base_exp, uf=uf_up, lf=asm_lf)
    stage(445, roof_exp, inner_exp, upper_a,  qe_exp, lower_exp, base_exp, uf=asm_uf, lf=asm_lf)
    stage(460, roof_exp, inner_exp, upper_a,  qe_a,   lower_exp, base_exp, uf=asm_uf, lf=asm_lf)
    stage(475, roof_exp, inner_exp, upper_a,  qe_a,   lower_a,   base_exp, uf=asm_uf, lf=asm_lf)
    stage(490, roof_exp, inner_a,  upper_a,  qe_a,   lower_a,   base_exp, uf=asm_uf, lf=asm_lf)
    stage(505, roof_a,   inner_a,  upper_a,  qe_a,   lower_a,   base_exp, uf=asm_uf, lf=asm_lf)
    stage(540, roof_a,   inner_a,  upper_a,  qe_a,   lower_a,   base_a,   uf=asm_uf, lf=asm_lf)
    stage(570, roof_a,   inner_a,  upper_a,  qe_a,   lower_a,   base_a,   uf=asm_uf, lf=asm_lf)

    # Fade dimensions/texts in slowly during the exploded hold, then out before assembly.
    def key_dim_alpha(frame, value):
        for obj in dim_col.objects:
            for slot in obj.material_slots:
                mat = slot.material
                if not mat:
                    continue
                try:
                    if hasattr(mat, "surface_render_method"):
                        mat.surface_render_method = 'BLENDED'
                    else:
                        mat.blend_method = 'BLEND'
                except Exception:
                    pass
                if not mat.use_nodes:
                    continue
                for node in mat.node_tree.nodes:
                    if node.type == 'BSDF_PRINCIPLED':
                        inp = node.inputs.get("Alpha")
                        if inp:
                            inp.default_value = value
                            inp.keyframe_insert(data_path="default_value", frame=frame)

    key_dim_alpha(319, 0.0)
    key_dim_alpha(340, 1.0)
    key_dim_alpha(365, 1.0)
    key_dim_alpha(380, 0.0)

    # Camera for the .blend render: wide orbit, then a clear straight display view.
    radius = 3.0
    z = 1.18
    start_angle = math.radians(-60)
    end_angle = math.radians(78)
    for f in [1, 40, 70, 100, 130, 160, 220, 280]:
        t = (f - 1) / (570 - 1)
        tt = t * t * (3 - 2 * t)
        ang = start_angle + (end_angle - start_angle) * tt * 0.55
        r = radius - 0.08 * math.sin(t * math.pi)
        zz = z + 0.10 * math.sin(t * math.pi)
        cam.location = Vector((r * math.sin(ang), -r * math.cos(ang), zz))
        cam.keyframe_insert(data_path="location", frame=f)

    # straight-on, fully visible exploded arrangement
    for f in [320, 380]:
        cam.location = Vector((2.25, -2.90, 1.38))
        cam.keyframe_insert(data_path="location", frame=f)
    cam.location = Vector((2.60, -2.65, 1.20))
    cam.keyframe_insert(data_path="location", frame=445)
    for f in [505, 570]:
        t = (f - 1) / (570 - 1)
        ang = math.radians(30 + 48 * t)
        cam.location = Vector((radius * math.sin(ang), -radius * math.cos(ang), z))
        cam.keyframe_insert(data_path="location", frame=f)

    cam.data.lens = 38; cam.data.keyframe_insert(data_path="lens", frame=1)
    cam.data.lens = 40; cam.data.keyframe_insert(data_path="lens", frame=220)
    cam.data.lens = 39; cam.data.keyframe_insert(data_path="lens", frame=320)
    cam.data.lens = 40; cam.data.keyframe_insert(data_path="lens", frame=505)
    cam.data.lens = 38; cam.data.keyframe_insert(data_path="lens", frame=570)

    target.location = Vector((0, 0, 0.40)); target.keyframe_insert(data_path="location", frame=1)
    target.location = Vector((0, 0, 0.46)); target.keyframe_insert(data_path="location", frame=220)
    target.location = Vector((0, 0, 0.54)); target.keyframe_insert(data_path="location", frame=320)
    target.location = Vector((0, 0, 0.54)); target.keyframe_insert(data_path="location", frame=380)
    target.location = Vector((0, 0, 0.42)); target.keyframe_insert(data_path="location", frame=505)
    target.location = Vector((0, 0, 0.40)); target.keyframe_insert(data_path="location", frame=570)

# ---------------- Validation ----------------

def world_bbox(obj):
    # include children? for our use objects are simple
    depsgraph = bpy.context.evaluated_depsgraph_get()
    ob = obj.evaluated_get(depsgraph)
    if not ob.bound_box: return None
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    xs=[p.x for p in pts]; ys=[p.y for p in pts]; zs=[p.z for p in pts]
    return {"min":[min(xs),min(ys),min(zs)], "max":[max(xs),max(ys),max(zs)], "size":[max(xs)-min(xs), max(ys)-min(ys), max(zs)-min(zs)]}

def report_dimensions(parts, positions):
    rep = {}
    def mmv(v): return round(v*1000, 3)
    for name,obj in [("Base_BottomBoard",parts["base"]),("LowerBroodBox",parts["lower"]),("UpperHiveBox",parts["upper"]),("QueenExcluder",parts["qe"]),("InnerCover",parts["inner"]),("Roof_Telescoping",parts["roof"])]:
        bb = world_bbox(obj)
        if bb:
            rep[name] = {k:[mmv(x) for x in v] for k,v in bb.items()}
    ramp = bpy.data.objects.get("Base_EntranceRamp")
    if ramp:
        bb = world_bbox(ramp)
        if bb:
            rep["Base_EntranceRamp"] = {k:[mmv(x) for x in v] for k,v in bb.items()}
    # frames
    fr0 = parts["frames"][0][0]
    bb = world_bbox(fr0)
    if bb: rep["Frame_01"] = {k:[mmv(x) for x in v] for k,v in bb.items()}
    # spacing check (frames spaced along Y)
    if len(parts["frames"])>=2:
        y0 = parts["frames"][0][0].location.y
        y1 = parts["frames"][1][0].location.y
        rep["frame_center_spacing_mm"] = mmv(abs(y1-y0))
    # clearances / fit checks
    checks = {}
    innerW = CFG["box_W"] - 2*CFG["wall"]
    innerL = CFG["box_L"] - 2*CFG["wall"]
    checks["frame_top_bar_vs_inner_length_mm"] = {
        "inner_length_mm": innerL,
        "frame_top_bar_L_mm": CFG["frame_top_bar_L"],
        "ear_rest_per_side_mm": round((CFG["frame_top_bar_L"] - innerL)/2,3),
        "note": "Top bar runs along X; ears rest on front/back wall rabbets (within wall zone)."
    }
    checks["frame_width_vs_inner_width_mm"] = {
        "inner_width_mm": innerW,
        "frame_side_bar_depth_mm": CFG["frame_side_W"],
        "lateral_clearance_mm": round(innerW - CFG["frame_side_W"],3)
    }
    checks["frame_spacing_mm"] = {"spacing_center_to_center": CFG["frame_spacing"], "frame_count": CFG["frame_count"], "total_span_mm": round((CFG["frame_count"]-1)*CFG["frame_spacing"],3), "fits_inner_width_mm": innerW}
    checks["roof_over_box_clearance_mm"] = {"roof_L_minus_box_L": CFG["roof_L"]-CFG["box_L"], "roof_W_minus_box_W": CFG["roof_W"]-CFG["box_W"]}
    checks["queen_excluder_matches_box"] = {"qe_L": CFG["qe_L"], "box_L": CFG["box_L"], "qe_W": CFG["qe_W"], "box_W": CFG["box_W"]}
    checks["frame_height_vs_box_height_mm"] = {"frame_H": CFG["frame_H"], "box_H": CFG["box_H"], "headroom_mm": round(CFG["box_H"]-CFG["frame_H"],3), "bee_space_bottom_mm": CFG["bee_space"]}
    checks["entrance_ramp"] = {
        "type": "solid wedge block",
        "length_mm": CFG["landing_L"] + CFG["ramp_extra_L"],
        "width_mm": CFG["base_W"],
        "front_top_height_mm": CFG["ramp_front_H"],
        "rear_top_height_mm": CFG["base_deck_T"],
        "note": "Full-width solid ramp filled from ground to the deck top edge; not a thin sloped layer."
    }
    checks["note"] = "No standard dimensions were silently modified. Frame orientation modeled with top bar along hive length (X) so ears rest on front/back rabbets; this matches Langstroth practice and fits the provided 482.6mm top bar."
    rep["checks"] = checks
    # intersection sanity (bounding-box overlap) - simple
    # ensure roof is above inner cover
    rep["stack_z_mm"] = {k:(round(v*1000,3) if isinstance(v,(int,float)) else [round(x*1000,3) for x in v]) for k,v in positions.items()}
    return rep

# ---------------- Render ----------------

def configure_render(scene, mode="fast"):
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 570
    # transparent-ish look not needed; solid background
    scene.render.film_transparent = False
    if mode == "fast":
        scene.render.engine = 'BLENDER_EEVEE'
        eevee = scene.eevee
        if hasattr(eevee, "taa_render_samples"): eevee.taa_render_samples = 32
        if hasattr(eevee, "use_raytracing"): eevee.use_raytracing = False
        scene.render.resolution_percentage = 75
    else:
        scene.render.engine = 'CYCLES'
        cy = scene.cycles
        cy.samples = 128
        cy.use_adaptive_sampling = True
        cy.adaptive_threshold = 0.02
        cy.use_denoising = True
        # GPU
        prefs = bpy.context.preferences.addons.get('cycles')
        if prefs:
            cp = prefs.preferences
            for backend in ['OPTIX','CUDA','HIP','ONEAPI','NONE']:
                try:
                    cp.compute_device_type = backend
                    cp.get_devices()
                    gpu_found=False
                    for d in cp.devices:
                        if d.type != 'CPU':
                            d.use=True; gpu_found=True
                        else:
                            d.use=False
                    if gpu_found or backend=='NONE':
                        print(f"[render] compute_device_type={backend} devices={[ (d.name,d.type,d.use) for d in cp.devices ]}")
                        break
                except Exception:
                    continue
        cy.device='GPU'
        scene.render.resolution_percentage = 100
    # output mp4
    img = scene.render.image_settings
    try: img.media_type='VIDEO'
    except: pass
    img.file_format='FFMPEG'
    ff=scene.render.ffmpeg
    ff.format='MPEG4'; ff.codec='H264'; ff.constant_rate_factor='HIGH' if mode=='fast' else 'MEDIUM'
    ff.ffmpeg_preset='GOOD'; ff.gopsize=18; ff.audio_codec='NONE'
    return scene

def render_anim(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(animation=True)
    print("[render] wrote", path)

def save_blend(path):
    bpy.ops.wm.save_as_mainfile(filepath=path)
    print("[save]", path)

def make_web_material_map():
    """Simple PBR materials for glTF/WebGL (procedural Blender nodes do not translate)."""
    palette = {
        "Paint_White":         ((0.90, 0.89, 0.86, 1), 0.55, 0.0),
        "Paint_Blue":          ((0.20, 0.38, 0.68, 1), 0.55, 0.0),
        "Paint_Yellow":        ((0.92, 0.74, 0.18, 1), 0.55, 0.0),
        "Wood_Frame_Dark":     ((0.42, 0.28, 0.16, 1), 0.62, 0.0),
        "Paint_White_Exterior":((0.86, 0.84, 0.80, 1), 0.62, 0.0),
        "Metal_Galvanized":    ((0.72, 0.76, 0.79, 1), 0.30, 0.85),
        "Metal_Wire":          ((0.55, 0.59, 0.63, 1), 0.28, 0.80),
        "Foundation_Wax":      ((0.82, 0.68, 0.28, 1), 0.50, 0.0),
    }
    out = {}
    for mat in bpy.data.materials:
        for key, (col, rough, metal) in palette.items():
            if mat.name.startswith(key):
                name = "WEB_" + key
                m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
                m.use_nodes = True
                nt = m.node_tree
                nt.nodes.clear()
                outn = nt.nodes.new("ShaderNodeOutputMaterial"); outn.location = (300, 0)
                bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (0, 0)
                bsdf.inputs["Base Color"].default_value = srgb_to_linear(col)
                bsdf.inputs["Roughness"].default_value = rough
                bsdf.inputs["Metallic"].default_value = metal
                nt.links.new(bsdf.outputs["BSDF"], outn.inputs["Surface"])
                out[mat.name] = m
                break
    return out

def export_web_model(glb_path, col_root, col_studio, dim_col):
    """Export only the hive parts + animation to GLB for the browser viewer."""
    excluded = set()
    for col in [dim_col, col_studio]:
        for obj in col.objects:
            excluded.add(obj.name)

    deselect_all()
    meshes = []
    for obj in bpy.data.objects:
        if obj.type == 'MESH' and obj.name not in excluded:
            obj.select_set(True)
            meshes.append(obj)
    if not meshes:
        print("[web] no meshes selected for export")
        return False

    web_mats = make_web_material_map()
    for obj in meshes:
        for slot in obj.material_slots:
            if slot.material and slot.material.name in web_mats:
                slot.material = web_mats[slot.material.name]

    bpy.context.view_layer.objects.active = meshes[0]
    kwargs = dict(
        filepath=glb_path,
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_animations=True,
        export_frame_range=True,
        export_frame_step=1,
        export_force_sampling=True,
        export_yup=True,
        export_cameras=False,
        export_lights=False,
        export_materials='EXPORT',
        export_extras=True,
        export_normals=True,
        export_texcoords=False,
    )
    bpy.ops.export_scene.gltf(**kwargs)
    print("[web] exported", glb_path, "meshes", len(meshes), "materials", len(web_mats))
    return True

def build_web_html(glb_path, html_path, template_path):
    import base64
    with open(glb_path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    with open(template_path, "r", encoding="utf-8") as f:
        html = f.read()
    lib_dir = os.path.join(WEB_DIR, "lib")
    for token, filename in [
        ("/*__THREE__*/", "three.min.js"),
        ("/*__ORBIT__*/", "OrbitControls.js"),
        ("/*__GLTFLOADER__*/", "GLTFLoader.js"),
    ]:
        with open(os.path.join(lib_dir, filename), "r", encoding="utf-8") as f:
            html = html.replace(token, f.read(), 1)
    html = html.replace("__GLB_DATA__", data, 1)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    print("[web] wrote standalone viewer", html_path)

def main():
    argv=sys.argv
    args = argv[argv.index("--")+1:] if "--" in argv else []
    do_fast = "--render-fast" in args
    do_hq = "--render-hq" in args
    no_render = "--no-render" in args
    do_web = "--export-web" in args

    scene, col_root, col_studio, parts, positions = build_scene()
    setup_world()
    setup_lighting(col_studio)
    cam, target = setup_camera(scene, target_z=mm(350))
    # dimensions
    dim_col = add_dimensions(col_root, parts, positions)

    animate(scene, parts, positions, cam, target, dim_col)

    # Billboard labels to face camera (simple: add constraint)
    for obj in list(dim_col.objects):
        if obj.type == 'FONT':
            con = obj.constraints.new('COPY_ROTATION')
            con.target = cam
            con.mix_mode = 'REPLACE'
            con.owner_space = 'WORLD'
            con.target_space = 'WORLD'

    # Save blend (v2, does not overwrite old)
    blend_path = os.path.join(BUILD_DIR, "beehive_v6_spec.blend")
    save_blend(blend_path)

    rep = report_dimensions(parts, positions)
    rep_path = os.path.join(BUILD_DIR, "beehive_v6_dimensions.json")
    with open(rep_path,'w') as f: json.dump(rep,f,indent=2)
    print("[report]", rep_path)
    print("DIM_REPORT:"+json.dumps(rep))

    if do_fast and not no_render:
        configure_render(scene,'fast')
        out = os.path.join(RENDER_DIR, "beehive_v6_fast_preview.mp4")
        render_anim(out)
        scene.render.resolution_percentage=100
        save_blend(blend_path)
    if do_hq and not no_render:
        configure_render(scene,'hq')
        out = os.path.join(RENDER_DIR, "beehive_v6_hq.mp4")
        render_anim(out)
        save_blend(blend_path)

    glb_path = None
    html_path = None
    if do_web:
        glb_path = os.path.join(WEB_DIR, "beehive_interactive.glb")
        html_path = os.path.join(WEB_DIR, "beehive_interactive.html")
        template_path = os.path.join(WEB_DIR, "viewer_template.html")
        if export_web_model(glb_path, col_root, col_studio, dim_col):
            build_web_html(glb_path, html_path, template_path)

    print("SUMMARY_JSON:"+json.dumps({"ok":True,"blend":blend_path,"report":rep_path,"fast":os.path.join(RENDER_DIR,"beehive_v6_fast_preview.mp4") if do_fast else None,"hq":os.path.join(RENDER_DIR,"beehive_v6_hq.mp4") if do_hq else None,"glb":glb_path,"web_html":html_path}))

if __name__ == "__main__":
    main()
