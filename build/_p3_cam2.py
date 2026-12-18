p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

old = """    # Camera animation - orbit and keep full model in frame (floating)
    radius = 1.8
    z = 0.55
    start_angle = math.radians(-60)
    end_angle = math.radians(70)
    for f in [1, 80, 160, 240, 320, 370, 420]:
        t = (f-1)/(420-1)
        tt = t*t*(3-2*t)
        ang = start_angle + (end_angle-start_angle)*tt
        r = radius - 0.15*math.sin(t*math.pi)
        zz = z + 0.15*math.sin(t*math.pi)
        cam.location = Vector((r*math.sin(ang), -r*math.cos(ang), zz))
        cam.keyframe_insert(data_path="location", frame=f)
    # lens
    cam.data.lens = 45; cam.data.keyframe_insert(data_path="lens", frame=1)
    cam.data.lens = 45; cam.data.keyframe_insert(data_path="lens", frame=120)
    cam.data.lens = 55; cam.data.keyframe_insert(data_path="lens", frame=340) # detail on labels/frames
    cam.data.lens = 48; cam.data.keyframe_insert(data_path="lens", frame=420)

    # target
    target.location = Vector((0,0,0.35)); target.keyframe_insert(data_path="location", frame=1)
    target.location = Vector((0,0,0.42)); target.keyframe_insert(data_path="location", frame=160)
    target.location = Vector((0,0,0.38)); target.keyframe_insert(data_path="location", frame=320)
    target.location = Vector((0,0,0.35)); target.keyframe_insert(data_path="location", frame=420)"""
new = """    # Camera animation - wide orbit, always fully framing model
    radius = 2.8
    z = 1.15
    start_angle = math.radians(-60)
    end_angle = math.radians(70)
    for f in [1, 80, 160, 240, 320, 370, 420]:
        t = (f-1)/(420-1)
        tt = t*t*(3-2*t)
        ang = start_angle + (end_angle-start_angle)*tt
        r = radius - 0.10*math.sin(t*math.pi)
        zz = z + 0.10*math.sin(t*math.pi)
        cam.location = Vector((r*math.sin(ang), -r*math.cos(ang), zz))
        cam.keyframe_insert(data_path="location", frame=f)
    # lens - keep wide so nothing is cropped
    cam.data.lens = 38; cam.data.keyframe_insert(data_path="lens", frame=1)
    cam.data.lens = 40; cam.data.keyframe_insert(data_path="lens", frame=160)
    cam.data.lens = 42; cam.data.keyframe_insert(data_path="lens", frame=340)
    cam.data.lens = 40; cam.data.keyframe_insert(data_path="lens", frame=420)

    # target - center on stack
    target.location = Vector((0,0,0.38)); target.keyframe_insert(data_path="location", frame=1)
    target.location = Vector((0,0,0.45)); target.keyframe_insert(data_path="location", frame=160)
    target.location = Vector((0,0,0.42)); target.keyframe_insert(data_path="location", frame=320)
    target.location = Vector((0,0,0.38)); target.keyframe_insert(data_path="location", frame=420)"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
