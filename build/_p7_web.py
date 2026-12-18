p = r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s = open(p, encoding="utf-8").read()

def rep(old, new, label):
    global s
    if old not in s:
        print("NOT FOUND:", label)
        raise SystemExit(1)
    s = s.replace(old, new, 1)

# Directories
rep('RENDER_DIR = os.path.join(OUT_DIR, "renders")\nos.makedirs(BUILD_DIR, exist_ok=True)\nos.makedirs(RENDER_DIR, exist_ok=True)',
    'RENDER_DIR = os.path.join(OUT_DIR, "renders")\nWEB_DIR = os.path.join(OUT_DIR, "web")\nos.makedirs(BUILD_DIR, exist_ok=True)\nos.makedirs(RENDER_DIR, exist_ok=True)\nos.makedirs(WEB_DIR, exist_ok=True)', 'dirs')

# Visible, bright label colors for remaining dark label calls
rep('size=0.013, color=(0.1,0.1,0.1,1))', 'size=0.016, color=(0.98,0.95,0.75,1))', 'clearance color')
rep('t = make_text_label(nm, txt, loc, size=0.016, color=(0.05,0.05,0.05,1))',
    't = make_text_label(nm, txt, loc, size=0.018, color=(0.98,0.95,0.75,1))', 'component label color')

# Timeline lengths
rep('scene.frame_end = 480', 'scene.frame_end = 570', 'build frame end')
rep('scene.frame_end = 480\n    # transparent-ish', 'scene.frame_end = 570\n    # transparent-ish', 'configure frame end')

# Replace animate() entirely
start = s.find('def animate(scene, parts, positions, cam, target, dim_col):')
end_marker = '\n# ---------------- Validation ----------------'
end = s.find(end_marker)
if start == -1 or end == -1:
    print('ANIMATE BOUNDS NOT FOUND', start, end)
    raise SystemExit(1)

