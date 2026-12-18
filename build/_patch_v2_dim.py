p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()
# fix dim line for frame spacing to show along Y now
old = """    # frame spacing
    # show spacing between frame 1 and 2 at top
    fz = positions["FramesBaseZ"] + mm(CFG["frame_H"]) + mm(10)
    fx0 = - (CFG["frame_count"]-1)*mm(CFG["frame_spacing"])/2
    fs = make_dim_line("Dim_FrameSpacing", (fx0, 0, fz), (fx0+mm(CFG["frame_spacing"]), 0, fz), f"Frame spacing {CFG['frame_spacing']} mm c/c", dim_col, (0,0,0.015))"""
new = """    # frame spacing (along Y)
    fz = positions["FramesBaseZ"] + mm(CFG["frame_H"]) + mm(10)
    fy0 = - (CFG["frame_count"]-1)*mm(CFG["frame_spacing"])/2
    fs = make_dim_line("Dim_FrameSpacing", (0, fy0, fz), (0, fy0+mm(CFG["frame_spacing"]), fz), f"Frame spacing {CFG['frame_spacing']} mm c/c", dim_col, (0,0.03,0.015))"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
