p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

old = r'''    # Frame rest rabbet ledge near top inside (frame ears sit here).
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
            bpy.data.objects.remove(c, do_unlink=True)'''
new = r'''    # Frame rest rabbet on LEFT/RIGHT end walls (frame top bar runs along X; ears rest on end walls).
    # Cut a notch from the inner-top edge of end walls so ears have a shelf.
    if add_rabbet:
        rab_w = mm(16.0)  # how far rabbet extends into wall from inner face (shelf width for ear)
        rab_h = mm(12.0)  # rabbet depth down from top
        rab_z = h - rab_h/2
        # cutters remove inner-top corner of left/right walls
        for side, sx, target in [("L", -l/2, left), ("R", l/2, right)]:
            # cut on inner side of end wall: inner face is at sx + t (for left) or sx - t (for right)
            cx = sx + (t - rab_w/2) if sx < 0 else sx - (t - rab_w/2)
            cutter = make_box(f"{name}_RabbetCut_{side}", (rab_w, w - 2*t + mm(0.2), rab_h + mm(0.2)), (cx, 0, rab_z))
            boolean_diff(target, cutter, f"Rabbet_{side}")
            bpy.data.objects.remove(cutter, do_unlink=True)'''
if old not in s:
    print('NOT FOUND')
    # debug
    idx = s.find('Frame rest rabbet')
    print('idx', idx)
    raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
