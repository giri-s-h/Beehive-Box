p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()
old = """    for fr,found in frames:
        # store assembled loc
        fr["asm_loc"] = (fr.location.x, fr.location.y, fr.location.z)
        kf_loc(fr,1,fr.location); kf_loc(fr,40,fr.location)"""
new = """    for fr,found in frames:
        # store assembled loc
        fr["asm_loc"] = (fr.location.x, fr.location.y, fr.location.z)
        kf_loc(fr,1,fr.location); kf_loc(fr,40,fr.location)
    for fr,found in frames_upper:
        fr["asm_loc"] = (fr.location.x, fr.location.y, fr.location.z)
        kf_loc(fr,1,fr.location); kf_loc(fr,40,fr.location)"""
if old not in s:
    print('NOT FOUND')
    # try variant
    old2 = old.replace("# store assembled loc (as plain tuple to avoid IDProperty array issues)","# store assembled loc")
    print(old2 in s)
    raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
