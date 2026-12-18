p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

# Darker/browner wood materials
old = """    # Materials (painted white, blue, yellow hive boxes + natural for some parts)
    white = make_wood_material("Paint_White", (0.93,0.93,0.91), rough=0.55)
    blue = make_wood_material("Paint_Blue", (0.23,0.42,0.72), rough=0.55)
    yellow = make_wood_material("Paint_Yellow", (0.95,0.78,0.20), rough=0.55)
    wood_nat = make_wood_material("Wood_Natural", (0.82,0.68,0.48), rough=0.6)
    metal = make_metal_material("Metal_Galvanized")
    found_mat = make_plastic_material("Foundation_Plastic", (0.92,0.78,0.25,1))
    wire_mat = make_metal_grid_material("Metal_Wire")"""
new = """    # Materials (painted white, blue, yellow hive boxes + natural for some parts)
    white = make_wood_material("Paint_White", (0.93,0.93,0.91), rough=0.55)
    blue = make_wood_material("Paint_Blue", (0.20,0.38,0.68), rough=0.55)
    yellow = make_wood_material("Paint_Yellow", (0.92,0.74,0.18), rough=0.55)
    # Darker realistic brown for frames/base
    wood_nat = make_wood_material("Wood_Natural", (0.42,0.28,0.16), rough=0.62)
    metal = make_metal_material("Metal_Galvanized")
    found_mat = make_plastic_material("Foundation_Wax", (0.82,0.68,0.28,1))
    wire_mat = make_metal_grid_material("Metal_Wire")"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
