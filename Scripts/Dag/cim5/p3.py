import unreal, json
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lgt = unreal.load_asset('/Game/Cevre/Cim/LGT_GrassMedium')
for g in lgt.get_editor_property('grass_varieties'):
    m = g.get_editor_property('grass_mesh'); bb = m.get_bounding_box()
    print(m.get_path_name(), [round(bb.max.x - bb.min.x), round(bb.max.y - bb.min.y), round(bb.max.z - bb.min.z)])
ifa = [a for a in sub.get_all_level_actors() if isinstance(a, unreal.InstancedFoliageActor)][0]
for h in ifa.get_components_by_class(unreal.InstancedStaticMeshComponent):
    m = h.get_editor_property('static_mesh'); bb = m.get_bounding_box()
    print('FOL', m.get_name(), [round(bb.max.x - bb.min.x), round(bb.max.y - bb.min.y), round(bb.max.z - bb.min.z)])
ifa.set_is_temporarily_hidden_in_editor(True)
print('ifa hidden')
