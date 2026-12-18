import os, datetime, shutil
ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
base = r"D:\Workspace\OpenCode\Beehive_Box"
blend = os.path.join(base,"build",f"beehive_v9_exploded_dims_{ts}.blend")
mp4 = os.path.join(base,"renders",f"beehive_v9_exploded_dims_fast_{ts}.mp4")
src = os.path.join(base,"build","_v8_make_exploded_dims.py")
dst = os.path.join(base,"build","_v9_make_exploded_dims.py")
s=open(src,encoding="utf-8").read()
s=s.replace(r"build\beehive_v8_exploded_dims_20261218_213823.blend", blend).replace(r"renders\beehive_v8_exploded_dims_fast_20261218_213823.mp4", mp4)
old="""for o in old_dim_objs:
    key_hide(o, 1, orig_hide_r.get(o.name, True))
    key_hide(o, PRESERVE_UNTIL, orig_hide_r.get(o.name, True))
    key_hide(o, START - 1, True)"""
new="""for o in old_dim_objs:
    # v6 original state: dimension objects were visible; preserve through old animation range
    key_hide(o, 1, False)
    key_hide(o, PRESERVE_UNTIL, False)
    key_hide(o, START - 1, True)"""
assert old in s
s=s.replace(old,new,1)
old2="""for o in old_dim_objs:
    key_hide(o, END + 10, orig_hide_r.get(o.name, True))"""
new2="""for o in old_dim_objs:
    key_hide(o, END + 10, False)"""
assert old2 in s
s=s.replace(old2,new2,1)
s=s.replace("ExplodedDims8_Show","ExplodedDims9_Show").replace("Cam_ExplodedDims8","Cam_ExplodedDims9").replace("Tgt_ExplodedDims9","Tgt_ExplodedDims9").replace("T8_","T9_").replace("S8_","S9_").replace("A8_","A9_").replace("L8_","L9_").replace("D8_","D9_").replace("DimSunKey8","DimSunKey9").replace("DimSunFill8","DimSunFill9")
s=s.replace("VALIDATION8:","VALIDATION9:").replace("RENDER8_DONE:","RENDER9_DONE:")
open(dst,"w",encoding="utf-8").write(s)
open(os.path.join(base,"build","_v9_paths.txt"),"w").write(blend+"\n"+mp4+"\n")
print(blend)
print(mp4)
