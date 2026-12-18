import bpy
bpy.ops.wm.open_mainfile(filepath=r"D:\Workspace\OpenCode\Beehive_Box\build\beehive_v5_spec.blend")
mat=bpy.data.materials.get("Lbl_Roof_Mat")
print("mat",mat)
if mat:
    n=next(x for x in mat.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    a=n.inputs['Alpha']
    for f in [319,340,350,365,380]:
        bpy.context.scene.frame_set(f)
        print(f, round(a.default_value,3))
