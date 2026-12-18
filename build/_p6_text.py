p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

# make dimension text more visible on grey bg (bright yellow/white with emissive)
old = """def make_text_label(name, text, location, size=0.018, color=(0.05,0.05,0.05,1), align='CENTER'):
    txt_data = bpy.data.curves.new(name=name+"_Curve", type='FONT')
    txt_data.body = text
    txt_data.align_x = align
    txt_data.size = size
    txt_data.extrude = 0.0005
    obj = bpy.data.objects.new(name, txt_data)
    obj.location = Vector(location)
    mat = bpy.data.materials.new(name+"_Mat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = srgb_to_linear(color)
    bsdf.inputs["Roughness"].default_value = 0.4
    bsdf.inputs["Emission Color"].default_value = srgb_to_linear(color)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.3
    elif "Emission" in bsdf.inputs:
        # older naming fallback
        pass
    obj.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(obj)
    return obj"""
new = """def make_text_label(name, text, location, size=0.018, color=(0.98,0.95,0.75,1), align='CENTER'):
    txt_data = bpy.data.curves.new(name=name+"_Curve", type='FONT')
    txt_data.body = text
    txt_data.align_x = align
    txt_data.size = size
    txt_data.extrude = 0.0008
    obj = bpy.data.objects.new(name, txt_data)
    obj.location = Vector(location)
    mat = bpy.data.materials.new(name+"_Mat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = srgb_to_linear(color)
    bsdf.inputs["Roughness"].default_value = 0.4
    bsdf.inputs["Emission Color"].default_value = srgb_to_linear(color)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 1.2
    obj.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(obj)
    return obj"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
s=s.replace(old,new)

old2 = """def make_dim_line(name, start, end, label, col, label_offset=(0,0,0.02), color=(0.1,0.1,0.1,1)):"""
new2 = """def make_dim_line(name, start, end, label, col, label_offset=(0,0,0.02), color=(0.95,0.90,0.55,1)):"""
s=s.replace(old2,new2)
# also make dim lines a bit thicker/brighter
s=s.replace("""    bpy.ops.mesh.primitive_cylinder_add(radius=0.0008, depth=length, location=mid)""",
"""    bpy.ops.mesh.primitive_cylinder_add(radius=0.0012, depth=length, location=mid)""")
s=s.replace("""        bpy.ops.mesh.primitive_cylinder_add(radius=0.0008, depth=0.012, location=p)""",
"""        bpy.ops.mesh.primitive_cylinder_add(radius=0.0012, depth=0.016, location=p)""")
s=s.replace("""    if "Emission Strength" in bsdf.inputs: bsdf.inputs["Emission Strength"].default_value = 0.5""",
"""    if "Emission Strength" in bsdf.inputs: bsdf.inputs["Emission Strength"].default_value = 1.0""")
open(p,'w',encoding='utf-8').write(s)
print('ok')
