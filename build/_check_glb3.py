import json, struct
p=r"D:\Workspace\OpenCode\Beehive_Box\web\beehive_interactive.glb"
b=open(p,"rb").read(); magic,ver,total=struct.unpack_from("<III",b,0); off=12; chunks=[]
while off<len(b):
    ln,ty=struct.unpack_from("<II",b,off); off+=8; chunks.append((ty,b[off:off+ln])); off+=ln
j=json.loads(chunks[0][1].decode("utf-8"))
names=[n.get("name","") for n in j.get("nodes",[])]
print("glb", hex(magic), ver, total, len(b), "nodes", len(names), "meshes", len(j.get("meshes",[])), "materials", len(j.get("materials",[])), "animations", len(j.get("animations",[])))
print("ramp nodes", [n for n in names if "EntranceRamp" in n])
