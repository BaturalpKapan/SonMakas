import sys; sys.path.insert(0, r'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya3')
import importlib, bo3; importlib.reload(bo3)
import unreal
L = bo3.LS['Landscape3']
r = bo3.rt()
ok = L.render_weightmaps(L.get_actor_transform(), bo3.box(), [unreal.Name(n) for n in ['Yamac','Kaya','GrassMedium','GravelOnSoil']], r)
unreal.RenderingLibrary.export_render_target(bo3.world, r, bo3.B3, '_test.png')
px = unreal.RenderingLibrary.read_render_target_raw(bo3.world, r, False)
open(bo3.B3 + '/_test_raw.bin', 'wb').write(bytes(bytearray(int(round(v)) for c in px for v in (c.r, c.g, c.b, c.a))))
print('ok', ok)
