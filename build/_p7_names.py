p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()
for a,b in [("beehive_v5_spec.blend","beehive_v6_spec.blend"),("beehive_v5_dimensions.json","beehive_v6_dimensions.json"),("beehive_v5_fast_preview.mp4","beehive_v6_fast_preview.mp4"),("beehive_v5_hq.mp4","beehive_v6_hq.mp4")]:
    s=s.replace(a,b)
open(p,'w',encoding='utf-8').write(s)
print('ok')
