# Builds grass clump meshes from the Poly Haven .blend files and exports FBX.
# Run (background, never saves the .blend):
#   blender.exe -b --factory-startup --python export_cim.py
# Output: Assetler/Cim/Export/*.fbx + preview PNGs + report json
import bpy, bmesh, random, math, os, json
from mathutils import Matrix, Vector

ROOT = r"C:\Users\TR\Desktop\UnrealProjects\SonMakas\Assetler\Cim"
OUT = os.path.join(ROOT, "Export")
os.makedirs(OUT, exist_ok=True)
REPORT = []


def open_blend(name):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, name + "_2k.blend", name + "_2k.blend"))


def tuft_bmesh(obj, decimate=None):
    """Evaluated mesh of obj in world space, recentred: XY bbox centre -> 0, min Z -> 0."""
    if decimate:
        m = obj.modifiers.new("DecTmp", "DECIMATE")
        m.ratio = decimate
        m.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
    if decimate:
        obj.modifiers.remove(obj.modifiers["DecTmp"])
    me.transform(obj.matrix_world)
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    c = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)))
    me.transform(Matrix.Translation(-c))
    return me


def build_clump(name, parts, mat, seed, radius):
    """parts: list of mesh datablocks (already recentred). Places them randomly, joins, exports."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    placed = []
    for i, src in enumerate(parts):
        me = src.copy()
        # spread: first tuft near centre, rest on a disc, avoid stacking too close
        for _ in range(30):
            r = radius * math.sqrt(rnd.random()) if i else rnd.uniform(0, 0.05)
            a = rnd.uniform(0, 2 * math.pi)
            p = Vector((r * math.cos(a), r * math.sin(a), 0))
            if all((p - q).length > 0.12 for q in placed):
                break
        placed.append(p)
        s = rnd.uniform(0.85, 1.15)
        M = Matrix.Translation(p) @ Matrix.Rotation(rnd.uniform(0, 2 * math.pi), 4, "Z") @ Matrix.Scale(s, 4)
        me.transform(M)
        bm.from_mesh(me)  # appends; UV layers matched by name
        bpy.data.meshes.remove(me)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out); bm.free()
    # recentre XY on bbox centre, base on ground
    xs = [v.co.x for v in out.vertices]; ys = [v.co.y for v in out.vertices]; zs = [v.co.z for v in out.vertices]
    out.transform(Matrix.Translation(Vector((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs)))))
    export_mesh(name, out, mat, len(parts))


def export_mesh(name, me, mat, nparts=1):
    me.materials.clear()
    me.materials.append(mat)
    for p in me.polygons:
        p.material_index = 0
    for l in list(me.uv_layers)[1:]:
        me.uv_layers.remove(l)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    me.calc_loop_triangles()
    tris = len(me.loop_triangles)
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    dims = [round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3), round(max(zs) - min(zs), 3)]
    path = os.path.join(OUT, name + ".fbx")
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"},
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE",
                             axis_forward="-Y", axis_up="Z", mesh_smooth_type="FACE",
                             use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False,
                             path_mode="STRIP")
    REPORT.append({"name": name, "tris": tris, "dims_m": dims, "parts": nparts, "uv": [u.name for u in me.uv_layers]})
    print("EXPORTED", name, tris, dims)
    PREVIEW.append(ob.name)
    return ob


PREVIEW = []


def preview(tag):
    """Lay out exported objects in a row and render top + side with workbench."""
    sc = bpy.context.scene
    obs = [bpy.data.objects[n] for n in PREVIEW]
    for o in sc.objects:
        o.hide_render = o.name not in PREVIEW
    x = 0
    for o in obs:
        o.location = (x, 0, 0); x += 1.2
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.color_type = "TEXTURE"
    sc.display.shading.light = "STUDIO"
    sc.render.resolution_x, sc.render.resolution_y = 1400, 500
    cam_d = bpy.data.cameras.new("PrevCam"); cam_d.type = "ORTHO"; cam_d.ortho_scale = max(x, 2) + 0.4
    cam = bpy.data.objects.new("PrevCam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    cx = (x - 1.2) / 2
    for view, loc, rot in (("side", (cx, -10, 0.3), (math.radians(90), 0, 0)),
                           ("top", (cx, 0, 10), (0, 0, 0))):
        cam.location = loc; cam.rotation_euler = rot
        sc.render.filepath = os.path.join(OUT, f"preview_{tag}_{view}.png")
        bpy.ops.render.render(write_still=True)
    PREVIEW.clear()


def objs(prefix_list):
    return [bpy.data.objects[n] for n in prefix_list]


# ---------------- grass_medium_01 ----------------
open_blend("grass_medium_01")
mat = bpy.data.materials["grass_medium_01"]
G = "grass_medium_01_"
lib = {}
for k in ["tall_a", "tall_b", "tall_c", "mid_a", "mid_b", "mid_c", "small_a", "small_b",
          "tiny_a", "tiny_c", "tiny_d"]:
    lib[k] = tuft_bmesh(bpy.data.objects[G + k + "_LOD1"])
for k in ["large_a", "large_b", "large_c"]:
    lib[k] = tuft_bmesh(bpy.data.objects[G + k + "_LOD2"])
tri = {}
for k, m in lib.items():
    m.calc_loop_triangles(); tri[k] = len(m.loop_triangles)
print("M01 tuft tris", tri)
for vi, var in enumerate("ABC"):
    rnd = random.Random(100 + vi)
    while True:
        pick = [rnd.choice(["large_a", "large_b", "large_c"])]
        pick += rnd.sample(["mid_a", "mid_b", "mid_c"], 2)
        pick += rnd.sample(["small_a", "small_b"], rnd.randint(1, 2))
        pick += [rnd.choice(["tall_a", "tall_b", "tall_c"]) for _ in range(rnd.randint(3, 4))]
        pick += rnd.sample(["tiny_a", "tiny_c", "tiny_d"], 2)
        t = sum(tri[k] for k in pick)
        if 6 <= len(pick) <= 12 and t < 5800:
            break
    print("M01", var, pick, t)
    build_clump("SM_Cim_Medium01_" + var, [lib[k] for k in pick], mat, 200 + vi, 0.38)
preview("medium01")

# ---------------- grass_medium_02 ----------------
open_blend("grass_medium_02")
mat = bpy.data.materials["grass_medium_02"]
lib = {k: tuft_bmesh(bpy.data.objects["grass_medium_02_" + k], decimate=None if k in "ac" else 0.4)
       for k in "abcde"}
tri = {}
for k, m in lib.items():
    m.calc_loop_triangles(); tri[k] = len(m.loop_triangles)
print("M02 tuft tris", tri)
for vi, var in enumerate("AB"):
    rnd = random.Random(300 + vi)
    while True:
        pick = ["e", "d"] + [rnd.choice("abcde") for _ in range(rnd.randint(5, 7))]
        t = sum(tri[k] for k in pick)
        if t < 5800:
            break
    print("M02", var, pick, t)
    build_clump("SM_Cim_Medium02_" + var, [lib[k] for k in pick], mat, 400 + vi, 0.36)
preview("medium02")

# ---------------- celandine_01 (single plants) ----------------
open_blend("celandine_01")
mat = bpy.data.materials["celandine_01"]
for k, var in (("b", "A"), ("c", "B"), ("e", "C")):
    export_mesh("SM_Cim_Celandine_" + var, tuft_bmesh(bpy.data.objects[f"celandine_01_{k}_LOD1"]), mat)
preview("celandine")

with open(os.path.join(OUT, "export_report.json"), "w") as f:
    json.dump(REPORT, f, indent=1)
print("DONE")
# deliberately no save
