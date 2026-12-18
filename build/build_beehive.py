# build_beehive.py - Parametric cinematic beehive build + animation + render
# Run: blender -b --factory-startup --python build_beehive.py -- [--render-fast] [--render-hq]
import bpy, math, os, sys, json, argparse
from mathutils import Vector, Matrix

# -----------------------------
# PARAMETRIC CONFIG (inches -> meters)
# -----------------------------
IN = 0.0254
CFG = {
    # Standard Langstroth 10-frame external dimensions
    "box_outer_length": 19 + 7/8,   # in (front to back)
    "box_outer_width": 16 + 1/4,    # in (left to right)
    "board_thickness": 0.75,        # in
    "deep_height": 9 + 5/8,         # in
    "medium_height": 6 + 5/8,       # in
    "inner_cover_height": 0.75,     # in
    "telescoping_cover_height": 2 + 7/8, # in
    "telescoping_overhang": 0.5,    # in per side
    "telescoping_lip": 1.25,        # in (skirt depth)
    "bottom_board_height": 0.75,    # in
    "bottom_board_cleat_height": 0.75, # in (entrance riser)
    "bottom_board_side_rail": 2.0,  # in
    "entrance_height": 0.75,        # in
    "entrance_width": 14.0,         # in
    "handle_width": 4.0,            # in
    "handle_height": 0.75,          # in
    "handle_depth": 0.375,          # in (recess depth)
    "frame_count": 10,
    "frame_thickness": 0.375,       # in
    "frame_top_bar_height": 0.75,   # in
    "frame_rest_depth": 0.625,      # in (rabbet)
    "metal_cover_thickness": 0.02,  # in (visual)
    "include_medium_super": True,
    "include_frames": True,
    "frame_count_visible": 5,        # simplified frames for visual
}

OUT_DIR = r"D:\Workspace\OpenCode\Beehive_Box"
BUILD_DIR = os.path.join(OUT_DIR, "build")
RENDER_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(BUILD_DIR, exist_ok=True)
os.makedirs(RENDER_DIR, exist_ok=True)

def inch(v): return v * IN

# -----------------------------
# UTILITIES
# -----------------------------
def clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def ensure_collection(name, parent=None):
    if name in bpy.data.collections:
        col = bpy.data.collections[name]
    else:
        col = bpy.data.collections.new(name)
    if parent is None:
        if col.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(col)
    else:
        if col.name not in parent.children:
            parent.children.link(col)
    return col

def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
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
    # origin at bottom-center of bounding box (world Z min, XY center)
    set_origin_to_geometry(obj)
    bbox = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    minz = min(v.z for v in bbox)
    cx = sum(v.x for v in bbox)/8
    cy = sum(v.y for v in bbox)/8
    target_world = Vector((cx, cy, minz))
    # shift mesh so target_world becomes origin
    mw_inv = obj.matrix_world.inverted()
    local_target = mw_inv @ target_world
    obj.data.transform(Matrix.Translation(-local_target))
    obj.location += target_world - (obj.matrix_world @ Vector((0,0,0)))

def shade_smooth(obj):
    deselect_all(); set_active(obj)
    bpy.ops.object.shade_smooth()
    if obj.data and hasattr(obj.data, "use_auto_smooth"):
        obj.data.use_auto_smooth = True
        obj.data.auto_smooth_angle = math.radians(40)

def add_bevel(obj, width=0.003, segments=2):
    mod = obj.modifiers.new("Bevel", 'BEVEL')
    mod.width = width
    mod.segments = segments
    mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(30)
    return mod

def add_solidify(obj, thickness):
    mod = obj.modifiers.new("Solidify", 'SOLIDIFY')
    mod.thickness = thickness
    mod.offset = 0
    return mod

