import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=r"D:\Workspace\OpenCode\Beehive_Box\build\beehive_v6_spec.blend")
o=bpy.data.objects.get("Base_EntranceRamp")
print("RAMP", o is not None)
if o:
    dg=bpy.context.evaluated_depsgraph_get()
    e=o.evaluated_get(dg)
    pts=[e.matrix_world @ Vector(c) for c in e.bound_box]
    print("BBOX_MM", [round(min(p[i] for p in pts)*1000,2) for i in range(3)], [round(max(p[i] for p in pts)*1000,2) for i in range(3)])
    vs=[e.matrix_world @ v.co for v in e.data.vertices]
    xs=[v.x for v in vs]; xmin=min(xs); xmax=max(xs)
    front=[v.z for v in vs if abs(v.x-xmin)<1e-5]
    back=[v.z for v in vs if abs(v.x-xmax)<1e-5]
    print("FRONT_Z_MM", [round(z*1000,2) for z in sorted(front)])
    print("BACK_Z_MM", [round(z*1000,2) for z in sorted(back)])
    print("VERTS", len(vs), "FACES", len(e.data.polygons))
