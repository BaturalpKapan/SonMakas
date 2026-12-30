import unreal
bp = unreal.load_asset('/Game/TopDown/Blueprints/BP_TopDownCharacter')
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
L = unreal.SubobjectDataBlueprintFunctionLibrary
hs = sds.k2_gather_subobject_data_for_blueprint(bp)
name = {}
for h in hs:
    d=L.get_data(h); o=L.get_object(d); name[str(h)] = o
for h in hs:
    d = L.get_data(h); o = L.get_object(d)
    ph = L.get_parent_handle(d); po = L.get_object(L.get_data(ph)) if L.is_handle_valid(ph) else None
    line = [str(L.get_variable_name(d)), o.get_path_name(), 'parent=', po.get_name() if po else None]
    if isinstance(o, unreal.SceneComponent):
        line += [o.get_editor_property('relative_location'), o.get_editor_property('relative_rotation'), 'attachParent', o.get_attach_parent().get_name() if o.get_attach_parent() else None]
    if isinstance(o, unreal.CameraComponent): line += ['fov', o.get_editor_property('field_of_view'), 'active', o.get_editor_property('auto_activate')]
    print(*line)
