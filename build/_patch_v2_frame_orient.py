p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

old = r'''def make_frame(index, col, wood_mat, found_mat):
    """Single deep Langstroth-style frame. Origin at center-bottom of frame."""
    name = f"Frame_{index+1:02d}"
    top_L = mm(CFG["frame_top_bar_L"])
    H = mm(CFG["frame_H"])
    topW = mm(CFG["frame_top_bar_W"])   # Y depth of top bar
    topT = mm(CFG["frame_top_bar_T"])    # thickness Z of top bar
    sideT = mm(CFG["frame_side_T"])      # X thickness
    sideW = mm(CFG["frame_side_W"])      # Y depth
    botT = mm(CFG["frame_bottom_T"])
    botW = mm(CFG["frame_bottom_W"])
    foundT = mm(CFG["foundation_T"])

    # Top bar (long along Y). Ears extend beyond side bars.
    top = make_box(f"{name}_TopBar", (topW, top_L, topT), (0,0, H - topT/2))
    # Side bars (hang down)
    inner_y = top_L/2 - mm(10)  # approximate ear inset
    side_h = H - topT
    side_l = make_box(f"{name}_SideL", (sideT, sideW, side_h), (0, -inner_y + sideW/2, side_h/2))
    side_r = make_box(f"{name}_SideR", (sideT, sideW, side_h), (0,  inner_y - sideW/2, side_h/2))
    # Bottom bar
    bot = make_box(f"{name}_BottomBar", (botT, (inner_y*2 - sideW), botW), (0,0, botW/2))

    # Foundation/comb (removable sheet) - plastic/yellowish
    found_h = side_h - botW - mm(5)
    found_w = (inner_y*2 - sideW - mm(6))
    found = make_box(f"{name}_Foundation", (foundT, found_w, found_h), (0,0, botW + found_h/2 + mm(2)))

    # join wooden parts
    deselect_all()
    for p in [top, side_l, side_r, bot]: p.select_set(True)
    bpy.context.view_layer.objects.active = top
    bpy.ops.object.join()
    frame = bpy.context.active_object
    frame.name = name
    set_origin_to_base_center(frame)
    add_bevel(frame, width=0.0006, segments=1)
    shade_smooth(frame)
    assign_mat(frame, wood_mat)
    link_obj(frame, col)

    # foundation as separate child object (removable)
    found.name = f"{name}_Foundation"
    set_origin_to_base_center(found)
    assign_mat(found, found_mat)
    link_obj(found, col)
    found.parent = frame
    found.matrix_parent_inverse = frame.matrix_world.inverted()
    return frame, found'''
new = r'''def make_frame(index, col, wood_mat, found_mat):
    """Single deep Langstroth-style frame. Origin at center-bottom of frame.
    Top bar runs along X (length of hive) so ears rest on rabbets on front/back walls.
    Frames are spaced along Y (width of hive)."""
    name = f"Frame_{index+1:02d}"
    top_L = mm(CFG["frame_top_bar_L"])  # 482.6mm along X
    H = mm(CFG["frame_H"])
    topW = mm(CFG["frame_top_bar_W"])   # depth of top bar (along Y) = 22mm
    topT = mm(CFG["frame_top_bar_T"])    # thickness Z of top bar
    sideT = mm(CFG["frame_side_T"])      # thickness along Y
    sideW = mm(CFG["frame_side_W"])      # depth along X
    botT = mm(CFG["frame_bottom_T"])
    botW = mm(CFG["frame_bottom_W"])
    foundT = mm(CFG["foundation_T"])

    # Top bar (long along X). Ears extend beyond side bars.
    top = make_box(f"{name}_TopBar", (top_L, topW, topT), (0,0, H - topT/2))
    # Side bars hang down; inset from top bar ends to leave ears
    inner_x = top_L/2 - mm(10)  # ear inset
    side_h = H - topT
    side_l = make_box(f"{name}_SideL", (sideW, sideT, side_h), (-inner_x + sideW/2, 0, side_h/2))
    side_r = make_box(f"{name}_SideR", (sideW, sideT, side_h), ( inner_x - sideW/2, 0, side_h/2))
    # Bottom bar
    bot = make_box(f"{name}_BottomBar", ((inner_x*2 - sideW), botT, botW), (0,0, botW/2))

    # Foundation/comb (removable sheet)
    found_h = side_h - botW - mm(5)
    found_l = (inner_x*2 - sideW - mm(6))
    found = make_box(f"{name}_Foundation", (found_l, foundT, found_h), (0,0, botW + found_h/2 + mm(2)))

    # join wooden parts
    deselect_all()
    for p in [top, side_l, side_r, bot]: p.select_set(True)
    bpy.context.view_layer.objects.active = top
    bpy.ops.object.join()
    frame = bpy.context.active_object
    frame.name = name
    set_origin_to_base_center(frame)
    add_bevel(frame, width=0.0006, segments=1)
    shade_smooth(frame)
    assign_mat(frame, wood_mat)
    link_obj(frame, col)

    # foundation as separate child object (removable)
    found.name = f"{name}_Foundation"
    set_origin_to_base_center(found)
    assign_mat(found, found_mat)
    link_obj(found, col)
    found.parent = frame
    found.matrix_parent_inverse = frame.matrix_world.inverted()
    return frame, found'''
if old not in s:
    print('NOT FOUND')
    raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