def boolean_diff(target, cutter, name="BoolDiff"):
    mod = target.modifiers.new(name, 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = cutter
    mod.solver = 'EXACT'
    deselect_all(); set_active(target)
    bpy.ops.object.modifier_apply(modifier=mod.name)
# -----------------------------
# MATERIALS
# -----------------------------
def srgb_to_linear(c):
    def conv(x):
        return x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4
    return (conv(c[0]), conv(c[1]), conv(c[2]), c[3] if len(c)>3 else 1.0)

def make_wood_material(name="Wood_Pine", base_tint=None):
    mat = bpy.data.materials.get(name)
    if mat: return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes; links = nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial"); out.location=(500,0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location=(200,0)
    bsdf.inputs["Roughness"].default_value = 0.58
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.32
    if "Sheen Weight" in bsdf.inputs: bsdf.inputs["Sheen Weight"].default_value = 0.05

    texcoord = nodes.new("ShaderNodeTexCoord"); texcoord.location=(-1100,0)
    mapping = nodes.new("ShaderNodeMapping"); mapping.location=(-900,0)
    mapping.inputs["Scale"].default_value[0] = 8.0
    mapping.inputs["Scale"].default_value[1] = 1.6
    mapping.inputs["Scale"].default_value[2] = 1.0

    # primary grain
    noise = nodes.new("ShaderNodeTexNoise"); noise.location=(-700,140)
    noise.inputs["Scale"].default_value = 10.0
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.6
    noise.inputs["Distortion"].default_value = 0.35

    # fine grain / pores
    noise2 = nodes.new("ShaderNodeTexNoise"); noise2.location=(-700,-120)
    noise2.inputs["Scale"].default_value = 45.0
    noise2.inputs["Detail"].default_value = 6.0
    noise2.inputs["Roughness"].default_value = 0.55

    # knots / variation
    noise3 = nodes.new("ShaderNodeTexNoise"); noise3.location=(-700,-360)
    noise3.inputs["Scale"].default_value = 3.5
    noise3.inputs["Detail"].default_value = 4.0
    noise3.inputs["Roughness"].default_value = 0.7

    ramp = nodes.new("ShaderNodeValToRGB"); ramp.location=(-420,160)
    # warm natural pine (honey)
    tint = base_tint or (1.0,1.0,1.0)
    def tintc(c): return (c[0]*tint[0], c[1]*tint[1], c[2]*tint[2], 1)
    c1 = srgb_to_linear(tintc((0.93, 0.78, 0.56)))
    c2 = srgb_to_linear(tintc((0.78, 0.60, 0.38)))
    c3 = srgb_to_linear(tintc((0.60, 0.43, 0.25)))
    ramp.color_ramp.elements[0].position = 0.2
    ramp.color_ramp.elements[0].color = c1
    ramp.color_ramp.elements[1].position = 0.8
    ramp.color_ramp.elements[1].color = c3
    mid = ramp.color_ramp.elements.new(0.5); mid.color = c2

    mix = nodes.new("ShaderNodeMix"); mix.data_type='RGBA'; mix.blend_type='MULTIPLY'
    mix.inputs["Factor"].default_value = 0.18
    mix.location=(0,60)

    ramp2 = nodes.new("ShaderNodeValToRGB"); ramp2.location=(-420,-100)
    ramp2.color_ramp.elements[0].color = (0.30,0.30,0.30,1)
    ramp2.color_ramp.elements[1].color = (0.75,0.75,0.75,1)

    # roughness variation
    rampR = nodes.new("ShaderNodeValToRGB"); rampR.location=(-420, -300)
    rampR.color_ramp.elements[0].color = (0.40,0.40,0.40,1)
    rampR.color_ramp.elements[1].color = (0.75,0.75,0.75,1)

    bump = nodes.new("ShaderNodeBump"); bump.location=(0,-200)
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.03
    bump2 = nodes.new("ShaderNodeBump"); bump2.location=(120,-360)
    bump2.inputs["Strength"].default_value = 0.04
    bump2.inputs["Distance"].default_value = 0.01

    links.new(texcoord.outputs["Object"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise2.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise3.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], mix.inputs[6])
    links.new(noise2.outputs["Fac"], ramp2.inputs["Fac"])
    links.new(ramp2.outputs["Color"], mix.inputs[7])
    links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    links.new(noise.outputs["Fac"], rampR.inputs["Fac"])
    links.new(rampR.outputs["Color"], bsdf.inputs["Roughness"])
    links.new(noise2.outputs["Fac"], bump.inputs["Height"])
    links.new(noise3.outputs["Fac"], bump2.inputs["Height"])
    links.new(bump.outputs["Normal"], bump2.inputs["Normal"])
    links.new(bump2.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def make_metal_material(name="Metal_Galvanized"):
    mat = bpy.data.materials.get(name)
    if mat: return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nodes=nt.nodes; links=nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial"); out.location=(300,0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location=(0,0)
    bsdf.inputs["Base Color"].default_value = srgb_to_linear((0.75,0.76,0.78,1))
    bsdf.inputs["Metallic"].default_value = 0.9
    bsdf.inputs["Roughness"].default_value = 0.35
    tex = nodes.new("ShaderNodeTexNoise"); tex.location=(-350,-100)
    tex.inputs["Scale"].default_value = 40
    tex.inputs["Detail"].default_value = 6
    ramp = nodes.new("ShaderNodeValToRGB"); ramp.location=(-150,-100)
    ramp.color_ramp.elements[0].color = (0.25,0.25,0.25,1)
    ramp.color_ramp.elements[1].color = (0.55,0.55,0.55,1)
    bump = nodes.new("ShaderNodeBump"); bump.location=(-150,-260)
    bump.inputs["Strength"].default_value = 0.05
    links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Roughness"])
    links.new(tex.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def assign_mat(obj, mat):
    if not obj.data: return
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)
# -----------------------------
# GEOMETRY BUILDERS
# -----------------------------

def make_box(name, size, location=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size[0], size[1], size[2])
    apply_xform(obj, loc=False, rot=True, scale=True)
    return obj

def make_hive_box(name, outer_l, outer_w, height, board_t, col, mat, add_handles=True):
    """Hollow box (open top/bottom) made from 4 boards with finger joints. Origin at bottom-center."""
    l = inch(outer_l); w = inch(outer_w); h = inch(height); t = inch(board_t)
    # front/back boards run full length X; left/right fit inside
    front = make_box(f"{name}_Front", (l, t, h), (0, -w/2 + t/2, h/2))
    back  = make_box(f"{name}_Back",  (l, t, h), (0,  w/2 - t/2, h/2))
    left  = make_box(f"{name}_Left",  (t, w - 2*t, h), (-l/2 + t/2, 0, h/2))
    right = make_box(f"{name}_Right", (t, w - 2*t, h), ( l/2 - t/2, 0, h/2))
    parts = [front, back, left, right]

    # Finger/box joints at corners (visual interlocking)
    # Fingers on front/back at ends, mating gaps implied by overlay blocks on side faces
    finger_w = inch(1.0)
    finger_count = max(3, int(round(height / 1.2)))
    # create alternating finger blocks on the outer corners for visual detail
    for side_name, sx in [("L", -l/2), ("R", l/2)]:
        for fb_name, fy in [("F", -w/2), ("B", w/2)]:
            for i in range(finger_count):
                # alternating pattern
                if i % 2 == 0:
                    z0 = (i + 0.5) * (h / finger_count)
                    # finger protrusion on long board corner
                    fw = t
                    fd = t * 0.35
                    fx = sx + (fw/2 if sx < 0 else -fw/2)
                    fy_pos = fy + (fd/2 if fy < 0 else -fd/2)
                    finger = make_box(f"{name}_Joint_{side_name}{fb_name}_{i}", (fw, fd, h/finger_count * 0.92), (fx, fy_pos, z0))
                    parts.append(finger)

    # Top rabbet/frame rest ledge (inner lip)
    rab = inch(CFG["frame_rest_depth"])
    rab_h = inch(0.375)
    # ledges along front/back inside
    ledge_f = make_box(f"{name}_RabbetF", (l - 2*t, rab, rab_h), (0, -w/2 + t + rab/2, h - rab_h/2))
    ledge_b = make_box(f"{name}_RabbetB", (l - 2*t, rab, rab_h), (0,  w/2 - t - rab/2, h - rab_h/2))
    parts.extend([ledge_f, ledge_b])

    # Handles as recessed cutouts on left/right outer faces
    if add_handles:
        hw = inch(CFG["handle_width"]); hh = inch(CFG["handle_height"]); hd = inch(CFG["handle_depth"])
        for side, sx, target in [("L", -l/2, left), ("R", l/2, right)]:
            # main recess
            cutter = make_box(f"{name}_HandleCut_{side}", (hd*2.2, hw, hh), (sx, 0, h - hh/2 - inch(0.75)))
            boolean_diff(target, cutter, "HandleCut")
            bpy.data.objects.remove(cutter, do_unlink=True)
            # small lower lip cut for grip
            cutter2 = make_box(f"{name}_HandleCut2_{side}", (hd*1.2, hw - inch(0.3), inch(0.2)), (sx, 0, h - hh - inch(0.75) + inch(0.1)))
            boolean_diff(target, cutter2, "HandleCut2")
            bpy.data.objects.remove(cutter2, do_unlink=True)

    # join into one object
    deselect_all()
    for p in parts:
        if p.name in bpy.data.objects:
            p.select_set(True)
    bpy.context.view_layer.objects.active = front
    bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    set_origin_to_base_center(obj)
    add_bevel(obj, width=0.0025, segments=2)
    shade_smooth(obj)
    assign_mat(obj, mat)
    link_obj(obj, col)
    return obj

def make_bottom_board(col, mat):
    name = "BottomBoard"
    l = inch(CFG["box_outer_length"]); w = inch(CFG["box_outer_width"])
    t = inch(CFG["bottom_board_height"])
    cleat_h = inch(CFG["bottom_board_cleat_height"])
    rail = inch(CFG["bottom_board_side_rail"])
    # main deck
    deck = make_box(f"{name}_Deck", (l, w, t), (0,0,t/2))
    # side rails (raised)
    rail_l = make_box(f"{name}_RailL", (l, rail, t+cleat_h), (0, -w/2 + rail/2, (t+cleat_h)/2))
    rail_r = make_box(f"{name}_RailR", (l, rail, t+cleat_h), (0,  w/2 - rail/2, (t+cleat_h)/2))
    # back cleat
    back = make_box(f"{name}_BackCleat", (rail, w - 2*rail, t+cleat_h), (l/2 - rail/2, 0, (t+cleat_h)/2))
    # front entrance area: two short posts leaving entrance gap
    ent_w = inch(CFG["entrance_width"])
    front_left_w = (w - 2*rail - ent_w) / 2
    if front_left_w > 0:
        fl = make_box(f"{name}_FrontL", (rail, front_left_w, t+cleat_h), (-l/2 + rail/2, -ent_w/2 - front_left_w/2, (t+cleat_h)/2))
        fr = make_box(f"{name}_FrontR", (rail, front_left_w, t+cleat_h), (-l/2 + rail/2,  ent_w/2 + front_left_w/2, (t+cleat_h)/2))
        parts = [deck, rail_l, rail_r, back, fl, fr]
    else:
        parts = [deck, rail_l, rail_r, back]
    # landing board extension at front
    landing = make_box(f"{name}_Landing", (inch(1.6), ent_w + inch(1.0), inch(0.35)), (-l/2 - inch(0.8), 0, inch(0.175)))
    parts.append(landing)
    # small entrance reducer notch block (detail)
    reducer = make_box(f"{name}_Reducer", (inch(0.3), inch(4.0), inch(0.35)), (-l/2 + rail + inch(0.15), 0, t + inch(0.175)))
    parts.append(reducer)
    deselect_all()
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    set_origin_to_base_center(obj)
    add_bevel(obj, width=0.002, segments=2)
    shade_smooth(obj)
    assign_mat(obj, mat)
    link_obj(obj, col)
    return obj

def make_inner_cover(col, mat):
    name = "InnerCover"
    l = inch(CFG["box_outer_length"])
    w = inch(CFG["box_outer_width"])
    h = inch(CFG["inner_cover_height"])
    # sits on top of box - flat panel with small rim
    panel = make_box(f"{name}_Panel", (l - inch(0.2), w - inch(0.2), inch(0.25)), (0,0,inch(0.125)))
    rim_l = make_box(f"{name}_RimF", (l - inch(0.2), inch(0.5), h), (0, - (w-inch(0.2))/2 + inch(0.25), h/2))
    rim_r = make_box(f"{name}_RimB", (l - inch(0.2), inch(0.5), h), (0,  (w-inch(0.2))/2 - inch(0.25), h/2))
    # center hole/slot (vent/feeding hole) - visual
    hole_cutter = make_box(f"{name}_Hole", (inch(2.0), inch(1.0), inch(1.0)), (0,0,inch(0.25)))
    parts = [panel, rim_l, rim_r]
    deselect_all()
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    boolean_diff(obj, hole_cutter, "VentHole")
    bpy.data.objects.remove(hole_cutter, do_unlink=True)
    set_origin_to_base_center(obj)
    add_bevel(obj, width=0.0015, segments=2)
    shade_smooth(obj)
    assign_mat(obj, mat)
    link_obj(obj, col)
    return obj

def make_telescoping_cover(col, wood_mat, metal_mat):
    name = "TelescopingCover"
    over = inch(CFG["telescoping_overhang"])
    l = inch(CFG["box_outer_length"]) + over*2
    w = inch(CFG["box_outer_width"]) + over*2
    h = inch(CFG["telescoping_cover_height"])
    lip = inch(CFG["telescoping_lip"])
    top_t = inch(0.5)
    # top panel
    top = make_box(f"{name}_Top", (l, w, top_t), (0,0,h - top_t/2))
    # skirt sides (with slight inset for realism)
    front = make_box(f"{name}_SkirtF", (l, inch(0.5), lip), (0, -w/2 + inch(0.25), h - top_t - lip/2))
    back  = make_box(f"{name}_SkirtB", (l, inch(0.5), lip), (0,  w/2 - inch(0.25), h - top_t - lip/2))
    left  = make_box(f"{name}_SkirtL", (inch(0.5), w - inch(1.0), lip), (-l/2 + inch(0.25), 0, h - top_t - lip/2))
    right = make_box(f"{name}_SkirtR", (inch(0.5), w - inch(1.0), lip), ( l/2 - inch(0.25), 0, h - top_t - lip/2))
    # metal cap (sheet over top, slightly larger with drip edge)
    cap = make_box(f"{name}_MetalCap", (l + inch(0.15), w + inch(0.15), inch(0.05)), (0,0,h + inch(0.025)))
    # drip edge lip
    drip_f = make_box(f"{name}_DripF", (l + inch(0.15), inch(0.12), inch(0.25)), (0, -(w+inch(0.15))/2 + inch(0.06), h - inch(0.1)))
    drip_b = make_box(f"{name}_DripB", (l + inch(0.15), inch(0.12), inch(0.25)), (0,  (w+inch(0.15))/2 - inch(0.06), h - inch(0.1)))
    drip_l = make_box(f"{name}_DripL", (inch(0.12), w + inch(0.15), inch(0.25)), (-(l+inch(0.15))/2 + inch(0.06), 0, h - inch(0.1)))
    drip_r = make_box(f"{name}_DripR", (inch(0.12), w + inch(0.15), inch(0.25)), ( (l+inch(0.15))/2 - inch(0.06), 0, h - inch(0.1)))
    # join wood parts
    deselect_all()
    for p in [top, front, back, left, right]: p.select_set(True)
    bpy.context.view_layer.objects.active = top
    bpy.ops.object.join()
    wood = bpy.context.active_object
    wood.name = name
    set_origin_to_base_center(wood)
    add_bevel(wood, width=0.002, segments=2)
    shade_smooth(wood)
    assign_mat(wood, wood_mat)
    link_obj(wood, col)

    # metal cap assembly
    deselect_all()
    for p in [cap, drip_f, drip_b, drip_l, drip_r]: p.select_set(True)
    bpy.context.view_layer.objects.active = cap
    bpy.ops.object.join()
    cap = bpy.context.active_object
    cap.name = f"{name}_Metal"
    set_origin_to_base_center(cap)
    add_bevel(cap, width=0.0015, segments=2)
    shade_smooth(cap)
    assign_mat(cap, metal_mat)
    link_obj(cap, col)
    cap.parent = wood
    cap.matrix_parent_inverse = wood.matrix_world.inverted()
    return wood, cap

def make_frame(col, mat, index=0, total=5, box_inner_l=0, box_inner_w=0, box_h=0):
    """Simplified frame (top bar with ears, side bars, bottom bar)."""
    name = f"Frame_{index+1:02d}"
    t = inch(CFG["frame_thickness"])
    top_h = inch(CFG["frame_top_bar_height"])
    frame_h = box_h - inch(0.875)  # hangs below rabbet
    frame_w = box_inner_w - inch(0.25)
    ear = inch(0.375)  # ears rest on rabbet ledge
    # top bar (rests on rabbet) - includes ears
    top = make_box(f"{name}_Top", (t, frame_w + ear*2, top_h), (0,0,box_h - top_h/2))
    # small notch/detail on top bar
    notch = make_box(f"{name}_TopNotch", (t*1.2, inch(0.6), inch(0.12)), (0,0,box_h - inch(0.06)))
    boolean_diff(top, notch, "TopNotch")
    bpy.data.objects.remove(notch, do_unlink=True)
    side_l = make_box(f"{name}_SideL", (t, inch(0.45), frame_h - top_h), (0, -frame_w/2 + inch(0.225), (frame_h-top_h)/2 + (box_h-frame_h)))
    side_r = make_box(f"{name}_SideR", (t, inch(0.45), frame_h - top_h), (0,  frame_w/2 - inch(0.225), (frame_h-top_h)/2 + (box_h-frame_h)))
    bottom = make_box(f"{name}_Bottom", (t, frame_w - inch(0.4), inch(0.35)), (0,0,box_h - frame_h + inch(0.175)))
    # inner foundation line (thin sheet suggestion)
    foundation = make_box(f"{name}_Found", (inch(0.06), frame_w - inch(1.0), frame_h - top_h - inch(0.6)), (0,0,box_h - top_h - (frame_h-top_h-inch(0.6))/2 - inch(0.2)))
    deselect_all()
    for p in [top, side_l, side_r, bottom, foundation]: p.select_set(True)
    bpy.context.view_layer.objects.active = top
    bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    # position along X inside box
    spacing = (box_inner_l - inch(1.2)) / max(total,1)
    x = - (total-1)*spacing/2 + index*spacing
    obj.location.x = x
    set_origin_to_geometry(obj)
    add_bevel(obj, width=0.0008, segments=1)
    shade_smooth(obj)
    assign_mat(obj, mat)
    link_obj(obj, col)
    return obj

# -----------------------------
# SCENE ASSEMBLY
# -----------------------------

def build_scene():
    clean_scene()
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = 'METERS'
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 300

    # Collections
    col_root = ensure_collection("Beehive")
    col_bottom = ensure_collection("BottomBoard", col_root)
    col_deep = ensure_collection("DeepBroodBox", col_root)
    col_medium = ensure_collection("MediumSuper", col_root)
    col_frames = ensure_collection("Frames", col_root)
    col_inner = ensure_collection("InnerCover", col_root)
    col_top = ensure_collection("TelescopingCover", col_root)
    col_studio = ensure_collection("Studio")

    wood = make_wood_material("Wood_Pine")
    metal = make_metal_material("Metal_Galvanized")
    frame_mat = make_wood_material("Wood_Frame")
    # slightly different frame tone
    bsdf = frame_mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = srgb_to_linear((0.82,0.68,0.48,1))

    l = CFG["box_outer_length"]; w = CFG["box_outer_width"]; t = CFG["board_thickness"]
    inner_l = inch(l - 2*t)
    inner_w = inch(w - 2*t)

    # Build components
    bottom = make_bottom_board(col_bottom, wood)
    bottom.location = (0,0,0)

    deep = make_hive_box("DeepBroodBox", l, w, CFG["deep_height"], t, col_deep, wood, add_handles=True)
    deep_z = inch(CFG["bottom_board_height"] + CFG["bottom_board_cleat_height"])
    deep.location = (0,0, deep_z)

    medium = None
    medium_z = deep_z + inch(CFG["deep_height"])
    if CFG["include_medium_super"]:
        medium = make_hive_box("MediumSuper", l, w, CFG["medium_height"], t, col_medium, wood, add_handles=True)
        medium.location = (0,0, medium_z)

    inner_z = (medium_z + inch(CFG["medium_height"])) if medium else (deep_z + inch(CFG["deep_height"]))
    inner = make_inner_cover(col_inner, wood)
    inner.location = (0,0, inner_z)

    top_z = inner_z + inch(CFG["inner_cover_height"])
    top_cover, top_metal = make_telescoping_cover(col_top, wood, metal)
    top_cover.location = (0,0, top_z)
    # metal cap is parented, so it follows

    # Frames (sit inside deep box)
    frames = []
    if CFG["include_frames"]:
        n = CFG["frame_count_visible"]
        for i in range(n):
            fr = make_frame(col_frames, frame_mat, i, n, inner_l, inner_w, inch(CFG["deep_height"]))
            # place relative to deep box origin/base
            fr.location.z += deep_z
            # keep x centered
            frames.append(fr)

    # Ground plane
    bpy.ops.mesh.primitive_plane_add(size=2, location=(0,0,0))
    ground = bpy.context.active_object
    ground.name = "Ground"
    ground_mat = bpy.data.materials.new("Ground_Mat")
    ground_mat.use_nodes = True
    gbsdf = ground_mat.node_tree.nodes.get("Principled BSDF")
    gbsdf.inputs["Base Color"].default_value = srgb_to_linear((0.85,0.85,0.83,1))
    gbsdf.inputs["Roughness"].default_value = 0.6
    assign_mat(ground, ground_mat)
    link_obj(ground, col_studio)

    # store positions
    positions = {
        "BottomBoard": tuple(bottom.location),
        "DeepBroodBox": tuple(deep.location),
        "MediumSuper": tuple(medium.location) if medium else None,
        "InnerCover": tuple(inner.location),
        "TelescopingCover": tuple(top_cover.location),
        "TopZ": top_z,
        "InnerZ": inner_z,
        "MediumZ": medium_z,
        "DeepZ": deep_z,
    }
    return {
        "scene": scene,
        "collections": {"root": col_root, "studio": col_studio},
        "parts": {
            "bottom": bottom, "deep": deep, "medium": medium,
            "inner": inner, "top": top_cover, "top_metal": top_metal,
            "frames": frames, "ground": ground
        },
        "positions": positions,
        "mats": {"wood": wood, "metal": metal}
    }

# -----------------------------
# CAMERA, LIGHTING, ANIMATION
# -----------------------------

def setup_lighting(col_studio):
    # Key light (area) - warm sun-like
    bpy.ops.object.light_add(type='AREA', location=(1.8, -1.8, 2.2))
    key = bpy.context.active_object
    key.name = "Key_Light"
    key.data.energy = 180
    key.data.size = 1.6
    key.data.color = (1.0, 0.95, 0.88)
    key.rotation_euler = (math.radians(50), 0, math.radians(35))
    link_obj(key, col_studio)

    # Fill
    bpy.ops.object.light_add(type='AREA', location=(-2.0, -1.0, 1.4))
    fill = bpy.context.active_object
    fill.name = "Fill_Light"
    fill.data.energy = 70
    fill.data.size = 2.0
    fill.data.color = (0.88, 0.93, 1.0)
    fill.rotation_euler = (math.radians(65), 0, math.radians(-45))
    link_obj(fill, col_studio)

    # Rim/back - picks out edges/interlocks
    bpy.ops.object.light_add(type='AREA', location=(1.0, 1.8, 2.0))
    rim = bpy.context.active_object
    rim.name = "Rim_Light"
    rim.data.energy = 140
    rim.data.size = 1.2
    rim.data.color = (1.0, 0.98, 0.94)
    rim.rotation_euler = (math.radians(120), 0, math.radians(160))
    link_obj(rim, col_studio)

    # Low front kicker to show handle recesses
    bpy.ops.object.light_add(type='AREA', location=(0.0, -2.2, 0.6))
    kick = bpy.context.active_object
    kick.name = "Kicker_Light"
    kick.data.energy = 35
    kick.data.size = 1.2
    kick.data.color = (1.0, 0.97, 0.94)
    kick.rotation_euler = (math.radians(80), 0, 0)
    link_obj(kick, col_studio)

    # World subtle
    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = srgb_to_linear((0.80,0.83,0.88,1))
        bg.inputs["Strength"].default_value = 0.30
    return key, fill, rim

def setup_camera(parts, scene):
    # target at mid hive (center of full exploded+assembled range)
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0,0, inch(14)))
    target = bpy.context.active_object
    target.name = "Cam_Target"

    # Start farther back to fully cover exploded stack
    bpy.ops.object.camera_add(location=(2.4, -2.6, 1.25))
    cam = bpy.context.active_object
    cam.name = "Camera_Main"
    cam.data.lens = 48
    cam.data.sensor_width = 36
    cam.data.clip_start = 0.01
    cam.data.clip_end = 100

    # track to target
    track = cam.constraints.new('TRACK_TO')
    track.target = target
    track.track_axis = 'TRACK_NEGATIVE_Z'
    track.up_axis = 'UP_Y'

    scene.camera = cam
    return cam, target

