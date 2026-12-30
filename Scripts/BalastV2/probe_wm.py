"""Her Landscape icin hedef katmanlari listeler, Balast ve GravelOnSoil weightmap'lerini PNG'ye aktarir."""
import unreal as u, pathlib
W = pathlib.Path(__file__).parent
out = W / 'probe'; out.mkdir(exist_ok=True)
ue = u.get_editor_subsystem(u.UnrealEditorSubsystem)
world = ue.get_editor_world()
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
    if not isinstance(a, u.Landscape):
        continue
    lab = a.get_actor_label()
    names = [str(n) for n in a.get_target_layer_names()]
    print('WM', lab, 'targets=' + str(names))
    for layer in ('Balast', 'GravelOnSoil'):
        if layer not in names:
            print('WM', lab, layer, 'NOT_A_TARGET'); continue
        rt = u.RenderingLibrary.create_render_target2d(world, 505, 505, u.TextureRenderTargetFormat.RTF_RGBA8)
        ok = a.render_weightmap(a.get_actor_transform(), u.Box2D(min=u.Vector2D(0, 0), max=u.Vector2D(504, 504)), layer, rt)
        fn = lab + '_' + layer + '.png'
        u.RenderingLibrary.export_render_target(world, rt, str(out), fn)
        print('WM', lab, layer, 'render_ok=' + str(ok), 'file=' + fn)
