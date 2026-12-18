p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

# Fix finger joints: don't protrude past outer edge, make them inset cuts/details instead
old = r'''    # Finger joints (visual) at corners
    finger_count = 7
    for sx_name, sx in [("L", -l/2), ("R", l/2)]:
        for fy_name, fy in [("F", -w/2), ("B", w/2)]:
            for i in range(finger_count):
                if i % 2 == 0:
                    z0 = (i + 0.5) * (h / finger_count)
                    fx = sx + (t/2 if sx < 0 else -t/2)
                    fy_pos = fy + (t*0.18 if fy < 0 else -t*0.18)
                    finger = make_box(f"{name}_Joint_{sx_name}{fy_name}_{i}", (t*0.98, t*0.36, h/finger_count*0.92), (fx, fy_pos, z0))
                    parts.append(finger)'''
new = r'''    # Finger joint detail (inset, not protruding past outer faces)
    finger_count = 7
    for sx_name, sx in [("L", -l/2), ("R", l/2)]:
        for fy_name, fy in [("F", -w/2), ("B", w/2)]:
            for i in range(finger_count):
                if i % 2 == 0:
                    z0 = (i + 0.5) * (h / finger_count)
                    # small inset notch on corner (within wall thickness, not reaching extreme outer edge)
                    fx = sx + (t*0.35 if sx < 0 else -t*0.35)
                    fy_pos = fy + (t*0.35 if fy < 0 else -t*0.35)
                    notch = make_box(f"{name}_Joint_{sx_name}{fy_name}_{i}", (t*0.55, t*0.55, h/finger_count*0.88), (fx, fy_pos, z0))
                    # keep as subtle detail block but inset from outer edge
                    parts.append(notch)'''
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
