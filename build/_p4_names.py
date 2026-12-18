p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()
# update names to v4
s=s.replace('beehive_v3_fast_preview.mp4','beehive_v4_fast_preview.mp4')
s=s.replace('beehive_v3_hq.mp4','beehive_v4_hq.mp4')
s=s.replace('beehive_v3_spec.blend','beehive_v4_spec.blend')
s=s.replace('beehive_v3_dimensions.json','beehive_v4_dimensions.json')
open(p,'w',encoding='utf-8').write(s)
print('ok')
