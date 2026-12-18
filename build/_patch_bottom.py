p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive.py"
s=open(p,encoding='utf-8').read()
old = """def make_bottom_board(col, mat):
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
    # front entrance cleat (shorter to create entrance) - leave gap in middle
    ent_w = inch(CFG["entrance_width"])
    front_left_w = (w - 2*rail - ent_w) / 2
    if front_left_w > 0:
        fl = make_box(f"{name}_FrontL", (rail, front_left_w, t+cleat_h), (-l/2 + rail/2, -ent_w/2 - front_left_w/2, (t+cleat_h)/2))
        fr = make_box(f"{name}_FrontR", (rail, front_left_w, t+cleat_h), (-l/2 + rail/2,  ent_w/2 + front_left_w/2, (t+cleat_h)/2))
        parts = [deck, rail_l, rail_r, back, fl, fr]
    else:
        parts = [deck, rail_l, rail_r, back]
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
    return obj"""
new = """def make_bottom_board(col, mat):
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
    return obj"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
