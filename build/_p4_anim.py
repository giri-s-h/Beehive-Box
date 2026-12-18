p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

old = """def animate(scene, parts, positions, cam, target, dim_col):
    scene.frame_start=1; scene.frame_end=420
    # Key positions
    base = parts["base"]; lower=parts["lower"]; upper=parts["upper"]; qe=parts["qe"]
    inner=parts["inner"]; roof=parts["roof"]; frames=parts["frames"]
    P = {k: Vector(v) if isinstance(v, tuple) else v for k,v in positions.items()}

    # Offsets for exploded
    up1 = Vector((0,0,0.25))
    up2 = Vector((0,0,0.45))
    up3 = Vector((0,0,0.65))
    up4 = Vector((0,0,0.85))
    up5 = Vector((0,0,1.05))"""
new = """def animate(scene, parts, positions, cam, target, dim_col):
    scene.frame_start=1; scene.frame_end=420
    # Key positions
    base = parts["base"]; lower=parts["lower"]; upper=parts["upper"]; qe=parts["qe"]
    inner=parts["inner"]; roof=parts["roof"]; frames=parts["frames"]
    frames_upper = parts.get("frames_upper", [])
    P = {k: Vector(v) if isinstance(v, tuple) else v for k,v in positions.items()}

    # Offsets for exploded
    up1 = Vector((0,0,0.25))
    up2 = Vector((0,0,0.45))
    up3 = Vector((0,0,0.65))
    up4 = Vector((0,0,0.85))
    up5 = Vector((0,0,1.05))"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
s=s.replace(old,new)

# store asm loc for upper frames too
old2 = """    for fr,found in frames:
        # store assembled loc (as plain tuple to avoid IDProperty array issues)
        fr["asm_loc"] = (fr.location.x, fr.location.y, fr.location.z)
        kf_loc(fr,1,fr.location); kf_loc(fr,40,fr.location)"""
new2 = """    for fr,found in frames:
        # store assembled loc (as plain tuple to avoid IDProperty array issues)
        fr["asm_loc"] = (fr.location.x, fr.location.y, fr.location.z)
        kf_loc(fr,1,fr.location); kf_loc(fr,40,fr.location)
    for fr,found in frames_upper:
        fr["asm_loc"] = (fr.location.x, fr.location.y, fr.location.z)
        kf_loc(fr,1,fr.location); kf_loc(fr,40,fr.location)"""
if old2 not in s:
    print('NOT FOUND2'); raise SystemExit(1)
s=s.replace(old2,new2)

# when raising upper box, keep upper frames with it initially? easier to keep them at their asm loc relative to world and then lift
# but upper box moves up at 120-170. Upper frames should move with it or be lifted separately. Better lift upper frames after upper box is raised.
# adjust: hold upper frames with upper box during raise
old3 = """    # 4. Raise upper hive box (120-170)
    kf_loc(upper,120,P["UpperBox"]); kf_loc(upper,170,P["UpperBox"]+up2); kf_loc(upper,420,P["UpperBox"]+up2)
    for obj,pos in [(qe,Vector((0,0,P["QEZ"]))),(lower,P["LowerBox"])]:
        kf_loc(obj,170,pos)
    kf_loc(inner,170,Vector((0,0,P["InnerZ"]))+up2)
    kf_loc(roof,170,Vector((0,0,P["RoofZ"]))+up3)"""
new3 = """    # 4. Raise upper hive box (120-170) - upper frames move with it
    kf_loc(upper,120,P["UpperBox"]); kf_loc(upper,170,P["UpperBox"]+up2); kf_loc(upper,420,P["UpperBox"]+up2)
    for fr,found in frames_upper:
        asm = Vector(fr["asm_loc"])
        kf_loc(fr,120,asm)
        kf_loc(fr,170,asm+up2)
        kf_loc(fr,420,asm+up2)
    for obj,pos in [(qe,Vector((0,0,P["QEZ"]))),(lower,P["LowerBox"])]:
        kf_loc(obj,170,pos)
    kf_loc(inner,170,Vector((0,0,P["InnerZ"]))+up2)
    kf_loc(roof,170,Vector((0,0,P["RoofZ"]))+up3)"""
if old3 not in s:
    print('NOT FOUND3'); raise SystemExit(1)
s=s.replace(old3,new3)

# hold upper frames during qe raise
old4 = """    # 5. Raise queen excluder (170-210)
    kf_loc(qe,170,Vector((0,0,P["QEZ"]))); kf_loc(qe,210,Vector((0,0,P["QEZ"]))+up1); kf_loc(qe,420,Vector((0,0,P["QEZ"]))+up1)
    kf_loc(lower,210,P["LowerBox"])
    kf_loc(upper,210,P["UpperBox"]+up2); kf_loc(inner,210,Vector((0,0,P["InnerZ"]))+up2); kf_loc(roof,210,Vector((0,0,P["RoofZ"]))+up3)"""
new4 = """    # 5. Raise queen excluder (170-210)
    kf_loc(qe,170,Vector((0,0,P["QEZ"]))); kf_loc(qe,210,Vector((0,0,P["QEZ"]))+up1); kf_loc(qe,420,Vector((0,0,P["QEZ"]))+up1)
    kf_loc(lower,210,P["LowerBox"])
    kf_loc(upper,210,P["UpperBox"]+up2); kf_loc(inner,210,Vector((0,0,P["InnerZ"]))+up2); kf_loc(roof,210,Vector((0,0,P["RoofZ"]))+up3)
    for fr,found in frames_upper:
        asm = Vector(fr["asm_loc"])
        kf_loc(fr,210,asm+up2)"""
if old4 not in s:
    print('NOT FOUND4'); raise SystemExit(1)
s=s.replace(old4,new4)

# lift upper frames individually (210-270) then lower frames (270-330)
old5 = """    # 6. Lift frames individually (210-330)
    # keep frames assembled until 210
    for fr,found in frames:
        kf_loc(fr,210,Vector(fr["asm_loc"]))
    t = 210
    for i,(fr,found) in enumerate(frames):
        t0 = t + i*10
        t1 = t0 + 18
        up = Vector((0,0,0.35 + 0.01*i))
        side = Vector((0, 0.12 + i*0.008, 0))  # fan out slightly for visibility (along spacing axis)
        kf_loc(fr, t0, Vector(fr["asm_loc"]))
        kf_loc(fr, t1, Vector(fr["asm_loc"]) + up + side)
        kf_loc(fr, 330, Vector(fr["asm_loc"]) + up + side)
    # hold all lifted to 340
    for i,(fr,found) in enumerate(frames):
        up = Vector((0,0,0.35 + 0.01*i)); side = Vector((0, 0.12 + i*0.008, 0))
        kf_loc(fr,340, Vector(fr["asm_loc"]) + up + side)"""
new5 = """    # 6. Lift frames individually (upper then lower) (210-340)
    # Upper frames (no wax sheets) lift first
    for fr,found in frames_upper:
        kf_loc(fr,210,Vector(fr["asm_loc"]) + up2)
    t = 210
    for i,(fr,found) in enumerate(frames_upper):
        t0 = t + i*5
        t1 = t0 + 12
        up = Vector((0,0,0.55 + 0.01*i))
        side = Vector((0, 0.12 + i*0.008, 0))
        kf_loc(fr, t0, Vector(fr["asm_loc"]) + up2)
        kf_loc(fr, t1, Vector(fr["asm_loc"]) + up + side)
        kf_loc(fr, 340, Vector(fr["asm_loc"]) + up + side)

    # Lower frames (with wax sheets)
    for fr,found in frames:
        kf_loc(fr,260,Vector(fr["asm_loc"]))
    t = 265
    for i,(fr,found) in enumerate(frames):
        t0 = t + i*5
        t1 = t0 + 12
        up = Vector((0,0,0.35 + 0.01*i))
        side = Vector((0, 0.12 + i*0.008, 0))
        kf_loc(fr, t0, Vector(fr["asm_loc"]))
        kf_loc(fr, t1, Vector(fr["asm_loc"]) + up + side)
        kf_loc(fr, 340, Vector(fr["asm_loc"]) + up + side)"""
if old5 not in s:
    print('NOT FOUND5'); raise SystemExit(1)
s=s.replace(old5,new5)

# hold upper frames at 340-370
old6 = """    # 7. Dimensional labels shown during exploded hold (340-370) - keep state
    # hold everything
    for obj,pos in [(roof,Vector((0,0,P["RoofZ"]))+up3),(inner,Vector((0,0,P["InnerZ"]))+up2),(upper,P["UpperBox"]+up2),(qe,Vector((0,0,P["QEZ"]))+up1),(lower,P["LowerBox"]),(base,Vector((0,0,P["BaseZ"])) )]:
        kf_loc(obj,340,pos); kf_loc(obj,370,pos)
    for i,(fr,found) in enumerate(frames):
        up = Vector((0,0,0.35 + 0.01*i)); side = Vector((0, 0.12 + i*0.008, 0))
        kf_loc(fr,370, Vector(fr["asm_loc"]) + up + side)"""
new6 = """    # 7. Dimensional labels shown during exploded hold (340-370) - keep state
    # hold everything
    for obj,pos in [(roof,Vector((0,0,P["RoofZ"]))+up3),(inner,Vector((0,0,P["InnerZ"]))+up2),(upper,P["UpperBox"]+up2),(qe,Vector((0,0,P["QEZ"]))+up1),(lower,P["LowerBox"]),(base,Vector((0,0,P["BaseZ"])) )]:
        kf_loc(obj,340,pos); kf_loc(obj,370,pos)
    for i,(fr,found) in enumerate(frames):
        up = Vector((0,0,0.35 + 0.01*i)); side = Vector((0, 0.12 + i*0.008, 0))
        kf_loc(fr,370, Vector(fr["asm_loc"]) + up + side)
    for i,(fr,found) in enumerate(frames_upper):
        up = Vector((0,0,0.55 + 0.01*i)); side = Vector((0, 0.12 + i*0.008, 0))
        kf_loc(fr,370, Vector(fr["asm_loc"]) + up + side)"""
if old6 not in s:
    print('NOT FOUND6'); raise SystemExit(1)
s=s.replace(old6,new6)

# reverse: include upper frames
old7 = """    # 8. Reverse to assemble (370-420) - simple reverse by keyframing assembled positions
    # frames back in reverse order
    for i,(fr,found) in enumerate(frames):
        # start returning
        idx = (len(frames)-1-i)
        fr2, _ = frames[idx]
        t0 = 370 + i*3
        t1 = t0 + 8
        up = Vector((0,0,0.35 + 0.01*idx)); side = Vector((0, 0.12 + idx*0.008, 0))
        kf_loc(fr2, t0, Vector(fr2["asm_loc"]) + up + side)
        kf_loc(fr2, t1, Vector(fr2["asm_loc"]))
        kf_loc(fr2, 420, Vector(fr2["asm_loc"]))
    # others reassemble
    kf_loc(qe, 390, Vector((0,0,P["QEZ"]))+up1); kf_loc(qe, 400, Vector((0,0,P["QEZ"]))); kf_loc(qe,420,Vector((0,0,P["QEZ"])))
    kf_loc(upper,395,P["UpperBox"]+up2); kf_loc(upper,405,P["UpperBox"]); kf_loc(upper,420,P["UpperBox"])
    kf_loc(inner,400,Vector((0,0,P["InnerZ"]))+up2); kf_loc(inner,410,Vector((0,0,P["InnerZ"]))); kf_loc(inner,420,Vector((0,0,P["InnerZ"])))
    kf_loc(roof,405,Vector((0,0,P["RoofZ"]))+up3); kf_loc(roof,418,Vector((0,0,P["RoofZ"]))); kf_loc(roof,420,Vector((0,0,P["RoofZ"])))
    kf_loc(lower,420,P["LowerBox"]); kf_loc(base,420,Vector((0,0,P["BaseZ"])))"""
new7 = """    # 8. Reverse to assemble (370-420)
    # lower frames back in reverse order
    for i,(fr,found) in enumerate(frames):
        idx = (len(frames)-1-i)
        fr2, _ = frames[idx]
        t0 = 370 + i*2
        t1 = t0 + 6
        up = Vector((0,0,0.35 + 0.01*idx)); side = Vector((0, 0.12 + idx*0.008, 0))
        kf_loc(fr2, t0, Vector(fr2["asm_loc"]) + up + side)
        kf_loc(fr2, t1, Vector(fr2["asm_loc"]))
        kf_loc(fr2, 420, Vector(fr2["asm_loc"]))
    # upper frames back in
    for i,(fr,found) in enumerate(frames_upper):
        idx = (len(frames_upper)-1-i)
        fr2, _ = frames_upper[idx]
        t0 = 385 + i*2
        t1 = t0 + 6
        up = Vector((0,0,0.55 + 0.01*idx)); side = Vector((0, 0.12 + idx*0.008, 0))
        kf_loc(fr2, t0, Vector(fr2["asm_loc"]) + up + side)
        kf_loc(fr2, t1, Vector(fr2["asm_loc"]) + up2)
        kf_loc(fr2, 420, Vector(fr2["asm_loc"]))
    # others reassemble
    kf_loc(qe, 395, Vector((0,0,P["QEZ"]))+up1); kf_loc(qe, 402, Vector((0,0,P["QEZ"]))); kf_loc(qe,420,Vector((0,0,P["QEZ"])))
    kf_loc(upper,398,P["UpperBox"]+up2); kf_loc(upper,408,P["UpperBox"]); kf_loc(upper,420,P["UpperBox"])
    for fr,found in frames_upper:
        kf_loc(fr,408,Vector(fr["asm_loc"])) # settle with upper box
    kf_loc(inner,402,Vector((0,0,P["InnerZ"]))+up2); kf_loc(inner,412,Vector((0,0,P["InnerZ"]))); kf_loc(inner,420,Vector((0,0,P["InnerZ"])))
    kf_loc(roof,406,Vector((0,0,P["RoofZ"]))+up3); kf_loc(roof,418,Vector((0,0,P["RoofZ"]))); kf_loc(roof,420,Vector((0,0,P["RoofZ"])))
    kf_loc(lower,420,P["LowerBox"]); kf_loc(base,420,Vector((0,0,P["BaseZ"])))"""
if old7 not in s:
    print('NOT FOUND7'); raise SystemExit(1)
s=s.replace(old7,new7)
open(p,'w',encoding='utf-8').write(s)
print('ok')
