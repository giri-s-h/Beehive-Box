p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()
# also fix reverse side
old = """        up = Vector((0,0,0.35 + 0.01*idx)); side = Vector((0.18 + idx*0.01, 0, 0))"""
# there may be multiple; replace all
s2=s.replace(old, """        up = Vector((0,0,0.35 + 0.01*idx)); side = Vector((0, 0.12 + idx*0.008, 0))""")
# also the other occurrence
old2 = """        up = Vector((0,0,0.35 + 0.01*i)); side = Vector((0.18 + i*0.01, 0, 0))"""
s2=s2.replace(old2, """        up = Vector((0,0,0.35 + 0.01*i)); side = Vector((0, 0.12 + i*0.008, 0))""")
open(p,'w',encoding='utf-8').write(s2)
print('ok')
