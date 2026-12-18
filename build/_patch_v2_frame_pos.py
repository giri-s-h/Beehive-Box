p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()
old = """    for i in range(frame_count):
        fr, found = make_frame(i, col_frames, wood_nat, found_mat)
        x = - (frame_count-1)*spacing/2 + i*spacing
        fr.location = Vector((x, 0, frame_base_z))
        frames.append((fr, found))"""
new = """    for i in range(frame_count):
        fr, found = make_frame(i, col_frames, wood_nat, found_mat)
        # Frames spaced along Y (width). Top bar runs along X and rests on front/back rabbets.
        y = - (frame_count-1)*spacing/2 + i*spacing
        fr.location = Vector((0, y, frame_base_z))
        frames.append((fr, found))"""
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
