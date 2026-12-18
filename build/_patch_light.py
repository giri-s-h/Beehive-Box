p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive.py"
s=open(p,encoding='utf-8').read()
# improve lighting for detail
old = """def setup_lighting(col_studio):
    # Key light (area)
    bpy.ops.object.light_add(type='AREA', location=(1.2, -1.2, 1.5))
    key = bpy.context.active_object
    key.name = "Key_Light"
    key.data.energy = 120
    key.data.size = 1.2
    key.data.color = (1.0, 0.96, 0.92)
    key.rotation_euler = (math.radians(55), 0, math.radians(35))
    link_obj(key, col_studio)

    # Fill
    bpy.ops.object.light_add(type='AREA', location=(-1.4, -0.8, 1.0))
    fill = bpy.context.active_object
    fill.name = "Fill_Light"
    fill.data.energy = 40
    fill.data.size = 1.5
    fill.data.color = (0.9, 0.95, 1.0)
    fill.rotation_euler = (math.radians(65), 0, math.radians(-45))
    link_obj(fill, col_studio)

    # Rim/back
    bpy.ops.object.light_add(type='AREA', location=(0.8, 1.2, 1.6))
    rim = bpy.context.active_object
    rim.name = "Rim_Light"
    rim.data.energy = 80
    rim.data.size = 1.0
    rim.data.color = (1.0, 0.98, 0.95)
    rim.rotation_euler = (math.radians(120), 0, math.radians(160))
    link_obj(rim, col_studio)

    # World subtle
    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = srgb_to_linear((0.82,0.84,0.88,1))
        bg.inputs["Strength"].default_value = 0.35
    return key, fill, rim"""
new = """def setup_lighting(col_studio):
    # Key light (area) - warm sun-like
    bpy.ops.object.light_add(type='AREA', location=(1.8, -1.8, 2.2))
    key = bpy.context.active_object
    key.name = "Key_Light"
    key.data.energy = 180
    key.data.size = 1.6
    key.data.color = (1.0, 0.95, 0.88)
    key.rotation_euler = (math.radians(50), 0, math.radians(35))
    link_obj(key, col_studio)

    # Fill
    bpy.ops.object.light_add(type='AREA', location=(-2.0, -1.0, 1.4))
    fill = bpy.context.active_object
    fill.name = "Fill_Light"
    fill.data.energy = 70
    fill.data.size = 2.0
    fill.data.color = (0.88, 0.93, 1.0)
    fill.rotation_euler = (math.radians(65), 0, math.radians(-45))
    link_obj(fill, col_studio)

    # Rim/back - picks out edges/interlocks
    bpy.ops.object.light_add(type='AREA', location=(1.0, 1.8, 2.0))
    rim = bpy.context.active_object
    rim.name = "Rim_Light"
    rim.data.energy = 140
    rim.data.size = 1.2
    rim.data.color = (1.0, 0.98, 0.94)
    rim.rotation_euler = (math.radians(120), 0, math.radians(160))
    link_obj(rim, col_studio)

    # Low front kicker to show handle recesses
    bpy.ops.object.light_add(type='AREA', location=(0.0, -2.2, 0.6))
    kick = bpy.context.active_object
    kick.name = "Kicker_Light"
    kick.data.energy = 35
    kick.data.size = 1.2
    kick.data.color = (1.0, 0.97, 0.94)
    kick.rotation_euler = (math.radians(80), 0, 0)
    link_obj(kick, col_studio)

    # World subtle
    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = srgb_to_linear((0.80,0.83,0.88,1))
        bg.inputs["Strength"].default_value = 0.30
    return key, fill, rim"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
