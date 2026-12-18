p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

# Add edge cuttings on box top/bottom rims for stacking fit (small chamfer-like lip detail) and avoid protruding blocks
old = r'''    # Finger joint detail (inset, not protruding past outer faces)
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
                    notch = make_box(f"{name}_Joint_{sx_name}{fy_name}_{i}", (t*0.50, t*0.50, h/finger_count*0.86), (fx, fy_pos, z0))
                    parts.append(notch)

    # Stacking edge detail: small top rim recess (fit for upper box) and bottom locating lip
    # top edge shallow recess around outer perimeter (visual stacking seat) - cut from top
    rim_h = mm(4.0); rim_d = mm(2.5)
    # top outer chamfer strips (separate small cuts on each wall)
    for target, axis, pos in [(front,'Y', -w/2+t/2),(back,'Y', w/2-t/2)]:
        cut = make_box(f"{name}_TopRim_{axis}{pos}", (l - mm(2), rim_d, rim_h), (0, (-w/2 + rim_d/2) if pos<0 else (w/2 - rim_d/2), h - rim_h/2))
        boolean_diff(target, cut, "TopRim")
        bpy.data.objects.remove(cut, do_unlink=True)
    for target, sx in [(left,-l/2),(right,l/2)]:
        cut = make_box(f"{name}_TopRimX_{sx}", (rim_d, w - 2*t - mm(2), rim_h), ((-l/2 + rim_d/2) if sx<0 else (l/2 - rim_d/2), 0, h - rim_h/2))
        boolean_diff(target, cut, "TopRimX")
        bpy.data.objects.remove(cut, do_unlink=True)
    # bottom locating chamfer (small) to suggest stacking fit
    bot_h = mm(3.0); bot_d = mm(2.0)
    for target, pos in [(front,-w/2+t/2),(back,w/2-t/2)]:
        cut = make_box(f"{name}_BotRim_{pos}", (l - mm(2), bot_d, bot_h), (0, (-w/2 + bot_d/2) if pos<0 else (w/2 - bot_d/2), bot_h/2))
        boolean_diff(target, cut, "BotRim")
        bpy.data.objects.remove(cut, do_unlink=True)
    for target, sx in [(left,-l/2),(right,l/2)]:
        cut = make_box(f"{name}_BotRimX_{sx}", (bot_d, w - 2*t - mm(2), bot_h), ((-l/2 + bot_d/2) if sx<0 else (l/2 - bot_d/2), 0, bot_h/2))
        boolean_diff(target, cut, "BotRimX")
        bpy.data.objects.remove(cut, do_unlink=True)'''
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
