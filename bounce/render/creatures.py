"""Bug creatures for the cooties story (2026-11-19): chunky Roblox-style bugs built from bevelled parts.

Styles (all face +y at yaw 0, base at z = 0, kid-sized so `scale` sets the size the same way turkeys do):
  beetle      a kid turned into a beetle: green shell, big cartoon eyes      ("beetle:#ef4444" adds a cap in that colour)
  ladybug     red shell with black dots                                       ("ladybug:sash" adds the mayor's sash)
  firefly     dark body, glowing yellow tail, flapping wings (fly it with "z")
  cootie      the small cootie bug that spreads it (green, big eyes); scale 0.3-0.5 for swarms
  queen       the Cootie Queen: crowned, angry face, purple-spotted, big wings; use scale 3.5-4.5
  dog         a friendly brown dog with floppy ears and a red collar (scale 0.8)
  gatekeeper  the maze's stone giant ("gatekeeper[:reach|:wide][:red]"); use scale 3.5-4.5

Wing pivots are empties named "bugwing_L/R"; sets.prop() keyframes their flap along the prop's path.
Used through the turkey/creature system: plan beat "turkeys": [{"id": "q", "style": "queen", "scale": 4, ...}].
"""
import math
import os

import proplib

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

STYLES = ("beetle", "ladybug", "firefly", "cootie", "queen", "dog", "gatekeeper", "shadow_giant", "tyrant", "raid_boss", "kaykit_titan")


def _eyes(k, x0, y, z, r=0.32, angry=False):
    for sx in (-1, 1):
        k.sphere(r, (sx * x0, y, z), "#ffffff", scale=(1, 0.55, 1.15), rough=0.3)
        k.sphere(r * 0.48, (sx * x0 * 0.92, y + r * 0.42, z - r * 0.15), "#111111", scale=(1, 0.5, 1), rough=0.2)
        k.sphere(r * 0.14, (sx * x0 * 0.86, y + r * 0.62, z), "#ffffff", rough=0.2)           # catch-light
        if angry:
            k.box((r * 2.2, 0.18, 0.2), (sx * x0, y + 0.05, z + r * 1.25), "#111111", rot=(0, sx * 22, 0), bevel=0.05)


def _legs(k, color, n=3, half_w=1.1, ys=(0.9, 0.0, -0.9), z=0.75, thick=0.22, reach=0.9):
    for sx in (-1, 1):
        for y in ys[:n]:
            k.box((reach, thick, thick), (sx * (half_w + reach / 2 - 0.1), y, z), color, rot=(0, sx * -20, 0), bevel=0.06)
            k.box((thick, thick, z + 0.1), (sx * (half_w + reach - 0.15), y, (z + 0.1) / 2), color, bevel=0.06)


def _antennae(k, x0, y, z, color, tip, length=1.1):
    for sx in (-1, 1):
        k.box((0.1, 0.1, length), (sx * x0, y + 0.25, z + length / 2), color, rot=(-25, sx * 20, 0), bevel=0.03)
        k.sphere(0.16, (sx * (x0 + 0.2), y + 0.55, z + length * 0.95), tip)


