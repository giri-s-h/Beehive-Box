p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()
s=s.replace('beehive_v2_fast_preview.mp4','beehive_v3_fast_preview.mp4')
s=s.replace('beehive_v2_hq.mp4','beehive_v3_hq.mp4')
s=s.replace('beehive_v2_spec.blend','beehive_v3_spec.blend')
s=s.replace('beehive_v2_dimensions.json','beehive_v3_dimensions.json')
open(p,'w',encoding='utf-8').write(s)
print('ok')
