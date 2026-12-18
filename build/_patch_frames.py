p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive.py"
s=open(p,encoding='utf-8').read()
old = """def make_frame(col, mat, index=0, total=5, box_inner_l=0, box_inner_w=0, box_h=0):
    \"\"\"Simplified frame (top bar, two side bars, bottom bar).\"\"\"
    name = f"Frame_{index+1:02d}"
    t = inch(CFG["frame_thickness"])
    top_h = inch(CFG["frame_top_bar_height"])
    frame_h = box_h - inch(1.0)  # hangs below top
    frame_w = box_inner_w - inch(0.5)
    # top bar (rests on rabbet)
    top = make_box(f"{name}_Top", (t, frame_w + inch(0.5), top_h), (0,0,box_h - top_h/2))
    side_l = make_box(f"{name}_SideL", (t, inch(0.5), frame_h - top_h), (0, -frame_w/2 + inch(0.25), (frame_h-top_h)/2 + (box_h-frame_h)))
    side_r = make_box(f"{name}_SideR", (t, inch(0.5), frame_h - top_h), (0,  frame_w/2 - inch(0.25), (frame_h-top_h)/2 + (box_h-frame_h)))
    bottom = make_box(f"{name}_Bottom", (t, frame_w - inch(0.5), inch(0.375)), (0,0,box_h - frame_h + inch(0.1875)))
    deselect_all()
    for p in [top, side_l, side_r, bottom]: p.select_set(True)
    bpy.context.view_layer.objects.active = top
    bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    # position along X inside box
    spacing = (box_inner_l - inch(1.0)) / max(total,1)
    x = - (total-1)*spacing/2 + index*spacing
    obj.location.x = x
    set_origin_to_geometry(obj)
    assign_mat(obj, mat)
    link_obj(obj, col)
    return obj"""
new = """def make_frame(col, mat, index=0, total=5, box_inner_l=0, box_inner_w=0, box_h=0):
    \"\"\"Simplified frame (top bar with ears, side bars, bottom bar).\"\"\"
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
    return obj"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
