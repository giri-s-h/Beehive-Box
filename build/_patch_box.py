p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive.py"
s=open(p,encoding='utf-8').read()

old = r'''def make_hive_box(name, outer_l, outer_w, height, board_t, col, mat, add_handles=True):
    """Hollow box (open top/bottom) made from 4 boards. Origin at bottom-center."""
    l = inch(outer_l); w = inch(outer_w); h = inch(height); t = inch(board_t)
    parts = []
    # front/back boards (along width, at +/-Y) - length spans full outer width? 
    # Langstroth: long sides overlap short sides or vice versa; we'll model simple butt joint box.
    # We'll make long sides (front/back) run full length X, short sides fit inside.
    # front ( -Y )
    front = make_box(f"{name}_Front", (l, t, h), (0, -w/2 + t/2, h/2))
    back  = make_box(f"{name}_Back",  (l, t, h), (0,  w/2 - t/2, h/2))
    left  = make_box(f"{name}_Left",  (t, w - 2*t, h), (-l/2 + t/2, 0, h/2))
    right = make_box(f"{name}_Right", (t, w - 2*t, h), ( l/2 - t/2, 0, h/2))
    parts = [front, back, left, right]

    # handles as recessed cutouts on left/right outer faces
    cutters = []
    if add_handles:
        hw = inch(CFG["handle_width"]); hh = inch(CFG["handle_height"]); hd = inch(CFG["handle_depth"])
        for side, sx in [("L", -l/2), ("R", l/2)]:
            cutter = make_box(f"{name}_HandleCut_{side}", (hd*2, hw, hh), (sx, 0, h - hh/2 - inch(0.5)))
            cutters.append(cutter)
        # apply boolean cuts
        for cutter in cutters:
            for p in [left, right]:
                # only cut the relevant side
                pass
        # simpler: cut left with left cutter, right with right cutter
        boolean_diff(left, cutters[0], "HandleCut")
        boolean_diff(right, cutters[1], "HandleCut")
        for c in cutters:
            bpy.data.objects.remove(c, do_unlink=True)

    # finger/hand grip notch alternative: also add small top rail detail? skip for clean look
    # join into one object
    deselect_all()
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    set_origin_to_base_center(obj)
    # add bevel
    add_bevel(obj, width=0.002, segments=2)
    shade_smooth(obj)
    assign_mat(obj, mat)
    link_obj(obj, col)
    return obj'''
new = r'''def make_hive_box(name, outer_l, outer_w, height, board_t, col, mat, add_handles=True):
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
    return obj'''
if old not in s:
    print('NOT FOUND')
    raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
