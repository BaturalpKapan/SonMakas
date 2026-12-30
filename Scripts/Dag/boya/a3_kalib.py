import sys
sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya')
import importlib, bo; importlib.reload(bo)
import unreal
L = bo.LS['Landscape3']
r = unreal.RenderingLibrary.create_render_target2d(bo.world, 505, 505, unreal.TextureRenderTargetFormat.RTF_RGBA32F, unreal.LinearColor(0,0,0,0), False)
L.landscape_export_heightmap_to_render_target(r, True, True)
L.landscape_export_heightmap_to_render_target(r, True, True)
print('rawref', unreal.RenderingLibrary.read_render_target_raw(bo.world, r, False)[100000])
ref = [int(round(c.r*255))*256 + int(round(c.g*255)) for c in unreal.RenderingLibrary.read_render_target_raw(bo.world, r, False)]
for off in [-0.5, 0.0]:
    r8 = bo.rt()
    ok = L.render_heightmap(L.get_actor_transform(), bo.box(off), r8)
    px = unreal.RenderingLibrary.read_render_target_raw(bo.world, r8, False)
    nonint = sum(1 for c in px[:5000] if abs(c.r*255-round(c.r*255))>0.01)
    print('raw8', px[100000]); v = [int(round(c.r))*256 + int(round(c.g)) for c in px]
    diff = [abs(a-b) for a, b in zip(v, ref)]
    print('off', off, ok, 'nonint', nonint, 'mism', sum(1 for d in diff if d), 'maxdiff', max(diff), 'sample', v[100000:100004], ref[100000:100004])
