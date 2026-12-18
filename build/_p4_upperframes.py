p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

old = """    # Frames inside lower box
    frames = []
    frame_count = CFG["frame_count"]
    spacing = mm(CFG["frame_spacing"])
    # frame top sits on rabbet: rabbet is 11mm deep, 12mm high at top inside. frame top bar thickness 19mm.
    # Let frame top bar rest at top of box minus a small recess: top of frame = lower_z + box_H - mm(3)
    box_h = mm(CFG["box_H"])
    frame_h = mm(CFG["frame_H"])
    frame_top_z = lower_z + box_h - mm(3)  # top surface of top bar
    frame_base_z = frame_top_z - frame_h
    # but ensure clearance above bottom: bee space
    min_base = lower_z + mm(CFG["bee_space"])
    if frame_base_z < min_base:
        frame_base_z = min_base
        frame_top_z = frame_base_z + frame_h
    for i in range(frame_count):
        fr, found = make_frame(i, col_frames, wood_frame, found_mat, name_prefix="Frame_Lower", include_foundation=True)
        # Frames spaced along Y (width). Top bar runs along X and rests on front/back rabbets.
        y = - (frame_count-1)*spacing/2 + i*spacing
        fr.location = Vector((0, y, frame_base_z))
        frames.append((fr, found))"""
new = """    # Frames inside lower box (with wax/foundation sheets)
    frames = []
    frame_count = CFG["frame_count"]
    spacing = mm(CFG["frame_spacing"])
    box_h = mm(CFG["box_H"])
    frame_h = mm(CFG["frame_H"])
    frame_top_z = lower_z + box_h - mm(3)  # top surface of top bar
    frame_base_z = frame_top_z - frame_h
    min_base = lower_z + mm(CFG["bee_space"])
    if frame_base_z < min_base:
        frame_base_z = min_base
        frame_top_z = frame_base_z + frame_h
    for i in range(frame_count):
        fr, found = make_frame(i, col_frames, wood_frame, found_mat, name_prefix="Frame_Lower", include_foundation=True)
        # Frames spaced along Y (width). Top bar runs along X and rests on front/back rabbets.
        y = - (frame_count-1)*spacing/2 + i*spacing
        fr.location = Vector((0, y, frame_base_z))
        frames.append((fr, found))"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
s=s.replace(old,new)

# add upper frames after upper box creation
old2 = """    # Upper hive box (yellow) sits on queen excluder
    upper = make_hive_box("UpperHiveBox", CFG["box_L"], CFG["box_W"], CFG["box_H"], CFG["wall"], col_upper, yellow, add_handles=True, add_rabbet=True)
    upper_z = qe_z + mm(CFG["qe_H"])
    upper.location = (0,0,upper_z)"""
new2 = """    # Upper hive box (yellow) sits on queen excluder
    upper = make_hive_box("UpperHiveBox", CFG["box_L"], CFG["box_W"], CFG["box_H"], CFG["wall"], col_upper, yellow, add_handles=True, add_rabbet=True)
    upper_z = qe_z + mm(CFG["qe_H"])
    upper.location = (0,0,upper_z)

    # Frames inside upper box (NO wax sheets, only 3 steel wires)
    frames_upper = []
    frame_top_z_u = upper_z + box_h - mm(3)
    frame_base_z_u = frame_top_z_u - frame_h
    min_base_u = upper_z + mm(CFG["bee_space"])
    if frame_base_z_u < min_base_u:
        frame_base_z_u = min_base_u
    for i in range(frame_count):
        fr, found = make_frame(i, col_frames, wood_frame, found_mat, name_prefix="Frame_Upper", include_foundation=False)
        y = - (frame_count-1)*spacing/2 + i*spacing
        fr.location = Vector((0, y, frame_base_z_u))
        frames_upper.append((fr, found))"""
if old2 not in s:
    print('NOT FOUND2'); raise SystemExit(1)
s=s.replace(old2,new2)

# include frames_upper in parts/positions
old3 = """    positions = {
        "BaseZ": base_z,
        "LowerBox": (0,0,lower_z),
        "UpperBox": (0,0,upper_z),
        "FramesBaseZ": frame_base_z,
        "QEZ": qe_z,
        "InnerZ": inner_z,
        "RoofZ": roof_z,
    }
    parts = {
        "base": base, "lower": lower, "upper": upper,
        "frames": frames, "qe": qe, "qe_grid": qe_grid,
        "inner": inner, "roof": roof_wood, "roof_metal": roof_metal,
    }"""
new3 = """    positions = {
        "BaseZ": base_z,
        "LowerBox": (0,0,lower_z),
        "UpperBox": (0,0,upper_z),
        "FramesBaseZ": frame_base_z,
        "FramesUpperBaseZ": frame_base_z_u,
        "QEZ": qe_z,
        "InnerZ": inner_z,
        "RoofZ": roof_z,
    }
    parts = {
        "base": base, "lower": lower, "upper": upper,
        "frames": frames, "frames_upper": frames_upper, "qe": qe, "qe_grid": qe_grid,
        "inner": inner, "roof": roof_wood, "roof_metal": roof_metal,
    }"""
if old3 not in s:
    print('NOT FOUND3'); raise SystemExit(1)
s=s.replace(old3,new3)
open(p,'w',encoding='utf-8').write(s)
print('ok')
