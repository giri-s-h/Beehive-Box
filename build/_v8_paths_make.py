import os, datetime
ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
base = r"D:\Workspace\OpenCode\Beehive_Box"
blend = os.path.join(base,"build",f"beehive_v8_exploded_dims_{ts}.blend")
mp4 = os.path.join(base,"renders",f"beehive_v8_exploded_dims_fast_{ts}.mp4")
open(os.path.join(base,"build","_v8_paths.txt"),"w").write(blend+"\n"+mp4+"\n")
print(blend)
print(mp4)
