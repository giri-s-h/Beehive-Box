p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

# Camera fix - wider
old = """def setup_camera(scene, target_z=0.35):
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0,0,target_z))
    target=bpy.context.active_object; target.name="Cam_Target"
    bpy.ops.object.camera_add(location=(2.2,-2.4,1.2))
    cam=bpy.context.active_object; cam.name="Camera_Main"
    cam.data.lens=50; cam.data.sensor_width=36; cam.data.clip_start=0.01; cam.data.clip_end=100
    con=cam.constraints.new('TRACK_TO'); con.target=target; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
    scene.camera=cam
    return cam, target"""
new = """def setup_camera(scene, target_z=0.35):
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0,0,target_z))
    target=bpy.context.active_object; target.name="Cam_Target"
    bpy.ops.object.camera_add(location=(2.8,-3.0,1.5))
    cam=bpy.context.active_object; cam.name="Camera_Main"
    cam.data.lens=42; cam.data.sensor_width=36; cam.data.clip_start=0.01; cam.data.clip_end=100
    con=cam.constraints.new('TRACK_TO'); con.target=target; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
    scene.camera=cam
    return cam, target"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
