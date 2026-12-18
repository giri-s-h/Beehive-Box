import json
p=r"D:\Workspace\OpenCode\Beehive_Box\build\beehive_v6_dimensions.json"
d=json.load(open(p,encoding="utf-8"))
print("ramp entry", json.dumps(d.get("Base_EntranceRamp"), indent=2))
print("ramp check", json.dumps(d.get("checks",{}).get("entrance_ramp"), indent=2))
h=r"D:\Workspace\OpenCode\Beehive_Box\web\beehive_interactive.html"
s=open(h,encoding="utf-8").read()
for txt in ["solid ramp block","full-height wedge ramp","btnPan","btnDims","themeSlider","mixer.update(0)","addEventListener('keydown'"]:
    print(txt, "->", txt in s)
print("size", len(s))
