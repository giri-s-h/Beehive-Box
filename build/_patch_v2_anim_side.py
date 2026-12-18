p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()
# fix animation side fan-out to Y
old = """        side = Vector((0.18 + i*0.01, 0, 0))  # fan out slightly for visibility"""
new = """        side = Vector((0, 0.12 + i*0.008, 0))  # fan out slightly for visibility (along spacing axis)"""
if old not in s:
    print('NOT FOUND'); 
else:
    open(p,'w',encoding='utf-8').write(s.replace(old,new))
    print('ok')
