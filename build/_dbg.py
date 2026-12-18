p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()
# check
old2 = """    for fr,found in frames:
        # store assembled loc (as plain tuple to avoid IDProperty array issues)
        fr["asm_loc"] = (fr.location.x, fr.location.y, fr.location.z)
        kf_loc(fr,1,fr.location); kf_loc(fr,40,fr.location)"""
print(old2 in s)
# find actual
idx = s.find('store assembled loc')
print(repr(s[idx:idx+200]))
