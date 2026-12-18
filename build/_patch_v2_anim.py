p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()
old = """    for i,(fr,found) in enumerate(frames):
        # store assembled loc
        fr["asm_loc"] = fr.location.copy()
        kf_loc(fr,1,fr.location); kf_loc(fr,40,fr.location)"""
new = """    for i,(fr,found) in enumerate(frames):
        # store assembled loc (as plain tuple to avoid IDProperty array issues)
        fr["asm_loc"] = (fr.location.x, fr.location.y, fr.location.z)
        kf_loc(fr,1,fr.location); kf_loc(fr,40,fr.location)"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
s=s.replace(old,new)
# also fix uses: fr["asm_loc"] is now tuple but we wrap with Vector() in uses - that's fine since Vector(tuple) works
# but also fix the reverse loop which does fr2.location.copy() assignment
old2 = """        kf_loc(fr2, t0, fr2.location.copy())
        kf_loc(fr2, t1, fr2["asm_loc"])"""
new2 = """        kf_loc(fr2, t0, Vector(fr2["asm_loc"]) + Vector((0,0,0.35 + 0.01*idx)) + Vector((0.18 + idx*0.01, 0, 0)))
        kf_loc(fr2, t1, Vector(fr2["asm_loc"]))"""
if old2 not in s:
    print('NOT FOUND2'); # not fatal
else:
    s=s.replace(old2,new2)
open(p,'w',encoding='utf-8').write(s)
print('ok')
