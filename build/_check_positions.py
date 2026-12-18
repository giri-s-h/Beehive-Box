import bpy
bpy.ops.wm.open_mainfile(filepath=r"D:\Workspace\OpenCode\Beehive_Box\build\beehive_v5_spec.blend")
for f in [1,160,220,280,320,350,380,445,505,570]:
    bpy.context.scene.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    def loc(name):
        o=bpy.data.objects.get(name)
        if not o: return None
        e=o.evaluated_get(dg)
        return tuple(round(v,3) for v in e.matrix_world.translation)
    print("FRAME",f)
    for n in ["Base_BottomBoard","LowerBroodBox","QueenExcluder","UpperHiveBox","InnerCover","Roof_Telescoping_Wood","Frame_Lower_01","Frame_Lower_10","Frame_Upper_01","Frame_Upper_10"]:
        print(" ",n,loc(n))
