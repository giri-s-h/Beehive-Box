import os, datetime
ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
base = r"D:\Workspace\OpenCode\Beehive_Box"
blend = os.path.join(base,"build",f"beehive_v7_exploded_dims_{ts}.blend")
mp4 = os.path.join(base,"renders",f"beehive_v7_exploded_dims_fast_{ts}.mp4")
for p in [blend,mp4]:
    print(p, "EXISTS" if os.path.exists(p) else "OK")
# write paths for next step
open(os.path.join(base,"build","_v7_paths.txt"),"w").write(blend+"\n"+mp4+"\n")
print("ts",ts)
