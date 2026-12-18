p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

old = """    # Materials (painted white, blue, yellow hive boxes + natural for some parts)
    white = make_wood_material("Paint_White", (0.93,0.93,0.91), rough=0.55)
    blue = make_wood_material("Paint_Blue", (0.20,0.38,0.68), rough=0.55)
    yellow = make_wood_material("Paint_Yellow", (0.92,0.74,0.18), rough=0.55)
    # Darker realistic brown for frames/base
    wood_nat = make_wood_material("Wood_Natural", (0.42,0.28,0.16), rough=0.62)
    metal = make_metal_material("Metal_Galvanized")
    found_mat = make_plastic_material("Foundation_Wax", (0.82,0.68,0.28,1))
    wire_mat = make_metal_grid_material("Metal_Wire")"""
new = """    # Materials
    white = make_wood_material("Paint_White", (0.93,0.93,0.91), rough=0.55)
    blue = make_wood_material("Paint_Blue", (0.20,0.38,0.68), rough=0.55)
    yellow = make_wood_material("Paint_Yellow", (0.92,0.74,0.18), rough=0.55)
    # Darker realistic brown for internal frames
    wood_frame = make_wood_material("Wood_Frame_Dark", (0.42,0.28,0.16), rough=0.62)
    # Exterior wood painted white (base, roof wood, etc.) excl blue/yellow boxes
    wood_ext_white = make_wood_material("Paint_White_Exterior", (0.93,0.93,0.91), rough=0.55)
    metal = make_metal_material("Metal_Galvanized")
    found_mat = make_plastic_material("Foundation_Wax", (0.82,0.68,0.28,1))
    wire_mat = make_metal_grid_material("Metal_Wire")"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
s=s.replace(old,new)

# use wood_ext_white for base, roof, qe rim; wood_frame for frames
s=s.replace("""    # Base
    base = make_bottom_board(col_base, wood_nat)""",
"""    # Base (exterior wood painted white)
    base = make_bottom_board(col_base, wood_ext_white)""")
s=s.replace("""        fr, found = make_frame(i, col_frames, wood_nat, found_mat)""",
"""        fr, found = make_frame(i, col_frames, wood_frame, found_mat, name_prefix="Frame_Lower", include_foundation=True)""")
s=s.replace("""    # Queen excluder sits on top of lower box
    qe_z = lower_z + box_h
    qe, qe_grid = make_queen_excluder(col_qe, wood_nat, wire_mat)""",
"""    # Queen excluder sits on top of lower box
    qe_z = lower_z + box_h
    qe, qe_grid = make_queen_excluder(col_qe, wood_ext_white, wire_mat)""")
s=s.replace("""    # Roof
    roof_wood, roof_metal = make_roof(col_roof, wood_nat, metal)""",
"""    # Roof (exterior wood painted white)
    roof_wood, roof_metal = make_roof(col_roof, wood_ext_white, metal)""")
open(p,'w',encoding='utf-8').write(s)
print('ok')
