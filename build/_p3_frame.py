p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

old = r'''def make_frame(index, col, wood_mat, found_mat):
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
new = r'''def make_frame(index, col, wood_mat, found_mat):
    """Single deep Langstroth-style frame. Origin at center-bottom of frame.
    Top bar runs along X (length of hive) so ears rest on rabbets on front/back walls.
    Frames are spaced along Y (width of hive).
    Spec: top bar length 482.6mm, overall frame height 231.775mm."""
    name = f"Frame_{index+1:02d}"
    top_L = mm(CFG["frame_top_bar_L"])  # 482.6mm along X
    H = mm(CFG["frame_H"])
    # Visual proportions tuned to reference: thinner top bar, thicker side bars
    topW = mm(22.0)    # depth of top bar (along Y)
    topT = mm(10.0)    # thinner top bar thickness Z
    sideT = mm(10.0)   # thickness along Y (visible edge)
    sideW = mm(38.0)   # thicker side bar depth along X (vertical side members)
    botT = mm(10.0)
    botW = mm(15.0)
    foundT = mm(CFG["foundation_T"])

    # Top bar (long along X). Ears extend beyond side bars.
    top = make_box(f"{name}_TopBar", (top_L, topW, topT), (0,0, H - topT/2))
    # Central pierced shape in top bar (decorative/handling cut) - does NOT go to extreme edges
    pierce = make_box(f"{name}_TopPierce", (mm(60), topW + mm(2), topT + mm(2)), (0,0,H-topT/2))
    boolean_diff(top, pierce, "TopPierce")
    bpy.data.objects.remove(pierce, do_unlink=True)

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

    return frame, found'''
if old not in s:
    print('NOT FOUND')
    # debug
    idx=s.find('def make_frame')
    print('idx',idx)
    raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
