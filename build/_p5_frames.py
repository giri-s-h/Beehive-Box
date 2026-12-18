p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()
s=s.replace("""    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 420""","""    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 480""")
# also in configure_render
s=s.replace("""    scene.frame_start = 1
    scene.frame_end = 420""","""    scene.frame_start = 1
    scene.frame_end = 480""")
# remove old duplicate line inside animate? no, animate sets it
open(p,'w',encoding='utf-8').write(s)
print('ok')
