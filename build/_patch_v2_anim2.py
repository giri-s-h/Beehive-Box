p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()
s=s.replace('fr["asm_loc"] = fr.location.copy()', 'fr["asm_loc"] = (fr.location.x, fr.location.y, fr.location.z)')
# wrap all uses
s=s.replace('kf_loc(fr, t1, fr["asm_loc"] + up + side)', 'kf_loc(fr, t1, Vector(fr["asm_loc"]) + up + side)')
s=s.replace('kf_loc(fr,210,fr["asm_loc"])', 'kf_loc(fr,210,Vector(fr["asm_loc"]))')
s=s.replace('kf_loc(fr, t0, fr["asm_loc"])', 'kf_loc(fr, t0, Vector(fr["asm_loc"]))')
s=s.replace('kf_loc(fr,330, fr["asm_loc"] + up + side)', 'kf_loc(fr,330, Vector(fr["asm_loc"]) + up + side)')
s=s.replace('kf_loc(fr,340, fr["asm_loc"] + up + side)', 'kf_loc(fr,340, Vector(fr["asm_loc"]) + up + side)')
s=s.replace('kf_loc(fr,370, fr["asm_loc"] + up + side)', 'kf_loc(fr,370, Vector(fr["asm_loc"]) + up + side)')
s=s.replace('kf_loc(fr2, t1, fr2["asm_loc"])', 'kf_loc(fr2, t1, Vector(fr2["asm_loc"]))')
s=s.replace('kf_loc(fr2, 420, fr2["asm_loc"])', 'kf_loc(fr2, 420, Vector(fr2["asm_loc"]))')
# fix reverse start position
s=s.replace("""        kf_loc(fr2, t0, fr2.location.copy())
        kf_loc(fr2, t1, Vector(fr2[\"asm_loc\"]))""",
"""        up = Vector((0,0,0.35 + 0.01*idx)); side = Vector((0.18 + idx*0.01, 0, 0))
        kf_loc(fr2, t0, Vector(fr2["asm_loc"]) + up + side)
        kf_loc(fr2, t1, Vector(fr2["asm_loc"]))""")
open(p,'w',encoding='utf-8').write(s)
print('ok')
