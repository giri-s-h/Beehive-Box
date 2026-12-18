import sys
p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive.py"
s=open(p,encoding='utf-8').read()
old = """def setup_camera(parts, scene):
    # target at mid hive
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0,0, inch(10)))
    target = bpy.context.active_object
    target.name = "Cam_Target"

    bpy.ops.object.camera_add(location=(1.3, -1.4, 0.9))
    cam = bpy.context.active_object
    cam.name = "Camera_Main"
    cam.data.lens = 55
    cam.data.sensor_width = 36
    cam.data.clip_start = 0.01
    cam.data.clip_end = 50

    # track to target
    track = cam.constraints.new('TRACK_TO')
    track.target = target
    track.track_axis = 'TRACK_NEGATIVE_Z'
    track.up_axis = 'UP_Y'

    scene.camera = cam
    return cam, target"""
new = """def setup_camera(parts, scene):
    # target at mid hive (center of full exploded+assembled range)
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0,0, inch(14)))
    target = bpy.context.active_object
    target.name = "Cam_Target"

    # Start farther back to fully cover exploded stack
    bpy.ops.object.camera_add(location=(2.4, -2.6, 1.25))
    cam = bpy.context.active_object
    cam.name = "Camera_Main"
    cam.data.lens = 48
    cam.data.sensor_width = 36
    cam.data.clip_start = 0.01
    cam.data.clip_end = 100

    # track to target
    track = cam.constraints.new('TRACK_TO')
    track.target = target
    track.track_axis = 'TRACK_NEGATIVE_Z'
    track.up_axis = 'UP_Y'

    scene.camera = cam
    return cam, target"""
if old not in s:
    print('NOT FOUND')
    sys.exit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
