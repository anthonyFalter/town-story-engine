"""Render a side-by-side preview of KayKit CC0 boss models (Skeleton_Mage & Skeleton_Warrior)
in dark obsidian Shadow Titan styling -> out/kaykit_boss_preview.png
"""
import math
import os
import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out", "kaykit_boss_preview.png")
MODELS = [
    ("Skeleton_Mage", os.path.join(ROOT, "assets", "gltf", "kaykit_boss_cc0", "Skeleton_Mage.glb"), -2.2),
    ("Skeleton_Warrior", os.path.join(ROOT, "assets", "gltf", "kaykit_boss_cc0", "Skeleton_Warrior.glb"), 2.2),
]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items else "BLENDER_EEVEE"
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.filepath = OUT
scene.eevee.taa_render_samples = 16

# Dark moody twilight backdrop
world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.04, 0.035, 0.075, 1.0)
bg.inputs[1].default_value = 1.2

# Ground plane
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
gmat = bpy.data.materials.new("Ground")
gmat.use_nodes = True
gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.06, 0.06, 0.09, 1.0)
gmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
bpy.context.active_object.data.materials.append(gmat)

# Dark Shadow Titan material (dark obsidian-charcoal with subtle violet sheen)
smat = bpy.data.materials.new("ShadowObsidian")
smat.use_nodes = True
bsdf = smat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.045, 0.04, 0.07, 1.0)
bsdf.inputs["Roughness"].default_value = 0.48
bsdf.inputs["Metallic"].default_value = 0.25

# Glowing eyes material
emat = bpy.data.materials.new("ShadowEyes")
emat.use_nodes = True
eb = emat.node_tree.nodes["Principled BSDF"]
eb.inputs["Base Color"].default_value = (1.0, 0.25, 0.35, 1.0)
eb.inputs["Emission Color"].default_value = (1.0, 0.25, 0.4, 1.0)
eb.inputs["Emission Strength"].default_value = 14.0

for label, path, xoff in MODELS:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new_objs = [o for o in bpy.data.objects if o not in before]
    # Find root empty/armature
    roots = [o for o in new_objs if o.parent is None]
    for r in roots:
        r.location.x += xoff
    for o in new_objs:
        if o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(smat)
    # Add two glowing eye spheres near head height (~2.05m for KayKit scale)
    for ex in (-0.13, 0.13):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(xoff + ex, -0.22, 2.02))
        eye = bpy.context.active_object
        eye.data.materials.append(emat)

# Lights: cool front-key + dramatic violet/crimson rim
for name, loc, energy, color in [
    ("Key", (0, -7, 5), 240, (0.75, 0.82, 1.0)),
    ("RimL", (-5, 4, 4.5), 350, (0.65, 0.25, 1.0)),
    ("RimR", (5, 4, 4.5), 350, (1.0, 0.2, 0.35)),
]:
    ld = bpy.data.lights.new(name, type="POINT")
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    scene.collection.objects.link(lo)

# Camera
cd = bpy.data.cameras.new("Cam")
cd.lens = 45
cam = bpy.data.objects.new("Cam", cd)
cam.location = (0, -7.8, 1.85)
cam.rotation_euler = (math.radians(85), 0, 0)
scene.collection.objects.link(cam)
scene.camera = cam

bpy.ops.render.render(write_still=True)
print("WROTE", OUT)
