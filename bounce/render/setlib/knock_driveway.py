"""knock_driveway: genuinely eerie dead-of-night 2-story suburban house & fog-shrouded driveway.
Features rolling ground mist, dark gnarled trees, wrought-iron horror fencing, flickering dim amber
streetlamps, bundled Roblox neighborhood houses fading into pitch-black fog, and ONE single illuminated
second-floor bedroom window directly above the front porch where Fake Theo presses against the glass.
"""
import math
import os
import bpy
import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane, box, point, grass_mat, concrete_mat, asphalt_mat

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
TOWN_DIR = os.path.join(ROOT_DIR, "assets", "gltf", "town")


def _glass_mat():
    m = bpy.data.materials.new("kd_win_glass")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.65, 0.78, 0.90, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.06
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = 0.14
    if hasattr(m, "blend_method"):
        m.blend_method = "BLEND"
    return m


def _mist_mat(name, alpha=0.22):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.14, 0.18, 0.26, 1.0)
        bsdf.inputs["Roughness"].default_value = 1.0
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (0.10, 0.14, 0.22, 1.0)
            bsdf.inputs["Emission Strength"].default_value = 0.35
    if hasattr(m, "blend_method"):
        m.blend_method = "BLEND"
    return m


def _place_town_glb(filename, cache, loc, yaw=0.0, scale=1.0, dark_col="#0c1118"):
    if filename not in cache:
        path = os.path.join(TOWN_DIR, filename)
        if not os.path.exists(path):
            return None
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        added = [o for o in bpy.data.objects if o not in before]
        meshes = []
        for o in added:
            if o.type == "MESH":
                for col in list(o.users_collection):
                    col.objects.unlink(o)
                meshes.append((o.name, o.data, o.matrix_world.copy()))
            else:
                bpy.data.objects.remove(o, do_unlink=True)
        cache[filename] = meshes
    holder = bpy.data.objects.new(f"kd_{filename[:-4]}", None)
    bpy.context.scene.collection.objects.link(holder)
    holder.location = loc
    holder.rotation_euler = (0.0, 0.0, math.radians(yaw))
    holder.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    ov = mat(f"kd_ov_{dark_col}", dark_col, 0.88)
    for name, me, mw in cache[filename]:
        ob = bpy.data.objects.new(f"kd_{name}", me.copy())
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = holder
        ob.matrix_local = mw
        ob.data.materials.clear()
        ob.data.materials.append(ov)
    return holder


