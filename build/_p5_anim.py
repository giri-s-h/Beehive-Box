p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

old_start = '''def animate(scene, parts, positions, cam, target, dim_col):
    scene.frame_start=1; scene.frame_end=420'''
old_end = """    # target - center on stack
    target.location = Vector((0,0,0.38)); target.keyframe_insert(data_path="location", frame=1)
    target.location = Vector((0,0,0.45)); target.keyframe_insert(data_path="location", frame=160)
    target.location = Vector((0,0,0.42)); target.keyframe_insert(data_path="location", frame=320)
    target.location = Vector((0,0,0.38)); target.keyframe_insert(data_path="location", frame=420)"""

start = s.find(old_start)
end = s.find(old_end)
if start==-1 or end==-1:
    print('NOT FOUND', start, end)
    raise SystemExit(1)
end = end + len(old_end)

new = r'''def animate(scene, parts, positions, cam, target, dim_col):
    scene.frame_start=1; scene.frame_end=480
    # Key positions
    base = parts["base"]; lower=parts["lower"]; upper=parts["upper"]; qe=parts["qe"]
    inner=parts["inner"]; roof=parts["roof"]; frames=parts["frames"]
    frames_upper = parts.get("frames_upper", [])
    P = {k: Vector(v) if isinstance(v, tuple) else v for k,v in positions.items()}

    up1 = Vector((0,0,0.25))
    up2 = Vector((0,0,0.45))
    up3 = Vector((0,0,0.65))

    # store asm locations
    for fr,found in frames:
        fr["asm_loc"] = (fr.location.x, fr.location.y, fr.location.z)
    for fr,found in frames_upper:
        fr["asm_loc"] = (fr.location.x, fr.location.y, fr.location.z)

    def place_all(f, roof_loc, inner_loc, upper_loc, qe_loc, lower_loc, base_loc, upper_frames_off=Vector((0,0,0)), lower_frames_locs=None):
        kf_loc(roof,f,roof_loc); kf_loc(inner,f,inner_loc); kf_loc(upper,f,upper_loc)
        kf_loc(qe,f,qe_loc); kf_loc(lower,f,lower_loc); kf_loc(base,f,base_loc)
        for i,(fr,found) in enumerate(frames_upper):
            asm = Vector(fr["asm_loc"])
            kf_loc(fr,f, asm + upper_frames_off)
        if lower_frames_locs:
            for i,(fr,found) in enumerate(frames):
                kf_loc(fr,f, lower_frames_locs[i])
        else:
            for fr,found in frames:
                kf_loc(fr,f, Vector(fr["asm_loc"]))

    # assembled positions
    roof_a = Vector((0,0,P["RoofZ"]))
    inner_a = Vector((0,0,P["InnerZ"]))
    upper_a = P["UpperBox"]
    qe_a = Vector((0,0,P["QEZ"]))
    lower_a = P["LowerBox"]
    base_a = Vector((0,0,P["BaseZ"]))

    # 1. assembled hold
    place_all(1, roof_a, inner_a, upper_a, qe_a, lower_a, base_a)
    place_all(40, roof_a, inner_a, upper_a, qe_a, lower_a, base_a)

    # 2. raise roof
    roof_up = roof_a + Vector((0,0.10,0.55))
    kf_loc(roof,70, roof_up)
    # hold others
    for obj,pos in [(inner,inner_a),(upper,upper_a),(qe,qe_a),(lower,lower_a),(base,base_a)]:
        kf_loc(obj,70,pos)

    # 3. raise inner cover
    inner_up = inner_a + Vector((-0.10,0.05,0.45))
    kf_loc(inner,100, inner_up); kf_loc(roof,100, roof_up)
    for obj,pos in [(upper,upper_a),(qe,qe_a),(lower,lower_a),(base,base_a)]: kf_loc(obj,100,pos)

    # 4. raise upper hive box (frames move with it)
    upper_up = upper_a + Vector((0.18,0,0.35))
    kf_loc(upper,140, upper_up); kf_loc(inner,140, inner_up); kf_loc(roof,140, roof_up)
    for i,(fr,found) in enumerate(frames_upper):
        asm = Vector(fr["asm_loc"])
        kf_loc(fr,140, asm + (upper_up - upper_a))
    for obj,pos in [(qe,qe_a),(lower,lower_a),(base,base_a)]: kf_loc(obj,140,pos)

    # 5. raise queen excluder
    qe_up = qe_a + Vector((-0.18,0.0,0.25))
    kf_loc(qe,175, qe_up)
    for obj,pos in [(upper,upper_up),(inner,inner_up),(roof,roof_up),(lower,lower_a),(base,base_a)]: kf_loc(obj,175,pos)
    for fr,found in frames_upper: kf_loc(fr,175, Vector(fr["asm_loc"]) + (upper_up-upper_a))

    # 6. lift upper frames individually and spread them out (no overlap)
    for fr,found in frames_upper:
        kf_loc(fr,175, Vector(fr["asm_loc"]) + (upper_up-upper_a))
    for i,(fr,found) in enumerate(frames_upper):
        asm = Vector(fr["asm_loc"])
        t0 = 175 + i*6
        t1 = t0 + 16
        # spread in a row to the side, elevated, no overlap
        spread = Vector((0.55, -0.22 + i*0.05, 0.35 + 0.005*i))
        kf_loc(fr,t0, asm + (upper_up-upper_a))
        kf_loc(fr,t1, asm + spread)
        kf_loc(fr,320, asm + spread)

    # 7. lift lower frames individually and spread them out
    for fr,found in frames:
        kf_loc(fr,240, Vector(fr["asm_loc"]))
    for i,(fr,found) in enumerate(frames):
        asm = Vector(fr["asm_loc"])
        t0 = 240 + i*6
        t1 = t0 + 16
        spread = Vector((-0.55, -0.22 + i*0.05, 0.20 + 0.005*i))
        kf_loc(fr,t0, asm)
        kf_loc(fr,t1, asm + spread)
        kf_loc(fr,320, asm + spread)

    # 8. move main parts to separated exploded positions (clear view, no overlap)
    # hold until 300 then spread
    for obj,pos in [(roof,roof_up),(inner,inner_up),(upper,upper_up),(qe,qe_up),(lower,lower_a),(base,base_a)]:
        kf_loc(obj,300,pos)

    roof_exp  = roof_a  + Vector((0.0,  0.35, 0.75))
    inner_exp = inner_a + Vector((-0.35, 0.20, 0.55))
    upper_exp = upper_a + Vector((0.45, -0.05, 0.35))
    qe_exp    = qe_a    + Vector((-0.45,-0.10, 0.30))
    lower_exp = lower_a + Vector((0.35, -0.25, 0.10))
    base_exp  = base_a  + Vector((-0.30,-0.25, 0.0))

    for obj,pos in [(roof,roof_exp),(inner,inner_exp),(upper,upper_exp),(qe,qe_exp),(lower,lower_exp),(base,base_exp)]:
        kf_loc(obj,340,pos)
        kf_loc(obj,390,pos)

    # keep frames in spread during exploded hold
    for i,(fr,found) in enumerate(frames_upper):
        asm=Vector(fr["asm_loc"]); spread=Vector((0.55, -0.22 + i*0.05, 0.35 + 0.005*i))
        kf_loc(fr,340, asm+spread); kf_loc(fr,390, asm+spread)
    for i,(fr,found) in enumerate(frames):
        asm=Vector(fr["asm_loc"]); spread=Vector((-0.55, -0.22 + i*0.05, 0.20 + 0.005*i))
        kf_loc(fr,340, asm+spread); kf_loc(fr,390, asm+spread)

    # 9. Reassemble (reverse) 390-480
    # bring main parts back
    for obj,exp,asm in [(base,base_exp,base_a),(lower,lower_exp,lower_a),(qe,qe_exp,qe_a),(upper,upper_exp,upper_a),(inner,inner_exp,inner_a),(roof,roof_exp,roof_a)]:
        kf_loc(obj,400,exp)
    # base/lower first
    kf_loc(base,420,base_a); kf_loc(lower,425,lower_a)
    # lower frames return
    for i,(fr,found) in enumerate(frames):
        idx = (len(frames)-1-i)
        fr2,_ = frames[idx]
        asm=Vector(fr2["asm_loc"]); spread=Vector((-0.55, -0.22 + idx*0.05, 0.20 + 0.005*idx))
        kf_loc(fr2,425, asm+spread)
        kf_loc(fr2,440, asm)
        kf_loc(fr2,480, asm)
    # qe
    kf_loc(qe,440,qe_a)
    # upper frames return
    for i,(fr,found) in enumerate(frames_upper):
        idx = (len(frames_upper)-1-i)
        fr2,_ = frames_upper[idx]
        asm=Vector(fr2["asm_loc"]); spread=Vector((0.55, -0.22 + idx*0.05, 0.35 + 0.005*idx))
        kf_loc(fr2,445, asm+spread)
        kf_loc(fr2,458, asm + (upper_up-upper_a))
        kf_loc(fr2,468, asm)
        kf_loc(fr2,480, asm)
    # upper box down
    kf_loc(upper,450,upper_up); kf_loc(upper,468,upper_a); kf_loc(upper,480,upper_a)
    # inner + roof
    kf_loc(inner,455,inner_up); kf_loc(inner,472,inner_a); kf_loc(inner,480,inner_a)
    kf_loc(roof,460,roof_up); kf_loc(roof,478,roof_a); kf_loc(roof,480,roof_a)
    # final hold
    for obj,pos in [(base,base_a),(lower,lower_a),(qe,qe_a),(upper,upper_a),(inner,inner_a),(roof,roof_a)]:
        kf_loc(obj,480,pos)

    # Dimension visibility: show during exploded/spread/labels phase
    for obj in dim_col.objects:
        kf_hide(obj, 1, True)
        kf_hide(obj, 59, True)
        kf_hide(obj, 60, False)
        kf_hide(obj, 480, False)

    # Camera animation - wide orbit, always fully framing model
    radius = 2.9
    z = 1.15
    start_angle = math.radians(-60)
    end_angle = math.radians(75)
    for f in [1, 80, 160, 240, 320, 390, 440, 480]:
        t = (f-1)/(480-1)
        tt = t*t*(3-2*t)
        ang = start_angle + (end_angle-start_angle)*tt
        r = radius - 0.10*math.sin(t*math.pi)
        zz = z + 0.10*math.sin(t*math.pi)
        cam.location = Vector((r*math.sin(ang), -r*math.cos(ang), zz))
        cam.keyframe_insert(data_path="location", frame=f)
    cam.data.lens = 38; cam.data.keyframe_insert(data_path="lens", frame=1)
    cam.data.lens = 40; cam.data.keyframe_insert(data_path="lens", frame=200)
    cam.data.lens = 42; cam.data.keyframe_insert(data_path="lens", frame=360)
    cam.data.lens = 40; cam.data.keyframe_insert(data_path="lens", frame=480)

    # target - center on stack
    target.location = Vector((0,0,0.38)); target.keyframe_insert(data_path="location", frame=1)
    target.location = Vector((0,0,0.45)); target.keyframe_insert(data_path="location", frame=180)
    target.location = Vector((0,0,0.42)); target.keyframe_insert(data_path="location", frame=340)
    target.location = Vector((0,0,0.38)); target.keyframe_insert(data_path="location", frame=480)'''
open(p,'w',encoding='utf-8').write(s[:start] + new + s[end:])
print('ok')
