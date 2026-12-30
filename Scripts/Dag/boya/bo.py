# common helpers for landscape paint work (run inside UE)
import unreal, os, json
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
LS = {lab: [a for a in acts if a.get_actor_label() == lab][0] for lab in ['Landscape3', 'Ag_Zemin_2_-1']}
N = 505
LAYERS = ['Yamac','Kaya','DampSand','ForestFloor','GrayRocks','RockyTrail','BrownMud','FarmSoil','LeafyGrass','Boulder','RockMoss','GrassMedium','GravelOnSoil','Snow']
def rt(fmt=unreal.TextureRenderTargetFormat.RTF_RGBA8):
    return unreal.RenderingLibrary.create_render_target2d(world, N, N, fmt, unreal.LinearColor(0, 0, 0, 0), False)
def box(off=-0.5):
    b = unreal.Box2D(unreal.Vector2D(off, off), unreal.Vector2D(504 - off, 504 - off))
    try: b.set_editor_property('is_valid', True)
    except Exception as ex: print('isvalid', ex)
    return b
def render4(L, names, off=-0.5):
    r = rt()
    ok = L.render_weightmaps(L.get_actor_transform(), box(off), [unreal.Name(n) for n in names], r)
    px = unreal.RenderingLibrary.read_render_target_raw(world, r, False)
    return ok, px
def export_layers(L, path, off=-0.5):
    """write uint8 per layer, layer-major, N*N each; returns stats"""
    out = bytearray(); stats = {}
    for k in range(0, len(LAYERS), 4):
        names = LAYERS[k:k+4]
        ok, px = render4(L, names, off)
        chans = [bytearray(N*N) for _ in names]; err = 0.0
        for i, c in enumerate(px):
            v = (c.r, c.g, c.b, c.a)
            for j in range(len(names)):
                f = v[j]; q = int(round(f))
                if q < 0: q = 0
                if q > 255: q = 255
                e = abs(f - q)
                if e > err: err = e
                chans[j][i] = q
        for j, n in enumerate(names):
            out += chans[j]; stats[n] = (ok, sum(1 for b in chans[j] if b), max(chans[j]), round(err, 4))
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
