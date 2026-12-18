p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

old = """    ramp_L = mm(CFG["landing_L"]) + mm(20)
    ramp_W = ent_w - mm(10)
    ramp_H = deck_t
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-boxL/2 - ramp_L/2 + mm(2), 0, ramp_H/2))
    ramp = bpy.context.active_object
    ramp.name = "Base_EntranceRamp"
    ramp.scale = (ramp_L, ramp_W, ramp_H)
    apply_xform(ramp, loc=False, rot=True, scale=True)
    # taper ramp into a proper slope (front tip near ground, back meets deck height)
    mesh = ramp.data"""
new = """    ramp_L = mm(CFG["landing_L"]) + mm(40)
    ramp_W = W  # full width of the base
    ramp_H = deck_t
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-boxL/2 - ramp_L/2 + mm(2), 0, ramp_H/2))
    ramp = bpy.context.active_object
    ramp.name = "Base_EntranceRamp"
    ramp.scale = (ramp_L, ramp_W, ramp_H)
    apply_xform(ramp, loc=False, rot=True, scale=True)
    # gentle slope from thin front lip to deck height
    mesh = ramp.data"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
s=s.replace(old,new)
open(p,'w',encoding='utf-8').write(s)
print('ok')
