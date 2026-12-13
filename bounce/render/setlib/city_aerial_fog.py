"""city_aerial_fog: Bird's-eye city skyline with a massive fog wall and 16 menacing colossal horror giants on the horizon.

- Ominous apocalyptic horror sky (seamless blood-crimson horizon -> bruised storm-purple -> pitch-black sky).
- Posed, front-facing sculpted humanoid horror giants (NO T-posing!) staring straight at the city with piercing
  glowing white eyes and eerie shadowed smiles.
"""
import math
import os

import bmesh
import bpy
from mathutils import Vector
import sets as S
from sets import Batch, mat, emit_mat, plane

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
GIANT_GLB = os.path.join(ROOT_DIR, "assets", "gltf", "shadow_giant", "zombie_colossus.glb")


def _apocalyptic_sky_mat(name="ca_horror_sky"):
    """Seamless ominous horror sky gradient (eerie crimson-ash horizon -> bruised storm violet -> pitch black)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Strength"].default_value = 1.25
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "B_SPLINE"
    cr.elements[0].position = 0.00
    cr.elements[0].color = (0.48, 0.12, 0.14, 1.0)  # ominous blood-crimson horizon glow
    cr.elements[1].position = 0.25
    cr.elements[1].color = (0.20, 0.11, 0.18, 1.0)  # bruised storm purple-ash
    e2 = cr.elements.new(0.55)
    e2.color = (0.06, 0.07, 0.13, 1.0)              # dark storm slate
    e3 = cr.elements.new(0.88)
    e3.color = (0.01, 0.015, 0.03, 1.0)             # pitch-black horror zenith
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return m


def _bake_posed_giant_mesh():
    """Import zombie_colossus.glb, evaluate its hunched stalking pose (NO T-pose!), and return a clean static mesh."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GIANT_GLB)
    added = [o for o in bpy.data.objects if o not in before]
    bpy.context.scene.frame_set(12)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    baked_meshes = []
    for o in added:
        if o.type == "MESH" and "icosphere" not in o.name.lower():
            eo = o.evaluated_get(deps)
            me = bpy.data.meshes.new_from_object(eo)
            for p in me.polygons:
                p.use_smooth = True
            baked_meshes.append((me, o.matrix_world.copy()))
    for o in added:
        bpy.data.objects.remove(o, do_unlink=True)
    pts = [mw @ v.co for me, mw in baked_meshes for v in me.vertices]
    min_z = min((p.z for p in pts), default=0.0)
    max_z = max((p.z for p in pts), default=8.0)
    return baked_meshes, min_z, max(0.1, max_z - min_z)