def keyframe_loc(obj, frame, loc=None):
    if loc is not None:
        obj.location = Vector(loc)
    obj.keyframe_insert(data_path="location", frame=frame)

def keyframe_rot(obj, frame, rot=None):
    if rot is not None:
        obj.rotation_euler = Euler(rot)
    obj.keyframe_insert(data_path="rotation_euler", frame=frame)

def set_linear_interp(obj):
    if not obj.animation_data or not obj.animation_data.action: return
    action = obj.animation_data.action
    # Blender 5.x layered actions: use fcurves via slot/channelbag or legacy
    if hasattr(action, "fcurves"):
        for fc in action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
    else:
        # layered actions
        try:
            from bpy_extras import anim_utils
            slot = obj.animation_data.action_slot
            if slot:
                bag = anim_utils.action_get_channelbag_for_slot(action, slot)
                if bag:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:
                            kp.interpolation = 'LINEAR'
        except Exception:
            pass

def animate_exploded(parts, positions, scene):
    """Exploded assembly animation: parts lift out then settle into place."""
    scene.frame_start = 1
    scene.frame_end = 300
    fps = scene.render.fps

    bottom = parts["bottom"]
    deep = parts["deep"]
    medium = parts["medium"]
    inner = parts["inner"]
    top = parts["top"]
    frames = parts["frames"]

    # Assembled (final) positions
    p_bottom = Vector(positions["BottomBoard"])
    p_deep = Vector(positions["DeepBroodBox"])
    p_medium = Vector(positions["MediumSuper"]) if positions["MediumSuper"] else None
    p_inner = Vector(positions["InnerCover"])
    p_top = Vector(positions["TelescopingCover"])

    # Exploded offsets (upward)
    off = inch(10)
    p_top_ex = p_top + Vector((0,0, off*2.2))
    p_inner_ex = p_inner + Vector((0,0, off*1.6))
    p_medium_ex = (p_medium + Vector((0,0, off*1.0))) if p_medium else None
    p_deep_ex = p_deep + Vector((0,0, off*0.4))
    p_bottom_ex = p_bottom  # base stays

    # Timeline (frames @30fps)
    # 1-30: hold exploded
    # 30-70: bottom/base settle (already there) / deep drops in
    # 70-110: medium drops
    # 110-150: frames slide in
    # 150-190: inner cover
    # 190-230: top cover
    # 230-270: hero hold
    # 270-300: small orbit settle
    def set_anim(obj, start_ex, end_as, f_start, f_end):
        keyframe_loc(obj, 1, start_ex)
        keyframe_loc(obj, f_start, start_ex)
        keyframe_loc(obj, f_end, end_as)
        keyframe_loc(obj, 300, end_as)

    # bottom static
    keyframe_loc(bottom, 1, p_bottom_ex); keyframe_loc(bottom, 300, p_bottom)

    # deep
    set_anim(deep, p_deep_ex, p_deep, 30, 75)

    # medium
    if medium and p_medium:
        set_anim(medium, p_medium_ex, p_medium, 75, 120)

    # frames: stagger in
    if frames:
        base_f = 110
        for i, fr in enumerate(frames):
            assembled = Vector(fr.location)
            exploded = assembled + Vector((0,0, inch(8) + i*inch(0.5)))
            fs = base_f + i*4
            fe = fs + 25
            keyframe_loc(fr, 1, exploded)
            keyframe_loc(fr, fs, exploded)
            keyframe_loc(fr, fe, assembled)
            keyframe_loc(fr, 300, assembled)

    # inner cover
    set_anim(inner, p_inner_ex, p_inner, 170, 210)

    # top cover
    set_anim(top, p_top_ex, p_top, 200, 245)

    # make interpolation bezier for nice ease (default) except camera orbit we'll set linear
    for obj in [bottom, deep, inner, top] + ([medium] if medium else []) + frames:
        pass # default bezier is fine for assembly

    # Camera orbit: wide enough to cover full exploded stack, then gentle push for detail
    cam = scene.camera
    target = bpy.data.objects.get("Cam_Target")
    radius = 3.0
    z = 1.25
    start_angle = math.radians(-65)
    end_angle = math.radians(60)
    for f in [1, 60, 120, 180, 240, 300]:
        t = (f-1) / (300-1)
        tt = t*t*(3-2*t)  # smoothstep
        ang = start_angle + (end_angle - start_angle) * tt
        # keep wide during exploded phase, ease in slightly for assembled hero/detail
        r = radius - 0.15*math.sin(t*math.pi) - 0.35*max(0,(t-0.6)/0.4)
        zz = z + 0.20*math.sin(t*math.pi) - 0.15*max(0,(t-0.6)/0.4)
        x = r * math.sin(ang)
        y = -r * math.cos(ang)
        cam.location = Vector((x, y, zz))
        cam.keyframe_insert(data_path="location", frame=f)
    # lens: wide for exploded coverage, modest push for detail on assembled hive
    cam.data.lens = 40
    cam.data.keyframe_insert(data_path="lens", frame=1)
    cam.data.lens = 42
    cam.data.keyframe_insert(data_path="lens", frame=120)
    cam.data.lens = 48
    cam.data.keyframe_insert(data_path="lens", frame=240)
    cam.data.lens = 52
    cam.data.keyframe_insert(data_path="lens", frame=300)

    # target tracks center of action (higher during exploded phase, lower for assembled detail)
    target.location = Vector((0,0, inch(18)))
    target.keyframe_insert(data_path="location", frame=1)
    target.location = Vector((0,0, inch(15)))
    target.keyframe_insert(data_path="location", frame=90)
    target.location = Vector((0,0, inch(11)))
    target.keyframe_insert(data_path="location", frame=200)
    target.location = Vector((0,0, inch(9.5)))
    target.keyframe_insert(data_path="location", frame=300)

