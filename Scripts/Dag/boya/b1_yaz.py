# write L3 weightmaps from PNGs (R channel) into edit layer 0; usage: set DIR in b1_arg.txt
import sys, os
sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya')
import importlib, bo; importlib.reload(bo)
import unreal
DIR = open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya/b1_arg.txt').read().strip()
L = bo.LS['Landscape3']
print('edit layers', [e.get_name_bp() for e in L.get_edit_layers_bp()])
for f in sorted(os.listdir(DIR)):
    if not f.endswith('.png'): continue
    name = f[:-4]
    data = open(os.path.join(DIR, f), 'rb').read()
    tex = unreal.RenderingLibrary.import_buffer_as_texture2d(bo.world, list(data))
    tex.set_editor_property('srgb', False)
    tex.set_editor_property('filter', unreal.TextureFilter.TF_NEAREST)
    tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    rt = unreal.RenderingLibrary.create_render_target2d(bo.world, bo.N, bo.N, unreal.TextureRenderTargetFormat.RTF_RGBA32F, unreal.LinearColor(0, 0, 0, 0), False)
    canvas, size, ctx = unreal.RenderingLibrary.begin_draw_canvas_to_render_target(bo.world, rt)
    canvas.draw_texture(tex, unreal.Vector2D(0, 0), unreal.Vector2D(bo.N, bo.N), unreal.Vector2D(0, 0), unreal.Vector2D(1, 1), unreal.LinearColor(1, 1, 1, 1), unreal.BlendMode.BLEND_OPAQUE, 0.0, unreal.Vector2D(0, 0))
    unreal.RenderingLibrary.end_draw_canvas_to_render_target(bo.world, ctx)
    ok = L.landscape_import_weightmap_from_render_target(rt, unreal.Name(name), 0)
    print('IMPORT', name, ok)