new_animate = r'''def animate(scene, parts, positions, cam, target, dim_col):
    scene.frame_start = 1
    scene.frame_end = 570

    base = parts["base"]; lower = parts["lower"]; upper = parts["upper"]; qe = parts["qe"]
    inner = parts["inner"]; roof = parts["roof"]
    frames = parts["frames"]
    frames_upper = parts.get("frames_upper", [])
    P = {k: Vector(v) if isinstance(v, tuple) else v for k, v in positions.items()}

    # assembled positions
    roof_a = Vector((0, 0, P["RoofZ"]))
    inner_a = Vector((0, 0, P["InnerZ"]))
    upper_a = P["UpperBox"]
    qe_a = Vector((0, 0, P["QEZ"]))
    lower_a = P["LowerBox"]
    base_a = Vector((0, 0, P["BaseZ"]))

    asm_lf = [Vector(fr["asm_loc"]) for fr, _ in frames]
    asm_uf = [Vector(fr["asm_loc"]) for fr, _ in frames_upper]

    # raised (still aligned) positions during stepwise disassembly
    roof_up = roof_a + Vector((0, 0, 0.42))
    inner_up = inner_a + Vector((0, 0, 0.34))
    upper_up = upper_a + Vector((0, 0, 0.30))
    qe_up = qe_a + Vector((0, 0, 0.22))
    uf_up = [p + Vector((0, 0, 0.30)) for p in asm_uf]

    # straight frame rows (no overlap): upper frames to +X, lower frames to -X
    y_row = [-(len(frames)-1)*0.05/2 + i*0.05 for i in range(len(frames))]
    uf_row = [Vector((0.62, y_row[i], asm_uf[i].z + 0.32 + i*0.003)) for i in range(len(frames_upper))]
    lf_row = [Vector((-0.62, y_row[i], asm_lf[i].z + 0.26 + i*0.003)) for i in range(len(frames))]

    # straight exploded stack: one component per level, clear vertical gaps
    box_h = mm(CFG["box_H"])
    qe_h = mm(CFG["qe_H"])
    inner_h = mm(CFG["inner_H"])
    lower_exp = Vector((0, 0, lower_a.z + 0.10))
    qe_exp = Vector((0, 0, lower_exp.z + box_h + 0.10))
    upper_exp = Vector((0, 0, qe_exp.z + qe_h + 0.10))
    inner_exp = Vector((0, 0, upper_exp.z + box_h + 0.10))
    roof_exp = Vector((0, 0, inner_exp.z + inner_h + 0.12))
    base_exp = base_a

    def stage(f, r, i, u, q, l, b, uf=None, lf=None):
        kf_loc(roof, f, r); kf_loc(inner, f, i); kf_loc(upper, f, u)
        kf_loc(qe, f, q); kf_loc(lower, f, l); kf_loc(base, f, b)
        if uf is None: uf = asm_uf
        if lf is None: lf = asm_lf
        for (fr, _), pos in zip(frames_upper, uf):
            kf_loc(fr, f, pos)
        for (fr, _), pos in zip(frames, lf):
            kf_loc(fr, f, pos)

    # 1. assembled hold
    stage(1, roof_a, inner_a, upper_a, qe_a, lower_a, base_a)
    stage(40, roof_a, inner_a, upper_a, qe_a, lower_a, base_a)

    # 2-5. stepwise straight lift (each layer clears the next)
    stage(70, roof_up, inner_a, upper_a, qe_a, lower_a, base_a)
    stage(100, roof_up, inner_up, upper_a, qe_a, lower_a, base_a)
    stage(130, roof_up, inner_up, upper_up, qe_a, lower_a, base_a, uf=uf_up)
    stage(160, roof_up, inner_up, upper_up, qe_up, lower_a, base_a, uf=uf_up)

    # 6-7. individual frames into two straight, fully separated rows
    stage(220, roof_up, inner_up, upper_up, qe_up, lower_a, base_a, uf=uf_row, lf=asm_lf)
    stage(280, roof_up, inner_up, upper_up, qe_up, lower_a, base_a, uf=uf_row, lf=lf_row)

    # 8. explode main parts into a straight vertical display
    stage(320, roof_exp, inner_exp, upper_exp, qe_exp, lower_exp, base_exp, uf=uf_row, lf=lf_row)

    # 9. held exploded display (2 s at 30 fps = frames 320-380)
    stage(380, roof_exp, inner_exp, upper_exp, qe_exp, lower_exp, base_exp, uf=uf_row, lf=lf_row)

    # 10. reassemble: frames first, then boxes/covers top-down
    stage(405, roof_exp, inner_exp, upper_exp, qe_exp, lower_exp, base_exp, uf=uf_up, lf=asm_lf)
    stage(410, roof_exp, inner_exp, upper_exp, qe_exp, lower_exp, base_exp, uf=uf_up, lf=asm_lf)
    stage(445, roof_exp, inner_exp, upper_a,  qe_exp, lower_exp, base_exp, uf=asm_uf, lf=asm_lf)
    stage(460, roof_exp, inner_exp, upper_a,  qe_a,   lower_exp, base_exp, uf=asm_uf, lf=asm_lf)
    stage(475, roof_exp, inner_exp, upper_a,  qe_a,   lower_a,   base_exp, uf=asm_uf, lf=asm_lf)
    stage(490, roof_exp, inner_a,  upper_a,  qe_a,   lower_a,   base_exp, uf=asm_uf, lf=asm_lf)
    stage(505, roof_a,   inner_a,  upper_a,  qe_a,   lower_a,   base_exp, uf=asm_uf, lf=asm_lf)
    stage(540, roof_a,   inner_a,  upper_a,  qe_a,   lower_a,   base_a,   uf=asm_uf, lf=asm_lf)
    stage(570, roof_a,   inner_a,  upper_a,  qe_a,   lower_a,   base_a,   uf=asm_uf, lf=asm_lf)

    # Fade dimensions/texts in slowly during the exploded hold, then out before assembly.
    def key_dim_alpha(frame, value):
        for obj in dim_col.objects:
            for slot in obj.material_slots:
                mat = slot.material
                if not mat:
                    continue
                try:
                    if hasattr(mat, "surface_render_method"):
                        mat.surface_render_method = 'BLENDED'
                    else:
                        mat.blend_method = 'BLEND'
                except Exception:
                    pass
                if not mat.use_nodes:
                    continue
                for node in mat.node_tree.nodes:
                    if node.type == 'BSDF_PRINCIPLED':
                        inp = node.inputs.get("Alpha")
                        if inp:
                            inp.default_value = value
                            inp.keyframe_insert(data_path="default_value", frame=frame)

    key_dim_alpha(319, 0.0)
    key_dim_alpha(340, 1.0)
    key_dim_alpha(365, 1.0)
    key_dim_alpha(380, 0.0)

    # Camera for the .blend render: wide orbit, then a clear straight display view.
    radius = 3.0
    z = 1.18
    start_angle = math.radians(-60)
    end_angle = math.radians(78)
    for f in [1, 40, 70, 100, 130, 160, 220, 280]:
        t = (f - 1) / (570 - 1)
        tt = t * t * (3 - 2 * t)
        ang = start_angle + (end_angle - start_angle) * tt * 0.55
        r = radius - 0.08 * math.sin(t * math.pi)
        zz = z + 0.10 * math.sin(t * math.pi)
        cam.location = Vector((r * math.sin(ang), -r * math.cos(ang), zz))
        cam.keyframe_insert(data_path="location", frame=f)

    # straight-on, fully visible exploded arrangement
    for f in [320, 380]:
        cam.location = Vector((2.25, -2.90, 1.38))
        cam.keyframe_insert(data_path="location", frame=f)
    cam.location = Vector((2.60, -2.65, 1.20))
    cam.keyframe_insert(data_path="location", frame=445)
    for f in [505, 570]:
        t = (f - 1) / (570 - 1)
        ang = math.radians(30 + 48 * t)
        cam.location = Vector((radius * math.sin(ang), -radius * math.cos(ang), z))
        cam.keyframe_insert(data_path="location", frame=f)

    cam.data.lens = 38; cam.data.keyframe_insert(data_path="lens", frame=1)
    cam.data.lens = 40; cam.data.keyframe_insert(data_path="lens", frame=220)
    cam.data.lens = 39; cam.data.keyframe_insert(data_path="lens", frame=320)
    cam.data.lens = 40; cam.data.keyframe_insert(data_path="lens", frame=505)
    cam.data.lens = 38; cam.data.keyframe_insert(data_path="lens", frame=570)

    target.location = Vector((0, 0, 0.40)); target.keyframe_insert(data_path="location", frame=1)
    target.location = Vector((0, 0, 0.46)); target.keyframe_insert(data_path="location", frame=220)
    target.location = Vector((0, 0, 0.54)); target.keyframe_insert(data_path="location", frame=320)
    target.location = Vector((0, 0, 0.54)); target.keyframe_insert(data_path="location", frame=380)
    target.location = Vector((0, 0, 0.42)); target.keyframe_insert(data_path="location", frame=505)
    target.location = Vector((0, 0, 0.40)); target.keyframe_insert(data_path="location", frame=570)
'''
s = s[:start] + new_animate + s[end:]

