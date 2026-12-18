p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

old = """    # Materials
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
new = """    # Materials
    white = make_wood_material("Paint_White", (0.90,0.89,0.86), rough=0.55)
    blue = make_wood_material("Paint_Blue", (0.20,0.38,0.68), rough=0.55)
    yellow = make_wood_material("Paint_Yellow", (0.92,0.74,0.18), rough=0.55)
    # Darker realistic brown for internal frames
    wood_frame = make_wood_material("Wood_Frame_Dark", (0.42,0.28,0.16), rough=0.62)
    # Exterior wood painted off-white with subtle stains/rustiness
    wood_ext_white = make_paint_material("Paint_White_Exterior", (0.86,0.84,0.80), rough=0.62, stain_strength=0.22)
    metal = make_metal_material("Metal_Galvanized")
    found_mat = make_plastic_material("Foundation_Wax", (0.82,0.68,0.28,1))
    wire_mat = make_metal_grid_material("Metal_Wire")"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
