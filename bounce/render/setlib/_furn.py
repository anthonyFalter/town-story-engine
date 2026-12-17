"""Shared loader for CC0 Kenney Furniture GLB models (assets/gltf/furniture/*.glb)."""
import math
import os
import bpy

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
FURN_DIR = os.path.join(ROOT_DIR, "assets", "gltf", "furniture")


def load_glb(filename, cache):
    if filename in cache:
        return cache[filename]
    path = os.path.join(FURN_DIR, filename)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    added = [o for o in bpy.data.objects if o not in before]
    meshes = []
    for o in added:
        if o.type in ("LIGHT", "CAMERA", "SPEAKER"):
            bpy.data.objects.remove(o, do_unlink=True)
        elif o.type == "MESH":
            for m in o.data.materials:
                if m and m.use_nodes:
                    for n in m.node_tree.nodes:
                        if n.type == "BSDF_PRINCIPLED":
                            n.inputs["Roughness"].default_value = 0.65
            for col in list(o.users_collection):
                col.objects.unlink(o)
            meshes.append((o.name, o.data, o.matrix_world.copy()))
        else:
            bpy.data.objects.remove(o, do_unlink=True)
    cache[filename] = meshes
    return meshes


def place_furn(filename, cache, loc, yaw=0.0, scale=1.0, occ=False):
    meshes = load_glb(filename, cache)
    holder = bpy.data.objects.new(f"kf_{filename[:-4]}", None)
    bpy.context.scene.collection.objects.link(holder)
    holder.location = loc
    holder.rotation_euler = (0.0, 0.0, math.radians(yaw))
    holder.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    objs = [holder]
    for name, me, mw in meshes:
        ob = bpy.data.objects.new(f"kf_{name}", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = holder
        ob.matrix_local = mw
        if occ:
            ob["occ"] = True
        objs.append(ob)
    return objs
