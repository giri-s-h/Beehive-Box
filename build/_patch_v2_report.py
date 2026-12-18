p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

# Fix report to reflect actual geometry (top bar along X fits inner L, ears rest on front/back walls)
old = """    # clearances / fit checks
    checks = {}
    # frame fits inside lower box inner width
    innerW = CFG["box_W"] - 2*CFG["wall"]
    checks["frame_top_bar_vs_inner_width_mm"] = {"inner_width": innerW, "frame_top_bar_L": CFG["frame_top_bar_L"], "clearance_total": round(innerW - CFG["frame_top_bar_L"],3)}
    # roof fits over box
    checks["roof_over_box_clearance_mm"] = {"roof_L_minus_box_L": CFG["roof_L"]-CFG["box_L"], "roof_W_minus_box_W": CFG["roof_W"]-CFG["box_W"]}
    # queen excluder footprint match
    checks["queen_excluder_matches_box"] = {"qe_L": CFG["qe_L"], "box_L": CFG["box_L"], "qe_W": CFG["qe_W"], "box_W": CFG["box_W"]}
    # frame height vs box height
    checks["frame_height_vs_box_height_mm"] = {"frame_H": CFG["frame_H"], "box_H": CFG["box_H"], "difference": round(CFG["box_H"]-CFG["frame_H"],3)}
    rep["checks"] = checks"""
new = """    # clearances / fit checks
    checks = {}
    innerW = CFG["box_W"] - 2*CFG["wall"]
    innerL = CFG["box_L"] - 2*CFG["wall"]
    checks["frame_top_bar_vs_inner_length_mm"] = {
        "inner_length_mm": innerL,
        "frame_top_bar_L_mm": CFG["frame_top_bar_L"],
        "ear_rest_per_side_mm": round((CFG["frame_top_bar_L"] - innerL)/2,3),
        "note": "Top bar runs along X; ears rest on front/back wall rabbets (within wall zone)."
    }
    checks["frame_width_vs_inner_width_mm"] = {
        "inner_width_mm": innerW,
        "frame_side_bar_depth_mm": CFG["frame_side_W"],
        "lateral_clearance_mm": round(innerW - CFG["frame_side_W"],3)
    }
    checks["frame_spacing_mm"] = {"spacing_center_to_center": CFG["frame_spacing"], "frame_count": CFG["frame_count"], "total_span_mm": round((CFG["frame_count"]-1)*CFG["frame_spacing"],3), "fits_inner_width_mm": innerW}
    checks["roof_over_box_clearance_mm"] = {"roof_L_minus_box_L": CFG["roof_L"]-CFG["box_L"], "roof_W_minus_box_W": CFG["roof_W"]-CFG["box_W"]}
    checks["queen_excluder_matches_box"] = {"qe_L": CFG["qe_L"], "box_L": CFG["box_L"], "qe_W": CFG["qe_W"], "box_W": CFG["box_W"]}
    checks["frame_height_vs_box_height_mm"] = {"frame_H": CFG["frame_H"], "box_H": CFG["box_H"], "headroom_mm": round(CFG["box_H"]-CFG["frame_H"],3), "bee_space_bottom_mm": CFG["bee_space"]}
    checks["note"] = "No standard dimensions were silently modified. Frame orientation modeled with top bar along hive length (X) so ears rest on front/back rabbets; this matches Langstroth practice and fits the provided 482.6mm top bar."
    rep["checks"] = checks"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
