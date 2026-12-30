exec(open(r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/f_ortak.py').read())
for lab in LS: set_vis(lab, True, True)
print('render_heightmap ::', unreal.Landscape.render_heightmap.__doc__)
L = LS['Landscape3']
for fmt in [unreal.TextureRenderTargetFormat.RTF_RGBA32F, unreal.TextureRenderTargetFormat.RTF_RGBA16F]:
    rt = unreal.RenderingLibrary.create_render_target2d(world, N, N, fmt, unreal.LinearColor(0.5, 0, 0, 1), False)
    ok = L.landscape_export_heightmap_to_render_target(rt, True, True)
    print(fmt, ok, [unreal.RenderingLibrary.read_render_target_raw_pixel(world, rt, x, y) for x, y in [(10, 10), (503, 317), (300, 300)]])
print('DONE')
