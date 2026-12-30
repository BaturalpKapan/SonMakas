# v3 ortak yardimcilar (editor icinde)
import unreal as u, os, json
W = 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastV2'
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
LS = {a.get_actor_label(): a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if isinstance(a, u.Landscape)}
RAY = ['Landscape', 'Landscape2', 'Landscape3', 'Landscape4', 'Ag_Zemin_-1_-1', 'Ag_Zemin_-1_0', 'Ag_Zemin_0_-2', 'Ag_Zemin_0_1', 'Ag_Zemin_1_1', 'Ag_Zemin_2_-1', 'Ag_Zemin_2_0']
LAYERS = ['Yamac', 'Kaya', 'DampSand', 'ForestFloor', 'GrayRocks', 'RockyTrail', 'BrownMud', 'FarmSoil', 'LeafyGrass', 'Boulder', 'RockMoss', 'GrassMedium', 'GravelOnSoil', 'Snow']
N = 505
def key(lab): return lab.replace('-', 'm')
def box():
    return u.Box2D(u.Vector2D(-0.5, -0.5), u.Vector2D(504.5, 504.5))
def export_weights(L, d, k):
    os.makedirs(d, exist_ok=True)
    for b in range(0, len(LAYERS), 4):
        names = LAYERS[b:b + 4]
        r = u.RenderingLibrary.create_render_target2d(world, N, N, u.TextureRenderTargetFormat.RTF_RGBA8, u.LinearColor(0, 0, 0, 0), False)
        L.render_weightmaps(L.get_actor_transform(), box(), [u.Name(n) for n in names], r)
        u.RenderingLibrary.export_render_target(world, r, d, '%s_w%d.png' % (k, b // 4))
def export_height(L, path):
    r = u.RenderingLibrary.create_render_target2d(world, N, N, u.TextureRenderTargetFormat.RTF_RGBA32F, u.LinearColor(0, 0, 0, 0), False)
    L.landscape_export_heightmap_to_render_target(r, True, True)
    L.landscape_export_heightmap_to_render_target(r, True, True)
    px = u.RenderingLibrary.read_render_target_raw(world, r, False)
    buf = bytearray(N * N * 2)
    for i, c in enumerate(px):
        buf[2 * i] = int(round(c.r * 255)); buf[2 * i + 1] = int(round(c.g * 255))
    open(path, 'wb').write(bytes(buf))
def write_png_layer(L, pngpath, name, layer_idx):
    data = open(pngpath, 'rb').read()
    tex = u.RenderingLibrary.import_buffer_as_texture2d(world, list(data))
    tex.set_editor_property('srgb', False)
    tex.set_editor_property('filter', u.TextureFilter.TF_NEAREST)
    tex.set_editor_property('mip_gen_settings', u.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    r = u.RenderingLibrary.create_render_target2d(world, N, N, u.TextureRenderTargetFormat.RTF_RGBA32F, u.LinearColor(0, 0, 0, 0), False)
    canvas, size, ctx = u.RenderingLibrary.begin_draw_canvas_to_render_target(world, r)
    canvas.draw_texture(tex, u.Vector2D(0, 0), u.Vector2D(N, N), u.Vector2D(0, 0), u.Vector2D(1, 1), u.LinearColor(1, 1, 1, 1), u.BlendMode.BLEND_OPAQUE, 0.0, u.Vector2D(0, 0))
    u.RenderingLibrary.end_draw_canvas_to_render_target(world, ctx)
    return L.landscape_import_weightmap_from_render_target(r, u.Name(name), layer_idx)
def arg(name):
    return json.load(open(W + '/v3/' + name))
