p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

# World background - distinctive grey
old = """def setup_world():
    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = srgb_to_linear((0.92,0.93,0.95,1))
        bg.inputs["Strength"].default_value = 0.8
    return world"""
new = """def setup_world():
    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        # neutral mid-grey to expose model clearly
        bg.inputs["Color"].default_value = srgb_to_linear((0.38,0.40,0.43,1))
        bg.inputs["Strength"].default_value = 1.0
    return world"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