# Add web export helpers before main()
insert_at = s.find('def main():')
if insert_at == -1:
    print('MAIN NOT FOUND')
    raise SystemExit(1)

web_helpers = r'''def make_web_material_map():
    """Simple PBR materials for glTF/WebGL (procedural Blender nodes do not translate)."""
    palette = {
        "Paint_White":         ((0.90, 0.89, 0.86, 1), 0.55, 0.0),
        "Paint_Blue":          ((0.20, 0.38, 0.68, 1), 0.55, 0.0),
        "Paint_Yellow":        ((0.92, 0.74, 0.18, 1), 0.55, 0.0),
        "Wood_Frame_Dark":     ((0.42, 0.28, 0.16, 1), 0.62, 0.0),
        "Paint_White_Exterior":((0.86, 0.84, 0.80, 1), 0.62, 0.0),
        "Metal_Galvanized":    ((0.72, 0.76, 0.79, 1), 0.30, 0.85),
        "Metal_Wire":          ((0.55, 0.59, 0.63, 1), 0.28, 0.80),
        "Foundation_Wax":      ((0.82, 0.68, 0.28, 1), 0.50, 0.0),
    }
    out = {}
    for mat in bpy.data.materials:
        for key, (col, rough, metal) in palette.items():
            if mat.name.startswith(key):
                name = "WEB_" + key
                m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
                m.use_nodes = True
                nt = m.node_tree
                nt.nodes.clear()
                outn = nt.nodes.new("ShaderNodeOutputMaterial"); outn.location = (300, 0)
                bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (0, 0)
                bsdf.inputs["Base Color"].default_value = srgb_to_linear(col)
                bsdf.inputs["Roughness"].default_value = rough
                bsdf.inputs["Metallic"].default_value = metal
                nt.links.new(bsdf.outputs["BSDF"], outn.inputs["Surface"])
                out[mat.name] = m
                break
    return out

def export_web_model(glb_path, col_root, col_studio, dim_col):
    """Export only the hive parts + animation to GLB for the browser viewer."""
    excluded = set()
    for col in [dim_col, col_studio]:
        for obj in col.objects:
            excluded.add(obj.name)

    deselect_all()
    meshes = []
    for obj in bpy.data.objects:
        if obj.type == 'MESH' and obj.name not in excluded:
            obj.select_set(True)
            meshes.append(obj)
    if not meshes:
        print("[web] no meshes selected for export")
        return False

    web_mats = make_web_material_map()
    for obj in meshes:
        for slot in obj.material_slots:
            if slot.material and slot.material.name in web_mats:
                slot.material = web_mats[slot.material.name]

    bpy.context.view_layer.objects.active = meshes[0]
    kwargs = dict(
        filepath=glb_path,
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_animations=True,
        export_frame_range=True,
        export_frame_step=1,
        export_force_sampling=True,
        export_yup=True,
        export_cameras=False,
        export_lights=False,
        export_materials='EXPORT',
        export_extras=True,
        export_normals=True,
        export_texcoords=False,
    )
    bpy.ops.export_scene.gltf(**kwargs)
    print("[web] exported", glb_path, "meshes", len(meshes), "materials", len(web_mats))
    return True

def build_web_html(glb_path, html_path, template_path):
    import base64
    with open(glb_path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    with open(template_path, "r", encoding="utf-8") as f:
        html = f.read()
    lib_dir = os.path.join(WEB_DIR, "lib")
    for token, filename in [
        ("/*__THREE__*/", "three.min.js"),
        ("/*__ORBIT__*/", "OrbitControls.js"),
        ("/*__GLTFLOADER__*/", "GLTFLoader.js"),
    ]:
        with open(os.path.join(lib_dir, filename), "r", encoding="utf-8") as f:
            html = html.replace(token, f.read(), 1)
    html = html.replace("__GLB_DATA__", data, 1)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    print("[web] wrote standalone viewer", html_path)

'''
s = s[:insert_at] + web_helpers + s[insert_at:]

