p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()
# fix spacing report axis (now along Y)
old = """    # spacing check
    if len(parts["frames"])>=2:
        x0 = parts["frames"][0][0].location.x
        x1 = parts["frames"][1][0].location.x
        rep["frame_center_spacing_mm"] = mmv(abs(x1-x0))"""
new = """    # spacing check (frames spaced along Y)
    if len(parts["frames"])>=2:
        y0 = parts["frames"][0][0].location.y
        y1 = parts["frames"][1][0].location.y
        rep["frame_center_spacing_mm"] = mmv(abs(y1-y0))"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
