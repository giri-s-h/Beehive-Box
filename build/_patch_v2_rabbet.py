p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

old = """    # Frame rest rabbet ledge near top inside (frame ears sit here)
    if add_rabbet:
        rab_d = mm(11.0)  # depth into box
        rab_h = mm(12.0)
        rab_z = h - rab_h/2
        ledge_f = make_box(f"{name}_RabbetF", (l - 2*t, rab_d, rab_h), (0, -w/2 + t + rab_d/2, rab_z))
        ledge_b = make_box(f"{name}_RabbetB", (l - 2*t, rab_d, rab_h), (0,  w/2 - t - rab_d/2, rab_z))
        parts.extend([ledge_f, ledge_b])"""
new = """    # Frame rest rabbet ledge near top inside (frame ears sit here).
    # Rabbet is a step cut into the top inner edge of front/back walls (not an added block that narrows cavity).
    # We model as ledges positioned within the wall thickness zone so frame ears (482.6mm long) can rest.
    if add_rabbet:
        rab_d = mm(11.0)  # rabbet depth (into wall from inner face)
        rab_h = mm(12.0)
        rab_z = h - rab_h/2
        # place ledge within wall thickness (centered in wall) so it creates a shelf without blocking inner opening
        ledge_f = make_box(f"{name}_RabbetF", (l - 2*(t-rab_d), t, rab_h), (0, -w/2 + t/2, rab_z))
        ledge_b = make_box(f"{name}_RabbetB", (l - 2*(t-rab_d), t, rab_h), (0,  w/2 - t/2, rab_z))
        # cut away inner portion to form the step (leave shelf on inner top edge)
        cut_f = make_box(f"{name}_RabbetCutF", (l - 2*t, rab_d, rab_h+mm(0.2)), (0, -w/2 + t + rab_d/2, rab_z))
        cut_b = make_box(f"{name}_RabbetCutB", (l - 2*t, rab_d, rab_h+mm(0.2)), (0,  w/2 - t - rab_d/2, rab_z))
        # We'll add ledges as parts (they sit flush in wall zone) - gives visual shelf; do not add inner blocking blocks
        parts.extend([ledge_f, ledge_b])
        # remove cut markers
        for c in [cut_f, cut_b]:
            bpy.data.objects.remove(c, do_unlink=True)"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