def _wings(k, x0, y, z, L, W, color="#dff6ff", emit=0.35, tilt=20):
    """Two wing pivots (bugwing_L / bugwing_R) at the back; each holds a translucent-looking pane + a vein."""
    import bpy
    for sx, nm in ((-1, "L"), (1, "R")):
        piv = bpy.data.objects.new("bugwing_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * x0, y, z)
        piv["side"] = sx
        w = k.sphere(1.0, (0, 0, 0), color, scale=(L / 2, W / 2, 0.05), emit=emit, rough=0.2)   # oval wing
        v = k.box((L * 0.85, 0.08, 0.07), (0, 0, 0), "#7dd3fc", bevel=0.02)                     # vein
        for o in (w, v):
            o.parent = piv
            o.location = (sx * L / 2, -W * 0.3, 0.0 if o is w else 0.05)
            o.rotation_euler = (0, 0, math.radians(sx * -tilt))


def beetle(k, cap=None, shell="#2fa84f", dots=None):
    dark = "#14532d" if not dots else "#111111"
    k.box((2.3, 3.0, 0.6), (0, -0.1, 0.75), "#1f2937", bevel=0.2)                          # belly
    k.sphere(1.45, (0, -0.25, 1.35), shell, scale=(0.95, 1.2, 0.62), rough=0.25)           # shell
    k.box((0.09, 3.2, 0.12), (0, -0.25, 2.25), dark, rot=(0, 0, 0), bevel=0.02)             # wing-case split
    if dots:
        for (x, y) in ((-0.7, 0.4), (0.7, 0.4), (-0.85, -0.7), (0.85, -0.7), (-0.4, -1.5), (0.4, -1.5), (0, 0.9)):
            k.sphere(0.28, (x, y - 0.25, 2.0 - 0.15 * abs(x)), "#111111", scale=(1, 1, 0.45), rough=0.3)
    k.box((1.5, 1.2, 1.15), (0, 1.7, 1.3), "#1f2937", bevel=0.3)                            # head
    _eyes(k, 0.42, 2.25, 1.55, r=0.3)
    k.box((0.5, 0.1, 0.12), (0, 2.32, 0.95), "#111111", bevel=0.03)                         # mouth
    _antennae(k, 0.35, 1.9, 1.85, "#111111", "#111111")
    _legs(k, "#111111", half_w=1.0, ys=(0.8, -0.1, -1.0), z=0.7)
    if cap:                                                                                 # the kid's cap
        k.box((1.3, 1.2, 0.45), (0, 1.65, 2.05), cap, bevel=0.15)
        k.box((1.2, 0.8, 0.12), (0, 2.4, 1.86), cap, bevel=0.04)


def ladybug(k, sash=False):
    beetle(k, shell="#e11d2e", dots=True)
    if sash:
        k.box((0.35, 0.12, 2.6), (0, 0.5, 1.75), "#facc15", rot=(55, 0, 90), bevel=0.04)


def firefly(k):
    k.box((1.3, 1.4, 1.1), (0, 0.4, 1.5), "#3f2a1d", bevel=0.3)                             # thorax
    k.box((1.15, 1.8, 1.0), (0, -1.1, 1.35), "#fde047", emit=3.0, bevel=0.35)               # glowing tail
    k.box((1.1, 1.0, 1.0), (0, 1.5, 1.6), "#1f2937", bevel=0.3)                             # head
    k.box((1.25, 0.5, 0.25), (0, 1.3, 2.15), "#ef4444", bevel=0.08)                         # red head shield
    _eyes(k, 0.32, 2.0, 1.65, r=0.26)
    _antennae(k, 0.25, 1.6, 2.0, "#111111", "#111111", length=1.0)
    _legs(k, "#111111", half_w=0.6, ys=(0.7, 0.2, -0.3), z=0.85, thick=0.16, reach=0.6)
    _wings(k, 0.35, 0.2, 2.1, 2.3, 1.3)


def cootie(k):
    k.sphere(1.0, (0, -0.1, 1.15), "#5fd13f", scale=(1.0, 1.2, 0.85), rough=0.4)            # round body
    for (x, y, z) in ((-0.55, -0.6, 1.7), (0.6, -0.2, 1.8), (0.0, -1.1, 1.3), (0.7, -0.9, 1.1)):
        k.sphere(0.22, (x, y, z), "#3c9a2a", scale=(1, 1, 0.5), rough=0.4)
    k.sphere(0.75, (0, 1.05, 1.4), "#7ee05a", rough=0.4)                                     # head
    _eyes(k, 0.3, 1.62, 1.55, r=0.3)
    k.box((0.45, 0.1, 0.1), (0, 1.78, 1.05), "#14532d", bevel=0.03)
    _antennae(k, 0.3, 1.05, 2.0, "#14532d", "#a3e635", length=0.9)
    _legs(k, "#14532d", half_w=0.85, ys=(0.6, -0.1, -0.8), z=0.6, thick=0.17, reach=0.7)


def queen(k):
    body, spot, dark = "#4fbf35", "#7c3aed", "#14532d"
    k.sphere(1.3, (0, -1.4, 1.5), body, scale=(1.0, 1.35, 0.8), rough=0.35)                 # abdomen
    k.box((2.1, 1.6, 1.6), (0, 0.4, 1.7), body, bevel=0.4)                                   # thorax
    for (x, y, z) in ((-0.7, -1.2, 2.3), (0.75, -1.8, 2.1), (0.1, -2.5, 1.8), (-0.9, -2.2, 1.3), (0.9, -0.7, 2.2)):
        k.sphere(0.3, (x, y, z), spot, scale=(1, 1, 0.5), rough=0.3)
    k.box((2.0, 1.7, 1.7), (0, 1.75, 2.35), "#5fd13f", bevel=0.45)                           # big head
    _eyes(k, 0.48, 2.6, 2.55, r=0.38, angry=True)
    k.box((1.0, 0.12, 0.2), (0, 2.66, 1.85), "#111111", bevel=0.04)                          # frown
    for sx in (-1, 1):                                                                       # mandibles
        k.box((0.25, 0.8, 0.25), (sx * 0.45, 2.75, 1.55), dark, rot=(0, 0, sx * 25), bevel=0.08)
    gold = "#facc15"
    k.box((1.5, 1.2, 0.3), (0, 1.75, 3.35), gold, bevel=0.08)                                # crown band
    for i, x in enumerate((-0.55, 0.0, 0.55)):
        k.cyl(0.22, 0.6, (x, 1.75 + (0.35 if i == 1 else 0.0), 3.75), gold, r2=0.02, sides=4, bevel=0.0)
        k.sphere(0.1, (x, 2.3, 3.4), ("#ef4444", "#3b82f6", "#ef4444")[i])
    _antennae(k, 0.55, 1.75, 3.3, dark, "#a3e635", length=1.3)
    _legs(k, dark, half_w=1.0, ys=(0.9, 0.0, -0.9), z=1.0, thick=0.3, reach=1.2)
    _wings(k, 0.6, -0.2, 2.6, 3.2, 1.8, color="#e9d5ff", emit=0.4, tilt=25)


def dog(k, coat="#c58a50"):
    k.box((1.3, 2.6, 1.2), (0, 0, 1.55), coat, bevel=0.3)                                  # body
    k.box((1.15, 1.1, 1.05), (0, 1.55, 2.35), coat, bevel=0.3)                             # head
    k.box((0.7, 0.7, 0.5), (0, 2.25, 2.15), "#e8c79c", bevel=0.18)                         # snout
    k.sphere(0.16, (0, 2.62, 2.3), "#111111", rough=0.3)                                   # nose
    k.box((0.4, 0.04, 0.12), (0, 2.6, 1.98), "#7f1d1d", bevel=0.03)                        # mouth
    k.box((0.3, 0.15, 0.32), (0, 2.5, 1.8), "#f472b6", bevel=0.08)                         # tongue
    for sx in (-1, 1):
        k.sphere(0.13, (sx * 0.3, 2.1, 2.6), "#111111", rough=0.2)                         # eyes
        k.sphere(0.04, (sx * 0.27, 2.21, 2.65), "#ffffff", rough=0.2)
        k.box((0.3, 0.45, 0.7), (sx * 0.62, 1.4, 2.5), "#7c4a24", rot=(0, sx * -15, 0), bevel=0.1)   # floppy ears
        for y in (0.9, -0.9):
            k.box((0.38, 0.38, 1.0), (sx * 0.4, y, 0.5), coat, bevel=0.1)                  # legs
            k.box((0.42, 0.5, 0.18), (sx * 0.4, y + 0.08, 0.09), "#e8c79c", bevel=0.06)    # paws
    k.box((0.22, 0.9, 0.22), (0, -1.6, 2.2), coat, rot=(-40, 0, 0), bevel=0.08)            # tail
    k.box((1.2, 0.2, 0.25), (0, 1.0, 2.0), "#ef4444", bevel=0.06)                          # collar


def gatekeeper(k, pose="down", red=False):
    """The maze's Gatekeeper (2026-11-20): a hunched stone giant, mossy, heavy brow, glowing eyes (cyan, or red when
    it hunts), a big nose (it sniffs) and arms so long the fists hang by its ankles. Kid-sized like the other
    creatures: about 7.3 tall at scale 1, so scale 3.5-4.5 makes it 26-33 studs (the maze walls are 36).
    pose: "down" (arms hanging), "reach" (both arms straight forward, hands open), "wide" (arms out to the sides,
    wall to wall). Build variants and swap them with show/hide to change pose or eye colour."""
    import bpy
    st, st2, moss = "#a2a6aa", "#b3b6b8", "#4f9a3f"
    eye = "#ff2a2a" if red else "#5ef2ff"
    dark = eye                                                         # cracks glow with the eyes (reads at night)
    for sx in (-1, 1):                                                                    # legs + feet
        k.box((1.2, 1.3, 2.4), (sx * 0.8, -0.1, 1.3), st, rough=0.9, bevel=0.12)
        k.box((1.5, 1.9, 0.6), (sx * 0.8, 0.15, 0.3), st2, rough=0.9, bevel=0.12)
        k.box((0.7, 0.12, 0.07), (sx * 0.8, 0.56, 1.6), dark, emit=2.5, rough=0.9, bevel=0.0)       # knee crack
    k.box((2.9, 1.5, 0.9), (0, -0.1, 2.9), st2, rough=0.9, bevel=0.15)                   # hips
    k.box((3.8, 2.1, 2.9), (0, 0.1, 4.7), st, rot=(10, 0, 0), rough=0.9, bevel=0.2)       # hunched torso
    k.box((1.6, 0.12, 0.08), (0.6, 1.2, 4.2), dark, rot=(10, 0, 20), emit=2.5, rough=0.9, bevel=0.0)    # cracks
    k.box((0.08, 0.12, 1.0), (-0.9, 1.2, 5.2), dark, rot=(10, 12, 0), emit=2.5, rough=0.9, bevel=0.0)
    for sx in (-1, 1):                                                                    # mossy shoulders
        k.box((1.5, 1.9, 0.5), (sx * 1.6, 0.0, 6.25), moss, rough=0.95, bevel=0.15)
    k.box((2.2, 2.0, 1.8), (0, 0.75, 6.8), st2, rough=0.9, bevel=0.2)                     # head
    k.box((2.4, 0.7, 0.55), (0, 1.75, 7.35), st, rough=0.9, bevel=0.12)                   # heavy brow
    for sx in (-1, 1):
        k.box((0.6, 0.12, 0.3), (sx * 0.5, 1.78, 6.95), eye, emit=9.0, rough=0.4, bevel=0.03)   # glowing eyes
    k.box((0.55, 0.7, 0.75), (0, 1.95, 6.55), st, rough=0.9, bevel=0.12)                  # big nose
    k.box((1.3, 0.12, 0.14), (0, 1.77, 6.0), "#2b2f36", rough=0.9, bevel=0.0)                  # stone mouth slit
    k.box((1.2, 1.4, 0.4), (0.2, 0.6, 7.85), moss, rough=0.95, bevel=0.12)                # moss on its head
    for sx, nm in ((-1, "L"), (1, "R")):                                                  # long arms on pivots
        piv = bpy.data.objects.new("gk_arm_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * 2.35, 0.2, 6.0)
        parts = [k.box((1.1, 1.1, 2.8), (0, 0, -1.4), st, rough=0.9, bevel=0.12),        # upper arm
                 k.box((1.2, 1.2, 2.6), (0, 0.05, -4.0), st2, rough=0.9, bevel=0.12),     # forearm
                 k.box((1.6, 1.4, 1.3), (0, 0.1, -5.9), st, rough=0.9, bevel=0.15),       # big hand
                 k.box((0.35, 0.4, 0.8), (-0.5, 0.55, -6.7), st2, rough=0.9, bevel=0.06),  # fingers
                 k.box((0.35, 0.4, 0.8), (0.0, 0.6, -6.75), st2, rough=0.9, bevel=0.06),
                 k.box((0.35, 0.4, 0.8), (0.5, 0.55, -6.7), st2, rough=0.9, bevel=0.06),
                 k.box((0.6, 0.12, 0.07), (0.1, 0.6, -2.6), dark, emit=2.5, rough=0.9, bevel=0.0)]    # elbow crack
        for o in parts:
            loc = o.location.copy()
            o.parent = piv
            o.location = loc
        if pose == "reach":
            piv.rotation_euler = (math.radians(95), 0, math.radians(sx * 6))
        elif pose == "wide":
            piv.rotation_euler = (math.radians(-15), math.radians(sx * 95), 0)
        else:
            piv.rotation_euler = (math.radians(6), math.radians(sx * 6), 0)


def import_glb(k, rel_path, scale=1.0, z_offset=0.0, hide_names=(), color=None, rough=0.9):
    """Import a CC0 .glb/.gltf model from assets/gltf/ and parent it to k.root."""
    import bpy
    import sets as S
    path = os.path.join(ROOT_DIR, rel_path)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    added = [o for o in bpy.data.objects if o not in before]
    holder = bpy.data.objects.new("glb_holder", None)
    bpy.context.scene.collection.objects.link(holder)
    holder.parent = k.root
    holder.location = (0, 0, z_offset)
    holder.scale = (scale, scale, scale)
    mat_override = S.mat("shadow_glb", color, rough) if color else None
    for o in added:
        if any(h.lower() in o.name.lower() for h in hide_names):
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        if o.parent is None:
            o.parent = holder
        if mat_override and o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(mat_override)
    return holder


def _horror_skin_mat(name="horror_skin"):
    """Procedural bumpy pale-ashen organic horror skin (clearly visible under moonlight, matching reference)."""
    import bpy
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.16, 0.17, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.55
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.62
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.72
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.55
    bump.inputs["Distance"].default_value = 0.09
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def shadow_giant(k, pose="down", smile=False, frozen=False):
    """High-detail gaunt horror monster (CC0 Quaternius ZombieSmooth.glb, 2,116 tris, ashen bumpy skin)
    with large glowing wide horror eyes, unmistakable gaping razor-toothed horror grin, and front+rim lighting."""
    import bpy
    from mathutils import Vector

    path = os.path.join(ROOT_DIR, "assets", "gltf", "shadow_giant", "zombie_colossus.glb")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    added = [o for o in bpy.data.objects if o not in before]
    holder = bpy.data.objects.new("zombie_colossus_holder", None)
    bpy.context.scene.collection.objects.link(holder)
    holder.parent = k.root

    skin_mat = _horror_skin_mat()
    arm_obj = None
    for o in added:
        if o.type in ("LIGHT", "CAMERA", "SPEAKER") or "icosphere" in o.name.lower():
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        if o.parent is None:
            o.parent = holder
        if o.type == "ARMATURE":
            arm_obj = o
        elif o.type == "MESH":
            for p in o.data.polygons:
                p.use_smooth = True
            o.data.materials.clear()
            o.data.materials.append(skin_mat)

    # zombie_colossus.glb faces -Y in posed frame; rotate 180 deg Z so it faces DEAD-ON +Y (straight at camera!)
    s = 7.4 / 8.13
    holder.rotation_euler = (0.0, 0.0, math.radians(180.0))
    holder.scale = (s * 0.90, s * 0.90, s * 1.05)
    holder.location = (0.0, 0.0, 0.0)

    if arm_obj is not None:
        # Clear erratic sideways-swaying glTF actions so the monster NEVER turns into profile or detaches its face!
        # Pose cleanly on frame 12 (hunched stalking silhouette), then lock front-facing with subtle heavy breathing.
        bpy.context.scene.frame_set(12)
        bpy.context.view_layer.update()
        arm_obj.animation_data_clear()
        if "Head" in arm_obj.pose.bones:
            pb = arm_obj.pose.bones["Head"]
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = (math.radians(8.0), 0.0, 0.0)
        if not frozen:
            # Smooth, heavy colossal breathing heave on holder scale (100% front-facing, zero jank!)
            base_sx, base_sy, base_sz = holder.scale
            for fi in range(1, 260, 6):
                breath = 1.0 + 0.025 * math.sin(fi * 0.12)
                holder.scale = (base_sx * (1.0 + 0.01 * math.sin(fi * 0.12)), base_sy, base_sz * breath)
                holder.keyframe_insert("scale", frame=fi)

    # Attach eyes & razor-toothed horror grin DIRECTLY to the Armature's Head bone so they NEVER detach when it moves!
    # Verified Head bone axes: local X = left/right across face, local Y = up along skull (origin at tail/crown),
    # local +Z = straight out the FRONT of the sculpted face (toward camera after 180 deg Z rotation!).
    face_anchor = bpy.data.objects.new(k.name + "_face_anchor", None)
    bpy.context.scene.collection.objects.link(face_anchor)
    if arm_obj is not None and "Head" in arm_obj.data.bones:
        face_anchor.parent = arm_obj
        face_anchor.parent_type = "BONE"
        face_anchor.parent_bone = "Head"
        face_anchor.location = (0.0, 0.0, 0.0)
        face_anchor.rotation_euler = (0.0, 0.0, 0.0)
    else:
        face_anchor.parent = k.root
        face_anchor.location = (0.0, 0.45, 6.5)

    def _face_part(ob):
        ob.parent = face_anchor
        return ob

    # Sunken dark horror eye sockets + glowing pale cyan-white wide eyes with pinpoint pupils
    # (local X = left/right, local Y = down from crown, local +Z = out front of face)
    for sx in (-1, 1):
        _face_part(k.sphere(0.13, (sx * 0.21, -0.34, 0.46), "#04060a", scale=(1.05, 1.15, 0.55), rough=0.9))
        _face_part(k.sphere(0.095, (sx * 0.21, -0.34, 0.51), "#e0f2fe", scale=(0.95, 1.15, 0.55), emit=5.8))
        _face_part(k.sphere(0.030, (sx * 0.21, -0.34, 0.56), "#020617", scale=(0.9, 1.05, 0.4), rough=0.1))
    if smile:
        # Creepy ear-to-ear gaping crimson-black horror grin + gleaming white razor fangs locked to the jaw!
        my = -0.74
        _face_part(k.sphere(0.26, (0.0, my, 0.48), "#1a0408", scale=(1.38, 0.78, 0.55), rough=0.3))
        for i in range(-4, 5):
            tx = i * 0.068
            curve = 0.010 * (i * i)
            # Upper fangs pointing down (-Y), lower fangs pointing up (+Y)
            _face_part(k.cyl(0.024, 0.12, (tx, my + 0.08 + curve, 0.58), "#ffffff", r2=0.004, rot=(90, 0, 0), sides=6, emit=4.0, bevel=0.0))
            _face_part(k.cyl(0.022, 0.11, (tx, my - 0.09 + curve, 0.57), "#f1f5f9", r2=0.004, rot=(-90, 0, 0), sides=6, emit=3.6, bevel=0.0))
    # Front eerie moonlight key + back rim light so the ENTIRE sculpted gaunt body, arms & horror face read clearly!
    lt_front = bpy.data.lights.new(k.name + "_key", "POINT")
    lt_front.energy = 2600.0
    lt_front.color = (0.68, 0.80, 1.0)
    lt_front.shadow_soft_size = 1.8
    lob_f = bpy.data.objects.new(k.name + "_key", lt_front)
    bpy.context.scene.collection.objects.link(lob_f)
    lob_f.parent = k.root
    lob_f.location = (0.0, 4.2, 5.5)

    lt_rim = bpy.data.lights.new(k.name + "_rim", "POINT")
    lt_rim.energy = 2400.0
    lt_rim.color = (0.50, 0.70, 1.0)
    lob_r = bpy.data.objects.new(k.name + "_rim", lt_rim)
    bpy.context.scene.collection.objects.link(lob_r)
    lob_r.parent = k.root
    lob_r.location = (0.0, -3.2, 6.8)
    return holder


def _obsidian_armor_mat(name="tyrant_obsidian"):
    """Polished dark obsidian plate armor with subtle metallic specular sheen."""
    import bpy
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.045, 0.052, 0.075, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.85
    bsdf.inputs["Roughness"].default_value = 0.28
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.75
    return m


def _tyrant_cape_mat(name="tyrant_cape"):
    import bpy
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.28, 0.02, 0.03, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.78
    return m


def _flaming_sword_mat(name="tyrant_flame_blade"):
    import bpy
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.95, 0.22, 0.03, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.65
    bsdf.inputs["Roughness"].default_value = 0.25
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.32, 0.04, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 4.5
    return m


def tyrant(k, pose="idle"):
    """Obsidian-armored dark fantasy Tyrant (CC0 KayKit Knight.glb) wielding a giant flaming 2H greatsword.
    Poses: idle, slam, walk, hit, down, unarmed. Faces +Y at yaw=0, ~7.4 studs at scale=1.0."""
    import bpy

    path = os.path.join(ROOT_DIR, "assets", "gltf", "arena", "knight.glb")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    added = [o for o in bpy.data.objects if o not in before]

    holder = bpy.data.objects.new(k.name + "_tyrant_holder", None)
    bpy.context.scene.collection.objects.link(holder)
    holder.parent = k.root

    hide_weapons = {"1h_sword", "1h_sword_offhand", "badge_shield", "rectangle_shield",
                    "round_shield", "spike_shield", "icosphere"}
    if pose in ("down", "unarmed"):
        hide_weapons.add("2h_sword")

    armor_mat = _obsidian_armor_mat()
    cape_mat = _tyrant_cape_mat()
    sword_mat = _flaming_sword_mat()

    arm_obj = None
    sword_obj = None
    for o in added:
        low = o.name.lower().split(".")[0]
        if o.type in ("LIGHT", "CAMERA", "SPEAKER") or low in hide_weapons:
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        if o.parent is None:
            o.parent = holder
        if o.type == "ARMATURE":
            arm_obj = o
        elif o.type == "MESH":
            for p in o.data.polygons:
                p.use_smooth = True
            o.data.materials.clear()
            if "cape" in low:
                o.data.materials.append(cape_mat)
            elif "2h_sword" in low:
                o.data.materials.append(sword_mat)
                sword_obj = o
                o.scale = (o.scale[0] * 1.45, o.scale[1] * 1.45, o.scale[2] * 1.55)
            else:
                o.data.materials.append(armor_mat)

    # Knight.glb is 2.46 units tall facing -Y -> rotate 180 deg Z to face +Y, scale 3.0x (~7.4 studs at scale=1)
    s = 7.4 / 2.46
    holder.rotation_euler = (0.0, 0.0, math.radians(180.0))
    holder.scale = (s, s, s)
    holder.location = (0.0, 0.0, 0.0)

    act_map = {
        "idle": ("2H_Melee_Idle_Rig", True, 1),
        "slam": ("2H_Melee_Attack_Chop_Rig", False, 17),
        "walk": ("Walking_B_Rig", True, 1),
        "hit": ("Hit_B_Rig", False, 10),
        "down": ("Death_A_Pose_Rig", False, 1),
        "unarmed": ("Unarmed_Idle_Rig", True, 1),
    }
    act_name, loop_anim, freeze_fr = act_map.get(pose, ("2H_Melee_Idle_Rig", True, 1))

    if arm_obj is not None and act_name in bpy.data.actions:
        act = bpy.data.actions[act_name]
        arm_obj.animation_data_create()
        arm_obj.animation_data.action = act
        if not loop_anim:
            bpy.context.scene.frame_set(freeze_fr)
            bpy.context.view_layer.update()
            arm_obj.animation_data_clear()
        else:
            # Make the action loop cleanly across the whole segment
            for fc in act.fcurves:
                mod = fc.modifiers.new(type="CYCLES")
                mod.mode_before = "REPEAT"
                mod.mode_after = "REPEAT"

    # Glowing crimson visor eyes attached to the head bone (positioned inside the visor slit, not on the crown)
    if arm_obj is not None and "head" in arm_obj.data.bones:
        eye_anchor = bpy.data.objects.new(k.name + "_eye_anchor", None)
        bpy.context.scene.collection.objects.link(eye_anchor)
        eye_anchor.parent = arm_obj
        eye_anchor.parent_type = "BONE"
        eye_anchor.parent_bone = "head"
        eye_anchor.location = (0.0, 0.0, 0.0)
        for sx in (-1, 1):
            eob = k.sphere(0.055, (sx * 0.14, -0.32, -0.36), "#ff2a2a", scale=(1.4, 0.55, 0.55), emit=8.0)
            eob.parent = eye_anchor
            eob.visible_shadow = False

    # Fiery rim & key lights so the obsidian armor gleams dramatically in the dark arena
    lt_key = bpy.data.lights.new(k.name + "_tkey", "POINT")
    lt_key.energy = 2400.0
    lt_key.color = (1.0, 0.42, 0.18) if sword_obj else (0.75, 0.82, 1.0)
    lt_key.shadow_soft_size = 1.6
    lob_k = bpy.data.objects.new(k.name + "_tkey", lt_key)
    bpy.context.scene.collection.objects.link(lob_k)
    lob_k.parent = k.root
    lob_k.location = (0.0, 4.0, 5.2)

    lt_rim = bpy.data.lights.new(k.name + "_trim", "POINT")
    lt_rim.energy = 2600.0
    lt_rim.color = (1.0, 0.24, 0.14)
    lob_r = bpy.data.objects.new(k.name + "_trim", lt_rim)
    bpy.context.scene.collection.objects.link(lob_r)
    lob_r.parent = k.root
    lob_r.location = (0.0, -3.5, 7.2)
    return holder


def _raid_boss_skin_mat(name="raid_boss_void_obsidian"):
    """Pitch-black bumpy organic void-obsidian flesh (terrifying high-contrast silhouette, never bright pink!)."""
    import bpy
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.025, 0.020, 0.035, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.25
    bsdf.inputs["Roughness"].default_value = 0.48
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.65
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 22.0
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.78
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.75
    bump.inputs["Distance"].default_value = 0.12
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def raid_boss(k, pose="reach"):
    """Colossal terrifying Void-Titan Sky Raid Boss (built on sculpted gaunt CC0 zombie_colossus.glb + jagged obsidian
    curved horns, sunken pitch-black sockets, burning crimson-white eyes, gaping razor-fang jaw, and colossal reaching pose).
    Faces +Y dead-on at yaw=0, ~10.0 studs tall at scale=1.0 (use scale 3.5-4.5 to dwarf skyscrapers!)."""
    import bpy

    path = os.path.join(ROOT_DIR, "assets", "gltf", "shadow_giant", "zombie_colossus.glb")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    added = [o for o in bpy.data.objects if o not in before]

    holder = bpy.data.objects.new(k.name + "_raid_boss_holder", None)
    bpy.context.scene.collection.objects.link(holder)
    holder.parent = k.root

    skin_mat = _raid_boss_skin_mat()
    arm_obj = None
    for o in added:
        if o.type in ("LIGHT", "CAMERA", "SPEAKER") or "icosphere" in o.name.lower():
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        if o.parent is None:
            o.parent = holder
        if o.type == "ARMATURE":
            arm_obj = o
        elif o.type == "MESH":
            for p in o.data.polygons:
                p.use_smooth = True
            o.data.materials.clear()
            o.data.materials.append(skin_mat)

    # Rotate 180 deg Z so sculpted face points dead-on +Y toward camera; tall gaunt titan proportions (~10 studs @ scale=1)
    s = 10.0 / 8.13
    holder.rotation_euler = (0.0, 0.0, math.radians(180.0))
    holder.scale = (s * 1.05, s * 0.95, s * 1.15)
    holder.location = (0.0, 0.0, 0.0)

    if arm_obj is not None:
        bpy.context.scene.frame_set(12)
        bpy.context.view_layer.update()
        arm_obj.animation_data_clear()
        if "Head" in arm_obj.pose.bones:
            pb = arm_obj.pose.bones["Head"]
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = (math.radians(14.0), 0.0, 0.0)  # tilted down staring right at Kai!

    # Slow ominous colossal looming heave
    base_sx, base_sy, base_sz = holder.scale
    for fi in range(1, 200, 6):
        b = 1.0 + 0.025 * math.sin(fi * 0.10)
        holder.scale = (base_sx * b, base_sy, base_sz * b)
        holder.keyframe_insert("scale", frame=fi)

    # Lock terrifying sunken eyes, razor-fanged maw, and towering jagged obsidian horns directly to Head bone!
    face_anchor = bpy.data.objects.new(k.name + "_rb_face_anchor", None)
    bpy.context.scene.collection.objects.link(face_anchor)
    if arm_obj is not None and "Head" in arm_obj.data.bones:
        face_anchor.parent = arm_obj
        face_anchor.parent_type = "BONE"
        face_anchor.parent_bone = "Head"
        face_anchor.location = (0.0, 0.0, 0.0)
        face_anchor.rotation_euler = (0.0, 0.0, 0.0)
    else:
        face_anchor.parent = k.root
        face_anchor.location = (0.0, 0.5, 8.5)

    def _fp(ob):
        ob.parent = face_anchor
        return ob

    # Deep black eye sockets + blazing crimson outer glow + pinpoint white nightmare irises
    for sx in (-1, 1):
        _fp(k.sphere(0.16, (sx * 0.22, -0.34, 0.46), "#020205", scale=(1.15, 1.0, 0.55), rough=0.95))
        _fp(k.sphere(0.11, (sx * 0.22, -0.34, 0.51), "#ff1e42", scale=(1.15, 0.62, 0.50), emit=6.5))
        _fp(k.sphere(0.042, (sx * 0.22, -0.34, 0.55), "#ffffff", scale=(0.85, 0.70, 0.40), emit=9.0))
        # Sweeping massive jagged obsidian demon horns curving outward and upward from the temples!
        _fp(k.cyl(0.14, 0.95, (sx * 0.55, 0.12, 0.05), "#0a0812", r2=0.06, rot=(18, sx * -48, 0), sides=7, rough=0.35, bevel=0.0))
        _fp(k.cyl(0.07, 1.05, (sx * 0.95, 0.65, 0.22), "#14091e", r2=0.01, rot=(-22, sx * -22, 0), sides=6, rough=0.30, bevel=0.0))
        # Inner crimson horn veins
        _fp(k.cyl(0.03, 0.75, (sx * 0.56, 0.15, 0.14), "#ff1e42", r2=0.01, rot=(18, sx * -48, 0), sides=5, emit=4.5, bevel=0.0))
    # Central jagged void crown spike
    _fp(k.cyl(0.11, 0.90, (0.0, 0.35, 0.10), "#0a0812", r2=0.01, rot=(10, 0, 0), sides=5, rough=0.35, bevel=0.0))

    # Massive gaping crimson-black nightmare maw lined with gleaming razor fangs
    my = -0.76
    _fp(k.sphere(0.30, (0.0, my, 0.48), "#120206", scale=(1.45, 0.92, 0.55), rough=0.3))
    for i in range(-5, 6):
        tx = i * 0.064
        curve = 0.010 * (i * i)
        _fp(k.cyl(0.024, 0.15, (tx, my + 0.10 + curve, 0.58), "#f8fafc", r2=0.004, rot=(90, 0, 0), sides=6, emit=2.4, bevel=0.0))
        _fp(k.cyl(0.022, 0.13, (tx, my - 0.11 + curve, 0.57), "#e2e8f0", r2=0.004, rot=(-90, 0, 0), sides=6, emit=2.2, bevel=0.0))

    # Dramatic dark horror rim lighting (cold crimson under-glow + sharp violet back-rim — NEVER flat bright pink!)
    lt_under = bpy.data.lights.new(k.name + "_rbunder", "POINT")
    lt_under.energy = 1400.0
    lt_under.color = (1.0, 0.12, 0.22)
    lt_under.shadow_soft_size = 2.0
    lob_u = bpy.data.objects.new(k.name + "_rbunder", lt_under)
    bpy.context.scene.collection.objects.link(lob_u)
    lob_u.parent = k.root
    lob_u.location = (0.0, 5.0, 4.5)

    lt_rim = bpy.data.lights.new(k.name + "_rbrim", "POINT")
    lt_rim.energy = 2400.0
    lt_rim.color = (0.55, 0.25, 1.0)
    lob_r = bpy.data.objects.new(k.name + "_rbrim", lt_rim)
    bpy.context.scene.collection.objects.link(lob_r)
    lob_r.parent = k.root
    lob_r.location = (0.0, -4.5, 9.5)
    return holder


def kaykit_titan(k, pose="reach"):
    """Colossal Horned Shadow Titan using KayKit CC0 Skeleton_Warrior.glb (100% CC0, non-Quaternius).
    Dark obsidian armor + glowing crimson eyes directly on Skeleton_Warrior_Eyes + subtle violet rim lighting.
    """
    import bpy
    path = os.path.join(ROOT_DIR, "assets", "gltf", "kaykit_boss_cc0", "Skeleton_Warrior.glb")
    if not os.path.exists(path):
        raise FileNotFoundError(path)

    holder = bpy.data.objects.new(k.name + "_kaykit_titan", None)
    bpy.context.scene.collection.objects.link(holder)
    holder.parent = k.root

    obsidian = _raid_boss_skin_mat("kaykit_titan_obsidian")
    eye_mat = bpy.data.materials.get("kaykit_titan_eyes")
    if eye_mat is None:
        eye_mat = bpy.data.materials.new("kaykit_titan_eyes")
        eye_mat.use_nodes = True
        eb = eye_mat.node_tree.nodes["Principled BSDF"]
        eb.inputs["Base Color"].default_value = (1.0, 0.18, 0.25, 1.0)
        eb.inputs["Emission Color"].default_value = (1.0, 0.15, 0.28, 1.0)
        eb.inputs["Emission Strength"].default_value = 18.0
        eye_mat["no_haze"] = True

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new_objs = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new_objs if o.parent is None]
    for r in roots:
        r.parent = holder
        # Face +Y (toward default camera), scaled up to ~10.5 studs at scale=1.0 (so scale=2.8 -> ~29 studs tall)
        r.rotation_euler = (0.0, 0.0, 0.0)
        r.scale = (3.8, 3.8, 3.8)
    for o in new_objs:
        if o.type == "MESH":
            o.data.materials.clear()
            if "Eyes" in o.name:
                o.data.materials.append(eye_mat)
            else:
                o.data.materials.append(obsidian)
        elif o.type == "ARMATURE":
            # Pose arms slightly raised if pose == "reach"
            if pose == "reach":
                for pb in o.pose.bones:
                    nm = pb.name.lower()
                    if "upperarm" in nm or "arm" in nm:
                        pb.rotation_mode = "XYZ"
                        pb.rotation_euler[0] -= math.radians(48)

    # Subtle breathing heave
    holder.location = (0.0, 0.0, 0.0)
    for fr in range(0, 240, 24):
        holder.location.z = 0.0 if (fr // 24) % 2 == 0 else 0.35
        holder.keyframe_insert("location", index=2, frame=fr)

    # Front cool key + dramatic crimson/violet rim light so silhouette pops against dark_fog
    lt_key = bpy.data.lights.new(k.name + "_ktkey", "POINT")
    lt_key.energy = 1200.0
    lt_key.color = (0.80, 0.85, 1.0)
    lob_k = bpy.data.objects.new(k.name + "_ktkey", lt_key)
    bpy.context.scene.collection.objects.link(lob_k)
    lob_k.parent = k.root
    lob_k.location = (0.0, 6.5, 8.0)

    lt_rim = bpy.data.lights.new(k.name + "_ktrim", "POINT")
    lt_rim.energy = 2600.0
    lt_rim.color = (0.78, 0.20, 1.0)
    lob_r = bpy.data.objects.new(k.name + "_ktrim", lt_rim)
    bpy.context.scene.collection.objects.link(lob_r)
    lob_r.parent = k.root
    lob_r.location = (0.0, -4.5, 9.5)
    return holder


def build(style_spec, loc=(0, 0, 0), yaw=0.0, scale=1.0):
    style, _, arg = str(style_spec).partition(":")
    k = proplib.Kit("bug_" + style)
    if style == "beetle":
        beetle(k, cap=arg or None)
    elif style == "ladybug":
        ladybug(k, sash=(arg == "sash"))
    elif style == "firefly":
        firefly(k)
    elif style == "cootie":
        cootie(k)
    elif style == "queen":
        queen(k)
    elif style == "dog":
        dog(k)
    elif style == "gatekeeper":                      # "gatekeeper", "gatekeeper:reach", "gatekeeper:wide:red"
        opts = arg.split(":") if arg else []
        gatekeeper(k, pose=next((o for o in opts if o in ("down", "reach", "wide")), "down"), red="red" in opts)
    elif style == "shadow_giant":                    # "shadow_giant", "shadow_giant:reach", "shadow_giant:smile", "shadow_giant:frozen"
        opts = arg.split(":") if arg else []
        shadow_giant(k, pose=next((o for o in opts if o in ("down", "reach", "wide")), "down"),
                     smile="smile" in opts, frozen="frozen" in opts)
    elif style == "tyrant":                          # "tyrant:idle", "tyrant:slam", "tyrant:walk", "tyrant:hit", "tyrant:down", "tyrant:unarmed"
        tyrant(k, pose=(arg or "idle"))
    elif style == "raid_boss":                       # "raid_boss", "raid_boss:reach"
        raid_boss(k, pose=(arg or "idle"))
    elif style == "kaykit_titan":                    # "kaykit_titan", "kaykit_titan:reach"
        kaykit_titan(k, pose=(arg or "reach"))
    else:
        raise ValueError("unknown creature style %r" % style_spec)
    k.root.location = loc
    k.root.rotation_euler = (0, 0, math.radians(yaw))
    k.root.scale = (scale, scale, scale)
    return k.root


def is_bug(style_spec):
    return str(style_spec).partition(":")[0] in STYLES
