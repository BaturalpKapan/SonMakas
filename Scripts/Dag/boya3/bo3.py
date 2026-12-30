# common helpers for boya3 (run inside UE)
import unreal, os, json
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
LS = {a.get_actor_label(): a for a in acts if isinstance(a, unreal.Landscape)}
N = 505
LAYERS = ['Yamac','Kaya','DampSand','ForestFloor','GrayRocks','RockyTrail','BrownMud','FarmSoil','LeafyGrass','Boulder','RockMoss','GrassMedium','GravelOnSoil','Snow']
B3 = 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3'
def rt(fmt=unreal.TextureRenderTargetFormat.RTF_RGBA8):
    return unreal.RenderingLibrary.create_render_target2d(world, N, N, fmt, unreal.LinearColor(0, 0, 0, 0), False)
def box(off=-0.5):
    b = unreal.Box2D(unreal.Vector2D(off, off), unreal.Vector2D(504 - off, 504 - off))
    try: b.set_editor_property('is_valid', True)
    except Exception as ex: pass
    return b
def render4(L, names, off=-0.5):
    r = rt()
    ok = L.render_weightmaps(L.get_actor_transform(), box(off), [unreal.Name(n) for n in names], r)
    px = unreal.RenderingLibrary.read_render_target_raw(world, r, False)
    return ok, px
def export_layers(L, path, off=-0.5):
    out = bytearray(); stats = {}
    for k in range(0, len(LAYERS), 4):
        names = LAYERS[k:k+4]
        ok, px = render4(L, names, off)
        chans = [bytearray(N*N) for _ in names]
        for i, c in enumerate(px):
            v = (c.r, c.g, c.b, c.a)
            for j in range(len(names)):
                q = int(round(v[j]))
                chans[j][i] = 0 if q < 0 else (255 if q > 255 else q)
        for j, n in enumerate(names):
            out += chans[j]; stats[n] = (ok, sum(1 for b in chans[j] if b), max(chans[j]))
    open(path, 'wb').write(bytes(out))
    return stats
def export_height(L, path):
    r = unreal.RenderingLibrary.create_render_target2d(world, N, N, unreal.TextureRenderTargetFormat.RTF_RGBA32F, unreal.LinearColor(0,0,0,0), False)
    L.landscape_export_heightmap_to_render_target(r, True, True)
    L.landscape_export_heightmap_to_render_target(r, True, True)
    px = unreal.RenderingLibrary.read_render_target_raw(world, r, False)
    buf = bytearray(N*N*2)
    for i, c in enumerate(px):
        buf[2*i] = int(round(c.r*255)); buf[2*i+1] = int(round(c.g*255))
    open(path, 'wb').write(bytes(buf))
def key(lab): return lab.replace('-', 'm')
def write_png_layer(L, pngpath, name, layer_idx):
    data = open(pngpath, 'rb').read()
    tex = unreal.RenderingLibrary.import_buffer_as_texture2d(world, list(data))
    tex.set_editor_property('srgb', False)
    tex.set_editor_property('filter', unreal.TextureFilter.TF_NEAREST)
    tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    r = unreal.RenderingLibrary.create_render_target2d(world, N, N, unreal.TextureRenderTargetFormat.RTF_RGBA32F, unreal.LinearColor(0, 0, 0, 0), False)
    canvas, size, ctx = unreal.RenderingLibrary.begin_draw_canvas_to_render_target(world, r)
    canvas.draw_texture(tex, unreal.Vector2D(0, 0), unreal.Vector2D(N, N), unreal.Vector2D(0, 0), unreal.Vector2D(1, 1), unreal.LinearColor(1, 1, 1, 1), unreal.BlendMode.BLEND_OPAQUE, 0.0, unreal.Vector2D(0, 0))
    unreal.RenderingLibrary.end_draw_canvas_to_render_target(world, ctx)
    return L.landscape_import_weightmap_from_render_target(r, unreal.Name(name), layer_idx)
ALL = LAYERS + ['Balast', 'Camur', 'Kum', 'Kuru Ot', 'Toprak']
def export_png(L, names, path):
    r = rt()
    ok = L.render_weightmaps(L.get_actor_transform(), box(), [unreal.Name(n) for n in names], r)
    d, f = os.path.split(path)
    unreal.RenderingLibrary.export_render_target(world, r, d, f)
    return ok
def export_all(L, d, k, names=None):
    names = names or ALL
    for b in range(0, len(names), 4):
        export_png(L, names[b:b+4], '%s/%s_w%d.png' % (d, k, b // 4))
