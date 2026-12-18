p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive_v2.py"
s=open(p,encoding='utf-8').read()

old = r'''def make_wood_material(name, base_hex, rough=0.6):
    mat = bpy.data.materials.get(name)
    if mat: return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nodes=nt.nodes; links=nt.links; nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial"); out.location=(500,0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location=(200,0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.3
    texcoord = nodes.new("ShaderNodeTexCoord"); texcoord.location=(-1000,0)
    mapping = nodes.new("ShaderNodeMapping"); mapping.location=(-800,0)
    mapping.inputs["Scale"].default_value = (10, 1.5, 1)
    noise = nodes.new("ShaderNodeTexNoise"); noise.location=(-600,120)
    noise.inputs["Scale"].default_value = 12.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.6
    noise.inputs["Distortion"].default_value = 0.25
    noise2 = nodes.new("ShaderNodeTexNoise"); noise2.location=(-600,-120)
    noise2.inputs["Scale"].default_value = 40.0
    noise2.inputs["Detail"].default_value = 6.0
    ramp = nodes.new("ShaderNodeValToRGB"); ramp.location=(-350,140)
    # base color +/- variation
    r,g,b = base_hex
    c1 = srgb_to_linear((min(1,r*1.08), min(1,g*1.08), min(1,b*1.08),1))
    c2 = srgb_to_linear((r*0.92, g*0.92, b*0.92,1))
    c3 = srgb_to_linear((r*0.75, g*0.75, b*0.75,1))
    ramp.color_ramp.elements[0].position=0.2; ramp.color_ramp.elements[0].color=c1
    ramp.color_ramp.elements[1].position=0.8; ramp.color_ramp.elements[1].color=c3
    mid = ramp.color_ramp.elements.new(0.5); mid.color=c2
    mix = nodes.new("ShaderNodeMix"); mix.data_type='RGBA'; mix.blend_type='MULTIPLY'; mix.inputs["Factor"].default_value=0.12; mix.location=(-50,60)
    ramp2 = nodes.new("ShaderNodeValToRGB"); ramp2.location=(-350,-120)
    ramp2.color_ramp.elements[0].color=(0.35,0.35,0.35,1); ramp2.color_ramp.elements[1].color=(0.7,0.7,0.7,1)
    bump = nodes.new("ShaderNodeBump"); bump.location=(0,-200); bump.inputs["Strength"].default_value=0.10; bump.inputs["Distance"].default_value=0.02
    links.new(texcoord.outputs["Object"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise2.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], mix.inputs[6])
    links.new(noise2.outputs["Fac"], ramp2.inputs["Fac"])
    links.new(ramp2.outputs["Color"], mix.inputs[7])
    links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    links.new(noise2.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat'''
