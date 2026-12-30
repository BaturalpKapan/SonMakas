exec(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/f_ortak.py').read())
L = LS['Landscape3']
for fmt in [unreal.TextureRenderTargetFormat.RTF_RGBA8, unreal.TextureRenderTargetFormat.RTF_RGBA16F]:
    rt = unreal.RenderingLibrary.create_render_target2d(world, N, N, fmt, unreal.LinearColor(0.5, 0, 0, 1), False)
    print('RT', rt.get_editor_property('render_target_format'), rt.get_editor_property('size_x'))
    print('pre', unreal.RenderingLibrary.read_render_target_raw_pixel(world, rt, 10, 10))
    ok = L.landscape_export_heightmap_to_render_target(rt, False, True)
    print('ok', ok)
    for x, y in [(10, 10), (503, 317), (300, 300)]:
        print('  px', x, y, unreal.RenderingLibrary.read_render_target_pixel(world, rt, x, y), unreal.RenderingLibrary.read_render_target_raw_pixel(world, rt, x, y))
print('DONE')
