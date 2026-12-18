p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

# remove top bar center pierce cut
old = """    # Top bar (long along X). Ears extend beyond side bars.
    top = make_box(f"{name}_TopBar", (top_L, topW, topT), (0,0, H - topT/2))
    # Central pierced shape in top bar (decorative/handling cut) - does NOT go to extreme edges
    pierce = make_box(f"{name}_TopPierce", (mm(60), topW + mm(2), topT + mm(2)), (0,0,H-topT/2))
    boolean_diff(top, pierce, "TopPierce")
    bpy.data.objects.remove(pierce, do_unlink=True)"""
new = """    # Top bar (long along X). Ears extend beyond side bars. Continuous (no center break).
    top = make_box(f"{name}_TopBar", (top_L, topW, topT), (0,0, H - topT/2))"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
