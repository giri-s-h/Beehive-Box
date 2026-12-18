p=r"D:\Workspace\OpenCode\Beehive_Box\build\build_beehive.py"
s=open(p,encoding='utf-8').read()
old = """def make_wood_material(name="Wood_Pine"):
    mat = bpy.data.materials.get(name)
    if mat: return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes; links = nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial"); out.location=(400,0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location=(100,0)
    bsdf.inputs["Roughness"].default_value = 0.55
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.35
    texcoord = nodes.new("ShaderNodeTexCoord"); texcoord.location=(-900,0)
    mapping = nodes.new("ShaderNodeMapping"); mapping.location=(-700,0)
    mapping.inputs["Scale"].default_value[0] = 6.0
    mapping.inputs["Scale"].default_value[1] = 1.2
    mapping.inputs["Scale"].default_value[2] = 1.0
    noise = nodes.new("ShaderNodeTexNoise"); noise.location=(-500,100)
    noise.inputs["Scale"].default_value = 8.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.55
    noise.inputs["Distortion"].default_value = 0.2
    noise2 = nodes.new("ShaderNodeTexNoise"); noise2.location=(-500,-150)
    noise2.inputs["Scale"].default_value = 30.0
    noise2.inputs["Detail"].default_value = 4.0
    noise2.inputs["Roughness"].default_value = 0.6
    ramp = nodes.new("ShaderNodeValToRGB"); ramp.location=(-250,120)
    c1 = srgb_to_linear((0.86, 0.72, 0.52, 1))
    c2 = srgb_to_linear((0.72, 0.56, 0.36, 1))
    c3 = srgb_to_linear((0.58, 0.42, 0.26, 1))
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = c1
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = c3
    mid = ramp.color_ramp.elements.new(0.5); mid.color = c2
    mix = nodes.new("ShaderNodeMix"); mix.data_type='RGBA'; mix.blend_type='MULTIPLY'
    mix.inputs["Factor"].default_value = 0.15
    mix.location=(-50,20)
    bump = nodes.new("ShaderNodeBump"); bump.location=(-50,-200)
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.02
    links.new(texcoord.outputs["Object"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise2.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], mix.inputs[6])
    ramp2 = nodes.new("ShaderNodeValToRGB"); ramp2.location=(-250,-120)
    ramp2.color_ramp.elements[0].color = (0.35,0.35,0.35,1)
    ramp2.color_ramp.elements[1].color = (0.65,0.65,0.65,1)
    links.new(noise2.outputs["Fac"], ramp2.inputs["Fac"])
    links.new(ramp2.outputs["Color"], mix.inputs[7])
    links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    links.new(noise2.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat"""
new = """def make_wood_material(name="Wood_Pine", base_tint=None):
    mat = bpy.data.materials.get(name)
    if mat: return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes; links = nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial"); out.location=(500,0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location=(200,0)
    bsdf.inputs["Roughness"].default_value = 0.58
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.32
    if "Sheen Weight" in bsdf.inputs: bsdf.inputs["Sheen Weight"].default_value = 0.05

    texcoord = nodes.new("ShaderNodeTexCoord"); texcoord.location=(-1100,0)
    mapping = nodes.new("ShaderNodeMapping"); mapping.location=(-900,0)
    mapping.inputs["Scale"].default_value[0] = 8.0
    mapping.inputs["Scale"].default_value[1] = 1.6
    mapping.inputs["Scale"].default_value[2] = 1.0

    # primary grain
    noise = nodes.new("ShaderNodeTexNoise"); noise.location=(-700,140)
    noise.inputs["Scale"].default_value = 10.0
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.6
    noise.inputs["Distortion"].default_value = 0.35

    # fine grain / pores
    noise2 = nodes.new("ShaderNodeTexNoise"); noise2.location=(-700,-120)
    noise2.inputs["Scale"].default_value = 45.0
    noise2.inputs["Detail"].default_value = 6.0
    noise2.inputs["Roughness"].default_value = 0.55

    # knots / variation
    noise3 = nodes.new("ShaderNodeTexNoise"); noise3.location=(-700,-360)
    noise3.inputs["Scale"].default_value = 3.5
    noise3.inputs["Detail"].default_value = 4.0
    noise3.inputs["Roughness"].default_value = 0.7

    ramp = nodes.new("ShaderNodeValToRGB"); ramp.location=(-420,160)
    # warm natural pine (honey)
    tint = base_tint or (1.0,1.0,1.0)
    def tintc(c): return (c[0]*tint[0], c[1]*tint[1], c[2]*tint[2], 1)
    c1 = srgb_to_linear(tintc((0.93, 0.78, 0.56)))
    c2 = srgb_to_linear(tintc((0.78, 0.60, 0.38)))
    c3 = srgb_to_linear(tintc((0.60, 0.43, 0.25)))
    ramp.color_ramp.elements[0].position = 0.2
    ramp.color_ramp.elements[0].color = c1
    ramp.color_ramp.elements[1].position = 0.8
    ramp.color_ramp.elements[1].color = c3
    mid = ramp.color_ramp.elements.new(0.5); mid.color = c2

    mix = nodes.new("ShaderNodeMix"); mix.data_type='RGBA'; mix.blend_type='MULTIPLY'
    mix.inputs["Factor"].default_value = 0.18
    mix.location=(0,60)

    ramp2 = nodes.new("ShaderNodeValToRGB"); ramp2.location=(-420,-100)
    ramp2.color_ramp.elements[0].color = (0.30,0.30,0.30,1)
    ramp2.color_ramp.elements[1].color = (0.75,0.75,0.75,1)

    # roughness variation
    rampR = nodes.new("ShaderNodeValToRGB"); rampR.location=(-420, -300)
    rampR.color_ramp.elements[0].color = (0.40,0.40,0.40,1)
    rampR.color_ramp.elements[1].color = (0.75,0.75,0.75,1)

    bump = nodes.new("ShaderNodeBump"); bump.location=(0,-200)
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.03
    bump2 = nodes.new("ShaderNodeBump"); bump2.location=(120,-360)
    bump2.inputs["Strength"].default_value = 0.04
    bump2.inputs["Distance"].default_value = 0.01

    links.new(texcoord.outputs["Object"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise2.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise3.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], mix.inputs[6])
    links.new(noise2.outputs["Fac"], ramp2.inputs["Fac"])
    links.new(ramp2.outputs["Color"], mix.inputs[7])
    links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    links.new(noise.outputs["Fac"], rampR.inputs["Fac"])
    links.new(rampR.outputs["Color"], bsdf.inputs["Roughness"])
    links.new(noise2.outputs["Fac"], bump.inputs["Height"])
    links.new(noise3.outputs["Fac"], bump2.inputs["Height"])
    links.new(bump.outputs["Normal"], bump2.inputs["Normal"])
    links.new(bump2.outputs["Normal"], bsdf.inputs["Normal"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat"""
if old not in s:
    print('NOT FOUND')
    raise SystemExit(1)
open(p,'w',encoding='utf-8').write(s.replace(old,new))
print('ok')
