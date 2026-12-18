p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive.py"
s=open(p,encoding='utf-8').read()
old = """    # Camera orbit: wide enough to cover full exploded stack, gentle cinematic arc
    cam = scene.camera
    target = bpy.data.objects.get("Cam_Target")
    radius = 2.6
    z = 1.15
    start_angle = math.radians(-60)
    end_angle = math.radians(55)
    for f in [1, 60, 120, 180, 240, 300]:
        t = (f-1) / (300-1)
        tt = t*t*(3-2*t)  # smoothstep
        ang = start_angle + (end_angle - start_angle) * tt
        # ease radius slightly in for detail but keep full coverage
        r = radius - 0.25*math.sin(t*math.pi)
        zz = z + 0.25*math.sin(t*math.pi)
        x = r * math.sin(ang)
        y = -r * math.cos(ang)
        cam.location = Vector((x, y, zz))
        cam.keyframe_insert(data_path="location", frame=f)
    # lens: keep wide enough to frame full model; slight push at hero moment
    cam.data.lens = 45
    cam.data.keyframe_insert(data_path="lens", frame=1)
    cam.data.lens = 48
    cam.data.keyframe_insert(data_path="lens", frame=150)
    cam.data.lens = 52
    cam.data.keyframe_insert(data_path="lens", frame=260)
    cam.data.lens = 50
    cam.data.keyframe_insert(data_path="lens", frame=300)

    # target tracks center of action (higher during exploded phase)
    target.location = Vector((0,0, inch(16)))
    target.keyframe_insert(data_path="location", frame=1)
    target.location = Vector((0,0, inch(13)))
    target.keyframe_insert(data_path="location", frame=120)
    target.location = Vector((0,0, inch(11)))
    target.keyframe_insert(data_path="location", frame=240)
    target.location = Vector((0,0, inch(11)))
    target.keyframe_insert(data_path="location", frame=300)"""
new = """    # Camera orbit: wide enough to cover full exploded stack, then gentle push for detail
    cam = scene.camera
    target = bpy.data.objects.get("Cam_Target")
    radius = 3.0
    z = 1.25
    start_angle = math.radians(-65)
    end_angle = math.radians(60)
    for f in [1, 60, 120, 180, 240, 300]:
        t = (f-1) / (300-1)
        tt = t*t*(3-2*t)  # smoothstep
        ang = start_angle + (end_angle - start_angle) * tt
        # keep wide during exploded phase, ease in slightly for assembled hero/detail
        r = radius - 0.15*math.sin(t*math.pi) - 0.35*max(0,(t-0.6)/0.4)
        zz = z + 0.20*math.sin(t*math.pi) - 0.15*max(0,(t-0.6)/0.4)
        x = r * math.sin(ang)
        y = -r * math.cos(ang)
        cam.location = Vector((x, y, zz))
        cam.keyframe_insert(data_path="location", frame=f)
    # lens: wide for exploded coverage, modest push for detail on assembled hive
    cam.data.lens = 40
    cam.data.keyframe_insert(data_path="lens", frame=1)
    cam.data.lens = 42
    cam.data.keyframe_insert(data_path="lens", frame=120)
    cam.data.lens = 48
    cam.data.keyframe_insert(data_path="lens", frame=240)
    cam.data.lens = 52
    cam.data.keyframe_insert(data_path="lens", frame=300)

    # target tracks center of action (higher during exploded phase, lower for assembled detail)
    target.location = Vector((0,0, inch(18)))
    target.keyframe_insert(data_path="location", frame=1)
    target.location = Vector((0,0, inch(15)))
    target.keyframe_insert(data_path="location", frame=90)
    target.location = Vector((0,0, inch(11)))
    target.keyframe_insert(data_path="location", frame=200)
    target.location = Vector((0,0, inch(9.5)))
    target.keyframe_insert(data_path="location", frame=300)"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
