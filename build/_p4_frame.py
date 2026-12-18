p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

old = r'''def make_frame(index, col, wood_mat, found_mat):
    """Single deep Langstroth-style frame. Origin at center-bottom of frame.
    Top bar runs along X (length of hive) so ears rest on rabbets on front/back walls.
    Frames are spaced along Y (width of hive).
    Spec: top bar length 482.6mm, overall frame height 231.775mm."""
    name = f"Frame_{index+1:02d}"'''
new = r'''def make_frame(index, col, wood_mat, found_mat, name_prefix="Frame", include_foundation=True):
    """Single deep Langstroth-style frame. Origin at center-bottom of frame.
    Top bar runs along X (length of hive) so ears rest on rabbets on front/back walls.
    Frames are spaced along Y (width of hive).
    Spec: top bar length 482.6mm, overall frame height 231.775mm."""
    name = f"{name_prefix}_{index+1:02d}"'''
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
s=s.replace(old,new)

# foundation conditional
old2 = """    # Foundation/wax sheet (removable) - sits in central space
    found_h = side_h - botW - mm(10)
    found_l = (inner_x*2 - sideW - mm(10))
    found = make_box(f"{name}_Foundation", (found_l, foundT, found_h), (0,0, botW + found_h/2 + mm(4)))"""
new2 = """    # Foundation/wax sheet (removable) - sits in central space
    found = None
    if include_foundation:
        found_h = side_h - botW - mm(10)
        found_l = (inner_x*2 - sideW - mm(10))
        found = make_box(f"{name}_Foundation", (found_l, foundT, found_h), (0,0, botW + found_h/2 + mm(4)))"""
if old2 not in s:
    print('NOT FOUND2'); raise SystemExit(1)
s=s.replace(old2,new2)

old3 = """    # foundation as separate child object (removable)
    found.name = f"{name}_Foundation"
    set_origin_to_base_center(found)
    assign_mat(found, found_mat)
    link_obj(found, col)
    found.parent = frame
    found.matrix_parent_inverse = frame.matrix_world.inverted()"""
new3 = """    # foundation as separate child object (removable)
    if found is not None:
        found.name = f"{name}_Foundation"
        set_origin_to_base_center(found)
        assign_mat(found, found_mat)
        link_obj(found, col)
        found.parent = frame
        found.matrix_parent_inverse = frame.matrix_world.inverted()"""
if old3 not in s:
    print('NOT FOUND3'); raise SystemExit(1)
s=s.replace(old3,new3)
open(p,'w',encoding='utf-8').write(s)
print('ok')