new = r'''def make_wood_material(name, base_hex, rough=0.6):
    mat = bpy.data.materials.get(name)
    if mat: return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nodes=nt.nodes; links=nt.links; nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial"); out.location=(500,0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location=(200,0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.3
    texcoord = nodes.new("ShaderNodeTexCoord"); texcoord.location=(-1000,0)
    mapping = nodes.new("ShaderNodeMapping"); mapping.location=(-800,0)
    mapping.inputs["Scale"].default_value = (10, 1.5, 1)
    noise = nodes.new("ShaderNodeTexNoise"); noise.location=(-600,120)
    noise.inputs["Scale"].default_value = 12.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.6
    noise.inputs["Distortion"].default_value = 0.25
    noise2 = nodes.new("ShaderNodeTexNoise"); noise2.location=(-600,-120)
    noise2.inputs["Scale"].default_value = 40.0
    noise2.inputs["Detail"].default_value = 6.0
    ramp = nodes.new("ShaderNodeValToRGB"); ramp.location=(-350,140)
    # base color +/- variation
    r,g,b = base_hex
    c1 = srgb_to_linear((min(1,r*1.08), min(1,g*1.08), min(1,b*1.08),1))
    c2 = srgb_to_linear((r*0.92, g*0.92, b*0.92,1))
    c3 = srgb_to_linear((r*0.75, g*0.75, b*0.75,1))
    ramp.color_ramp.elements[0].position=0.2; ramp.color_ramp.elements[0].color=c1
    ramp.color_ramp.elements[1].position=0.8; ramp.color_ramp.elements[1].color=c3
    mid = ramp.color_ramp.elements.new(0.5); mid.color=c2
    mix = nodes.new("ShaderNodeMix"); mix.data_type='RGBA'; mix.blend_type='MULTIPLY'; mix.inputs["Factor"].default_value=0.12; mix.location=(-50,60)
    ramp2 = nodes.new("ShaderNodeValToRGB"); ramp2.location=(-350,-120)
    ramp2.color_ramp.elements[0].color=(0.35,0.35,0.35,1); ramp2.color_ramp.elements[1].color=(0.7,0.7,0.7,1)
    bump = nodes.new("ShaderNodeBump"); bump.location=(0,-200); bump.inputs["Strength"].default_value=0.10; bump.inputs["Distance"].default_value=0.02
    links.new(texcoord.outputs["Object"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise2.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], mix.inputs[6])
    links.new(noise2.outputs["Fac"], ramp2.inputs["Fac"])
    links.new(ramp2.outputs["Color"], mix.inputs[7])
    links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    links.new(noise2.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def make_paint_material(name, base_hex, rough=0.58, stain_strength=0.18):
    """Painted wood with subtle weathering stains/rustiness."""
    mat = bpy.data.materials.get(name)
    if mat: return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nodes=nt.nodes; links=nt.links; nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial"); out.location=(700,0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location=(400,0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.25

    texcoord = nodes.new("ShaderNodeTexCoord"); texcoord.location=(-1200,0)
    mapping = nodes.new("ShaderNodeMapping"); mapping.location=(-1000,0)
    mapping.inputs["Scale"].default_value = (6, 2, 1)

    # base paint color (slightly off-white)
    base = nodes.new("ShaderNodeRGB"); base.location=(-500,220)
    base.outputs[0].default_value = srgb_to_linear((base_hex[0], base_hex[1], base_hex[2], 1))

    # subtle wood grain under paint
    noise = nodes.new("ShaderNodeTexNoise"); noise.location=(-800,60)
    noise.inputs["Scale"].default_value = 14.0
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.5
    rampg = nodes.new("ShaderNodeValToRGB"); rampg.location=(-600,60)
    rampg.color_ramp.elements[0].position = 0.3
    rampg.color_ramp.elements[1].position = 0.7
    rampg.color_ramp.elements[0].color = (0.85,0.85,0.85,1)
    rampg.color_ramp.elements[1].color = (1.0,1.0,1.0,1)
    grain_mix = nodes.new("ShaderNodeMix"); grain_mix.data_type='RGBA'; grain_mix.blend_type='MULTIPLY'
    grain_mix.inputs["Factor"].default_value = 0.12; grain_mix.location=(-250,160)

    # stains/rustiness (brownish patches)
    stain_noise = nodes.new("ShaderNodeTexNoise"); stain_noise.location=(-800,-180)
    stain_noise.inputs["Scale"].default_value = 5.0
    stain_noise.inputs["Detail"].default_value = 8.0
    stain_noise.inputs["Roughness"].default_value = 0.65
    stain_noise.inputs["Distortion"].default_value = 0.4
    stain_ramp = nodes.new("ShaderNodeValToRGB"); stain_ramp.location=(-600,-180)
    stain_ramp.color_ramp.elements[0].position = 0.45
    stain_ramp.color_ramp.elements[1].position = 0.72
    stain_ramp.color_ramp.elements[0].color = (0,0,0,1)
    stain_ramp.color_ramp.elements[1].color = (1,1,1,1)
    stain_color = nodes.new("ShaderNodeRGB"); stain_color.location=(-500,-360)
    stain_color.outputs[0].default_value = srgb_to_linear((0.36,0.24,0.16,1))  # brown/rust stain
    stain_mix = nodes.new("ShaderNodeMix"); stain_mix.data_type='RGBA'; stain_mix.blend_type='MIX'
    stain_mix.inputs["Factor"].default_value = stain_strength; stain_mix.location=(-50,-40)

    # roughness variation
    rough_ramp = nodes.new("ShaderNodeValToRGB"); rough_ramp.location=(-250,-260)
    rough_ramp.color_ramp.elements[0].color = (0.45,0.45,0.45,1)
    rough_ramp.color_ramp.elements[1].color = (0.80,0.80,0.80,1)

    bump = nodes.new("ShaderNodeBump"); bump.location=(150,-220)
    bump.inputs["Strength"].default_value = 0.05
    bump.inputs["Distance"].default_value = 0.015

    links.new(texcoord.outputs["Object"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    links.new(mapping.outputs["Vector"], stain_noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], rampg.inputs["Fac"])
    links.new(base.outputs["Color"], grain_mix.inputs[6])
    links.new(rampg.outputs["Color"], grain_mix.inputs[7])
    links.new(grain_mix.outputs[2], stain_mix.inputs[6])
    links.new(stain_color.outputs["Color"], stain_mix.inputs[7])
    # use stain ramp as factor blended
    stain_factor = nodes.new("ShaderNodeMath"); stain_factor.location=(-250,-140)
    stain_factor.operation = 'MULTIPLY'
    stain_factor.inputs[1].default_value = stain_strength
    links.new(stain_ramp.outputs["Color"], stain_factor.inputs[0])
    links.new(stain_factor.outputs[0], stain_mix.inputs["Factor"])
    links.new(stain_noise.outputs["Fac"], stain_ramp.inputs["Fac"])
    links.new(stain_mix.outputs[2], bsdf.inputs["Base Color"])
    links.new(stain_noise.outputs["Fac"], rough_ramp.inputs["Fac"])
    links.new(rough_ramp.outputs["Color"], bsdf.inputs["Roughness"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat'''
if old not in s:
    print('NOT FOUND'); raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
