# Read-only inspection of a .blend: run with
#   blender.exe -b FILE --python inspect_blend.py
# Prints objects, tri counts, bounds, modifiers, materials, textures. Saves nothing.
import bpy

dg = bpy.context.evaluated_depsgraph_get()
print("=== FILE:", bpy.data.filepath)
print("unit scale:", bpy.context.scene.unit_settings.scale_length)


def tris_of(obj_eval):
    try:
        me = obj_eval.to_mesh()
    except Exception:
        return None
    if me is None:
        return None
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    obj_eval.to_mesh_clear()
    return n


def mat_info(mat):
    imgs = []
    if mat and mat.use_nodes:
        for n in mat.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image:
                imgs.append(bpy.path.basename(n.image.filepath) or n.image.name)
    return imgs


for ob in bpy.data.objects:
    ev = ob.evaluated_get(dg)
    tri = tris_of(ev) if ob.type in {"MESH", "CURVE", "CURVES", "POINTCLOUD"} else None
    dims = tuple(round(d, 3) for d in ev.dimensions)
    gn = [m.name + ":" + (m.node_group.name if m.node_group else "-")
          for m in ob.modifiers if m.type == "NODES"]
    mods = [m.type for m in ob.modifiers]
    mats = [s.material.name if s.material else None for s in ob.material_slots]
    cols = [c.name for c in ob.users_collection]
    print(f"OBJ {ob.name!r} type={ob.type} data={ob.data.name if ob.data else None!r} "
          f"cols={cols} parent={ob.parent.name if ob.parent else None} "
          f"hide_render={ob.hide_render} hide_vp={ob.hide_get() if ob.name in bpy.context.view_layer.objects else 'n/a'} "
          f"tris_eval={tri} dims_m={dims} loc={tuple(round(v,3) for v in ob.location)} "
          f"mods={mods} GN={gn} mats={mats}")
    if ob.type == "MESH":
        me = ob.data
        print(f"    base mesh: verts={len(me.vertices)} polys={len(me.polygons)} "
              f"uvs={[u.name for u in me.uv_layers]} users={me.users}")

print("--- materials")
for m in bpy.data.materials:
    print(f"MAT {m.name!r} users={m.users} blend={getattr(m,'surface_render_method',None)} images={mat_info(m)}")
print("--- images")
for im in bpy.data.images:
    print(f"IMG {im.name!r} path={im.filepath!r}")
print("--- node groups")
for g in bpy.data.node_groups:
    print(f"NG {g.name!r} type={g.bl_idname} users={g.users}")
print("--- collections")
for c in bpy.data.collections:
    print(f"COL {c.name!r} objs={[o.name for o in c.objects]} children={[x.name for x in c.children]} "
          f"hide_render={c.hide_render}")

# scene total including instances
total = 0
inst_count = {}
for inst in dg.object_instances:
    o = inst.object
    if o.type != "MESH":
        continue
    me = o.data
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    total += n
    key = (o.original.name if o.original else o.name, inst.is_instance)
    inst_count[key] = inst_count.get(key, 0) + 1
print("--- depsgraph instances (name, is_instance): count")
for k, v in sorted(inst_count.items()):
    print("  ", k, v)
print("SCENE TOTAL EVAL TRIS:", total)
