p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

old = r'''def make_bottom_board(col, wood_mat):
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
    return obj'''
new = r'''def make_bottom_board(col, wood_mat):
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

    # Ramp/landing slope at entrance (separate object for clarity)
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
    return obj'''
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