def build(rng, lk):
    cache = {}
    # Cold dark midnight ground: damp lawn, dark weathered concrete, wet dark asphalt
    lawn = _noise_mat("kd_lawn", "#0e1a14", "#09120e", scale=18.0, rough=0.88, bump=0.25)
    concrete = _noise_mat("kd_conc", "#2a2e38", "#20242c", scale=28.0, rough=0.62, bump=0.14)
    sidewalk = _noise_mat("kd_sw", "#323742", "#262a33", scale=24.0, rough=0.65, bump=0.12)
    asphalt = _noise_mat("kd_asp", "#12141a", "#0b0d12", scale=36.0, rough=0.40, bump=0.18)
    mulch = _noise_mat("kd_mulch", "#1c120e", "#120b08", scale=90.0, rough=0.95, bump=0.4)
    yellow = mat("kd_yline", "#85640e", 0.65)

    plane("kd_lawn", -700, -700, 700, 700, 0.0, lawn)
    G = Batch("kd_ground")
    G.box((0.0, 2.0, 0.04), (16.0, 52.0, 0.08), concrete)
    G.box((0.0, -19.0, 0.05), (6.4, 8.0, 0.10), concrete)
    G.box((0.0, 28.0, 0.06), (700.0, 5.0, 0.12), sidewalk)
    G.box((0.0, 41.0, 0.03), (700.0, 21.0, 0.06), asphalt)
    G.box((0.0, 40.75, 0.07), (700.0, 0.25, 0.02), yellow)
    G.box((0.0, 41.25, 0.07), (700.0, 0.25, 0.02), yellow)
    G.box((-14.0, -21.0, 0.05), (14.0, 3.6, 0.10), mulch)
    G.box((14.0, -21.0, 0.05), (14.0, 3.6, 0.10), mulch)
    G.build()

    # ---- HERO 2-STORY HORROR HOUSE at y0 = -22.0 ----
    y0 = -22.0
    siding = _noise_mat("kd_siding", "#334155", "#273345", scale=35.0, rough=0.78, bump=0.16)
    brick = _noise_mat("kd_brick", "#4d2c28", "#3b211e", scale=55.0, rough=0.85, bump=0.24)
    trim = mat("kd_trim", "#94a3b8", 0.58)
    roofm = _noise_mat("kd_roof", "#0f141c", "#161d29", scale=110.0, rough=0.90, bump=0.3)
    door_m = mat("kd_fdoor", "#3b1414", 0.55)
    dead_win = mat("kd_dwin", "#03050a", 0.12, spec=0.85)
    warm_wall = mat("kd_bed_wall", "#c7b28e", 0.80)
    warm_floor = mat("kd_bed_flr", "#5c3a21", 0.58)

    H = Batch("kd_hero_house")
    H.box((0.0, y0 - 11.0, 5.5), (40.0, 22.0, 11.0), brick)
    H.box((0.0, y0 + 0.15, 11.0), (40.8, 0.5, 0.55), trim)

    # 2nd floor split around center illuminated bedroom window (x in [-3.2, 3.2], z in [11.6, 17.0])
    H.box((-11.6, y0 - 11.0, 15.5), (16.8, 22.0, 9.0), siding)
    H.box((11.6, y0 - 11.0, 15.5), (16.8, 22.0, 9.0), siding)
    H.box((0.0, y0 - 0.5, 11.3), (6.4, 1.0, 0.6), siding)
    H.box((0.0, y0 - 0.5, 18.5), (6.4, 1.0, 3.0), siding)
    # Recessed lit 2nd-floor bedroom interior
    H.box((0.0, y0 - 7.0, 14.6), (6.8, 0.5, 7.2), warm_wall)
    H.box((-3.3, y0 - 3.6, 14.6), (0.3, 6.8, 7.2), warm_wall)
    H.box((3.3, y0 - 3.6, 14.6), (0.3, 6.8, 7.2), warm_wall)
    H.box((0.0, y0 - 3.6, 11.1), (6.6, 6.8, 0.3), warm_floor)
    H.box((0.0, y0 - 3.6, 18.0), (6.6, 6.8, 0.3), warm_wall)

    # Window frame + sill around the hero 2nd-floor bedroom window
    H.box((0.0, y0 + 0.16, 11.55), (7.2, 0.65, 0.38), trim)
    H.box((0.0, y0 + 0.12, 17.10), (7.0, 0.45, 0.35), trim)
    H.box((-3.35, y0 + 0.12, 14.32), (0.38, 0.45, 5.8), trim)
    H.box((3.35, y0 + 0.12, 14.32), (0.38, 0.45, 5.8), trim)

    # Front porch + door + dim amber porch lantern
    H.box((0.0, y0 + 0.18, 3.9), (4.6, 0.3, 7.8), trim)
    H.box((0.0, y0 + 0.32, 3.8), (3.8, 0.25, 7.4), door_m)
    H.box((1.35, y0 + 0.48, 3.6), (0.24, 0.24, 0.24), mat("kd_knob", "#ca8a04", 0.3))
    H.box((0.0, y0 + 2.2, 9.2), (9.6, 4.8, 0.55), trim)
    for px in (-4.2, 4.2):
        H.box((px, y0 + 4.1, 4.6), (0.55, 0.55, 9.2), trim)
    H.box((2.9, y0 + 0.45, 6.6), (0.50, 0.50, 0.80), emit_mat("kd_porch_glow", "#ffbe6b", 3.5))

    # Flanking PITCH-BLACK dead windows so ONLY the 2nd-floor bedroom window glows!
    for wx in (-12.0, 12.0):
        for wz in (5.6, 14.5):
            H.box((wx, y0 + 0.14, wz), (5.4, 0.26, 4.4), trim)
            H.box((wx, y0 + 0.24, wz), (4.8, 0.12, 3.8), dead_win)
            H.box((wx, y0 + 0.30, wz), (0.20, 0.14, 3.9), trim)
            H.box((wx, y0 + 0.30, wz), (4.9, 0.14, 0.20), trim)
    H.build()

    # Subtle glass pane in front of 2nd-floor window
    gl = box("kd_bedroom_glass", (0.0, y0 + 0.02, 14.32), (6.3, 0.04, 5.35), _glass_mat(), bevel=0.0)
    gl.visible_shadow = False

    # Pitched roof
    pitch = math.radians(24)
    rise = 11.5 * math.tan(pitch)
    slab = 11.5 / math.cos(pitch) + 1.2
    for side in (-1, 1):
        r = box("kd_roof", (0.0, y0 - 11.0 + side * 5.8, 20.0 + rise / 2 + 0.2), (42.4, slab, 0.65), roofm, bevel=0)
        r.rotation_euler[0] = -side * pitch

    # ---- Eerie Practical Lights ----
    # Moody warm porch light + crisp moonlit driveway fill so house, trees, mist & faces are 100% readable!
    point((0.0, y0 + 6.0, 8.2), "#ffc478", 920.0, 1.0)
    point((0.0, 4.0, 10.5), "#94b4f0", 520.0, 1.4)
    # Sickly eerie amber bedroom lamp + subtle under-chin crimson dread glow on Fake Theo inside 2nd-floor window!
    point((0.0, y0 - 3.0, 16.4), "#ffd28a", 460.0, 0.6)
    point((0.0, y0 - 0.6, 13.9), "#ff9e7d", 190.0, 0.4)

    # ---- Creeping Low Ground Mist Layers flanking the Driveway (keeping center +y camera lane clear!) ----
    mist_m = _mist_mat("kd_mist", 0.22)
    for mx, my, mz, sx, sy, sz in (
        (-20.0, -10.0, 1.0, 22.0, 14.0, 2.0),
        (20.0, -10.0, 1.0, 22.0, 14.0, 2.0),
        (-28.0, 10.0, 1.2, 24.0, 16.0, 2.4),
        (28.0, 10.0, 1.2, 24.0, 16.0, 2.4),
    ):
        ob = box(f"kd_mist_{int(mx)}_{int(my)}", (mx, my, mz), (sx, sy, sz), mist_m, bevel=0.0)
        ob.visible_shadow = False

    # ---- Dark Gnarled Trees & Wrought-Iron Horror Fencing along yard edges (never blocking +y camera!) ----
    for tx, ty, sc, yaw in (
        (-24.0, -14.0, 7.5, 25), (24.0, -12.0, 8.0, -40),
        (-32.0, 4.0, 8.5, 75), (30.0, 6.0, 7.8, 120),
        (-18.0, -32.0, 9.0, 15), (20.0, -34.0, 9.2, -60),
    ):
        _place_town_glb("tree_large.glb", cache, (tx, ty, 0.0), yaw=yaw, scale=sc, dark_col="#090e14")
    for fy in (-16.0, -8.0, 0.0):
        _place_town_glb("iron_fence.glb", cache, (-20.0, fy, 0.0), yaw=90, scale=4.0, dark_col="#12161f")
        _place_town_glb("iron_fence.glb", cache, (20.0, fy, 0.0), yaw=90, scale=4.0, dark_col="#12161f")

    # ---- Bundled Roblox Studio streetlamps, mailbox, bushes, and distant dark houses ----
    P = S._models()
    BUSH, BUSH2, LAMP, MAILBOX = "1353190583", "5003870763", "15077974482", "16368315268"
    HOUSES = ["8881398029", "9870718323", "8990504731"]
    for bx in (-17, -10, 10, 17):
        P.place(BUSH if bx % 2 else BUSH2, (bx, y0 + 1.2, 0.08), yaw=bx * 17, scale=0.40)
    P.place(MAILBOX, (10.5, 22.5, 0.08), yaw=90, scale=0.95)
    for lx in (-34.0, 26.0, 88.0, -90.0):
        P.place(LAMP, (lx, 25.0, 0.12), yaw=180, scale=0.9)
        point((lx, 24.0, 17.5), "#e09f4c", 320.0, 1.0)
    for i, hx in enumerate((-62.0, 62.0, -118.0, 118.0)):
        P.place(HOUSES[i % len(HOUSES)], (hx, -40.0, 0.0), yaw=0, scale=1.0)
    for i, hx in enumerate((-55.0, 0.0, 55.0, -110.0, 110.0)):
        P.place(HOUSES[(i + 1) % len(HOUSES)], (hx, 74.0, 0.0), yaw=180, scale=1.0)
