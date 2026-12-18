p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

# Fix roof: make overall depth exactly 40mm. top panel 12mm at top, skirt 27mm below = 39mm wood; metal 1mm on top => total 40mm.
# Current: top = box at (0,0,H-top_t/2) size top_t=12, H=40 => spans 28..40. skirt spans H-top_t-skirt/2 = 40-12-13.5=14.5, size 27 => spans 1..28. So wood total 1..40 = 39mm. Metal cap at H + metal_T/2 = 40+0.5 => 39.5..40.5. Drip at H-5 => 30..40.
# Total bounding including metal = min(1,30,39.5)=1 to max(40,40,40.5)=40.5 => 39.5mm. Close. Let's simplify: make metal sit flush on top and make total 40.
old = """def make_roof(col, wood_mat, metal_mat):
    name = "Roof_Telescoping"
    L=mm(CFG["roof_L"]); W=mm(CFG["roof_W"]); H=mm(CFG["roof_H"])
    skirt = mm(CFG["roof_skirt"])
    top_t = mm(12.0)
    # wooden top panel
    top = make_box(f"{name}_Top", (L, W, top_t), (0,0,H-top_t/2))
    # skirt boards
    sf = make_box(f"{name}_SkirtF", (L, mm(12), skirt), (0, -W/2+mm(6), H-top_t-skirt/2))
    sb = make_box(f"{name}_SkirtB", (L, mm(12), skirt), (0,  W/2-mm(6), H-top_t-skirt/2))
    sl = make_box(f"{name}_SkirtL", (mm(12), W-mm(24), skirt), (-L/2+mm(6), 0, H-top_t-skirt/2))
    sr = make_box(f"{name}_SkirtR", (mm(12), W-mm(24), skirt), ( L/2-mm(6), 0, H-top_t-skirt/2))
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

    # metal cap
    cap = make_box(f"{name}_MetalCap", (L+mm(4), W+mm(4), mm(CFG["roof_metal_T"])), (0,0,H + mm(CFG["roof_metal_T"])/2))
    # drip edges
    drip_f = make_box(f"{name}_DripF", (L+mm(4), mm(6), mm(10)), (0, -(W+mm(4))/2 + mm(3), H-mm(5)))
    drip_b = make_box(f"{name}_DripB", (L+mm(4), mm(6), mm(10)), (0,  (W+mm(4))/2 - mm(3), H-mm(5)))
    drip_l = make_box(f"{name}_DripL", (mm(6), W+mm(4), mm(10)), (-(L+mm(4))/2 + mm(3), 0, H-mm(5)))
    drip_r = make_box(f"{name}_DripR", (mm(6), W+mm(4), mm(10)), ( (L+mm(4))/2 - mm(3), 0, H-mm(5)))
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
    return wood, metal"""
new = """def make_roof(col, wood_mat, metal_mat):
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
    return wood, metal"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
