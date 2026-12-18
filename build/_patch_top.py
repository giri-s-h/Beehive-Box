p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive.py"
s=open(p,encoding='utf-8').read()
old = """def make_telescoping_cover(col, wood_mat, metal_mat):
    name = "TelescopingCover"
    over = inch(CFG["telescoping_overhang"])
    l = inch(CFG["box_outer_length"]) + over*2
    w = inch(CFG["box_outer_width"]) + over*2
    h = inch(CFG["telescoping_cover_height"])
    lip = inch(CFG["telescoping_lip"])
    top_t = inch(0.5)
    # top panel
    top = make_box(f"{name}_Top", (l, w, top_t), (0,0,h - top_t/2))
    # skirt sides
    front = make_box(f"{name}_SkirtF", (l, inch(0.5), lip), (0, -w/2 + inch(0.25), h - top_t - lip/2))
    back  = make_box(f"{name}_SkirtB", (l, inch(0.5), lip), (0,  w/2 - inch(0.25), h - top_t - lip/2))
    left  = make_box(f"{name}_SkirtL", (inch(0.5), w - inch(1.0), lip), (-l/2 + inch(0.25), 0, h - top_t - lip/2))
    right = make_box(f"{name}_SkirtR", (inch(0.5), w - inch(1.0), lip), ( l/2 - inch(0.25), 0, h - top_t - lip/2))
    # metal cap (thin sheet over top, slightly larger)
    cap = make_box(f"{name}_MetalCap", (l + inch(0.1), w + inch(0.1), inch(0.06)), (0,0,h + inch(0.03)))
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

    # metal cap separate (different material)
    cap.name = f"{name}_Metal"
    set_origin_to_base_center(cap)
    add_bevel(cap, width=0.001, segments=2)
    shade_smooth(cap)
    assign_mat(cap, metal_mat)
    link_obj(cap, col)
    # parent metal cap to wood cover
    cap.parent = wood
    cap.matrix_parent_inverse = wood.matrix_world.inverted()
    return wood, cap"""
new = """def make_telescoping_cover(col, wood_mat, metal_mat):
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
    return wood, cap"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
