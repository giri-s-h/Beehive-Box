p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()
# make roof total depth 40mm: top panel 12 + skirt 25 + metal 1 = 38; adjust skirt/top to total 40
old='    "roof_H": 40.0,\n    "roof_metal_T": 1.0,\n    "roof_skirt": 25.0,'
new='    "roof_H": 40.0,\n    "roof_metal_T": 1.0,\n    "roof_skirt": 27.0,'
if old not in s:
    print('NOT FOUND')
else:
    open(p,'w',encoding='utf-8').write(s.replace(old,new))
    print('ok')
