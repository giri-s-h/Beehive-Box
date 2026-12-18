p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()
# replace any remaining fr["asm_loc"] that is not inside Vector(fr["asm_loc"]) already
# crude but effective: replace fr["asm_loc"] with VASM(fr) pattern via helper
# easier: change stored value to Vector by using a custom prop won't work; instead just wrap every occurrence
import re
# replace fr["asm_loc"] -> Vector(fr["asm_loc"]) but avoid double-wrapping
s2 = s.replace('Vector(fr["asm_loc"])', '___VASM___')
s2 = s2.replace('fr["asm_loc"]', 'Vector(fr["asm_loc"])')
s2 = s2.replace('___VASM___', 'Vector(fr["asm_loc"])')
# same for fr2
s2 = s2.replace('Vector(fr2["asm_loc"])', '___VASM2___')
s2 = s2.replace('fr2["asm_loc"]', 'Vector(fr2["asm_loc"])')
s2 = s2.replace('___VASM2___', 'Vector(fr2["asm_loc"])')
# but assignment target must remain plain
s2 = s2.replace('Vector(fr["asm_loc"]) = (fr.location.x, fr.location.y, fr.location.z)', 'fr["asm_loc"] = (fr.location.x, fr.location.y, fr.location.z)')
# also the key lookup in dict? no
open(p,'w',encoding='utf-8').write(s2)
print('ok', s2.count('Vector(fr["asm_loc"])'))