# -----------------------------
# RENDER CONFIG & MAIN
# -----------------------------

def configure_render(scene, mode="fast"):
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100 if mode == "hq" else 100
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 300

    if mode == "fast":
        # EEVEE fast preview
        scene.render.engine = 'BLENDER_EEVEE'
        eevee = scene.eevee
        # samples (version-dependent names)
        if hasattr(eevee, "taa_render_samples"):
            eevee.taa_render_samples = 32
        if hasattr(eevee, "taa_samples"):
            eevee.taa_samples = 16
        if hasattr(eevee, "use_raytracing"):
            eevee.use_raytracing = False
        if hasattr(eevee, "use_gtao"):
            eevee.use_gtao = True
        if hasattr(eevee, "use_bloom"):
            eevee.use_bloom = False
        scene.render.resolution_percentage = 75  # faster preview
    else:
        # Cycles HQ
        scene.render.engine = 'CYCLES'
        cy = scene.cycles
        cy.samples = 128
        cy.use_adaptive_sampling = True
        cy.adaptive_threshold = 0.02
        cy.use_denoising = True
        # Try GPU OptiX
        prefs = bpy.context.preferences.addons.get('cycles')
        if prefs:
            cprefs = prefs.preferences
            # try optix then cuda
            for backend in ['OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'NONE']:
                try:
                    cprefs.compute_device_type = backend
                    cprefs.get_devices()
                    # enable all GPU devices of that type
                    gpu_found = False
                    for dev in cprefs.devices:
                        if dev.type != 'CPU':
                            dev.use = True
                            gpu_found = True
                        else:
                            dev.use = False
                    if gpu_found or backend == 'NONE':
                        print(f"[render] compute_device_type={backend}")
                        break
                except Exception as e:
                    continue
        cy.device = 'GPU'
        scene.render.resolution_percentage = 100
        # motion blur off for clarity (product viz)
        scene.render.use_motion_blur = False

    # Output (Blender 4/5: set media_type before file_format for video)
    img = scene.render.image_settings
    try:
        img.media_type = 'VIDEO'
    except Exception:
        pass
    try:
        img.file_format = 'FFMPEG'
    except Exception:
        # fallback
        img.file_format = 'PNG'
    ff = scene.render.ffmpeg
    ff.format = 'MPEG4'
    ff.codec = 'H264'
    ff.constant_rate_factor = 'HIGH' if mode == 'fast' else 'MEDIUM'
    ff.ffmpeg_preset = 'GOOD'
    ff.gopsize = 18
    ff.audio_codec = 'NONE'
    return scene

def setup_world():
    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = srgb_to_linear((0.88,0.89,0.92,1))
        bg.inputs["Strength"].default_value = 0.6
    return world

def save_blend(path):
    bpy.ops.wm.save_as_mainfile(filepath=path)

def render_animation(out_path):
    bpy.context.scene.render.filepath = out_path
    bpy.ops.render.render(animation=True)
    print(f"[render] wrote {out_path}")

def main():
    # parse args after --
    argv = sys.argv
    args = argv[argv.index("--")+1:] if "--" in argv else []
    do_fast = "--render-fast" in args
    do_hq = "--render-hq" in args
    no_render = "--no-render" in args

    data = build_scene()
    scene = data["scene"]
    setup_lighting(data["collections"]["studio"])
    cam, target = setup_camera(data["parts"], scene)
    setup_world()
    animate_exploded(data["parts"], data["positions"], scene)

    # frame camera to include full exploded + assembled motion
    # adjust camera clip and ensure target visible
    cam.data.clip_end = 100

    # Save blend
    blend_path = os.path.join(BUILD_DIR, "beehive_cinematic.blend")
    save_blend(blend_path)
    print(f"[build] saved {blend_path}")

    # Report basic measurements
    print("[dims] Langstroth 10-frame (inches):")
    for k in ["box_outer_length","box_outer_width","deep_height","medium_height","board_thickness"]:
        print(f"  {k}: {CFG[k]}")

    if do_fast and not no_render:
        configure_render(scene, mode="fast")
        out = os.path.join(RENDER_DIR, "beehive_fast_preview.mp4")
        render_animation(out)
        # restore resolution percent for blend
        scene.render.resolution_percentage = 100
        save_blend(blend_path)

    if do_hq and not no_render:
        configure_render(scene, mode="hq")
        out = os.path.join(RENDER_DIR, "beehive_hq.mp4")
        render_animation(out)
        save_blend(blend_path)

    # print summary json
    summary = {
        "ok": True,
        "blend": blend_path,
        "fast_video": os.path.join(RENDER_DIR, "beehive_fast_preview.mp4") if do_fast else None,
        "hq_video": os.path.join(RENDER_DIR, "beehive_hq.mp4") if do_hq else None,
        "config_inches": {k:v for k,v in CFG.items() if isinstance(v,(int,float))},
        "frames": [scene.frame_start, scene.frame_end, scene.render.fps],
    }
    print("SUMMARY_JSON:" + json.dumps(summary))

if __name__ == "__main__":
    main()