# main: add web flag and actions
rep('    no_render = "--no-render" in args\n', '    no_render = "--no-render" in args\n    do_web = "--export-web" in args\n', 'web flag')

rep('''    print("SUMMARY_JSON:"+json.dumps({"ok":True,"blend":blend_path,"report":rep_path,"fast":os.path.join(RENDER_DIR,"beehive_v5_fast_preview.mp4") if do_fast else None,"hq":os.path.join(RENDER_DIR,"beehive_v5_hq.mp4") if do_hq else None}))''',
'''    glb_path = None
    html_path = None
    if do_web:
        glb_path = os.path.join(WEB_DIR, "beehive_interactive.glb")
        html_path = os.path.join(WEB_DIR, "beehive_interactive.html")
        template_path = os.path.join(WEB_DIR, "viewer_template.html")
        if export_web_model(glb_path, col_root, col_studio, dim_col):
            build_web_html(glb_path, html_path, template_path)

    print("SUMMARY_JSON:"+json.dumps({"ok":True,"blend":blend_path,"report":rep_path,"fast":os.path.join(RENDER_DIR,"beehive_v5_fast_preview.mp4") if do_fast else None,"hq":os.path.join(RENDER_DIR,"beehive_v5_hq.mp4") if do_hq else None,"glb":glb_path,"web_html":html_path}))''', 'summary web')

open(p, 'w', encoding='utf-8').write(s)
print('ok')