def build(rng, lk):
    # 1. Vast dark urban baseplate
    plane("ca_ground", -900, -900, 900, 900, 0.0, mat("ca_asphalt", "#0c0f17", 0.92))

    # 2. Dense sprawling city skyline
    B = Batch("ca_city")
    W = Batch("ca_windows")
    b_mats = [
        mat("ca_b1", "#141924", 0.85),
        mat("ca_b2", "#1c2230", 0.88),
        mat("ca_b3", "#252b38", 0.82),
        mat("ca_b4", "#2c2828", 0.85),
        mat("ca_b5", "#10141e", 0.90),
    ]
    win_warm = emit_mat("ca_win_warm", "#ffd28a", 2.0)
    win_cool = emit_mat("ca_win_cool", "#93c5fd", 1.5)
    red_beacon = emit_mat("ca_beacon", "#ef4444", 4.5)

    for gx in range(-220, 225, 16):
        for gy in range(-210, 45, 16):
            if abs(gx) < 8 and gy > -60:
                continue
            bx = gx + rng.uniform(-2.5, 2.5)
            by = gy + rng.uniform(-2.5, 2.5)
            bw = rng.uniform(7.0, 12.5)
            bd = rng.uniform(7.0, 12.5)
            r = rng.random()
            if r < 0.08:
                bh = rng.uniform(26.0, 42.0)
                bm = b_mats[3] if rng.random() < 0.4 else b_mats[2]
            elif r < 0.30:
                bh = rng.uniform(13.0, 24.0)
                bm = b_mats[rng.randrange(len(b_mats))]
            else:
                bh = rng.uniform(5.0, 12.5)
                bm = b_mats[rng.randrange(len(b_mats))]
            B.box((bx, by, bh / 2), (bw, bd, bh), bm)
            if bh > 10.0 and rng.random() < 0.72:
                wm = win_warm if rng.random() < 0.75 else win_cool
                rows = int(min(6, bh // 4.5))
                for k in range(rows):
                    wz = 3.0 + k * 4.0
                    if wz < bh - 1.5 and rng.random() < 0.65:
                        W.box((bx, by + bd / 2 + 0.12, wz), (bw * 0.72, 0.18, 0.85), wm)
            if bh > 28.0:
                W.box((bx, by, bh + 0.8), (0.9, 0.9, 0.9), red_beacon)
    B.build(shadows=False)
    W.build(shadows=False)

    # 3. Seamless apocalyptic horror sky backdrop (y = -340, z = 0..520)
    bm_sky = bmesh.new()
    bmesh.ops.create_cube(bm_sky, size=1.0)
    bmesh.ops.scale(bm_sky, vec=(1400.0, 2.0, 520.0), verts=bm_sky.verts)
    me_sky = bpy.data.meshes.new("ca_sky_mesh")
    bm_sky.to_mesh(me_sky)
    bm_sky.free()
    me_sky.materials.append(_apocalyptic_sky_mat())
    ob_sky = bpy.data.objects.new("ca_sky_backdrop", me_sky)
    bpy.context.scene.collection.objects.link(ob_sky)
    ob_sky.location = (0.0, -340.0, 260.0)
    ob_sky.visible_shadow = False

    # 4. Dark rolling pitch-black mist wall at the base of the giants
    fog_m = mat("ca_fog_mist", "#12151f", 1.0)
    for fx in range(-280, 285, 32):
        bm_f = bmesh.new()
        bmesh.ops.create_uvsphere(bm_f, u_segments=14, v_segments=8, radius=1.0)
        bmesh.ops.scale(bm_f, vec=(36.0, 24.0, rng.uniform(22.0, 34.0)), verts=bm_f.verts)
        me_f = bpy.data.meshes.new(f"ca_mist_{fx}")
        bm_f.to_mesh(me_f)
        bm_f.free()
        for p in me_f.polygons:
            p.use_smooth = True
        me_f.materials.append(fog_m)
        ob_f = bpy.data.objects.new(f"ca_mist_{fx}", me_f)
        bpy.context.scene.collection.objects.link(ob_f)
        ob_f.location = (fx, -238.0 + rng.uniform(-12, 12), 14.0)
        ob_f.visible_shadow = False

    # 5. 16 Posed, Front-Facing Colossal Horror Giants (NO T-pose!) with glowing white eyes dead-center on their faces!
    meshes, min_z, base_h = _bake_posed_giant_mesh()
    # Compute exact local head center from the top 10% of vertices of the baked posed mesh
    all_pts = [mw @ v.co for me, mw in meshes for v in me.vertices]
    max_z = max((p.z for p in all_pts), default=8.0)
    head_pts = [p for p in all_pts if p.z > max_z - base_h * 0.11]
    if head_pts:
        hx = sum(p.x for p in head_pts) / len(head_pts)
        hy = sum(p.y for p in head_pts) / len(head_pts)
        hz = sum(p.z for p in head_pts) / len(head_pts)
    else:
        hx, hy, hz = 0.0, 0.0, max_z - base_h * 0.06

    sil_mat = mat("ca_giant_sil", "#090b12", 0.98)
    eye_mat = emit_mat("ca_giant_eye", "#ffffff", 7.0)
    giant_specs = [
        (-205, -270, 92, 172), (-170, -262, 82, 188), (-136, -275, 112, 176),
        (-104, -260, 88, 186), (-74, -268, 124, 174), (-42, -262, 138, 184),
        (-10, -268, 132, 178), (22, -260, 116, 185),  (54, -272, 104, 175),
        (86, -264, 96, 188),   (118, -270, 122, 176), (152, -262, 106, 184),
        (186, -272, 94, 172),  (-26, -286, 148, 180), (38, -284, 134, 182), (-90, -282, 120, 178),
    ]
    for idx, (gx, gy, gh, gyaw) in enumerate(giant_specs):
        s = gh / base_h
        base_z = -min_z * s + 4.0
        holder = bpy.data.objects.new(f"ca_giant_{idx}", None)
        bpy.context.scene.collection.objects.link(holder)
        holder.location = (gx, gy, base_z)
        holder.rotation_euler = (0.0, 0.0, math.radians(gyaw))
        holder.scale = (s * 0.9, s * 0.9, s * 1.05)
        for me, mw in meshes:
            ob = bpy.data.objects.new(f"ca_giant_{idx}_m", me.copy())
            bpy.context.scene.collection.objects.link(ob)
            ob.parent = holder
            ob.matrix_local = mw
            ob.data.materials.clear()
            ob.data.materials.append(sil_mat)
            ob.visible_shadow = False
        # Parent glowing white eyes directly to this giant's holder so they march forward together!
        for sx in (-1, 1):
            bm_e = bmesh.new()
            bmesh.ops.create_cube(bm_e, size=1.0)
            bmesh.ops.scale(bm_e, vec=(base_h * 0.018, 0.25, base_h * 0.014), verts=bm_e.verts)
            me_e = bpy.data.meshes.new(f"ca_eye_{idx}_{sx}")
            bm_e.to_mesh(me_e)
            bm_e.free()
            me_e.materials.append(eye_mat)
            obe = bpy.data.objects.new(f"ca_eye_{idx}_{sx}", me_e)
            bpy.context.scene.collection.objects.link(obe)
            obe.parent = holder
            obe.location = (hx + sx * base_h * 0.022, hy - base_h * 0.08, hz)
            obe.visible_shadow = False
        # Animate colossal marching stomps forward toward the city (+Y) across frames 1..180!
        phase = idx * 0.85
        for fr in range(1, 181, 4):
            t_norm = (fr - 1) / 180.0
            stomp = abs(math.sin(fr * 0.14 + phase))
            sway = math.sin(fr * 0.14 + phase) * 2.8
            holder.location = (gx, gy + t_norm * 36.0, base_z + stomp * 2.8)
            holder.rotation_euler = (0.0, math.radians(sway), math.radians(gyaw))
            holder.keyframe_insert("location", frame=fr)
            holder.keyframe_insert("rotation_euler", frame=fr)
