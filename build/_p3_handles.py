p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

# Fix handle cuts: don't go through outer edge so they don't shine through.
# Make recess only on outside face (depth limited) and ensure cutter doesn't exceed wall.
old = r'''    # Recessed handholds on left/right outer walls
    if add_handles:
        hw = mm(100.0); hh = mm(25.0); hd = mm(12.0)
        zc = h - mm(45.0)
        for side, sx, target in [("L", -l/2, left), ("R", l/2, right)]:
            cutter = make_box(f"{name}_Hand_{side}", (hd*2.2, hw, hh), (sx, 0, zc))
            boolean_diff(target, cutter, "HandCut")
            bpy.data.objects.remove(cutter, do_unlink=True)
            # finger relief
            cutter2 = make_box(f"{name}_Hand2_{side}", (hd*1.2, hw-mm(15), mm(8)), (sx, 0, zc - hh/2 + mm(4)))
            boolean_diff(target, cutter2, "HandCut2")
            bpy.data.objects.remove(cutter2, do_unlink=True)'''
new = r'''    # Recessed handholds on left/right outer walls (shallow, do not pass through wall)
    if add_handles:
        hw = mm(100.0); hh = mm(22.0); hd = mm(8.0)  # shallow recess
        zc = h - mm(45.0)
        for side, sx, target in [("L", -l/2, left), ("R", l/2, right)]:
            # cutter positioned so it only bites into outer face, not through inner face
            cx = sx + (hd/2) if sx < 0 else sx - (hd/2)
            cutter = make_box(f"{name}_Hand_{side}", (hd, hw, hh), (cx, 0, zc))
            boolean_diff(target, cutter, "HandCut")
            bpy.data.objects.remove(cutter, do_unlink=True)
            # finger relief (smaller, also shallow)
            cx2 = sx + (hd*0.35) if sx < 0 else sx - (hd*0.35)
            cutter2 = make_box(f"{name}_Hand2_{side}", (hd*0.7, hw-mm(20), mm(7)), (cx2, 0, zc - hh/2 + mm(3)))
            boolean_diff(target, cutter2, "HandCut2")
            bpy.data.objects.remove(cutter2, do_unlink=True)'''
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
