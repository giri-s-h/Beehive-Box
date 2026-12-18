p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

old = """    # Ramp/landing slope at entrance (separate object for clarity)
    ramp_L = mm(CFG["landing_L"]) + mm(10)
    ramp_W = ent_w - mm(10)
    ramp_H = deck_t
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-boxL/2 - ramp_L/2 + mm(2), 0, ramp_H/2))
    ramp = bpy.context.active_object
    ramp.name = "Base_EntranceRamp"
    ramp.scale = (ramp_L, ramp_W, ramp_H)
    apply_xform(ramp, loc=False, rot=True, scale=True)
    # taper ramp into a wedge (lower front edge)
    # simple: rotate slightly and sink front - easier to bevel; use shear via edit not needed
    # make wedge by scaling vertices via modifier-like manual: use a simple tapered cube by moving verts
    mesh = ramp.data
    # select verts at front (most negative X) and lower them
    minx = min(v.co.x for v in mesh.vertices)
    for v in mesh.vertices:
        if abs(v.co.x - minx) < 1e-6:
            v.co.z = -ramp_H/2 + mm(1)  # near ground at front tip
    mesh.update()
    set_origin_to_geometry(ramp)
    add_bevel(ramp, width=0.001, segments=2)
    shade_smooth(ramp)
    assign_mat(ramp, wood_mat)
    link_obj(ramp, col)
    # parent ramp to base
    ramp.parent = obj
    ramp.matrix_parent_inverse = obj.matrix_world.inverted()
    return obj"""
new = """    # Ramp/landing slope at entrance (separate object for clarity)
    ramp_L = mm(CFG["landing_L"]) + mm(20)
    ramp_W = ent_w - mm(10)
    ramp_H = deck_t
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-boxL/2 - ramp_L/2 + mm(2), 0, ramp_H/2))
    ramp = bpy.context.active_object
    ramp.name = "Base_EntranceRamp"
    ramp.scale = (ramp_L, ramp_W, ramp_H)
    apply_xform(ramp, loc=False, rot=True, scale=True)
    # taper ramp into a proper slope (front tip near ground, back meets deck height)
    mesh = ramp.data
    minx = min(v.co.x for v in mesh.vertices)
    maxx = max(v.co.x for v in mesh.vertices)
    for v in mesh.vertices:
        if abs(v.co.x - minx) < 1e-6:
            # front edge: thin at ground
            v.co.z = -ramp_H/2 + mm(0.5)
        elif abs(v.co.x - maxx) < 1e-6:
            # back edge: full deck height
            v.co.z = ramp_H/2
    mesh.update()
    set_origin_to_geometry(ramp)
    add_bevel(ramp, width=0.001, segments=2)
    shade_smooth(ramp)
    assign_mat(ramp, wood_mat)
    link_obj(ramp, col)
    ramp.parent = obj
    ramp.matrix_parent_inverse = obj.matrix_world.inverted()
    return obj"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
