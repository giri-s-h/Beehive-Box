import bpy
op = bpy.ops.export_scene.gltf
print("GLTF_PROPS:")
for p in op.get_rna_type().properties:
    if p.identifier in ["filepath","export_format","use_selection","export_apply","export_animations","export_frame_range","export_frame_step","export_yup","export_cameras","export_lights","export_materials","export_extras","export_force_sampling","export_nla_strips","export_def_bones","export_optimize_animation_size","export_image_format","export_texture_dir","export_keep_originals","use_visible","use_renderable","use_active_collection","export_skins","export_morph","export_normals","export_tangents","export_texcoords","export_colors","export_attributes","export_hierarchy_flatten_objs","export_try_sparse_sk","export_try_expand_sk"]:
        d = getattr(p, "default", None)
        print(p.identifier, "=", d)
