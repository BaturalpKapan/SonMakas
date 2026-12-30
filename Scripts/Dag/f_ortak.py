import unreal, os, struct
OUT = r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/dikis_tmp'
os.makedirs(OUT, exist_ok=True)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
LS = {lab: [a for a in acts if a.get_actor_label() == lab][0] for lab in ['Landscape3', 'Ag_Zemin_2_-1']}
KEY = {'Landscape3': 'L3', 'Ag_Zemin_2_-1': 'AgZemin'}
N = 505
def make_rt():
    return unreal.RenderingLibrary.create_render_target2d(world, N, N, unreal.TextureRenderTargetFormat.RTF_RGBA8, unreal.LinearColor(0, 0, 0, 1), False)
def export(lab, tag):
    L = LS[lab]
    rt = unreal.RenderingLibrary.create_render_target2d(world, N, N, unreal.TextureRenderTargetFormat.RTF_RGBA32F, unreal.LinearColor(0, 0, 0, 0), False)
    ok = L.landscape_export_heightmap_to_render_target(rt, True, True)
    px = unreal.RenderingLibrary.read_render_target_raw(world, rt, False)
    assert len(px) == N * N, len(px)
    buf = bytearray(N * N * 2); bad = 0
    for i, c in enumerate(px):
        r = c.r * 255.0; g = c.g * 255.0
        ri = int(round(r)); gi = int(round(g))
        if abs(r - ri) > 0.01 or abs(g - gi) > 0.01: bad += 1
        buf[2 * i] = ri; buf[2 * i + 1] = gi   # big-endian uint16 (R=hi, G=lo)
    print('NONINT', bad)
    p = os.path.join(OUT, '%s_%s.bin' % (KEY[lab], tag))
    open(p, 'wb').write(bytes(buf))
    print('EXPORT', lab, tag, ok, p)
def set_vis(lab, base, dag):
    L = LS[lab]; ls = L.get_edit_layers_bp()
    ls[0].set_editor_property('visible', base); ls[1].set_editor_property('visible', dag)
    L.force_layers_full_update()
    print('VIS', lab, [(x.get_name_bp(), x.get_editor_property('visible')) for x in ls])
VIS = unreal.TraceTypeQuery.ECC_VISIBILITY
def h(x, y, keep):
    ign = [a for a in LS.values() if a is not keep]
    rs = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x, y, 50000), unreal.Vector(x, y, -50000), VIS, True, ign, unreal.DrawDebugTrace.NONE, True)
    for hh in (rs or []):
        t = hh.to_tuple()
        if t[9] == keep: return round(t[5].z, 2)
    return None
PTS = [(75960, -43900, 'Landscape3'), (75960, -38300, 'Landscape3'), (75960, -35100, 'Landscape3'), (60000, -40000, 'Landscape3'),
       (75980, -43900, 'Ag_Zemin_2_-1'), (75980, -35100, 'Ag_Zemin_2_-1'), (90000, -40000, 'Ag_Zemin_2_-1')]
def traces():
    return [h(x, y, LS[l]) for x, y, l in PTS]
def rt_from_png(png):
    data = open(png, 'rb').read()
    tex = unreal.RenderingLibrary.import_buffer_as_texture2d(world, list(data))
    tex.set_editor_property('srgb', False)
    tex.set_editor_property('filter', unreal.TextureFilter.TF_NEAREST)
    tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    rt = unreal.RenderingLibrary.create_render_target2d(world, N, N, unreal.TextureRenderTargetFormat.RTF_RGBA32F, unreal.LinearColor(0, 0, 0, 0), False)
    canvas, size, ctx = unreal.RenderingLibrary.begin_draw_canvas_to_render_target(world, rt)
    canvas.draw_texture(tex, unreal.Vector2D(0, 0), unreal.Vector2D(N, N), unreal.Vector2D(0, 0), unreal.Vector2D(1, 1), unreal.LinearColor(1, 1, 1, 1), unreal.BlendMode.BLEND_OPAQUE, 0.0, unreal.Vector2D(0, 0))
    unreal.RenderingLibrary.end_draw_canvas_to_render_target(world, ctx)
    return rt
def rt_read(rt):
    px = unreal.RenderingLibrary.read_render_target_raw(world, rt, False)
    out = []
    for c in px:
        out.append(int(round(c.r * 255.0)) * 256 + int(round(c.g * 255.0)))
    return out, px
def png_vals(png_vals_file):
    import struct
    b = open(png_vals_file, 'rb').read()
    return list(struct.unpack('>%dH' % (len(b) // 2), b))
